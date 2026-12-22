"""1.29: Wallbox-Einrichtung vom Auto uebernehmen (Panoptes ab 0.1.43.41, Vertrag wallbox-einrichtung/1).

Die Wallbox wird einmal im Auto eingerichtet. Das Cockpit liest ueber seine Kopplung (Art cockpit):
  GET /api/wallbox/einrichtung -> {ok, vertrag, quelle, eingerichtet, schluesselGeteilt, evcc?, ha?, tuya?, modelle}
  GET /api/wallbox/modelle     -> {ok, tuya, tuyaSha256, modbus, modbusSha256}
Den Schalter "teilen" (POST /api/wallbox/teilen) stellt nur der Besitzer im Auto um; ab Werk ist er aus. Das Cockpit
verlangt keine eigene Freigabe, es richtet sich nach der Antwort (Panoptes 0.1.43.41, WallboxEinrichtung.ausfuhr):
- Jede gelieferte Einrichtung (Tuya oder HA) darf angeboten werden. HA kommt auch bei Schalter aus vollstaendig
  (url + ladepunkte, es gibt dort kein Geheimnis).
- "Nicht freigegeben" meldet Panoptes nur indirekt: schluesselGeteilt=false und ein Geraet mit localKeyGesetzt=true,
  aber ohne localKey. Dann zeigt das Cockpit den Hinweis HINWEIS_FREIGABE (die Uebernahme ohne Schluessel bleibt moeglich).

Regeln:
- Nie still: uebernommen wird nur auf Klick, eine vorhandene andere Einrichtung nur nach zweiter Bestaetigung.
- Der Tuya-localKey kommt nur im Server an, nie im Browser, nie im Log. Gespeichert wird er wie jedes Wallbox-Geheimnis
  (wallbox_tuya_keys, geheim.py: DPAPI / Schluesselbund).
- Freigaben zum Steuern kommen nie mit (das Auto gibt sie nicht heraus); sie bleiben eine eigene Bestaetigung im Cockpit.
- Gleiche Regeln wie die Home-Assistant-Integration (REGELN unten): Adresse nur Heimnetz (RFC 1918) oder 100.64.0.0/10 (eigenes
  VPN), nie IPv6, Loopback oder oeffentlich; ein Name nur, wenn er allein auf solche Adressen aufloest (network_safety.private_ziel
  prueft beim Speichern und bei jeder Anfrage). Tuya-Protokoll 3.3, 3.4, 3.5; fehlt die Angabe, gilt 3.3. Geraete-ID 6 bis 64
  Buchstaben und Ziffern. Zugang nur "lan". Was davon abweicht, wird gar nicht erst angeboten.
  Bewusst anders als HA: Ist die Weitergabe im Auto aus, bietet das Cockpit die Uebernahme trotzdem an und bittet um den Schluessel.
- HA-Token und evcc-Schluessel gibt das Auto nie heraus; bei HA bleibt das Token Sache des Cockpits.
Nur Standardbibliothek.
"""
import hashlib
import ipaddress
import json
import os
import re
import urllib.error
from pathlib import Path

import tuya_lan
import wallbox_quellen as wq
from network_safety import private_ipv4

VERTRAG = "wallbox-einrichtung/1"
PFAD_EINRICHTUNG = "/api/wallbox/einrichtung"
PFAD_MODELLE = "/api/wallbox/modelle"
HINWEIS_FREIGABE = "Im Auto unter Wallbox → Weitergeben erlauben"
QUELLEN = ("tuya", "ha")                       # was das Cockpit selbst als Wallbox-Quelle kennt
GERAETE_ID = re.compile(r"[A-Za-z0-9]{6,64}")
MAX_TABELLE = 512 * 1024
MAX_MODELLE = 200


