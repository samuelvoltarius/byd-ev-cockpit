"""Offizielles Fahrzeugbild als Ersatz, wenn Panoptes nicht erreichbar ist (1.25).

Die Bildadresse steht in BYDs Fahrzeugliste (`cfPic.picMainUrl`, pyBYD `pic_main_url`). Das Cockpit nimmt sie NUR aus
Abrufen, die es ohnehin macht (Assistent "Fahrzeuge abrufen" bzw. hoechstens einmal pro Woche im laufenden Cloud-Abruf,
nach dem Login, der dort sowieso passiert). Nie get_vehicle_realtime dafuer, nie neue Zugangsdaten.
Geladen wird wie in Panoptes (FahrzeugBild.java): nur https, nur Hosts unter byd.auto, keine Weiterleitung, hoechstens
3 MB, nur PNG/JPEG/WebP (am Dateikopf geprueft). Das Bild liegt danach im Profilordner und wird hoechstens alle 30 Tage neu geholt.
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request

MAX_BYTES = 3 * 1024 * 1024
NEU_NACH_S = 30 * 86400
VERSUCH_ALLE_S = 7 * 86400


def url_erlaubt(url):
    if not isinstance(url, str) or not url or len(url) > 512:
        return False
    try:
        u = urllib.parse.urlsplit(url)
    except ValueError:
        return False
    if u.scheme.lower() != "https" or "@" in u.netloc:
        return False
    host = (u.hostname or "").lower()
    try:
        port = u.port
    except ValueError:
        return False
    return (host == "byd.auto" or host.endswith(".byd.auto")) and port in (None, 443)


def url_aus_fahrzeug(v):
    """pyBYD-Vehicle (oder dict) -> Bildadresse oder ''. Nimmt pic_main_url, sonst cfPic.picMainUrl aus den Rohdaten."""
    u = getattr(v, "pic_main_url", None) or (v.get("picMainUrl") if isinstance(v, dict) else None)
    if not u:
        raw = getattr(v, "raw", None) if not isinstance(v, dict) else v
        if isinstance(raw, dict):
            pic = raw.get("cfPic")
            u = (pic.get("picMainUrl") if isinstance(pic, dict) else None) or raw.get("picMainUrl")
    u = str(u or "").strip()
    return u if url_erlaubt(u) else ""


def art(daten):
    if not daten or len(daten) < 12:
        return None
    if daten[:4] == b"\x89PNG":
        return "image/png"
    if daten[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if daten[:4] == b"RIFF" and daten[8:12] == b"WEBP":
        return "image/webp"
    return None


class _KeineWeiterleitung(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def laden(url, oeffner=None, timeout=10):
    """-> (bytes, art) oder None. Nie einer Weiterleitung folgen."""
    if not url_erlaubt(url):
        return None
    o = oeffner or urllib.request.build_opener(_KeineWeiterleitung())
    try:
        with o.open(urllib.request.Request(url, headers={"User-Agent": "ev-cockpit"}), timeout=timeout) as r:
            if getattr(r, "status", 200) != 200:
                return None
            d = r.read(MAX_BYTES + 1)
    except (urllib.error.URLError, OSError, ValueError):
        return None
    a = art(d)
    return (d, a) if a and len(d) <= MAX_BYTES else None


def aus_cache(ordner):
    """Gespeichertes Bild (bytes, art, stand) oder None."""
    try:
        meta = json.loads((ordner / "fahrzeugbild.json").read_text("utf-8"))
        d = (ordner / "fahrzeugbild.bin").read_bytes()
    except Exception:
        return None
    a = art(d)
    if not a or len(d) > MAX_BYTES:
        return None
    return d, a, float(meta.get("stand") or 0), str(meta.get("url") or "")


def holen(ordner, url, uhr=time.time, lader=laden):
    """Bild aus dem Zwischenspeicher; ist es aelter als 30 Tage oder zu einer anderen Adresse, einmal neu laden.
    Scheitert das Laden, bleibt das alte Bild. -> (bytes, art) oder None."""
    c = aus_cache(ordner)
    if c and (c[3] == url or not url) and uhr() - c[2] < NEU_NACH_S:
        return c[0], c[1]
    if not url_erlaubt(url):
        return (c[0], c[1]) if c else None
    neu = lader(url)
    if not neu:
        return (c[0], c[1]) if c else None
    try:
        ordner.mkdir(parents=True, exist_ok=True)
        tmp = ordner / "fahrzeugbild.bin.neu"
        tmp.write_bytes(neu[0])
        tmp.replace(ordner / "fahrzeugbild.bin")
        (ordner / "fahrzeugbild.json").write_text(json.dumps({"stand": uhr(), "url": url}), "utf-8")
    except OSError:
        pass
    return neu
