"""3D-Automodelle wie in Panoptes (gemeinsames Manifest).

- Bekannte Autos liegen im Paket (static/modelle/: manifest.json und .glb). Dafuer gibt es keinen Netzabruf und keine Zustimmung.
- Nur neuere Modelle, die noch nicht im Paket sind, kommen mit Zustimmung von byd.serveone.at/tiles/models/.
- Welches Modell: Modell-Kennung aus Panoptes, sonst der Modellname (nur genaue Namen, nie Teiltreffer: ein Sealion 5
  ist kein Sealion 7). Kennt das Manifest das Auto nicht, bleibt es bei Foto/Silhouette - nie ein fremdes Auto.
- Gezeigt werden nur unsere eigenen Modelle (license "eigenes Modell", ab Manifest 21). Aeltere Eintraege anderer
  Urheber werden nicht geladen; darum braucht die Oberflaeche auch keine fremde Namensnennung.
- Ein Server-Modell wird EINMAL geladen, gegen die sha256 aus dem Manifest geprueft und lokal abgelegt.
  Passt eine abgelegte Datei nicht mehr zum Manifest, wird sie neu geladen bzw. geloescht (alte Modelle).
"""
import hashlib
import json
import os
import re
import time
import urllib.request

MANIFEST_URL = "https://byd.serveone.at/tiles/models/manifest.json"
BASIS_URL = "https://byd.serveone.at/tiles/models/"
MAX_BYTES = 8 * 1024 * 1024
EIGEN = "eigenes Modell"            # Wert von "license" im Manifest ab Version 21


PAKET_ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "modelle")
_PAKET = {"d": None}


def paket():
    """Manifest der mitgelieferten Modelle (einmal gelesen). Fehlt es, ist einfach kein Modell im Paket."""
    if _PAKET["d"] is None:
        try:
            with open(os.path.join(PAKET_ORDNER, "manifest.json"), encoding="utf-8") as f:
                _PAKET["d"] = json.load(f)
        except (OSError, ValueError) as e:
            print("3D-Modell: Modelle im Paket nicht lesbar:", type(e).__name__, e)
            _PAKET["d"] = {"models": []}
    return _PAKET["d"]


def paket_datei(m):
    """Bytes eines mitgelieferten Modells, geprueft wie ein geladenes."""
    with open(os.path.join(PAKET_ORDNER, m["file"]), "rb") as f:
        daten = f.read()
    if hashlib.sha256(daten).hexdigest() != m["sha256"]:
        raise ValueError("Modell im Paket ist beschädigt (sha256)")
    return daten


def _schluessel(text):
    return re.sub(r"[^0-9a-z]", "", str(text or "").lower())


def modell_id(modellname, manifest=None):
    """Kennung zu einem Modellnamen oder ''. Genauer Vergleich (ohne Gross/Klein, Leer- und Satzzeichen)."""
    import gemeinsame_daten as gd
    vid = gd.aus_name(modellname)
    if vid:
        return gd.modell_id(vid)
    n = _schluessel(modellname)
    if n:
        for m in (manifest or {}).get("models") or []:
            if n in {_schluessel(x) for x in [m.get("id"), m.get("name")] + list(m.get("aliases") or [])}:
                return m.get("id") or ""
    return ""


def eintrag(manifest, mid):
    """Manifest-Eintrag, wenn es unser eigenes Modell ist und es wirklich ladbar ist, sonst None."""
    for m in (manifest or {}).get("models") or []:
        if m.get("id") == mid:
            f = m.get("file")
            if m.get("verfuegbar") and m.get("license") == EIGEN \
                    and isinstance(f, str) and re.fullmatch(r"[a-z0-9_-]+\.glb", f) \
                    and re.fullmatch(r"[0-9a-f]{64}", str(m.get("sha256") or "")):
                return m
            return None
    return None


def info(m, farben=()):
    """Was die Oberflaeche braucht."""
    return {"verfuegbar": True, "id": m["id"], "name": m.get("name") or m["id"], "license": m["license"],
            "attribution": m.get("attribution") or "", "sha256": m["sha256"],
            "paint": m.get("paintMeshHint") or "bodypaint", "farben": list(farben)}


def _hole(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "ev-cockpit"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        daten = r.read(MAX_BYTES + 1)
    if len(daten) > MAX_BYTES:
        raise ValueError("Modell zu gross")
    return daten


def datei(m, ordner, hole=_hole):
    """Pfad zur lokal abgelegten, gepruften .glb. Laedt nur, wenn sie fehlt oder nicht passt."""
    ziel = os.path.join(ordner, m["file"])
    if os.path.exists(ziel):
        with open(ziel, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() == m["sha256"]:
                return ziel
    daten = hole(BASIS_URL + m["file"])
    if hashlib.sha256(daten).hexdigest() != m["sha256"]:
        raise ValueError("Modell stimmt nicht mit dem Manifest überein (sha256)")
    os.makedirs(ordner, exist_ok=True)
    tmp = ziel + ".tmp"
    with open(tmp, "wb") as f:
        f.write(daten)
    os.replace(tmp, ziel)
    return ziel


def aufraeumen(manifest, ordner):
    """Loescht abgelegte .glb, die nicht (mehr) zu einem eigenen Modell im Manifest gehoeren - z. B. alte Modelle."""
    gut = {(m["file"], m["sha256"]) for m in (eintrag(manifest, x.get("id")) for x in manifest.get("models") or []) if m}
    weg = []
    for n in os.listdir(ordner) if os.path.isdir(ordner) else ():
        p = os.path.join(ordner, n)
        if n.endswith(".glb") and os.path.isfile(p):
            with open(p, "rb") as f:
                passt = (n, hashlib.sha256(f.read()).hexdigest()) in gut
            if not passt:
                os.remove(p)
                weg.append(n)
    return weg


class Manifest:
    """Manifest hoechstens alle 6 h neu holen; frisch=True holt es sofort (Datei auf dem Server wurde getauscht).
    Ist der Server beim Auffrischen nicht erreichbar, gilt das zuletzt geladene weiter."""

    def __init__(self, hole=_hole, uhr=time.time):
        self.hole, self.uhr, self.t, self.d = hole, uhr, 0.0, None

    def get(self, frisch=False):
        if frisch or self.d is None or self.uhr() - self.t > 6 * 3600:
            try:
                self.d = json.loads(self.hole(MANIFEST_URL).decode("utf-8"))
                self.t = self.uhr()
            except Exception:
                if self.d is None:
                    raise
        return self.d