class Abholfehler(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def _holen(pv, pfad):
    """Ein GET ueber die Kopplung. Fehler nur als Code, nie mit Inhalt der Antwort."""
    try:
        d = pv._get(pfad)
    except urllib.error.HTTPError as e:
        raise Abholfehler("zu_alt" if e.code == 404 else "zugriff" if e.code in (401, 403) else "fehler") from None
    except Exception:
        raise Abholfehler("nicht_erreichbar") from None
    if not isinstance(d, dict):
        raise Abholfehler("antwort_ungueltig")
    st = d.get("_status")
    if st == 403:
        raise Abholfehler("nur_cockpit" if d.get("grund") == "nur_cockpit_oder_ha" else "zugriff")
    if st:
        raise Abholfehler("fehler")
    return d


def einrichtung(pv):
    """GET /api/wallbox/einrichtung (frisch, nie zwischengespeichert - die Antwort kann den Schluessel tragen)."""
    d = _holen(pv, PFAD_EINRICHTUNG)
    if d.get("ok") is not True or d.get("vertrag") != VERTRAG:
        raise Abholfehler("vertrag")
    return d


def _text(v, n):
    return str(v or "").strip()[:n]


def koerper(d):
    """Antwort des Autos -> Eingabe fuer die eigene Speicherung (_wb_einstellungen_speichern). Traegt ggf. den Schluessel!
    None, wenn das Cockpit diese Quelle nicht selbst fuehren kann."""
    q = d.get("quelle")
    if q == "tuya":
        t = d.get("tuya") if isinstance(d.get("tuya"), dict) else {}
        geraete = []
        for g in (t.get("geraete") or [])[:4]:
            if not isinstance(g, dict):
                continue
            o = {"schluessel": _text(g.get("schluessel"), 32), "titel": _text(g.get("titel"), 40),
                 "geraeteId": _text(g.get("geraeteId"), 65), "ip": _text(g.get("ip"), 64),
                 "version": _text(g.get("version"), 8) or "3.3", "modell": g.get("modell") or None,
                 "zuordnung": g.get("zuordnung") if isinstance(g.get("zuordnung"), dict) else None}
            k = g.get("localKey")
            if isinstance(k, str) and k:
                o["localKey"] = k
            geraete.append(o)
        return {"quelle": "tuya", "tuya": {"geraete": geraete}}
    if q == "ha":
        h = d.get("ha") if isinstance(d.get("ha"), dict) else {}
        lp = [z for z in (h.get("ladepunkte") or []) if isinstance(z, dict)][:4]
        return {"quelle": "ha", "ha": {"url": _text(h.get("url"), 200), "ladepunkte": lp}}
    return None


def geraet_grund(g):
    """Warum das Cockpit dieses Tuya-Geraet nicht uebernehmen kann, sonst None. Namen loest erst das Speichern auf."""
    if g["version"] not in tuya_lan.VERSIONEN:
        return "tuya_protokoll"
    if not GERAETE_ID.fullmatch(g["geraeteId"]):
        return "einstellung_ungueltig"
    try:
        ipaddress.ip_address(g["ip"])
    except ValueError:
        return None if g["ip"] else "adresse_gesperrt"
    try:
        private_ipv4(g["ip"])
    except ValueError:
        return "adresse_gesperrt"
    return None


def ohne_geheimnis(k):
    """Kopie ohne localKey (fuer Vergleich und Anzeige)."""
    if not k:
        return k
    k = json.loads(json.dumps(k))
    for g in (k.get("tuya") or {}).get("geraete") or []:
        g.pop("localKey", None)
    return k


def fuer_vergleich(k):
    """HA-Ladepunkte so normalisieren, wie sie gespeichert wuerden (sonst unterscheidet sich der Fingerabdruck nur im Format)."""
    k = ohne_geheimnis(k)
    if k and k.get("quelle") == "ha":
        try:
            k["ha"]["ladepunkte"] = [wq.pruefe_ha_zuordnung(z) for z in k["ha"]["ladepunkte"]]
        except wq.WallboxFehler:
            pass
    return k


def angebot(d, alt_cfg, alt_keys, fingerabdruck, weg=""):
    """Was der Browser sehen darf - nie ein Schluessel. fingerabdruck = _wb_fingerabdruck des Cockpits."""
    q = d.get("quelle")
    freigegeben = d.get("schluesselGeteilt") is True
    out = {"ok": True, "gekoppelt": True, "eingerichtet": bool(d.get("eingerichtet")), "quelle": q,
           "freigegeben": freigegeben, "moeglich": False, "grund": None, "hinweis": None,
           "alt_quelle": (alt_cfg or {}).get("quelle")}
    if not out["eingerichtet"] or not q:
        out["grund"] = "im_auto_nicht_eingerichtet"
        return out
    if q not in QUELLEN:
        out["grund"] = "quelle_nicht_uebernehmbar"          # evcc/direkt/kette: fuehrt das Cockpit nicht als Wallbox-Quelle
        return out
    k = koerper(d)
    zurueck = []                                            # Schluessel im Auto gesetzt, aber nicht weitergegeben
    if q == "tuya":
        t = d.get("tuya") if isinstance(d.get("tuya"), dict) else {}
        if (t.get("zugang") or "lan") != "lan":
            out["grund"] = "tuya_cloud"                     # Cloud-Zugang: das Cockpit spricht Tuya nur im Heimnetz an
            return out
        if not k["tuya"]["geraete"]:
            out["grund"] = "im_auto_nicht_eingerichtet"
            return out
        grund = next((x for x in map(geraet_grund, k["tuya"]["geraete"]) if x), None)
        if grund:
            out["grund"] = grund
            return out
        roh = [g for g in (t.get("geraete") or [])[:4] if isinstance(g, dict)]
        zurueck = [_text(g.get("schluessel"), 32) for g in roh
                   if g.get("localKeyGesetzt") is True and not (isinstance(g.get("localKey"), str) and g.get("localKey"))]
        if freigegeben:
            zurueck = []
        out["geraete"] = [{"titel": g["titel"], "geraeteId": g["geraeteId"], "ip": g["ip"], "version": g["version"],
                           "modell": g["modell"], "schluessel": "localKey" in g} for g in k["tuya"]["geraete"]]
    else:
        if not k["ha"]["url"]:
            out["grund"] = "im_auto_nicht_eingerichtet"
            return out
        out["ha"] = {"url": k["ha"]["url"], "ladepunkte": [_text(z.get("titel"), 40) for z in k["ha"]["ladepunkte"]]}
    fp_neu, fp_alt = fingerabdruck(fuer_vergleich(k)), fingerabdruck(alt_cfg or {})
    gleich = bool(fp_alt) and fp_neu == fp_alt
    if gleich and q == "tuya":                              # gleiche Box, aber hier fehlt noch ein Schluessel, das Auto hat ihn
        gleich = all(alt_keys.get(g["schluessel"]) or "localKey" not in g for g in k["tuya"]["geraete"])
    fehlt = [s for s in zurueck if not alt_keys.get(s)] if gleich else zurueck
    if fehlt:
        out["hinweis"] = HINWEIS_FREIGABE                   # Panoptes gibt den Schluessel (noch) nicht weiter
    out.update(moeglich=True, gleich=gleich, ueberschreibt=bool((alt_cfg or {}).get("quelle")) and fp_neu != fp_alt,
               spaeter=bool(weg) and weg == fp_neu, kennung=fp_neu)
    return out


# ---------------------------------------------------------------- Modellliste (eine Liste: die im Auto)
def sha256_lf(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def _tabelle_gueltig(t):
    if not isinstance(t, dict) or not isinstance(t.get("modelle"), list) or len(t["modelle"]) > MAX_MODELLE:
        return False
    return all(isinstance(m, dict) and isinstance(m.get("id"), str) and m["id"] for m in t["modelle"])


def modelle_abgleichen(pv, eigene=None, cache=None):
    """GET /api/wallbox/modelle. Weicht die Tuya-Liste des Autos (sha256 ueber LF) von der eigenen ab, kommt sie in den
    Cache (wallbox_quellen.tabelle_laden liest ihn bevorzugt). -> "gleich" | "aktualisiert" | Fehlercode. Nie fatal."""
    eigene = Path(eigene or wq.TABELLE)
    try:
        d = _holen(pv, PFAD_MODELLE)
    except Abholfehler as e:
        return e.code
    t, sha = d.get("tuya"), d.get("tuyaSha256")
    if not _tabelle_gueltig(t) or not isinstance(sha, str):
        return "antwort_ungueltig"
    try:
        if sha256_lf(eigene.read_text("utf-8")) == sha:
            if cache and Path(cache).exists():
                Path(cache).unlink()                        # Auto und Cockpit gleich: wieder die mitgelieferte Liste
            return "gleich"
    except OSError:
        pass
    if not cache:
        return "kein_cache"
    text = json.dumps(t, ensure_ascii=False, indent=1)
    if len(text.encode("utf-8")) > MAX_TABELLE:
        return "antwort_ungueltig"
    p = Path(cache)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(text, "utf-8")
    os.replace(tmp, p)
    return "aktualisiert"
