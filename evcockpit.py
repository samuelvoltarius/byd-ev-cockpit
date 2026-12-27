#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EV-Cockpit (Community) — eigenstaendiges, LOKALES Cockpit fuer BYD-Fahrzeuge.

Ein Programm: Setup-Assistent im Browser -> fragt Panoptes im Auto, Home Assistant oder die BYD-Cloud -> Cockpit.

DATENSCHUTZ: Alle Zugangsdaten und Fahrzeugdaten bleiben auf DIESEM Rechner (~/.evcockpit). Weitere Gegenstellen
(Karte, Routenplaner, Strompreise, Update-Pruefung, anonyme Zaehlung ...) nur mit eigenem Haekchen; Liste in der README.

WICHTIG — ZWEITER BYD-ACCOUNT:
Die BYD-Cloud erlaubt pro Account nur ~eine aktive Sitzung. Wenn dieses Tool
denselben Account nutzt wie deine BYD-App am Handy, stoeren sich beide
(Fehler 6024 "letzter Vorgang nicht abgeschlossen").
=> Lege einen ZWEITEN BYD-Account an und gib ihn im Auto als "Zusatznutzer"
   frei. Dann laufen App und Cockpit konfliktfrei nebeneinander.
"""
import asyncio, copy, json, os, re, threading, time, urllib.error, urllib.parse, urllib.request, uuid, weakref
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "1.32.0"
KARTE_STIL = "https://byd.serveone.at/tiles/style/surfmate-dark.json"   # Community-Karte (wie Panoptes/SurfMate)
PING_URL = "https://byd.serveone.at/ev-cockpit/ping"   # NUR bei ausdruecklicher Einwilligung


def _ping_id_loeschen(kennung):
    """Alle Eintraege dieser Zufalls-ID beim Zaehldienst loeschen lassen. True = der Dienst hat geantwortet."""
    try:
        req = urllib.request.Request(PING_URL, data=json.dumps({"id": kennung, "loeschen": True}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=6).read()
        return True
    except Exception:
        return False


def ping_optin():
    """Anonyme Nutzungszaehlung — AUSSCHLIESSLICH wenn der Nutzer sie im Assistenten
    aktiv angehakt hat. Standard ist AUS. Sendet genau drei Felder, sonst nichts:
    zufaellige Installations-ID (kein Personenbezug), Version, Automodell.
    Faellt still aus, wenn kein Netz — blockiert das Cockpit nie."""
    if _CFG.get("_ping_loeschen"):
        # Haekchen wurde weggenommen: alle Eintraege dieser Zufalls-ID beim Server loeschen (Regel 2);
        # ohne Netz bleibt der Auftrag stehen und wird beim naechsten Start nachgeholt.
        if _ping_id_loeschen(_CFG["_ping_loeschen"]):
            _CFG.pop("_ping_loeschen", None)
            save_cfg(_CFG)
    if not _CFG.get("count_optin"):
        return
    try:
        import urllib.request
        last = _CFG.get("_last_ping", 0)
        if time.time() - last < 86400:        # hoechstens 1x pro Tag
            return
        data = json.dumps({"id": _CFG.get("install_id", ""), "version": VERSION,
                           "model": _variante_id() or ""}).encode()
        req = urllib.request.Request(PING_URL, data=data,
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=6).read()
        _CFG["_last_ping"] = time.time()
        save_cfg(_CFG)
    except Exception:
        pass                                   # Zaehlung ist nie wichtig genug fuer eine Fehlermeldung

# Standard: nur auf diesem Rechner erreichbar (127.0.0.1) — das ist Absicht.
# Wer es bewusst im eigenen Netz braucht (NAS/Raspberry/Tablet):
#   EVCOCKPIT_BIND=0.0.0.0 EVCOCKPIT_PORT=8100 python3 evcockpit.py
WEBPORT = int(os.environ.get("EVCOCKPIT_PORT", "8099"))
BIND = os.environ.get("EVCOCKPIT_BIND", "127.0.0.1")
CFG_DIR = Path(os.environ.get("EVCOCKPIT_CFGDIR") or (Path.home() / ".evcockpit"))
CFG_FILE = CFG_DIR / "config.json"
CACHE_FILE = CFG_DIR / "cache.json"
PHOTO_FILE = CFG_DIR / "car_photo.jpg"
# Nur Verhaeltnisse gemessen/Modell je Planer-Profil (keine Fahrten, keine Orte) - bleibt hier.
PLANER_FAKTOR_FILE = CFG_DIR / "planer_faktor.json"
STATIC_DIR = Path(__file__).resolve().parent / "static"
THREE_DATEIEN = {
    "/static/three/three.module.min.js": "application/javascript",
    "/static/three/examples/jsm/loaders/GLTFLoader.js": "application/javascript",
    "/static/three/examples/jsm/loaders/DRACOLoader.js": "application/javascript",
    "/static/three/examples/jsm/utils/BufferGeometryUtils.js": "application/javascript",
    "/static/three/examples/jsm/libs/draco/gltf/draco_wasm_wrapper.js": "application/javascript",
    "/static/three/examples/jsm/libs/draco/gltf/draco_decoder.wasm": "application/wasm",
}
MODELL_DIR = CFG_DIR / "modelle"   # Leaflet liegt hier (kein CDN!)


def lan_ip():
    """Eigene LAN-Adresse ermitteln — fuer den Tablet-Hinweis."""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))          # verbindet nicht wirklich, ermittelt nur das Interface
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()

# Fahrzeuge kommen aus gemeinsam/fahrzeuge.json (1.26, V-3): gespeichert wird die Varianten-Kennung ("variante"),
# "model" bleibt nur als Anzeigename. Alte Namen ("BYD Seal (Design/RWD)") bildet gemeinsame_daten.aus_name ab.
import gemeinsame_daten as gd


def _variante_id(c=None):
    """Varianten-Kennung des eingerichteten Autos ('' = nichts gewaehlt)."""
    c = _CFG if c is None else c
    return c.get("variante") or gd.aus_name(c.get("model")) or ""


# Akku-Vorgaben des Assistenten bis 1.25 (nur fuer die Umstellung): wer sie nie von Hand geaendert hat, bekommt den
# Wert aus fahrzeuge.json. Beispiel Seal Design RWD: 61,4 -> 82,5 kWh.
ALT_KWH_125 = {"BYD Dolphin Surf / Seagull (Active)": 30.1, "BYD Dolphin Surf / Seagull (Comfort/Design)": 43.2,
               "BYD Dolphin (Active/Boost)": 44.9, "BYD Dolphin (Comfort/Design)": 60.4, "BYD Atto 3": 60.4,
               "BYD Seal (Design/RWD)": 61.4, "BYD Seal (Excellence/AWD)": 82.5, "BYD Seal U EV (Comfort)": 71.8,
               "BYD Seal U EV (Design)": 87.0, "BYD Sealion 7 (Comfort)": 82.5, "BYD Sealion 7 (Design AWD)": 91.3,
               "BYD Han": 85.4, "BYD Tang": 108.8, "Anderes / unbekannt": 60.0}


def umstellen_126(c):
    """Einmalig beim Laden: Varianten-Kennung ergaenzen; Akku-Vorgabe von 1.25 durch den Listenwert ersetzen, wenn
    sie nie von Hand geaendert und nicht von Panoptes kommt. -> True, wenn sich etwas geaendert hat."""
    if c.get("variante") or not c.get("model"):
        return False
    vid = gd.aus_name(c["model"])
    if not vid:
        return False
    c["variante"] = vid
    alt, neu = ALT_KWH_125.get(c["model"]), gd.kwh(vid)
    try:
        gespeichert = float(c.get("battery_kwh"))
    except (TypeError, ValueError):
        gespeichert = None
    if (neu and alt is not None and gespeichert is not None and abs(gespeichert - alt) < 0.05
            and not c.get("battery_kwh_hand") and c.get("battery_quelle") in (None, "")):
        c["battery_kwh"] = neu
    return True


def _modell_kwh(c=None):
    """Akkugroesse laut Fahrzeugliste (None bei unbekanntem Auto)."""
    return gd.kwh(_variante_id(c))


COUNTRIES = ["AT", "DE", "CH", "NL", "BE", "FR", "IT", "ES", "PT", "DK", "SE", "NO", "FI", "PL", "CZ", "HU", "GB", "IE"]
TIMEZONES = ["Europe/Vienna", "Europe/Berlin", "Europe/Zurich", "Europe/Amsterdam", "Europe/Brussels",
             "Europe/Paris", "Europe/Rome", "Europe/Madrid", "Europe/Lisbon", "Europe/Copenhagen",
             "Europe/Stockholm", "Europe/Oslo", "Europe/Helsinki", "Europe/Warsaw", "Europe/Prague",
             "Europe/Budapest", "Europe/London", "Europe/Dublin"]

# Strompreis-Quellen je Land. aWATTar (AT/DE) ist die erprobte Quelle, sonst energy-charts.info
# (Fraunhofer ISE, gratis, deckt die EU-Gebotszonen ab). Beide ohne Konto, ohne Schluessel.
# Laender mit mehreren Zonen: sinnvolle Standardzone (im Assistenten aenderbar).
PRICE_ZONES = {
    "AT": ("awattar", "https://api.awattar.at/v1/marketdata"),
    "DE": ("awattar", "https://api.awattar.de/v1/marketdata"),
    "CH": ("energycharts", "CH"),
    "NL": ("energycharts", "NL"),
    "BE": ("energycharts", "BE"),
    "FR": ("energycharts", "FR"),
    "IT": ("energycharts", "IT-North"),
    "ES": ("energycharts", "ES"),
    "PT": ("energycharts", "PT"),
    "DK": ("energycharts", "DK1"),
    "SE": ("energycharts", "SE3"),
    "NO": ("energycharts", "NO1"),
    "FI": ("energycharts", "FI"),
    "PL": ("energycharts", "PL"),
    "CZ": ("energycharts", "CZ"),
    "HU": ("energycharts", "HU"),
}

_STATE = {}
_CFG = {}
_LOCK = threading.Lock()
_HOLD_UNTIL = 0.0        # waehrend eines Befehls NICHT pollen (BYD erlaubt nur 1 Vorgang)
_MSG = {"text": "", "ts": 0}

POLL_DRIVE = 90          # 1,5 min waehrend der Fahrt
POLL_IDLE = 900          # 15 min wenn das Auto schlaeft
POLL_PANOPTES = 60       # 1 min, solange Panoptes im Auto antwortet (kein Cloud-Kontingent)
POLL_HA = 60             # 1 min, Home Assistant als Quelle (lokal, kein Cloud-Kontingent)
# Panoptes-Takt (1.9.8): jede Abfrage weckt die App im Auto -> der Nutzer waehlt, wie oft.
ABFRAGE_WAHL = (1, 2, 5, 10, 15, 30, 0)   # Minuten; 0 = nur manuell (Knopf ↻)
ABFRAGE_STD = {"abfrage_geparkt": 5, "abfrage_fahrt": 1}
ABFRAGE_SCHNELL_S = 5        # nach einer Nutzeraktion kurz alle 5 s ...
ABFRAGE_SCHNELL_DAUER = 60   # ... hoechstens 60 s lang, dann wieder der gewaehlte Takt
ABFRAGE_FEHLER_MAX_S = 600   # antwortet Panoptes nicht, hoechstens so weit strecken
CLOUD_MIN_S = 60             # BYD-Cloud: auch auf Knopfdruck nie oefter
SICHTBAR_FRIST = 30          # so lange nach dem letzten Abruf eines SICHTBAREN Tabs gilt "jemand schaut hin"


# ---------------------------------------------------------------- Konfig
def _profil_id():
    """Kurze Kennung des Profilordners, damit zwei Profile im Schluesselbund getrennt bleiben."""
    import hashlib
    return hashlib.sha256(str(CFG_DIR.resolve()).encode("utf-8")).hexdigest()[:12]


def load_cfg():
    """Im Speicher Klartext; auf der Platte sind Geheimnisse unter Windows per DPAPI geschuetzt (geheim.py)."""
    global _CFG
    import geheim
    try:
        roh = json.loads(CFG_FILE.read_text("utf-8-sig"))   # utf-8-sig: auch von Hand mit BOM gespeichert
    except Exception:
        roh = {}
    _CFG = geheim.aus_platte(roh, _profil_id())
    try:
        if umstellen_126(_CFG):
            save_cfg(_CFG)                 # 1.26: Kennung statt Name, falsche alte Akku-Vorgabe ersetzt
    except Exception:
        pass
    if geheim.noch_klartext(roh):
        try:
            save_cfg(_CFG)                 # aeltere Version: Klartext-Geheimnisse einmal geschuetzt neu schreiben
        except Exception:
            pass
    return _CFG


_SPEICHER_LOCK = threading.RLock()


_ABGEMELDET = weakref.WeakSet()     # Faeden, die beim Abmelden schon liefen: ihre alten Daten duerfen nicht zurueck auf die Platte


def _darf_schreiben():
    """Nach dem Abmelden schreiben alte Hintergrundfaeden nichts mehr, bis wieder ein Auto eingerichtet ist."""
    return bool(_CFG.get("vin")) or threading.current_thread() not in _ABGEMELDET


def save_cfg(c):
    import geheim
    # F-6: mehrere Server-Faeden duerfen nicht gleichzeitig ueber dieselbe .neu-Datei schreiben
    with _SPEICHER_LOCK:
        if not _darf_schreiben():
            return
        CFG_DIR.mkdir(parents=True, exist_ok=True)
        tmp = CFG_FILE.with_name("%s.%d.%d.neu" % (CFG_FILE.name, os.getpid(), threading.get_ident()))
        tmp.write_text(json.dumps(geheim.fuer_platte(c, _profil_id()), indent=1, ensure_ascii=False), "utf-8")
        try:
            os.chmod(tmp, 0o600)           # nur der eigene Benutzer darf lesen
        except Exception:
            pass
        os.replace(tmp, CFG_FILE)


def load_cache():
    try:
        return json.loads(CACHE_FILE.read_text("utf-8-sig"))
    except Exception:
        return {}


def save_cache(c):
    try:
        with _SPEICHER_LOCK:            # F-6: atomar - ein Absturz mitten im Schreiben laesst die alte Datei stehen
            if not _darf_schreiben():
                return
            CFG_DIR.mkdir(parents=True, exist_ok=True)
            tmp = CACHE_FILE.with_name("%s.%d.%d.neu" % (CACHE_FILE.name, os.getpid(), threading.get_ident()))
            tmp.write_text(json.dumps(c, ensure_ascii=False), "utf-8")
            os.replace(tmp, CACHE_FILE)
    except Exception:
        pass


def byd_cfg():
    from pybyd import BydConfig
    return BydConfig(username=_CFG["username"], password=_CFG["password"],
                     control_pin=_CFG["control_pin"], country_code=_CFG.get("country_code", "AT"),
                     language=_CFG.get("language", "de"), time_zone=_CFG.get("time_zone", "Europe/Vienna"))


def ev(x):
    try:
        return x.value if hasattr(x, "value") else x
    except Exception:
        return x


# ---------------------------------------------------------------- BYD abfragen
async def _fetch_vehicles(cfg_dict):
    """Fuer den Assistenten: einloggen und die Fahrzeuge des Accounts holen."""
    from pybyd import BydClient, BydConfig
    conf = BydConfig(username=cfg_dict["username"], password=cfg_dict["password"],
                     control_pin=cfg_dict.get("control_pin", "000000"),
                     country_code=cfg_dict.get("country_code", "AT"),
                     language=cfg_dict.get("language", "de"),
                     time_zone=cfg_dict.get("time_zone", "Europe/Vienna"))
    async with BydClient(conf) as c:
        await c.login()
        out = []
        try:
            vs = await c.get_vehicles()
        except Exception:
            vs = None
        if vs:
            for v in (vs if isinstance(vs, list) else [vs]):
                vin = getattr(v, "vin", None) or (v.get("vin") if isinstance(v, dict) else None)
                nm = getattr(v, "series_name", None) or getattr(v, "model", None) or ""
                if vin:
                    out.append({"vin": vin, "name": str(nm)})
                    try:
                        import fahrzeugbild
                        u = fahrzeugbild.url_aus_fahrzeug(v)        # 1.25: Bildadresse aus derselben Antwort, kein Zusatzabruf
                        if u:
                            _BILD_URLS[vin] = u
                    except Exception:
                        pass
        return out


_BILD_URLS = {}       # VIN -> Bildadresse aus der Fahrzeugliste (Assistent), bis sie in der Config steht


async def _bild_url_nachtragen(byd, vin, uhr=time.time):
    """1.25: Fehlt die Bildadresse, hoechstens einmal pro Woche die Fahrzeugliste lesen - im SELBEN, ohnehin laufenden
    Cloud-Abruf nach dem Login (Kontodaten, kein Weckauftrag an das Auto). Fehler sind still."""
    import fahrzeugbild
    if _CFG.get("byd_bild_url") or uhr() - float(_CFG.get("byd_bild_versuch") or 0) < fahrzeugbild.VERSUCH_ALLE_S:
        return
    _CFG["byd_bild_versuch"] = uhr()
    try:
        vs = await byd.get_vehicles()
        for v in (vs if isinstance(vs, list) else [vs] if vs else []):
            if (getattr(v, "vin", None) or (v.get("vin") if isinstance(v, dict) else None)) == vin:
                u = fahrzeugbild.url_aus_fahrzeug(v)
                if u:
                    _CFG["byd_bild_url"] = u
    except Exception:
        pass
    try:
        save_cfg(_CFG)
    except Exception:
        pass


async def _poll_once(byd, cache):
    vin = _CFG["vin"]
    await byd.login()
    rt = await byd.get_vehicle_realtime(vin)
    await _bild_url_nachtragen(byd, vin)
    try:
        gps = await byd.get_gps_info(vin)
    except Exception:
        gps = None
    try:
        chg = await byd.get_charging_status(vin)
    except Exception:
        chg = None
    try:
        hv = await byd.get_hvac_status(vin)
    except Exception:
        hv = None

    online = ev(getattr(rt, "online_state", -1)) not in (-1, 0) or ev(getattr(rt, "vehicle_state", 0)) == 1

    def g(attr, default=None):
        return ev(getattr(rt, attr, default))

    st = {}
    st["odometer"] = g("total_mileage") or cache.get("odometer")
    st["soc"] = g("elec_percent") or cache.get("soc")
    st["range_km"] = g("endurance_mileage") or cache.get("range_km")      # BYDs eigene Anzeige
    for k, a in [("tyre_fl", "left_front_tire_pressure"), ("tyre_fr", "right_front_tire_pressure"),
                 ("tyre_rl", "left_rear_tire_pressure"), ("tyre_rr", "right_rear_tire_pressure")]:
        v = g(a)
        st[k] = v if v else cache.get(k)
    try:
        st["consumption_avg"] = float(getattr(rt, "total_energy_ev", None) or cache.get("consumption_avg") or 0) or cache.get("consumption_avg")
    except Exception:
        st["consumption_avg"] = cache.get("consumption_avg")
    # realistische Reichweite aus ECHTEM Verbrauch (BYDs Zahl ist meist optimistisch)
    st["real_range_km"] = reichweite_geschaetzt(st.get("soc"), st.get("consumption_avg"))
    st["charge_power"] = g("power_battery")
    st["gear"] = {1: "P", 2: "R", 3: "N", 4: "D"}.get(ev(getattr(rt, "power_gear", None)), cache.get("gear"))
    # Fuer die Sperre der Fernbefehle (sicherheit.py): Zuendungszustand und Tempo aus DIESER ohnehin
    # laufenden Abfrage merken - nie aus dem Cache, damit kein alter Wert als Beweis dient.
    _vs = ev(getattr(rt, "vehicle_state", None))
    st["vehicle_state"] = _vs if isinstance(_vs, int) else None
    st["speed"] = g("speed")
    st["_zustand_t"] = time.time()

    _hvraw = hv.raw if hv is not None else {}
    tout = g("temp_out_car")
    if tout is None:
        _to = _hvraw.get("tempOutCar")
        if isinstance(_to, (int, float)) and _to > -50:
            tout = _to
    st["temp_out"] = tout if tout is not None else cache.get("temp_out")

    # Verriegelt: Rohfeld ist camelCase (leftFrontDoorLock), 2 = verriegelt
    _rr = getattr(rt, "raw", None) or {}
    lv = [_rr.get(k) for k in ("leftFrontDoorLock", "rightFrontDoorLock", "leftRearDoorLock", "rightRearDoorLock")]
    lv = [v for v in lv if isinstance(v, int)]
    st["locked"] = ("ON" if all(v == 2 for v in lv) else "OFF") if lv else cache.get("locked", "OFF")

    doors = [ev(getattr(rt, a, 0)) for a in ("left_front_door", "right_front_door", "left_rear_door", "right_rear_door")]
    st["doors_open"] = "ON" if any(x == 1 for x in doors) else "OFF"
    wp = [ev(getattr(rt, a, 0)) for a in ("left_front_window_pct", "right_front_window_pct",
                                          "left_rear_window_pct", "right_rear_window_pct")]
    st["windows_open"] = "ON" if any(isinstance(x, (int, float)) and x > 0 for x in wp) else "OFF"

    chs = ev(getattr(chg, "charging_state", -1)) if chg is not None else -1
    st["charging"] = "ON" if chs == 1 else "OFF"
    cn = ev(getattr(chg, "connect_state", -1)) if chg is not None else -1
    st["plugged"] = "ON" if cn in (1, 2) else "OFF"
    # Restzeit: BYD liefert Stunden+Minuten getrennt, -1 wenn unbekannt.
    fh = ev(getattr(chg, "full_hour", None)) if chg is not None else None
    fm = ev(getattr(chg, "full_minute", None)) if chg is not None else None
    if (fh is not None and fh >= 0) or (fm is not None and fm >= 0):
        st["charge_remaining"] = "%dh %02dmin" % (max(fh or 0, 0), max(fm or 0, 0))
    else:
        st["charge_remaining"] = cache.get("charge_remaining")
    st["online"] = "ON" if online else "OFF"
    bh = ev(getattr(rt, "battery_heat_state", 0))
    st["battery_heat"] = "ON" if bh == 1 else "OFF"

    # Klima laeuft? Luefter (windPosition/firstWind/secondWind) oder acSwitch==2. tempInCar=-129 ist Muell.
    def hf(k):
        v = _hvraw.get(k, 0)
        return v if isinstance(v, (int, float)) else 0
    st["klima_on"] = "ON" if (hf("acSwitch") == 2 or hf("windPosition") > 0 or
                              hf("firstWind") > 0 or hf("secondWind") > 0) else "OFF"

    if gps is not None:
        la, lo = ev(getattr(gps, "latitude", None)), ev(getattr(gps, "longitude", None))
        if la and lo:
            st["latitude"], st["longitude"] = la, lo
    if "latitude" not in st:
        st["latitude"], st["longitude"] = cache.get("latitude"), cache.get("longitude")

    return st, online


def _friendly(e):
    """BYD-Fehler in Klartext uebersetzen — der Nutzer soll wissen, was zu tun ist."""
    m = str(e)
    if "3002" in m:
        return ("BYD hat E-Mail oder Passwort abgelehnt (Fehler 3002). "
                "Automatische Versuche wurden gestoppt — bitte das separate Cockpit-Konto prüfen.")
    if "6024" in m or "1008" in m or "nicht abgeschlossen" in m:
        return ("BYD ist beschäftigt. Läuft deine BYD-App mit DEMSELBEN Account? "
                "Bitte einen zweiten Account als Zusatznutzer verwenden.")
    if any(x in m.lower() for x in ("password", "auth", "login", "credential")):
        return "Login abgelehnt — E-Mail, Passwort oder Land stimmen nicht (⚙︎ → neu einrichten)."
    if "not supported" in m or "1001" in m:
        return "BYD liefert für diese VIN gerade keine Daten (oft nur kurz — es versucht's weiter)."
    return m[:150]


def _auth_failure(error):
    message = str(error).lower()
    return "3002" in message or any(word in message for word in
                                    ("wrong password", "falsche e-mail", "falsches passwort",
                                     "invalid credential", "login failed"))


from sicherheit import befehl_erlaubt, aus_letzter_abfrage, ERLAUBTE_BEFEHLE, NIE
from live_saeulen import Live
import neu_look
import hell_look
import textschluessel
import anpassen
import handy_verbinden
import apps_display
import planer_ansicht

_LIVE = Live()

_PANOPTES = {"key": None, "obj": None, "aktiv": None, "handy_kaputt": ""}
_PANOPTES_K = {"key": None, "obj": None}      # 1.23: Cockpit-Kopplung (Art cockpit bzw. alt), getrennt vom Lese-Zugang
_PAN_TEST = {"url": "", "jwt": "", "verbraucht": False, "kopplung_id": "", "bruecke": None}   # JWT aus Test bzw. erlaubter Anfrage
def _kartenquelle():
    """"community" | "osm" | "keine". Nur eine ausdrueckliche Wahl (ab 1.9.2) zaehlt; ohne Wahl werden gar keine
    Kartenkacheln geladen - auch OpenStreetMap sieht IP und Gegend (Regel 2)."""
    q = _CFG.get("kartenquelle")
    return q if q in ("community", "osm") else "keine"


EINWILLIGUNG_STAND = "1.9.2"     # einmaliger Hinweis "Karte und 3D sind freiwillig" bis zu dieser Version
_HANDY_ANFRAGE = {"url": "", "id": "", "bis": 0.0}                 # Kopplung zum Steuern (art=handy), getrennt vom Lesen
_PAN_ANFRAGE = {"url": "", "id": "", "bis": 0.0}     # offene Kopplungs-Anfrage; id = Abholrecht, bleibt im Prozess
_PLANER_NEU = {"poll": "", "token": "", "bis": 0.0}  # Planer-Geraete-Fluss; pollId = Abholrecht, bleibt im Prozess
DISCLAIMER_VERSION = "2026-10-21"                    # Textversion der Hinweise im Assistenten (DISCLAIMER.md Fassung 1)
_KOPPLUNG_GRUND = {
    "zu_alt": "Dieses Panoptes kann Anfragen noch nicht (erst ab Version 0.1.7). Nimm unter „Erweitert“ den Kopplungs-Code.",
    "zu_viele_offen": "In Panoptes warten schon 3 Anfragen. Bitte dort ablehnen oder 2 Minuten warten.",
    "ratenlimit": "Zu viele Anfragen in kurzer Zeit. Bitte 10 Minuten warten.",
    "pruefzahl": "Fehler bei der Prüfzahl. Bitte nochmal versuchen."}
_KOPPLUNG_STATUS = {
    "abgelehnt": "In Panoptes abgelehnt.",
    "abgelaufen": "Nicht rechtzeitig erlaubt (2 Minuten). Bitte nochmal verbinden.",
    "abgeholt": "Diese Erlaubnis wurde schon abgeholt. Bitte nochmal verbinden.",
    "unbekannt": "Panoptes kennt die Anfrage nicht mehr (neu gestartet?). Bitte nochmal verbinden.",
    "fehler": "Unerwartete Antwort von Panoptes. Bitte nochmal verbinden."}


def _cloud_an():
    """BYD-Cloud eingerichtet? (Ohne Konto - Quelle HA oder Panoptes - gibt es nur eine lokale Kennung.)"""
    return bool(_CFG.get("username") and _CFG.get("password") and _CFG.get("vin")
                and not str(_CFG.get("vin")).startswith("lokal-"))


def _ha_quelle_runde(cache):
    """Eine Abfrage bei Home Assistant als Datenquelle. True = Werte kamen von dort."""
    import ha_quelle
    t0 = time.time()
    try:
        st = ha_quelle.aus_states(ha_quelle.hole_states(_CFG["ha_src_url"], _ha_token(_CFG["ha_src_url"], _CFG.get("ha_src_token") or "")),
                                  _CFG.get("ha_src_map") or {})
    except Exception as e:
        _STATE["_err"] = "Home Assistant nicht erreichbar (%s) — Adresse und Token prüfen." % type(e).__name__
        return False
    if "soc" not in st:
        _STATE["_err"] = "Home Assistant liefert gerade keinen Akkuwert (Sensor „unavailable“?)."
        return False
    _r = reichweite_geschaetzt(st.get("soc"), st.get("consumption_avg") or cache.get("consumption_avg"))
    if _r is not None:
        st["real_range_km"] = _r
    st["online"] = "ON"
    cache.update({k: v for k, v in st.items() if v is not None})
    cache["_poll_ts"] = time.time()
    save_cache(cache)
    _STATE.update(st)
    _STATE.update({"_err": "", "_poll_ts": time.time(), "quelle": "Home Assistant",
                   "_latency_ms": int((time.time() - t0) * 1000)})
    return True                       # bewusst KEIN _ha_publish: was aus HA kommt, nicht nach HA zurueck


def _panoptes_verbindung():
    """Gekoppeltes Panoptes oder None (JWT bleibt auf diesem Rechner)."""
    return _panoptes_obj()


def _panoptes_gekoppelt():
    return bool(_CFG.get("panoptes") and _CFG.get("panoptes_url") and (_CFG.get("panoptes_code") or _CFG.get("panoptes_jwt")))


PANOPTES_NUR_UNTERWEGS = ("Das Auto ist gerade nicht direkt erreichbar. Bitte einmal im selben WLAN oder über Tailscale koppeln, "
                          "danach „Unterwegs verbinden“ einrichten.")


_BRUECKE_FELDER = ("bruecke_p", "bruecke_a_pub", "bruecke_h_priv", "bruecke_h_pub", "bruecke_g_handy", "bruecke_server")
_WEG = {"key": None}


def _bruecke_zugang():
    """Zugang zur Panoptes-Bruecke aus dem Profil (alle sechs Felder gesetzt) oder None."""
    c = {k[len("bruecke_"):]: _CFG.get(k) for k in _BRUECKE_FELDER}
    return c if all(c.values()) else None


def _weg_einrichten():
    """1.22: Hat das Profil einen Bruecken-Zugang, geht jeder Aufruf an Panoptes erst direkt (Tailnet/LAN, kurz), sonst ueber die
    Bruecke (ns1, Ende-zu-Ende verschluesselt). Ohne Zugang bleibt alles wie bisher (nur direkt)."""
    import panoptes_source as ps
    z = _bruecke_zugang()
    key = (tuple(sorted(z.items())) if z else None, _CFG.get("panoptes_url"))
    if _WEG["key"] == key:
        return ps.WEG
    _WEG["key"] = key
    if ps.WEG is not None and getattr(ps.WEG, "bruecke", None) is not None:
        ps.WEG.bruecke.schliessen()
    if z and _CFG.get("panoptes_url"):
        import bruecke_client as bc
        ps.WEG = bc.Weg(_CFG["panoptes_url"], bc.Bruecke(z), ps._http_direkt, ps._roh_direkt,
                        jwt_bruecke=lambda: _CFG.get("panoptes_handy_jwt", ""))
    else:
        ps.WEG = None
    return ps.WEG


_BR = {"versuch": 0.0, "grund": ""}
_QR_ANFRAGE = {"id": "", "bis": 0.0}


_UPD = {"start": 0.0}


def _update_status():
    """Panoptes aktualisieren (0.1.26.1, Vertrag 8): was die Startseite zeigt. Nur mit Handy-Kopplung und nur, wenn Panoptes es meldet."""
    import panoptes_source as ps
    if not (_CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt()):
        return {"sichtbar": False}
    url, jwt = _CFG["panoptes_url"], _CFG["panoptes_handy_jwt"]
    lief = bool(_UPD["start"]) and time.time() - _UPD["start"] < 1800
    gleich = {"sichtbar": True, "zustand": "laeuft", "knopf": False, "text": "Panoptes kommt gleich wieder …"}
    try:
        if not ps.update_fern(url, jwt):
            return gleich if lief else {"sichtbar": False}
        d = ps.update_lesen(url, jwt)
    except Exception:
        return gleich if lief else {"sichtbar": False}          # waehrend des Updates sind Netzfehler normal
    if not d:
        return gleich if lief else {"sichtbar": False}
    z = d.get("zustand")
    neu = d.get("neueste") if isinstance(d.get("neueste"), dict) else None
    if z == "laeuft":
        return gleich
    if z == "fertig" and lief:
        _UPD["start"] = 0.0
        return {"sichtbar": True, "zustand": "fertig", "knopf": False, "text": "Panoptes ist jetzt auf Version %s." % str(d.get("installiert") or "")[:20]}
    if z == "fehler" and lief:
        _UPD["start"] = 0.0
        return {"sichtbar": True, "zustand": "fehler", "knopf": bool(neu and d.get("darf") and d.get("moeglich")),
                "version": str((neu or {}).get("version") or "")[:20], "text": str(d.get("text") or "Das Update hat nicht geklappt. Ein neuer Versuch ist möglich.")[:300]}
    if not neu:
        # 1.24.1 (Alfred): ist Panoptes aktuell, zeigt die Startseite KEINE Zeile. Der Text bleibt fuer die Seite "Updates".
        return {"sichtbar": False, "knopf": False, "zustand": "aktuell", "text": "Panoptes ist aktuell (Version %s)." % str(d.get("installiert") or "")[:20]}
    if not d.get("darf"):
        return {"sichtbar": True, "knopf": False, "zustand": "verfuegbar", "text": "Dieses Cockpit darf Panoptes nicht aktualisieren – am Auto erlauben."}
    return {"sichtbar": True, "knopf": bool(d.get("moeglich")), "zustand": "verfuegbar", "version": str(neu.get("version") or "")[:20],
            "text": str(d.get("text") or "")[:300]}


def _update_starten(version):
    """Nach der Rueckfrage im Cockpit. Die Version muss genau die aktuell angebotene sein; Panoptes prueft zusaetzlich alles selbst."""
    import panoptes_source as ps
    if not (_CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt()):
        return {"ok": False, "text": "Dafür erst „Steuern einrichten“."}
    url, jwt = _CFG["panoptes_url"], _CFG["panoptes_handy_jwt"]
    try:
        d = ps.update_lesen(url, jwt)
    except Exception:
        return {"ok": False, "text": ps.HANDY_GRUENDE["keine_antwort"]}
    neu = (d or {}).get("neueste") if isinstance((d or {}).get("neueste"), dict) else None
    if not neu or not d.get("darf"):
        return {"ok": False, "text": ps.HANDY_GRUENDE["kein_update"] if not neu else "Dieses Cockpit darf Panoptes nicht aktualisieren – am Auto erlauben."}
    if str(neu.get("version")) != str(version):
        return {"ok": False, "text": ps.HANDY_GRUENDE["andere_version"]}
    r = ps.handy_aktion(url, jwt, "update_starten", {"version": str(neu["version"]), "bestaetigt": True, "sprache": "de"})
    if not r["ok"]:
        return {"ok": False, "text": ps.HANDY_GRUENDE.get(r["grund"], "Panoptes lehnt ab (%s)" % r["grund"])}
    _UPD["start"] = time.time()
    return {"ok": True, "text": "Das Update läuft. Panoptes kommt gleich wieder."}


def _handy_zugang_verlaengern():
    """Der Handy-Zugang (JWT, 30 Tage) wird still verlaengert, solange das Auto direkt erreichbar ist (Tailnet/WLAN). Hoechstens alle 6 Stunden,
    nur wenn er in weniger als 10 Tagen ablaeuft (oder das nicht lesbar ist). Geht es nicht, bleibt es still; abgelaufen heisst "Neu verbinden"."""
    import base64
    import panoptes_source as ps
    j = _CFG.get("panoptes_handy_jwt") or ""
    if not j or not _panoptes_gekoppelt() or time.time() - _BR.get("erneuert", 0.0) < 6 * 3600:
        return False
    try:
        exp = json.loads(base64.urlsafe_b64decode(j.split(".")[1] + "==")).get("exp")
        rest = float(exp) - time.time() if exp else None
    except Exception:
        rest = None
    if rest is not None and rest > 10 * 86400:
        return False
    _BR["erneuert"] = time.time()
    try:
        d = ps._http_direkt(_CFG["panoptes_url"].rstrip("/") + "/api/sitzung/erneuern", {}, jwt=j, timeout=6)
    except Exception:
        return False
    neu = str((d or {}).get("jwt") or (d or {}).get("token") or "")
    if neu and neu != j:
        _CFG["panoptes_handy_jwt"] = neu
        save_cfg(_CFG)
        if ps.WEG is not None and ps.WEG.letzter_fehler == "jwt":
            ps.WEG.letzter_fehler = ""
        return True
    return False


def _bruecke_hinweis():
    """Was die Startseite zur Verbindung unterwegs sagen soll: "" (nichts), "einrichten" (Knopf), "neu" (gilt nicht mehr, Knopf)."""
    if not (_panoptes_gekoppelt() and _CFG.get("panoptes_handy_jwt")):
        return ""
    import panoptes_source as ps
    if _bruecke_zugang() is None:
        return "einrichten"
    if ps.WEG is not None and ps.WEG.letzter_fehler in ("zugang", "geloescht", "handshake", "entkoppelt", "jwt"):
        return "neu"
    return ""


def _bruecke_einrichten():
    """1.22: Zugang fuer unterwegs holen (Regel DAU: ein Knopf, kein Abtippen). Braucht die Fernbedien-Kopplung ("Steuern einrichten") und
    einmal den DIREKTEN Weg zum Auto (Heimnetz/Tailscale/Hotspot). Das Auto muss "Handy-App unterwegs nutzen" an haben (Opt-in am Auto).
    -> {"ok": bool, "grund": "", "text": ""}"""
    import bruecke_client as bc
    import panoptes_source as ps
    _BR["versuch"] = time.time()
    if not _panoptes_gekoppelt():
        return {"ok": False, "grund": "nicht_gekoppelt", "text": "Erst mit Panoptes verbinden."}
    if not _CFG.get("panoptes_handy_jwt"):
        return {"ok": False, "grund": "handy_fehlt", "text": "Erst „Steuern einrichten“ auf der Startseite."}
    z = bc.neue_schluessel()
    try:
        code, d = ps._roh_direkt(_CFG["panoptes_url"].rstrip("/") + "/api/handy/v1/bruecke",
                                 {"h_pub": z["h_pub"], "g_handy": z["g_handy"]}, timeout=8, jwt=_CFG["panoptes_handy_jwt"])
    except Exception:
        return {"ok": False, "grund": "kein_weg", "text": "Das Auto ist gerade nicht erreichbar. Einmal zu Hause im WLAN (oder im Auto) probieren."}
    d = d if isinstance(d, dict) else {}
    b = d.get("bruecke") if code == 200 and d.get("ok") else None
    if isinstance(b, dict) and b.get("p") and b.get("a_pub") and b.get("server"):
        _CFG.update(bruecke_p=b["p"], bruecke_a_pub=b["a_pub"], bruecke_server=b["server"],
                    bruecke_h_priv=z["h_priv"], bruecke_h_pub=z["h_pub"], bruecke_g_handy=z["g_handy"])
        save_cfg(_CFG)
        _weg_einrichten()
        return {"ok": True, "grund": "", "text": "Fertig: Das Cockpit erreicht dein Auto jetzt auch unterwegs."}
    g = str(d.get("grund") or ("http_%s" % code))
    text = {"bruecke_aus": "Am Auto ist „Handy-App unterwegs nutzen“ noch aus. Bitte in Panoptes (Einstellungen → Gerät koppeln) einschalten.",
            "server_nicht_erreichbar": "Der Internet-Dienst für unterwegs antwortet gerade nicht. Bitte später noch einmal.",
            "schluessel": "Das hat nicht geklappt. Bitte noch einmal versuchen."}.get(g)
    if code == 401:
        return {"ok": False, "grund": "handy_abgelaufen", "text": "Die Erlaubnis zum Steuern ist abgelaufen. Bitte oben „Steuern einrichten“ noch einmal."}
    if code in (403, 404) and not d.get("grund"):
        text = "Dein Panoptes kann das noch nicht (ab Version 0.1.21)."
    return {"ok": False, "grund": g, "text": text or "Das hat nicht geklappt (%s)." % g}


def _erstkopplung_bruecke(einmal, code, kandidaten):
    """1.28 (Rest von U-11): Kopplungslink v2 ohne erreichbare Adresse. Wie die Handy-App mit dem Einmal-Zugang aus dem QR ueber die
    Bruecke koppeln (bruecke_client.erstkopplung). Gespeichert wird erst mit "Speichern" (/save, ueber _PAN_TEST).
    Adresse: die erste aus dem Link (spaeter zu Hause vielleicht direkt erreichbar), sonst bruecke_client.NUR_BRUECKE."""
    import bruecke_client as bc
    from panoptes_source import geraetename
    try:
        r = bc.erstkopplung(einmal, code, geraetename())
    except bc.BrueckeFehler as e:
        return {"ok": False, "error": GRUND_ERSTKOPPLUNG.get(e.grund) or bc.GRUND_TEXT.get(e.grund, str(e))[:160]}
    url = (kandidaten or [bc.NUR_BRUECKE])[0]
    _PAN_TEST.update(url=url, jwt=r["jwt"], verbraucht=True, kopplung_id=r["kopplung_id"], bruecke=r["felder"])
    return {"ok": True, "soc": None, "url": url, "bruecke": True}


GRUND_ERSTKOPPLUNG = {"netz": "Der Internet-Dienst für unterwegs ist gerade nicht erreichbar. Bitte später noch einmal.",
                      "auto_offline": "Das Auto ist gerade nicht online. Bitte Panoptes am Auto öffnen und noch einmal versuchen."}


def _panoptes_obj():
    """Zugang fuer alles Lesen (und Tacho/Launcher). 1.23: Gibt es die Handy-Kopplung ("Steuern einrichten", Art handy), gilt NUR sie -
    wie ueber die Bruecke schon seit 1.22. Sie liest alles, was die Cockpit-Kopplung liest (ExternGuard.LESEN gilt fuer jede Art) und
    traegt die Rechte kamera/tacho/launcher; eine Alt-Kopplung ohne Art kann keine Rechte tragen. Geht sie nicht mehr (401, kein Code),
    faellt das Cockpit still auf die Cockpit-Kopplung zurueck, solange es die noch gibt."""
    if not _panoptes_gekoppelt():
        return None
    if _CFG.get("panoptes_handy_jwt") and _PANOPTES.get("handy_kaputt") != _CFG["panoptes_handy_jwt"]:
        o = _panoptes_obj_handy()
    else:
        o = _panoptes_obj_kopplung()
    _PANOPTES["aktiv"] = o
    return o


def _panoptes_obj_handy():
    _weg_einrichten()
    from panoptes_source import Panoptes
    key = (_CFG.get("panoptes_url"), "handy")
    if _PANOPTES["key"] != key:
        def merken(jwt, code_verbraucht=False):
            _CFG["panoptes_handy_jwt"] = jwt
            save_cfg(_CFG)
        _PANOPTES.update(key=key, obj=Panoptes(key[0], "", _CFG["panoptes_handy_jwt"], jwt_gespeichert=merken))
    _PANOPTES["obj"].jwt = _CFG["panoptes_handy_jwt"]        # still verlaengert (_handy_zugang_verlaengern) -> gleich weiter nutzen
    return _PANOPTES["obj"]


def _panoptes_obj_kopplung():
    """Kopplung (Vertrag v1.1): Der Kopplungs-Code ist einmal verwendbar - nach dem Tausch zaehlt nur der JWT,
    der Code wird aus der Konfiguration geloescht. Wird gebraucht fuer "weiteres Geraet koppeln" (nur Art cockpit) und solange
    es keine Handy-Kopplung gibt."""
    if not (_panoptes_gekoppelt() and (_CFG.get("panoptes_code") or _CFG.get("panoptes_jwt"))):
        return None
    _weg_einrichten()
    from panoptes_source import Panoptes
    key = (_CFG.get("panoptes_url"), _CFG.get("panoptes_code") or "jwt")
    if _PANOPTES_K["key"] != key:
        def merken(jwt, code_verbraucht=False):
            _CFG["panoptes_jwt"] = jwt
            if code_verbraucht:
                _CFG["panoptes_code"] = ""
                _PANOPTES_K["key"] = (_CFG.get("panoptes_url"), "jwt")
            save_cfg(_CFG)
        _PANOPTES_K.update(key=key, obj=Panoptes(key[0], _CFG.get("panoptes_code", ""), _CFG.get("panoptes_jwt", ""),
                                               jwt_gespeichert=merken))
    return _PANOPTES_K["obj"]


def _kopplung_erneuern():
    """1.23: Liest das Cockpit ueber die Handy-Kopplung, bleibt der Zugang der Cockpit-Kopplung trotzdem gueltig (fuer "weiteres Geraet
    koppeln" und als Rueckfall). Nur DIREKT: ueber die Bruecke gilt allein der Handy-Zugang, eine Antwort von dort gehoert nicht hierher."""
    import panoptes_source as ps
    try:
        d = ps._http_direkt(_CFG["panoptes_url"].rstrip("/") + "/api/sitzung/erneuern", {}, jwt=_CFG["panoptes_jwt"], timeout=6)
    except Exception:
        return False
    neu = str((d or {}).get("jwt") or (d or {}).get("token") or "")
    if neu and neu != _CFG.get("panoptes_jwt") and neu != _CFG.get("panoptes_handy_jwt"):
        _CFG["panoptes_jwt"] = neu
        if _PANOPTES_K.get("obj") is not None:
            _PANOPTES_K["obj"].jwt = neu
        save_cfg(_CFG)
        return True
    return False


_LETZT = {"t": 0.0, "zu_alt_bis": 0.0}
_LADEN = {"t": 0.0, "d": None}
_NACHFRAGE = {"d": None, "zu_alt_bis": 0.0}   # GET /api/laden/nachfrage: offene Ladungen ohne Preis (das Auto ist die Quelle)     # GET /api/laden (Panoptes >= 0.1.10): das Auto ist die Quelle fuer Karten und Vorlieben
_VORSCHAU = {}              # Vorschaubilder im Arbeitsspeicher (nichts auf Platte), hoechstens 40


_CAMPING = {"d": None, "zu_alt_bis": 0.0}      # GET /api/camping (Panoptes >= 0.1.16.1); aelter -> hoechstens stuendlich neu probieren


def _camping_lesen(pv, jetzt_gleich=False):
    jetzt = time.time()
    if not jetzt_gleich and jetzt < _CAMPING["zu_alt_bis"]:
        return _CAMPING["d"]
    try:
        import camping
        d = camping.lesen(pv)
    except Exception:
        d = None
    _CAMPING.update(d=d, zu_alt_bis=0.0 if d is not None else jetzt + 3600)
    return d


def _nachfrage_lesen(pv, jetzt_gleich=False):
    """GET /api/laden/nachfrage (Panoptes >= 0.1.10). Aelteres Panoptes: hoechstens stuendlich neu probieren."""
    jetzt = time.time()
    if not jetzt_gleich and jetzt < _NACHFRAGE["zu_alt_bis"]:
        return
    try:
        import ladenachfrage
        d = ladenachfrage.lesen(pv)
    except Exception:
        d = None
    _NACHFRAGE.update(d=d, zu_alt_bis=0.0 if d is not None else jetzt + 3600)


def _waechter_letztes(pv):
    """Neuestes Waechter-Ereignis fuer die Uebersicht: nur im normalen Abfrage-Takt, hoechstens alle 60 s, nur lesend."""
    jetzt = time.time()
    if jetzt - _LETZT["t"] < 60 or jetzt < _LETZT["zu_alt_bis"]:
        return
    _LETZT["t"] = jetzt
    try:
        import route_planer
        _LADEN.update(d=route_planer.laden_lesen(pv), t=jetzt)
    except Exception:
        pass
    _nachfrage_lesen(pv)
    _camping_lesen(pv)
    try:
        z = ((pv._get("/api/surveillance/status") or {}).get("status") or {}).get("zustand")
        _STATE["waechter_zustand"] = z if z in ("scharf", "startet", "unterdrueckt", "aus", "nicht_gewaehlt") else None
    except Exception:
        _STATE["waechter_zustand"] = None
    try:
        import waechter
        a = waechter.letztes(pv)
    except Exception:
        return
    if a and a.get("grund") == "zu_alt":
        _LETZT["zu_alt_bis"] = jetzt + 6 * 3600       # Panoptes vor 0.1.9: nicht staendig nachfragen
        _STATE["waechter_letzt"] = {"zu_alt": True}
        return
    if a and a.get("grund") == "kamera_recht":        # Panoptes ab 0.1.30: Kopplung braucht das Recht "kamera"; den Satz von Panoptes zeigen
        _LETZT["zu_alt_bis"] = jetzt + 600
        _STATE["waechter_letzt"] = {"kamera_recht": True, "text": a.get("text") or ""}
        return
    if not a:
        _STATE["waechter_letzt"] = {"keins": True}
        return
    ort = a.get("place")
    ort = ort if isinstance(ort, str) else ((ort or {}).get("short") if isinstance(ort, dict) else "")
    _STATE["waechter_letzt"] = dict({k: a.get(k) for k in ("id", "type", "timestamp", "dateFormatted", "timeFormatted",
                                                             "available")}, place=str(ort or "")[:60])


def _panoptes_runde(cache):
    """Eine Abfrage bei Panoptes im Auto. True = Daten kamen von dort (dann keine BYD-Cloud-Abfrage)."""
    pv = _panoptes_obj()
    if pv is None:
        return False
    try:
        _handy_zugang_verlaengern()
    except Exception:
        pass
    if _CFG.get("panoptes_handy_jwt") and _bruecke_zugang() is None and time.time() - _BR["versuch"] > 1800:
        try:
            _BR["grund"] = _bruecke_einrichten()["grund"]        # von allein, hoechstens alle 30 Min.; ohne Erfolg bleibt es still
        except Exception:
            pass
    t0 = time.time()
    _abfrage_zaehlen()                   # jede Abfrage weckt die App im Auto -> ehrlich mitzaehlen
    st = pv.lies()
    if not st:
        _STATE["panoptes_erreichbar"] = False
        _STATE["panoptes_fehler"] = pv.letzter_fehler
        if (pv.letzter_fehler == "kopplung_abgelaufen" and pv is _PANOPTES.get("obj") and (_PANOPTES.get("key") or (0, 0))[1] == "handy"
                and (_CFG.get("panoptes_jwt") or _CFG.get("panoptes_code"))):
            _PANOPTES["handy_kaputt"] = _CFG.get("panoptes_handy_jwt") or ""     # 1.23: Handy-Zugang gilt nicht mehr -> Cockpit-Kopplung
        return False
    st.pop("_quelle", None)
    if not _CFG.get("panoptes_code") and time.time() - float(_CFG.get("panoptes_erneuert") or 0) > 86400:
        try:
            from panoptes_source import sitzung_erneuern
            sitzung_erneuern(pv)                       # neuer JWT wird ueber jwt_gespeichert gesichert
            if _CFG.get("panoptes_jwt") and pv is not _PANOPTES_K.get("obj"):
                _kopplung_erneuern()
            _CFG["panoptes_erneuert"] = time.time()
        except Exception:
            _CFG["panoptes_erneuert"] = time.time() - 86400 + 6 * 3600   # aeltere Panoptes ohne Endpunkt: in 6 h wieder
        save_cfg(_CFG)
    if "locked" not in st:                       # Schloss gerade unbekannt -> nicht den alten Wert zeigen
        _STATE.pop("locked", None)
        cache.pop("locked", None)
    for k in NICHT_VON_PANOPTES:                 # alte Cloud-Werte nicht stehen lassen
        if k not in st:
            _STATE.pop(k, None)
            cache.pop(k, None)
    _STATE["fehlt"] = [k for k in NICHT_VON_PANOPTES if k not in st]
    _schaetz = st.pop("usable_kwh", None)
    _nenn_auto = st.pop("akku_nenn", None)
    if _schaetz and _CFG.get("battery_quelle") != "manuell":
        # Panoptes rechnet usableKwh = Nennkapazitaet x geschaetzte Akku-Gesundheit (SOH) - KEIN Messwert vom Auto,
        # kann ueber der Nennkapazitaet liegen. Darum: als Schaetzung kennzeichnen, hoechstens die Nennkapazitaet.
        wert, nenn = akku_vom_auto(_schaetz, _nenn_auto, _variante_id())
        if (abs(float(_CFG.get("battery_kwh") or 0) - wert) >= 0.05 or _CFG.get("battery_quelle") != BATTERIE_SCHAETZUNG
                or _CFG.get("battery_schaetzung") != _schaetz):
            _CFG.update(battery_kwh=wert, battery_quelle=BATTERIE_SCHAETZUNG, battery_schaetzung=_schaetz,
                        battery_nenn=nenn)
            save_cfg(_CFG)
    _r = reichweite_geschaetzt(st.get("soc"), st.get("consumption_avg") or cache.get("consumption_avg"))   # Panoptes liefert ihn mit
    if _r is not None:
        st["real_range_km"] = _r
    cache.update({k: v for k, v in st.items() if v is not None})
    cache["_poll_ts"] = time.time()
    save_cache(cache)
    _STATE.update(st)
    _waechter_letztes(pv)
    _STATE.update({"_err": "", "_poll_ts": time.time(), "quelle": "Panoptes", "panoptes_erreichbar": True,
                   "_latency_ms": int((time.time() - t0) * 1000)})
    _ha_publish(st)
    return True


_WECKER = threading.Event()
# fehler: Fehlschlaege bei Panoptes in Folge. cloud_*: letzte Cloud-Abfrage, Abstand bis zur naechsten, Knopf ↻ gedrueckt
_TAKT = {"sichtbar_ts": 0.0, "schnell_bis": 0.0, "tag": "", "heute": 0, "fehler": 0,
         "cloud_ts": 0.0, "cloud_abstand": 0.0, "cloud_wunsch": False}


BATTERIE_SCHAETZUNG = "Panoptes (geschätzt)"
# Liefert die Panoptes-Telemetrie (Stand 0.1.8) nicht -> leer statt alter Cloud-Werte (ANZEIGE_MATRIX Punkt 5)
NICHT_VON_PANOPTES = ("plugged", "charge_remaining", "doors_open", "windows_open", "klima_on", "battery_heat")


def akku_vom_auto(schaetz, nenn_auto=None, modell=None):
    """U-14: Akkugroesse bei Quelle Panoptes. Nennkapazitaet meldet das Auto selbst (usableKwh / SOH), sonst die des
    gewaehlten Modells - aber nur, wenn das Modell zum Auto passen kann. Liegt der Wert des Autos deutlich ueber dem
    Modell (z. B. 42,1 statt 30,1 kWh: im Assistenten die kleine Variante gewaehlt), gilt das Auto.
    Rueckgabe (nutzbare kWh, Nennkapazitaet oder None)."""
    nenn_modell = gd.kwh(gd.aus_name(modell)) if modell else None
    if nenn_auto:
        nenn = nenn_auto
    elif nenn_modell and schaetz <= nenn_modell * 1.1:
        nenn = nenn_modell
    else:
        nenn = None
    return (min(schaetz, nenn) if nenn else schaetz), nenn


def reichweite_geschaetzt(soc, verbrauch):
    """Geschaetzte Reichweite = nutzbare kWh x Ladestand / Verbrauch (ANZEIGE_MATRIX 3.4). EINE Rechnung fuer alle Quellen.
    Akku: Profil (battery_kwh), sonst Nennkapazitaet des Modells; ohne beides keine Zahl (kein stilles 60 kWh)."""
    try:
        soc, verbrauch = float(soc), float(verbrauch)
    except (TypeError, ValueError):
        return None
    if not (0 < soc <= 100 and 5 <= verbrauch <= 60):
        return None
    kwh = _CFG.get("battery_kwh") or _modell_kwh()
    try:
        kwh = float(kwh)
    except (TypeError, ValueError):
        return None
    return round(kwh * soc / 100.0 / verbrauch * 100) if kwh > 0 else None


def _abfrage_min(key):
    try:
        v = int(_CFG.get(key, ABFRAGE_STD[key]))
    except (TypeError, ValueError):
        v = ABFRAGE_STD[key]
    return v if v in ABFRAGE_WAHL else ABFRAGE_STD[key]


def _unterwegs():
    return str(_STATE.get("gear") or "").upper() in ("D", "R") or _STATE.get("charging") == "ON"


def _panoptes_takt(jetzt=None):
    """Sekunden bis zur naechsten Panoptes-Abfrage, None = gerade keine (nur manuell oder kein Tab sichtbar)."""
    jetzt = time.time() if jetzt is None else jetzt
    if jetzt < _TAKT["schnell_bis"]:
        return ABFRAGE_SCHNELL_S
    t = _grundtakt(jetzt)
    return None if t is None else takt_nach_fehlern(t, _TAKT["fehler"])


def takt_nach_fehlern(takt, fehler):
    """Antwortet Panoptes nicht, wird der Abstand ab dem zweiten Fehlschlag verdoppelt, hoechstens 10 Minuten
    (gleiche Regel wie in der HA-Integration). Ein laenger eingestellter Takt bleibt."""
    return takt if fehler < 2 else min(max(takt, ABFRAGE_FEHLER_MAX_S), takt * 2 ** min(fehler - 1, 10))


def _grundtakt(jetzt):
    """Der eingestellte Takt ohne Schnellphase, None = Pause (kein Tab sichtbar) oder "nur manuell"."""
    if jetzt - _TAKT["sichtbar_ts"] > SICHTBAR_FRIST and not _CFG.get("ha"):
        return None                      # Tab verborgen/zu -> pausiert (ausser Werte gehen an Home Assistant)
    m = _abfrage_min("abfrage_fahrt" if _unterwegs() else "abfrage_geparkt")
    return m * 60 if m else None


def _abfrage_zaehlen():
    tag = time.strftime("%Y-%m-%d")
    if _TAKT["tag"] != tag:
        _TAKT.update(tag=tag, heute=0)
    _TAKT["heute"] += 1


def _warte_panoptes(seit):
    """Wartet bis zur naechsten faelligen Abfrage; der Takt wird jede Sekunde neu bewertet
    (Tab wieder sichtbar, Einstellung geaendert, Knopf gedrueckt)."""
    while True:
        if _WECKER.wait(1):
            _WECKER.clear()
            return
        t = _panoptes_takt()
        if t is not None and time.time() - seit >= t:
            return
        if _cloud_wunsch_faellig():
            return


def _cloud_wunsch_faellig(jetzt=None):
    """Knopf ↻ (oder neu gespeichert): die BYD-Cloud darf vor ihrem Takt gefragt werden, aber hoechstens alle CLOUD_MIN_S."""
    jetzt = time.time() if jetzt is None else jetzt
    return bool(_TAKT["cloud_wunsch"]) and jetzt - _TAKT["cloud_ts"] >= CLOUD_MIN_S


def _cloud_rueckfall_faellig(jetzt=None):
    """Nur bei Panoptes-Kopplung: Schweigt Panoptes, gelten fuer den Rueckfall auf die BYD-Cloud dieselben Regeln wie fuer Panoptes -
    kein sichtbarer Tab oder "nur manuell" heisst: nicht fragen (jede Cloud-Abfrage loest Anfragen ans Auto aus)."""
    jetzt = time.time() if jetzt is None else jetzt
    if _cloud_wunsch_faellig(jetzt):
        return True
    t = _grundtakt(jetzt)
    return t is not None and jetzt - _TAKT["cloud_ts"] >= max(t, _TAKT["cloud_abstand"])


def _warte_weckbar(sekunden, cloud=False):
    """Wie time.sleep, aber der Knopf ↻ und eine neue Einrichtung wirken sofort. cloud=True: ↻ mit Mindestabstand, andere
    Aktionen (Befehle) wecken nicht - eine Abfrage direkt neben einem Befehl kollidiert in der BYD-Cloud (6024)."""
    ende, quelle = time.time() + sekunden, (_CFG.get("vin"), _CFG.get("datenquelle"), _panoptes_gekoppelt())
    while time.time() < ende:
        if _WECKER.wait(1):
            _WECKER.clear()
            if not cloud:
                return
        if (cloud and _cloud_wunsch_faellig()) or quelle != (_CFG.get("vin"), _CFG.get("datenquelle"), _panoptes_gekoppelt()):
            return


# PYBYD_FEHLT steht in cockpit_texte.py (die englische Fassung braucht ihn als Schluessel).
from cockpit_texte import PYBYD_FEHLT  # noqa: E402


def nutzer_aktion(auch_cloud=False):
    """Nutzer hat etwas getan: sofort abfragen, dann kurz alle 5 s (hoechstens 60 s).
    auch_cloud: ausdruecklich neue Werte gewuenscht (↻, Speichern) -> auch die BYD-Cloud frueher fragen."""
    _TAKT.update(schnell_bis=time.time() + ABFRAGE_SCHNELL_DAUER, fehler=0)
    if auch_cloud:
        _TAKT["cloud_wunsch"] = True
    _WECKER.set()


def _tab_sichtbar():
    """Ein sichtbarer Tab hat Daten geholt. Schaut nach einer Pause wieder jemand hin, gilt sofort der normale Takt."""
    jetzt = time.time()
    if jetzt - _TAKT["sichtbar_ts"] > SICHTBAR_FRIST:
        _TAKT["fehler"] = 0
    _TAKT["sichtbar_ts"] = jetzt


def abfrage_status():
    t = _panoptes_takt()
    return {"geparkt": _abfrage_min("abfrage_geparkt"), "fahrt": _abfrage_min("abfrage_fahrt"),
            "heute": _TAKT["heute"] if _TAKT["tag"] == time.strftime("%Y-%m-%d") else 0,
            "schnell": time.time() < _TAKT["schnell_bis"], "unterwegs": _unterwegs(),
            "takt_s": t, "pausiert": t is None and time.time() - _TAKT["sichtbar_ts"] > SICHTBAR_FRIST
            and not _CFG.get("ha")}


def _poller():
    # pybyd (BYD-Cloud) wird erst geladen, wenn die Cloud wirklich gebraucht wird (weiter unten). Panoptes und Home Assistant
    # laufen ohne pybyd; fehlt es, endet der Thread NICHT (frueher: Thread weg, bevor Panoptes/HA ueberhaupt versucht wurden).
    cache = load_cache()
    _STATE.update({k: v for k, v in cache.items() if v is not None})   # sofort letzte bekannte Werte zeigen
    st = None
    while True:
        try:
            if not _CFG.get("vin"):
                if cache:                          # abgemeldet: auch die Werte einer Abfrage, die gerade noch lief
                    cache.clear()
                    _STATE.clear()
                time.sleep(3)
                continue
            _r0 = time.time()
            if _panoptes_runde(cache):
                _TAKT.update(fehler=0, cloud_wunsch=False)
                _warte_panoptes(_r0)
                continue
            gekoppelt = _panoptes_gekoppelt()
            if gekoppelt and _r0 >= _TAKT["schnell_bis"]:
                _TAKT["fehler"] += 1
            if _CFG.get("datenquelle") == "ha":
                # Nie zusaetzlich die BYD-Cloud abfragen: haengt an HA schon eine BYD-Anbindung mit
                # demselben Konto, gaebe es Fehler 6024. Die Cloud bleibt nur fuer Fernbefehle.
                _ha_quelle_runde(cache)
                _TAKT["cloud_wunsch"] = False
                _warte_weckbar(POLL_HA)
                continue
            if not _cloud_an():
                _STATE["_err"] = ("Keine Daten: Panoptes im Auto antwortet gerade nicht und es ist kein "
                                  "BYD-Konto eingerichtet. Ist das Auto wach und im Netz?")
                _TAKT["cloud_wunsch"] = False
                _warte_panoptes(_r0) if gekoppelt else _warte_weckbar(POLL_PANOPTES)
                continue
            if _STATE.get("_auth_blocked") or _CFG.get("auth_blocked"):
                _STATE["_auth_blocked"] = True
                _STATE["_err"] = ("BYD-Anmeldung pausiert. Bitte in den Einstellungen das separate "
                                  "Cockpit-Konto korrigieren und einmal bewusst speichern.")
                _TAKT["cloud_wunsch"] = False
                _warte_panoptes(_r0) if gekoppelt else time.sleep(30)
                continue
            if gekoppelt and not _cloud_rueckfall_faellig():
                _warte_panoptes(_r0)
                continue
            if time.time() < _HOLD_UNTIL:    # Befehl laeuft -> nicht pollen (sonst 6024-Kollision)
                time.sleep(4)
                continue
            try:
                from pybyd import BydClient
            except Exception as e:
                # F-5 (1.27): verstaendlich statt "pip install" - die Pakete fuer Windows (Start.bat) und Linux/Mac (start.sh)
                # bringen pybyd mit; es fehlt nur, wenn evcockpit.py direkt gestartet wird
                _STATE["_err"] = PYBYD_FEHLT
                _TAKT["cloud_wunsch"] = False
                _warte_panoptes(_r0) if gekoppelt else time.sleep(30)
                continue
            online = False
            try:
                async def _w():
                    async with BydClient(byd_cfg()) as b:
                        return await _poll_once(b, cache)
                with _LOCK:
                    st, online = asyncio.run(_w())
                cache.update({k: v for k, v in st.items() if v is not None})
                cache["_poll_ts"] = time.time()
                save_cache(cache)
                _STATE.update(st)
                _STATE["_err"] = ""
                _STATE["_poll_ts"] = time.time()
                _STATE["quelle"] = "BYD-Cloud"
                _ha_publish(st)          # tut nichts ohne Haekchen
            except Exception as e:
                _STATE["_err"] = _friendly(e)
                if _auth_failure(e):
                    _STATE["_auth_blocked"] = True
                    _CFG["auth_blocked"] = True
                    save_cfg(_CFG)
            drv = online and str((st or {}).get("gear", "")).upper() in ("D", "R")
            # Takt aus dem Assistenten (Minuten). Schlafendes Auto immer 15 min -> schont die 12V.
            wach = max(60, int(_CFG.get("poll_min") or 5) * 60)
            abstand = POLL_DRIVE if drv else (wach if online else POLL_IDLE)
            _TAKT.update(cloud_ts=time.time(), cloud_abstand=abstand, cloud_wunsch=False)
            _warte_panoptes(_r0) if gekoppelt else _warte_weckbar(abstand, cloud=True)
        except Exception as e:               # nichts darf den Poller killen
            _STATE["_err"] = _friendly(e)
            time.sleep(30)


# ---------------------------------------------------------------- Ladesaeulen in der Naehe (optional)
def _dist_km(la1, lo1, la2, lo2):
    from math import radians, sin, cos, asin, sqrt
    dla, dlo = radians(la2 - la1), radians(lo2 - lo1)
    a = sin(dla / 2) ** 2 + cos(radians(la1)) * cos(radians(la2)) * sin(dlo / 2) ** 2
    return 6371.0 * 2 * asin(sqrt(a))


def _charger_rows(data, lat, lon):
    """Normalise OpenGlance/Overpass and legacy Copilot charger responses."""
    elements = data.get("elements") if isinstance(data, dict) else None
    if isinstance(elements, list):
        rows = []
        for e in elements:
            t = e.get("tags", {}) or {}
            la, lo = e.get("lat"), e.get("lon")
            try:
                la, lo = float(la), float(lo)
            except (TypeError, ValueError):
                continue
            socks, powers = [], []
            for key, value in t.items():
                if key.startswith("socket:") and key.count(":") == 1 and str(value).lower() not in ("no", "0"):
                    socks.append(key.split(":", 1)[1].replace("_", " "))
                if key.endswith(":output") or key in ("charging_station:output", "maxpower"):
                    try:
                        powers.append(float(str(value).lower().replace("kw", "").strip()))
                    except ValueError:
                        pass
            try:
                price = float(t.get("x:price_eur_kwh")) if t.get("x:price_eur_kwh") else None
            except (TypeError, ValueError):
                price = None
            rows.append({
                "name": str(t.get("name") or t.get("operator") or "Ladesäule")[:80],
                "operator": str(t.get("operator") or "")[:60],
                "km": round(_dist_km(lat, lon, la, lo), 1),
                "sockets": ", ".join(sorted(set(socks))[:4]),
                "kw": max(powers) if powers else None,
                "n": str(t.get("capacity") or "")[:12],
                "eur_kwh": price if price and 0.1 <= price <= 3 else None,
                "source": str(t.get("x:source") or "OpenStreetMap")[:40],
                "lat": la, "lon": lo,
            })
        return rows
    if isinstance(data, list):
        rows = []
        for item in data:
            try:
                la, lo = float(item.get("lat")), float(item.get("lon"))
            except (AttributeError, TypeError, ValueError):
                continue
            sockets = item.get("stecker") or item.get("sockets") or []
            if isinstance(sockets, list):
                sockets = ", ".join(str(x).replace("_", " ") for x in sockets[:4])
            ct = item.get("ct_kwh")
            rows.append({
                "name": str(item.get("name") or "Ladesäule")[:80],
                "operator": str(item.get("operator") or "")[:60],
                "km": round(_dist_km(lat, lon, la, lo), 1),
                "sockets": str(sockets)[:100], "kw": item.get("kw"),
                "n": str(item.get("punkte") or item.get("n") or "")[:12],
                "eur_kwh": (float(ct) / 100) if isinstance(ct, (int, float)) and ct > 0 else None,
                "source": str(item.get("quelle") or "Eigener Server")[:40],
                "lat": la, "lon": lo,
            })
        return rows
    return None


def _fetch_chargers_server(lat, lon, radius_m, base_url, token=""):
    """Read the OpenGlance `/chargers` endpoint (or the older Copilot endpoint)."""
    import urllib.request
    base = str(base_url or "").strip().rstrip("/")
    if not base.startswith(("https://", "http://")) or len(base) > 300:
        return None
    endpoint = base if base.endswith(("/chargers", "/api/chargers")) else base + "/chargers"
    query = urllib.parse.urlencode({"lat": f"{lat:.6f}", "lon": f"{lon:.6f}",
                                    "radius": int(radius_m)})
    headers = {"Accept": "application/json", "User-Agent": "EV-Cockpit/%s" % VERSION}
    if token:
        headers["Authorization"] = "Bearer " + token
        headers["X-Copilot-Token"] = token
    try:
        req = urllib.request.Request(endpoint + "?" + query, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            return None
        return _charger_rows(json.loads(raw.decode("utf-8")), lat, lon)
    except Exception:
        return None


def _fetch_chargers(lat, lon, radius_m=10000):
    """Ladesaeulen aus OpenStreetMap (Overpass). Kein Schluessel, keine Anmeldung.
    BEWUSST OHNE PREISE: es gibt keine verlaessliche freie Preisquelle — falsche Preise
    waeren schlimmer als gar keine. Daten sind Community-gepflegt, also ohne Gewaehr."""
    import urllib.request
    own_url = _CFG.get("charger_url") or os.environ.get("EVCOCKPIT_CHARGERS_URL", "")
    if own_url:
        own = _fetch_chargers_server(lat, lon, radius_m, own_url,
                                     _CFG.get("charger_token") or os.environ.get("EVCOCKPIT_CHARGERS_TOKEN", ""))
        if own is not None:
            _STATE["charger_source"] = "Eigener OpenGlance-Server · E-Control / Bundesnetzagentur"
            own.sort(key=lambda x: x["km"])
            return own[:8]
    q = ('[out:json][timeout:25];node["amenity"="charging_station"](around:%d,%f,%f);out body 40;'
         % (radius_m, lat, lon))
    # Overpass ist ein freier Gemeinschaftsdienst und antwortet unter Last auch mal mit 504.
    # Darum zwei Server nacheinander probieren, bevor wir aufgeben.
    d = None
    for host in ("https://overpass-api.de/api/interpreter",
                 "https://overpass.kumi.systems/api/interpreter"):
        try:
            req = urllib.request.Request(host, data=("data=" + urllib.parse.quote(q)).encode(),
                                         headers={"User-Agent": "EV-Cockpit/%s (privates Werkzeug)" % VERSION})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.loads(r.read().decode())
            break
        except Exception:
            continue
    if not d:
        return []
    _STATE["charger_source"] = "OpenStreetMap · öffentliche Ausweichquelle"
    # OSM nutzt amenity=charging_station AUCH fuer E-Bike-Ladepunkte — in der Praxis ist das
    # fast die Haelfte der Treffer. Ohne Filter zeigen wir einem Autofahrer Fahrradsaeulen.
    AUTO_STECKER = ("type2", "type2_combo", "type2_cable", "ccs", "chademo", "type1",
                    "type1_combo", "type3", "type3c", "tesla_supercharger", "tesla_destination")

    def ist_auto(t):
        mc = (t.get("motorcar") or "").lower()
        if mc == "no":
            return False              # explizit kein Auto -> raus (kickt die Fahrrad-Punkte sauber)
        if mc == "yes":
            return True
        # kein motorcar-Tag: nur nehmen, wenn ein AUTO-Stecker getaggt ist (z.B. Salzburg AG: type2)
        return any(k.startswith("socket:") and k.split(":")[1] in AUTO_STECKER for k in t)

    out = []
    for e in d.get("elements", []):
        t = e.get("tags", {}) or {}
        la, lo = e.get("lat"), e.get("lon")
        if la is None or lo is None or not ist_auto(t):
            continue
        # Steckertypen und Leistung aus den OSM-Tags zusammensuchen (sehr uneinheitlich gepflegt)
        socks, kw = [], []
        for k, v in t.items():
            if k.startswith("socket:") and k.count(":") == 1 and v not in ("no", "0"):
                socks.append(k.split(":")[1].replace("_", " "))
            if k.endswith(":output") or k == "charging_station:output":
                try:
                    kw.append(float(str(v).lower().replace("kw", "").strip()))
                except Exception:
                    pass
        out.append({
            "name": (t.get("name") or t.get("operator") or "Ladesäule")[:42],
            "operator": (t.get("operator") or "")[:30],
            "km": round(_dist_km(lat, lon, la, lo), 1),
            "sockets": ", ".join(sorted(set(socks))[:3]),
            "kw": max(kw) if kw else None,
            "n": t.get("capacity") or "",
            "lat": la, "lon": lo,
        })
    out.sort(key=lambda x: x["km"])
    return out[:8]


def _charger_loop():
    """Laeuft NUR mit Haekchen. Overpass ist ein freier Gemeinschaftsdienst — deshalb
    nur neu abfragen, wenn das Auto sich wirklich bewegt hat (>3 km), sonst alle 12 h."""
    letzte = None
    while True:
        try:
            if _CFG.get("show_chargers") and _STATE.get("latitude"):
                la, lo = _STATE["latitude"], _STATE["longitude"]
                weit = letzte is None or _dist_km(letzte[0], letzte[1], la, lo) > 3
                alt = time.time() - (_STATE.get("_chg_ts") or 0) > 43200
                if weit or alt:
                    c = _fetch_chargers(la, lo)
                    _STATE["chargers"] = c
                    _STATE["_chg_ts"] = time.time()
                    letzte = (la, lo)
        except Exception:
            pass                       # Ladesaeulen sind nie wichtig genug fuer eine Fehlermeldung
        # Noch nichts gefunden (z.B. Overpass ueberlastet)? Bald nochmal statt 10 min stumm.
        time.sleep(600 if _STATE.get("chargers") else 60)


# ---------------------------------------------------------------- Routenplaner der BYD-Community (optional)
_PLANER = None
_ROUTE = {"t": 0.0, "d": None, "fehler": ""}
_PAN_ID = {"t": 0.0, "auto": ""}


_RP2 = {}                      # 1.24 Planer-Ansicht: letzter Plan (plan-ergebnis/1 bzw. Kurzform), nur im Arbeitsspeicher
_RP_BREMSE = planer_ansicht.Bremse()


def _route_ueber_auto():
    """1.27.0 (V-4): Routen gehen ueber das Auto, sobald es gekoppelt ist (Handy-Kopplung, direkt oder ueber die Bruecke).
    Die eigene Planer-Kopplung des Cockpits ist nur noch der Rueckfall fuer Nutzer ohne gekoppeltes Auto."""
    return bool(_CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt())


def _route_direkt():
    """Weg A (wie die Handy-App): Auto kennt plan_vorschau nicht oder der Planer ist zu alt -> Ziel direkt ins Auto,
    das Auto plant selbst und fragt am Display "Route uebernehmen?". Nichts startet von selbst."""
    import auto_route as ar
    r = _route_frage(ar.route_ziel_body(_RP2.get("ziel"), _RP2.get("zw")))
    if not r["ok"]:
        raise ValueError(ar.satz(r["grund"]))
    _ROUTE["t"] = 0
    return {"ok": True, "weg": "auto", "status": "direkt"}


def _route_frage(body):
    import auto_route as ar
    _weg_einrichten()
    return ar.frage(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"], body)
_PROFIL = {"t": 0.0, "name": ""}


def _planer_profil(tok):
    """Fahrzeugprofil fuer den Planer: im Assistenten gewaehlt, sonst das zum Modell passende (stuendlich neu)."""
    if _CFG.get("planer_fahrzeug"):
        return _CFG["planer_fahrzeug"]
    if not _PROFIL["name"] or time.time() - _PROFIL["t"] > 3600:
        import planer_bridge as pb
        _PROFIL.update(t=time.time(), name=pb.passendes_profil(pb.fahrzeuge(tok), _CFG.get("model"),
                                                              float(_CFG.get("battery_kwh") or 0), _variante_id()))
    return _PROFIL["name"]


def _planer_kennung():
    """Welche auto-Kennung beim Planer gilt: mit Panoptes gekoppelt die von Panoptes (dieselbe Route und
    Rueckmeldung wie im Auto, stuendlich nachgefragt), sonst die eigene des Cockpits."""
    if _CFG.get("panoptes") and _PANOPTES.get("aktiv") is not None:
        if time.time() - _PAN_ID["t"] > 3600:
            from panoptes_source import identitaet
            _PAN_ID.update(t=time.time(), auto=identitaet(_PANOPTES["aktiv"]))
        if _PAN_ID["auto"]:
            return _PAN_ID["auto"]
    return _CFG.get("planer_auto") or ""


class _ManifestLazy:
    """Manifest der 3D-Modelle erst laden, wenn das Cockpit es braucht."""
    def __init__(self):
        self.m = None

    def get(self, frisch=False):
        if self.m is None:
            import modell3d
            self.m = modell3d.Manifest()
        return self.m.get(frisch)


_MANIFEST = _ManifestLazy()


def _modell3d_id(mani=None):
    """Kennung des Autos: Panoptes (Kennung, sonst genauer Name) vor der Wahl im Assistenten. '' = unbekannt."""
    import modell3d
    return (_STATE.get("pan_modell_id") or modell3d.modell_id(_STATE.get("pan_modell"), mani)
            or gd.modell_id(_variante_id()))


def _modell3d_wahl(frisch=False):
    """(Eintrag, Manifest, aus_paket) fuer das Auto; Eintrag None = kein eigenes Modell.
    Was im Paket ist, kommt immer von dort: kein Netz, keine Zustimmung. Nur ein Auto, das das Paket nicht kennt, wird mit
    Zustimmung (modell3d) auf dem Community-Server gesucht."""
    import modell3d
    p = modell3d.paket()
    mid = _modell3d_id(p)
    m = modell3d.eintrag(p, mid)
    name = _STATE.get("pan_modell")
    fremd = bool(name) and not _STATE.get("pan_modell_id") and not modell3d.modell_id(name, p)     # Auto nennt einen Namen, den das Paket nicht kennt
    if (m and not fremd) or not (mid or name) or _CFG.get("modell3d") is not True:
        return m, p, True
    try:
        mani = _MANIFEST.get(frisch)
    except Exception:
        if m:
            return m, p, True
        raise
    sid = _modell3d_id(mani)
    m = modell3d.eintrag(p, sid)
    return (m, p, True) if m else (modell3d.eintrag(mani, sid), mani, False)


def _modell3d_datei():
    """Bytes des 3D-Modells. Passt die Datei auf dem Server nicht zum gemerkten Manifest, einmal mit frischem Manifest."""
    import modell3d
    for frisch in (False, True):
        m, mani, aus_paket = _modell3d_wahl(frisch)
        if m and aus_paket:
            daten = modell3d.paket_datei(m)      # nie der Zwischenspeicher: dort koennen alte Modelle liegen
            break
        try:
            if not m:
                raise LookupError("kein eigenes Modell")
            daten = Path(modell3d.datei(m, str(MODELL_DIR))).read_bytes()
            break
        except Exception:
            if frisch or aus_paket:
                raise
    try:
        modell3d.aufraeumen(mani, str(MODELL_DIR))
    except OSError as e:
        print("3D-Modell: alte Dateien nicht gelöscht:", type(e).__name__, e)
    return daten


_TARIFE = {"t": 0.0, "d": []}


def _planer_loop():
    """Nach jeder BYD-Abfrage: Ladestand (und erkannte Fahrten) an den persoenlichen Planer.
    Tut nichts ohne Haekchen und Planer-Link."""
    global _PLANER
    try:
        from planer_bridge import Bruecke, neue_auto_kennung
    except Exception:
        return

    def laden():
        try:
            return json.loads(PLANER_FAKTOR_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def speichern(d):
        if not _darf_schreiben():
            return
        CFG_DIR.mkdir(parents=True, exist_ok=True)
        tmp = PLANER_FAKTOR_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(d), encoding="utf-8")
        os.replace(tmp, PLANER_FAKTOR_FILE)

    _PLANER = Bruecke(speicher=(laden, speichern))
    zuletzt = None
    while True:
        time.sleep(15)
        ts = _STATE.get("_poll_ts")
        if not ts or ts == zuletzt:
            continue
        zuletzt = ts
        if _CFG.get("planer") and not _CFG.get("planer_auto"):
            _CFG["planer_auto"] = neue_auto_kennung()     # einmal je Fahrzeug, nie die VIN
            save_cfg(_CFG)
        try:
            _PLANER.nach_abfrage(_CFG, dict(_STATE))
        except Exception as e:           # Planer ist Zugabe - nie das Cockpit stoeren
            _PLANER.status["fehler"] = "Planer nicht erreichbar (%s)" % type(e).__name__


# ---------------------------------------------------------------- Waechter-Kamera (optional, Bastler)
# Glob ueber alle Sticks -> Stick-Wechsel egal. Panoptes (vormals SurfMate) und Overdrive:
# ls -t sortiert die Treffer beider Ordner gemeinsam, die neueste Aufnahme gewinnt.
SENT_GLOB = " ".join(d + "/event_*.jpg" for d in (
    "/storage/*/Panoptes/surveillance", "/storage/*/SurfMate/surveillance",
    "/storage/*/Overdrive/surveillance"))


def _adb(args, timeout=30):
    import subprocess
    return subprocess.run(["adb", "-s", _CFG.get("car_adb", "")] + args,
                          capture_output=True, timeout=timeout)


def _local_capabilities():
    """Detect optional local helpers without changing or connecting anything."""
    import shutil
    import subprocess
    adb_path = shutil.which("adb")
    devices = []
    if adb_path:
        try:
            result = subprocess.run([adb_path, "devices"], capture_output=True, text=True,
                                    timeout=5, check=False)
            for line in result.stdout.splitlines()[1:]:
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "device" and ":" in parts[0]:
                    devices.append(parts[0][:80])
        except (OSError, subprocess.SubprocessError):
            pass
    return {"adb_installed": bool(adb_path), "adb_devices": devices[:4]}


def _sentry_loop():
    """Holt die neueste Auslöse-Aufnahme des SurfMate- bzw. Overdrive-Wächters per adb vom USB-Stick im Auto.
    NUR aktiv, wenn im Assistenten angehakt UND eine adb-Adresse hinterlegt ist.
    Braucht: adb im System, kabelloses adb am Auto, Overdrive + USB-Stick. Das haben wenige."""
    import shutil, subprocess
    last = None
    while True:
        try:
            if not (_CFG.get("sentry") and _CFG.get("car_adb")) or _panoptes_gekoppelt():
                time.sleep(10)               # mit Panoptes kommen die Aufnahmen von dort - kein adb nebenher
                continue
            if not shutil.which("adb"):
                _STATE["sentry_err"] = ("adb ist auf diesem Rechner nicht installiert — "
                                        "ohne adb kann die Wächter-Kamera nicht ausgelesen werden.")
                time.sleep(120)
                continue
            try:
                subprocess.run(["adb", "connect", _CFG["car_adb"]], capture_output=True, timeout=15)
            except Exception:
                pass
            r = _adb(["shell", "ls -t %s 2>/dev/null | head -1" % SENT_GLOB], timeout=20)
            ev = r.stdout.decode(errors="ignore").strip()
            if not ev.endswith(".jpg"):
                _STATE["sentry_err"] = ("Auto per adb nicht erreichbar oder keine Aufnahmen gefunden "
                                        "(Adresse richtig? Auto wach? Stick drin?)")
                time.sleep(90)
                continue
            _STATE["sentry_err"] = ""
            if ev != last:
                tmp = str(CFG_DIR / "sentry.jpg")
                _adb(["pull", ev, tmp], timeout=90)
                if os.path.exists(tmp) and os.path.getsize(tmp) > 1000:
                    _STATE["sentry_img"] = True
                    _STATE["sentry_file"] = os.path.basename(ev)
                    # Zeitstempel steckt im Dateinamen: event_YYYYMMDD_HHMMSS.jpg
                    try:
                        b = os.path.basename(ev)[6:21]
                        _STATE["sentry_time"] = "%s.%s.%s %s:%s" % (b[6:8], b[4:6], b[0:4], b[9:11], b[11:13])
                    except Exception:
                        pass
                    last = ev
        except Exception as e:
            _STATE["sentry_err"] = str(e)[:120]
        time.sleep(int(_CFG.get("sentry_sec") or 60))


# ---------------------------------------------------------------- Strompreis (optional)
def _fetch_prices():
    """Holt die Boersenpreise fuer das im Assistenten gewaehlte Land.
    Rueckgabe: Liste [(unix_start, ct_pro_kWh)] — beide Quellen liefern EUR/MWh, /10 = ct/kWh."""
    import urllib.request
    src = PRICE_ZONES.get((_CFG.get("country_code") or "").upper())
    if not src:
        return None
    kind, arg = src
    if kind == "awattar":
        with urllib.request.urlopen(arg, timeout=12) as r:
            d = json.loads(r.read().decode())
        _STATE["price_src"] = "aWATTar"
        return [(int(x["start_timestamp"] / 1000), x["marketprice"] / 10.0) for x in d.get("data", [])]
    # energy-charts: ohne Datum kommt NUR der heutige Tag (abends bleiben dann 2-3 Balken uebrig).
    # Mit start/end holen wir heute + morgen (Day-ahead wird ~13 Uhr veroeffentlicht).
    heute = time.strftime("%Y-%m-%d")
    morgen = time.strftime("%Y-%m-%d", time.localtime(time.time() + 86400))
    url = "https://api.energy-charts.info/price?bzn=%s&start=%s&end=%s" % (arg, heute, morgen)
    with urllib.request.urlopen(url, timeout=12) as r:
        d = json.loads(r.read().decode())
    # CC BY 4.0 verlangt Namensnennung -> Quelle mitfuehren und im Cockpit anzeigen
    _STATE["price_src"] = "energy-charts.info"
    _STATE["price_lic"] = (d.get("license_info") or "")[:120]
    secs, pr = d.get("unix_seconds") or [], d.get("price") or []
    return [(int(s), p / 10.0) for s, p in zip(secs, pr) if p is not None]


_PREIS_WACH = threading.Event()
_PREIS_FELDER = ("price_now", "price_cheap_ct", "price_cheap_time", "price_max_ct", "price_bars", "price_zone", "price_src", "price_lic")


def _preis_schalten(an):
    """Ein Wert show_price (Einstellungen und Kachel). Aus: Anzeige leeren, nichts mehr abrufen. An: gleich abrufen."""
    if not an:
        for k in _PREIS_FELDER:
            _STATE.pop(k, None)
    _PREIS_WACH.set()


_TARIF = {"art": None, "ts": 0.0}
_TARIF_BOERSE = "boerse"       # ab Panoptes 0.1.21: tarif.art = fest | zeittarif | boerse | boerse_aus


def _tarif_art(auffrischen=True):
    """Stromtarif laut Panoptes (/api/ladeplan -> tarif.art), hoechstens alle 10 Min., nur lesend. None = unbekannt."""
    if auffrischen and time.time() - _TARIF["ts"] >= 600:
        _TARIF["ts"] = time.time()
        art = None
        try:
            pv = _panoptes_obj()
            if pv is not None:
                art = str((((pv._get("/api/ladeplan") or {}).get("tarif")) or {}).get("art") or "").lower() or None
        except Exception:
            art = None
        _TARIF["art"] = art
    return _TARIF["art"]


def _preis_erlaubt(auffrischen=True):
    """Boersenpreise nur, wenn der Schalter 'dynamischer Stromtarif' AN ist UND Panoptes keinen festen Preis/Zeittarif meldet."""
    if not _CFG.get("show_price"):
        return False                              # Schalter aus: dafuer das Auto gar nicht erst fragen
    art = _tarif_art(auffrischen)
    return (art is None or art == _TARIF_BOERSE)      # Tarif unlesbar: nur der Schalter; sonst NUR "boerse"


def _price_loop():
    """Aktualisiert die Preise. Laeuft NUR, wenn der Nutzer es angehakt hat."""
    while True:
        try:
            erlaubt = _preis_erlaubt()
            if not erlaubt:
                for k in _PREIS_FELDER:
                    _STATE.pop(k, None)
            if erlaubt:
                pts = _fetch_prices()
                if pts:
                    now = time.time()
                    # ACHTUNG: manche Zonen (NL/FR/PL/BE...) liefern VIERTELSTUNDEN-Werte (96/Tag),
                    # aWATTar/CH volle Stunden (24/Tag). Darum immer auf volle Stunden mitteln —
                    # sonst sieht ein Niederlaender nur 6 Stunden mit 4 gleichen Balken.
                    buckets = {}
                    for t, p in pts:
                        buckets.setdefault(int(t) - (int(t) % 3600), []).append(p)
                    hourly = sorted((h, sum(v) / len(v)) for h, v in buckets.items())
                    fut = [(t, p) for t, p in hourly if t + 3600 > now]
                    cur = next((p for t, p in hourly if t <= now < t + 3600), None)
                    horizon = fut[:24]
                    if horizon:
                        cheap = min(horizon, key=lambda x: x[1])
                        _STATE["price_now"] = round(cur, 2) if cur is not None else None
                        _STATE["price_cheap_ct"] = round(cheap[1], 2)
                        _STATE["price_cheap_time"] = time.strftime("%H:%M", time.localtime(cheap[0]))
                        _STATE["price_max_ct"] = round(max(p for _, p in horizon), 2)
                        _STATE["price_bars"] = [
                            {"h": time.strftime("%H", time.localtime(t)), "ct": round(p, 2),
                             "now": bool(t <= now < t + 3600), "cheap": bool(t == cheap[0])}
                            for t, p in horizon]
                        _STATE["price_zone"] = PRICE_ZONES.get((_CFG.get("country_code") or "").upper(), ("", ""))[1]
        except Exception:
            pass                              # Preis ist nie wichtig genug fuer eine Fehlermeldung
        _PREIS_WACH.wait(1800)                # Boersenpreise sind stuendlich, halbstuendlich pruefen reicht
        _PREIS_WACH.clear()


# ---------------------------------------------------------------- Steuerung
def _busy(e):
    s = str(e)
    return "6024" in s or "1008" in s or "nicht abgeschlossen" in s


async def _climate(temp=None, off=False):
    """Exakt der Aufruf, der sich in der Praxis bewaehrt hat:
    params ist KEYWORD-only, verify_command_access will die VIN, command_pwd ueberall mit."""
    from pybyd import BydClient
    from pybyd.models import ClimateStartParams
    vin, pin = _CFG["vin"], _CFG["control_pin"]
    async with BydClient(byd_cfg()) as c:
        await c.login()
        tt = max(15.0, min(31.0, float(temp or 22.0)))
        last = None
        for i in range(2):      # BYD drosselt (1008) -> genau EINMAL sanft nachfassen, nie hammern
            try:
                await c.verify_command_access(vin, command_pwd=pin)
                if off:
                    await c.stop_climate(vin, command_pwd=pin)
                else:
                    await c.start_climate(vin, params=ClimateStartParams(temperature=tt, time_span=2),
                                          command_pwd=pin)
                return
            except Exception as e:
                last = e
                if _busy(e) and i < 1:
                    await asyncio.sleep(8)
                    continue
                raise
        raise last


async def _battery(on):
    """Batterie vorheizen an/aus. Aufruf 1:1 wie in der erprobten Bridge."""
    from pybyd import BydClient
    from pybyd.models import BatteryHeatParams
    vin, pin = _CFG["vin"], _CFG["control_pin"]
    async with BydClient(byd_cfg()) as c:
        await c.login()
        last = None
        for i in range(2):          # BYD drosselt -> genau EINMAL sanft nachfassen
            try:
                await c.verify_command_access(vin, command_pwd=pin)
                await c.set_battery_heat(vin, params=BatteryHeatParams(on=bool(on)), command_pwd=pin)
                return
            except Exception as e:
                last = e
                if _busy(e) and i < 1:
                    await asyncio.sleep(8)
                    continue
                raise
        raise last


# ---------------------------------------------------------------- Faehigkeiten des Fahrzeugs
# unser Knopf  ->  (Feld in get_vehicle_capabilities, Beschriftung, Standard angehakt?)
FEATURES = [
    ("klima",     "climate",                   "🌡️ Klima — Heizen, Kühlen, Aus", True),
    ("batt",      "battery_heat",              "🔋 Akku heizen — im Winter vor dem Schnellladen", True),
    ("seat",      "driver_seat_heat",          "💺 Sitzheizung — Fahrer und Beifahrer", True),
    ("seatvent",  "driver_seat_ventilation",   "💨 Sitzbelüftung — Fahrer und Beifahrer", False),
    ("lock",      "lock",                      "🔒 Zusperren — falls du es mal vergessen hast", False),
]

# Sitz-Stufen laut BYD. 1 ist AUS, nicht AN — die Bibliothek gibt als Vorgabe 3 (=HOCH) vor!
SEAT_AUS, SEAT_NIEDRIG, SEAT_HOCH = 1, 2, 3


async def _fetch_caps(cfg_dict, vin):
    """Fragt das Auto, was es kann. Nur lesend."""
    from pybyd import BydClient, BydConfig
    conf = BydConfig(username=cfg_dict["username"], password=cfg_dict["password"],
                     control_pin=cfg_dict.get("control_pin", "000000"),
                     country_code=cfg_dict.get("country_code", "AT"),
                     language=cfg_dict.get("language", "de"),
                     time_zone=cfg_dict.get("time_zone", "Europe/Vienna"))
    async with BydClient(conf) as c:
        await c.login()
        cap = await c.get_vehicle_capabilities(vin)
        out = []
        for key, feld, text, standard in FEATURES:
            kann = bool(getattr(cap, feld, False))
            out.append({"key": key, "text": text, "kann": kann, "an": bool(kann and standard)})
        return out


async def _lock_car():
    """NUR zusperren. Aufsperren wird bewusst nirgends angeboten."""
    from pybyd import BydClient
    async with BydClient(byd_cfg()) as c:
        await c.login()
        vin, pin = _CFG["vin"], _CFG["control_pin"]
        await c.verify_command_access(vin, command_pwd=pin)
        await c.lock(vin, command_pwd=pin)


async def _seat(stufe, vent=False):
    """Sitzheizung/-belüftung für Fahrer UND Beifahrer. ALLE Werte explizit setzen —
    die Vorgaben der Bibliothek wären main_heat=3 (=HOCH) und würden die Sitze braten."""
    from pybyd import BydClient
    from pybyd.models import SeatClimateParams
    vin, pin = _CFG["vin"], _CFG["control_pin"]
    p = SeatClimateParams(
        main_heat=SEAT_AUS if vent else stufe,
        copilot_heat=SEAT_AUS if vent else stufe,
        main_ventilation=stufe if vent else SEAT_AUS,
        copilot_ventilation=stufe if vent else SEAT_AUS,
    )
    async with BydClient(byd_cfg()) as c:
        await c.login()
        last = None
        for i in range(2):
            try:
                await c.verify_command_access(vin, command_pwd=pin)
                await c.set_seat_climate(vin, params=p, command_pwd=pin)
                return
            except Exception as e:
                last = e
                if _busy(e) and i < 1:
                    await asyncio.sleep(8)
                    continue
                raise
        raise last


_BILD = {"t": 0.0, "key": None, "d": None}
_BILD_LOCK = threading.Lock()


def _byd_bild_url():
    u = _CFG.get("byd_bild_url") or _BILD_URLS.get(_CFG.get("vin") or "")
    if u and not _CFG.get("byd_bild_url") and _CFG.get("vin"):
        _CFG["byd_bild_url"] = u
        try:
            save_cfg(_CFG)
        except Exception:
            pass
    return u or ""


def _fahrzeugbild(uhr=time.time):
    """(bytes, art) des offiziellen Fahrzeugbilds. Zuerst aus Panoptes (Bild aus dem Auto, 1 h im Speicher), sonst als
    Ersatz von BYD (Adresse aus der Fahrzeugliste, im Profilordner zwischengespeichert, hoechstens alle 30 Tage neu)."""
    import fahrzeugbild
    d = _fahrzeugbild_panoptes(uhr) if _panoptes_gekoppelt() and _STATE.get("fahrzeugbild") else None
    if d:
        return d
    if not (_byd_bild_url() or (CFG_DIR / "fahrzeugbild.bin").exists()):
        return None
    return fahrzeugbild.holen(CFG_DIR, _byd_bild_url(), uhr)


def _fahrzeugbild_da():
    return bool((_panoptes_gekoppelt() and _STATE.get("fahrzeugbild")) or _byd_bild_url() or (CFG_DIR / "fahrzeugbild.bin").exists())


def _fahrzeugbild_panoptes(uhr=time.time):
    import panoptes_source as ps
    pv = _panoptes_obj()
    if pv is None or not getattr(pv, "url", ""):
        return None
    with _BILD_LOCK:
        key = pv.url
        frist = 3600 if _BILD["d"] else 600
        if _BILD["key"] == key and uhr() - _BILD["t"] < frist:
            return _BILD["d"]
        try:
            if not pv.jwt:
                pv._anmelden()
            d = ps.bild_holen(pv.url, pv.jwt)
        except Exception:
            d = None
        _BILD.update(t=uhr(), key=key, d=d)
        return d


HEAT_TEMP = 26.0    # Zieltemperatur "Heizen"  (bewaehrt)
DEFROST_MINUTEN = 20   # Vorheizen + Entfrosten: Panoptes nimmt 10/15/20/25/30 Minuten
COOL_TEMP = 19.0    # Zieltemperatur "Kuehlen" (bewaehrt)


def _frischer_zustand():
    """Zustand direkt vor einem Cloud-Befehl: zuerst Panoptes im Auto (power_level), sonst die
    BYD-Cloud frisch abfragen. Nie den Cache nehmen - der kann Minuten alt sein."""
    if _CFG.get("panoptes") and _PANOPTES.get("aktiv") is not None:
        try:
            st = _PANOPTES["aktiv"].lies()
            if st and st.get("power_level") is not None:
                return {"t": time.time(), "power_level": st.get("power_level"),
                        "gear": st.get("gear"), "speed": st.get("speed")}
        except Exception:
            pass
    # Stiller Beweis: die letzte REGULAERE Cloud-Abfrage, wenn sie frisch genug ist (kein Zusatzauftrag).
    z = aus_letzter_abfrage(_STATE, time.time())
    if z:
        return z
    if _CFG.get("auth_blocked") or not _cloud_an():
        return None                    # kein (gueltiger) Cloud-Zugang -> Zustand unbekannt -> gesperrt
    # Sonst einmal frisch fragen - nur direkt vor einem Befehl, der das Auto ohnehin anspricht.
    try:
        from pybyd import BydClient

        async def _rt():
            async with BydClient(byd_cfg()) as c:
                await c.login()
                return await c.get_vehicle_realtime(_CFG["vin"])
        rt = asyncio.run(_rt())
        return {"t": time.time(), "vehicle_state": ev(getattr(rt, "vehicle_state", None)),
                "gear": {1: "P", 2: "R", 3: "N", 4: "D"}.get(ev(getattr(rt, "power_gear", None))),
                "speed": ev(getattr(rt, "speed", None))}
    except Exception:
        return None


def _run_cmd(action, temp=None):
    """action: heat | cool | off. Laeuft im eigenen Thread und pausiert solange den Poller,
    weil BYD nur EINEN Vorgang gleichzeitig erlaubt (sonst 6024)."""
    labels = {"heat": "🔥 Heizen", "cool": "❄️ Kühlen", "off": "⏹️ Klima aus", "heat_stop": "⏹️ Heizen stoppen",
              "heat_defrost": "❄️ Vorheizen + Entfrosten", "defrost_off": "⏹️ Vorheizen + Entfrosten aus",
              "batt_on": "🔋 Akku heizen", "batt_off": "🔋 Akku heizen aus",
              "lock": "🔒 Zusperren",
              "seat_off": "💺 Sitzheizung aus", "seat_lo": "💺 Sitzheizung Stufe 1",
              "seat_hi": "💺 Sitzheizung Stufe 2",
              "vent_off": "💨 Belüftung aus", "vent_lo": "💨 Belüftung Stufe 1",
              "vent_hi": "💨 Belüftung Stufe 2"}

    def job():
        global _HOLD_UNTIL
        _HOLD_UNTIL = time.time() + 45
        _MSG.update({"text": "⏳ " + labels.get(action, "Befehl") + " wird gesendet …", "ts": time.time()})
        if action.startswith("sitz_"):
            # Sitzheizung ueber Panoptes (ab 0.1.21, Aktion "sitzheizung"): Fahrer oder Beifahrer, Stufe 0-2. Nie eine eigene Cloud-Abkuerzung.
            import panoptes_source as ps
            _, w, n = action.split("_")
            name = "💺 Sitzheizung " + ("Fahrer" if w == "f" else "Beifahrer") + (" aus" if n == "0" else " Stufe " + n)
            if not (_CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt()):
                _MSG.update({"text": "⛔ " + name + " nicht gesendet: erst „Steuern einrichten“ (Panoptes ab 0.1.21).", "ts": time.time()})
                return
            r = ps.handy_aktion(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"], "sitzheizung",
                                {"sitz": "fahrer" if w == "f" else "beifahrer", "stufe": int(n)})
            _MSG.update({"text": ps.antwort_satz(name, r), "ts": time.time()})
            return
        if action == "defrost_off":
            # Stopp (0.1.43.28: {aktion vorheizen_entfrosten, was aus}): Entfrosten aus, dann Klima aus - ohne Rueckfrage
            import panoptes_source as ps
            if not (_CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt()):
                _MSG.update({"text": "⛔ Ausschalten nicht gesendet: erst „Steuern einrichten“.", "ts": time.time()})
                return
            r = ps.handy_aktion(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"], "vorheizen_entfrosten", {"was": "aus"})
            _MSG.update({"text": ps.antwort_satz(labels[action], r), "ts": time.time()})
            return
        if action == "heat_defrost":
            # Vorheizen + Entfrosten (Panoptes 0.1.43.26, Aktion "vorheizen_entfrosten", Recht "klima"): Panoptes schickt genau
            # ein Vorheizen ueber die BYD-Cloud (eigenes Tor) und entfrostet erst danach. Nur ueber Panoptes, nie direkt zur Cloud.
            import panoptes_source as ps
            name = "❄️ Vorheizen + Entfrosten"
            if not (_CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt()):
                _MSG.update({"text": "⛔ " + name + " nicht gesendet: erst „Steuern einrichten“ (Panoptes ab 0.1.43.26).", "ts": time.time()})
                return
            tc = int(round(max(17.0, min(33.0, float(temp or HEAT_TEMP)))))
            kf = {"tempC": tc, "minuten": DEFROST_MINUTEN}
            if ps.klima_stufe_gemeldet(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"]):
                kf = {"stufe": tc - 16, "minuten": DEFROST_MINUTEN}
            r = ps.handy_aktion(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"], "vorheizen_entfrosten", kf)
            if r.get("ok") and r.get("gesendet") is not False:
                t = "✅ " + name + ": Vorheizen läuft (%d Min.)" % r.get("minuten", DEFROST_MINUTEN)
                if r.get("entfrosten") == "geplant":
                    t += ", die Frontscheibe wird in %d s entfrostet." % r.get("entfrosten_in_s", 25)
            else:
                t = ps.antwort_satz(name, r)
            _MSG.update({"text": t, "ts": time.time()})
            return
        if action in ("batt_on", "batt_off") and _CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt():
            # Akku heizen ueber Panoptes (ab 0.1.26, Aktion "akku_heizen", Recht "klima"): Panoptes prueft Recht, Gate und Ratenlimit.
            import panoptes_source as ps
            r = ps.handy_aktion(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"], "akku_heizen", {"an": action == "batt_on"})
            gruende = dict(ps.HANDY_GRUENDE, aktion="Dein Panoptes kann das noch nicht (ab 0.1.26).")
            _MSG.update({"text": ps.antwort_satz(labels[action], r, gruende), "ts": time.time()})
            return
        if action == "heat_stop":
            # Stoppen ist sicher (Panoptes 0.1.26, Aktion "heizen_stoppen"): Klima UND Akku-Heizen, ohne Rueckfrage. Nur ueber Panoptes.
            import panoptes_source as ps
            if not (_CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt()):
                _MSG.update({"text": "⛔ Heizen stoppen nicht gesendet: erst „Steuern einrichten“ (Panoptes ab 0.1.26).", "ts": time.time()})
                return
            r = ps.handy_aktion(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"], "heizen_stoppen", {})
            if r["ok"] and r.get("gesendet") is not False and r.get("bestaetigt"):
                t = "✅ Heizen gestoppt – Panoptes hat es bestätigt"
            elif r["ok"] and r.get("gesendet") is not False:
                t = "ℹ️ Stopp gesendet – das Auto hat es noch nicht zurückgemeldet. Bitte kurz prüfen."
            else:          # auch 0.1.43.26 "nichts gesendet, Timer": NICHT als Erfolg melden
                t = ps.antwort_satz("Heizen stoppen", r)
            _MSG.update({"text": t, "ts": time.time()})
            return
        if action in ("heat", "off", "lock") and _CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt():
            # Weg ueber Panoptes (/api/handy/v1): Panoptes prueft Recht, Gate, Echo, Ratenlimit. Kein Cloud-Gate hier.
            import panoptes_source as ps
            tc = int(round(max(17.0, min(33.0, float(temp or HEAT_TEMP)))))        # Panoptes: 17-33 C
            kf = {"tempC": tc, "minuten": 10}
            if action == "heat" and ps.klima_stufe_gemeldet(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"]):
                kf["stufe"] = tc - 16                 # Stufe 1-17 (0.1.26), nur wenn Panoptes es selbst meldet
            akt = {"heat": ("klima_an", kf), "off": ("klima_aus", {}), "lock": ("zusperren", {})}[action]
            r = ps.handy_aktion(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"], akt[0], akt[1])
            _MSG.update({"text": ps.antwort_satz(labels[action], r), "ts": time.time()})
            return
        try:
            with _LOCK:
                # Sicherheitsregel (Vorfall 13.10.): Cloud-Befehle NUR bei sicher ausgeschaltetem Auto.
                ok, grund = befehl_erlaubt(_frischer_zustand(), time.time())
                if not ok:
                    _MSG.update({"text": "⛔ " + labels.get(action, "Befehl") + " nicht gesendet: " + grund +
                                 ". Fernbefehle gehen nur, wenn das Auto ausgeschaltet ist.", "ts": time.time()})
                    return
                if action in ("batt_on", "batt_off"):
                    asyncio.run(_battery(action == "batt_on"))
                elif action == "lock":
                    asyncio.run(_lock_car())
                elif action.startswith("seat_") or action.startswith("vent_"):
                    stufe = {"off": SEAT_AUS, "lo": SEAT_NIEDRIG, "hi": SEAT_HOCH}[action.split("_")[1]]
                    asyncio.run(_seat(stufe, vent=action.startswith("vent_")))
                elif action == "off":
                    asyncio.run(_climate(off=True))
                else:
                    # BYD-Cloud: pybyd ClimateStartParams nimmt 15-31 C (pybyd-Doku); hier 17-31, Standard 26 C
                    asyncio.run(_climate(temp=max(17.0, min(31.0, float(temp))) if (action == "heat" and temp) else
                                         (HEAT_TEMP if action == "heat" else COOL_TEMP)))
            _MSG.update({"text": "✅ " + labels.get(action, "Befehl") +
                         " angekommen — das Auto braucht ein paar Sekunden", "ts": time.time()})
        except Exception as e:
            msg = str(e)
            if "not confirmed" in msg or "asleep" in msg:
                # NICHT "das Auto schläft" behaupten — das ist pyBYDs generischer Timeout-Text,
                # keine Diagnose. In der Praxis kam es von zu schnellen Wiederholungen.
                msg = ("BYD hat den Befehl nicht bestätigt. Kurz warten und nochmal — "
                       "wenn es öfter passiert, bitte melden (das ist nicht normal).")
            elif _busy(e):
                msg = "BYD ist beschäftigt — läuft deine BYD-App mit DEMSELBEN Account? Dafür der Zweit-Account."
            _MSG.update({"text": "⚠️ " + msg[:150], "ts": time.time()})
        finally:
            _HOLD_UNTIL = 0

    threading.Thread(target=job, daemon=True).start()


# ---------------------------------------------------------------- Sprachschicht und Seitenrahmen: cockpit_texte.py
from cockpit_texte import (_I18N, I18N_HEAD, I18N_BODY, ICON_KOPF, ICONS, _i18n,  # noqa: E402,F401
                           RAHMEN_CSS, RAHMEN_JS, LOOK_CSS)

# ---------------------------------------------------------------- HTML-Seiten (Impressum, Panoptes, Assistent, Cockpit, Energie): cockpit_seiten.py
from cockpit_seiten import ABOUT, PANOPTES_SEITE, WIZARD, COCKPIT, ENERGY_PANEL  # noqa: E402,F401


def _bar(kpa):
    return gd.zahl(float(kpa) / 100.0, 1)


def _reifen_urteil(st):
    """Bewertet den Reifendruck gegen den vom Nutzer eingetragenen Sollwert.
    Kein Sollwert -> kein Urteil (lieber nichts sagen als Falsches).
    Ich kann den Sollwert NICHT erraten: er haengt an Reifengroesse und Beladung
    und steht im Tuerrahmen des Autos."""
    soll = _CFG.get("tyre_target")
    if not soll:
        return None
    try:
        soll = float(soll)
    except Exception:
        return None
    werte = [st.get(k) for k in ("tyre_fl", "tyre_fr", "tyre_rl", "tyre_rr")]
    werte = [float(w) for w in werte if isinstance(w, (int, float)) and w > 50]
    if not werte:
        return None
    tief = min(werte)
    abw = (tief - soll) / soll * 100.0
    if abw < -20:
        return {"stufe": "rot", "text": "Deutlich zu wenig Druck (%s bar statt %s) — bitte bald prüfen." % (_bar(tief), _bar(soll))}
    if abw < -10:
        return {"stufe": "gelb", "text": "Etwas wenig Druck (%s bar statt %s) — beim nächsten Tanken nachfüllen." % (_bar(tief), _bar(soll))}
    if abw > 15:
        return {"stufe": "gelb", "text": "Reichlich viel Druck (%s bar statt %s)." % (_bar(tief), _bar(soll))}
    return {"stufe": "gruen", "text": "Druck passt (%s–%s bar)." % (_bar(min(werte)), _bar(max(werte)))}


# ---------------------------------------------------------------- Update-Hinweis (optional)
VERSION_URL = "https://byd.serveone.at/ev-cockpit/version.json"


def _ver_tupel(v):
    """'1.10' > '1.9' — als Text verglichen waere '1.10' kleiner. Darum in Zahlen zerlegen."""
    try:
        return tuple(int(x) for x in str(v).strip().split("."))
    except Exception:
        return (0,)


def _update_link(url):
    """F-4: Update-Link nur auf die eigene Seite (https, byd.serveone.at) - nie javascript: o. ae."""
    u = str(url or "")
    try:
        t = urllib.parse.urlsplit(u)
    except ValueError:
        t = None
    if t and t.scheme == "https" and t.hostname == "byd.serveone.at":
        return u
    return "https://byd.serveone.at/ev-cockpit/"


def _js(o, **kw):
    """F-4: JSON sicher in <script> einsetzen ('</script>' und '<!--' koennen den Block nicht beenden)."""
    return json.dumps(o, **kw).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def _update_loop():
    """Fragt EINE statische Datei ab und vergleicht LOKAL. Tut nichts ohne Haekchen.
    Der Server erfaehrt dabei nicht, welche Version hier laeuft."""
    import urllib.request
    while True:
        try:
            if _CFG.get("update_check"):
                req = urllib.request.Request(VERSION_URL, headers={"User-Agent": "EV-Cockpit"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    d = json.loads(r.read().decode())
                neu = d.get("version")
                if neu and _ver_tupel(neu) > _ver_tupel(VERSION):
                    _STATE["update"] = {"version": neu,
                                        "was_neu": (d.get("was_neu") or "")[:220],
                                        "url": _update_link(d.get("url"))}
                else:
                    _STATE.pop("update", None)      # schon aktuell -> Hinweis wieder weg
        except Exception:
            pass                                    # kein Netz? egal, das Cockpit laeuft weiter
        time.sleep(86400)                           # hoechstens einmal am Tag


# ---------------------------------------------------------------- PV aus Home Assistant (optional)
def _ha_get(url, token, pfad, timeout=10):
    """Liest aus HAs REST-API. NUR lesend."""
    import urllib.request
    u = url.rstrip("/") + pfad
    req = urllib.request.Request(u, headers={"Authorization": "Bearer " + token,
                                             "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


_HA_ZUGANG = None
_HA_ANMELDUNG = {}          # state -> (ha_url, client_id, zeit); nur im Arbeitsspeicher, 10 min gueltig


def _ha_token(url, token=""):
    """Von Hand eingetragener Token, sonst Zugang aus 'Mit Home Assistant anmelden' (gleiche Adresse)."""
    global _HA_ZUGANG
    if token:
        return token
    import ha_finden
    if _CFG.get("ha_refresh") and ha_finden.normal(url) == ha_finden.normal(_CFG.get("ha_oauth_url")):
        if _HA_ZUGANG is None:
            _HA_ZUGANG = ha_finden.Zugang()
        return _HA_ZUGANG.access(_CFG["ha_oauth_url"], _CFG["ha_refresh"], _CFG.get("ha_client_id") or "")
    if _CFG.get("pv_token") and ha_finden.normal(url) == ha_finden.normal(_CFG.get("pv_url")):
        return _CFG["pv_token"]
    raise ValueError("Bitte zuerst „Mit Home Assistant anmelden“ (oder unter „Erweitert“ einen Token eintragen)")


# ---------------------------------------------------------------- Wallbox ueber Home Assistant / Tuya (WALLBOX_VERTRAG v1.1)
def _verknuepfung_ziel():
    """(Start-Datei, Ordner, Icon) im ausgelieferten Windows-Paket, sonst None."""
    import sys
    ordner = Path(__file__).resolve().parent
    start = next((ordner / n for n in ("Start-mit-Panoptes.bat", "Start.bat") if (ordner / n).exists()), None)
    icon = STATIC_DIR / "ev-cockpit.ico"
    if sys.platform != "win32" or start is None or not icon.exists():
        return None
    return start, ordner, icon


def _verknuepfung_anlegen():
    """Legt die Verknuepfung an und liest sie zurueck. Pfade gehen nur ueber Umgebungsvariablen an PowerShell."""
    import subprocess
    z = _verknuepfung_ziel()
    if not z:
        return False, "Nur im Windows-Paket möglich"
    skript = ("$ws=New-Object -ComObject WScript.Shell;"
              "$p=[IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'EV-Cockpit.lnk');"
              "$l=$ws.CreateShortcut($p);$l.TargetPath=$env:EVC_ZIEL;$l.WorkingDirectory=$env:EVC_ORDNER;"
              "$l.IconLocation=$env:EVC_ICON+',0';$l.Description='EV-Cockpit';$l.Save();"
              "$r=$ws.CreateShortcut($p);Write-Output ($r.TargetPath+'|'+$r.IconLocation)")
    env = dict(os.environ, EVC_ZIEL=str(z[0]), EVC_ORDNER=str(z[1]), EVC_ICON=str(z[2]))
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", skript], env=env,
                           capture_output=True, text=True, timeout=30, creationflags=0x08000000)
    except Exception as e:
        return False, "PowerShell nicht verfügbar (%s)" % type(e).__name__
    aus = (r.stdout or "").strip()
    if r.returncode == 0 and aus.lower().startswith(str(z[0]).lower() + "|") and "ev-cockpit.ico" in aus.lower():
        return True, ""
    return False, "Verknüpfung konnte nicht angelegt werden"


def _wb_cfg():
    c = _CFG.get("wallbox")
    return c if isinstance(c, dict) else {"quelle": None}


def _wb_fingerabdruck(c):
    """Woran Freigaben haengen (§2): Quelle + HA-Adresse bzw. Tuya-Geraete (ID + IP). Wechsel loescht alle Freigaben."""
    import ha_finden
    q = c.get("quelle")
    if q == "ha":
        h = c.get("ha") or {}
        return "ha|" + ha_finden.normal(h.get("url") or "") + "|" + json.dumps(h.get("ladepunkte") or [], sort_keys=True)
    if q == "tuya":
        return "tuya|" + ";".join(sorted("%s=%s@%s" % (g.get("schluessel"), g.get("geraeteId"), g.get("ip"))
                                          for g in (c.get("tuya") or {}).get("geraete") or []))
    return ""


def _wb_tuya_keys():
    try:
        d = json.loads(_CFG.get("wallbox_tuya_keys") or "{}")
        return d if isinstance(d, dict) else {}
    except ValueError:
        return {}


def _mqtt_fehlertext(e, host="", port=1883):
    """Verstaendlich statt 'WinError 10061' (Fall Alfred 23.10.: Broker-Feld enthielt die HA-Adresse, dort laeuft kein MQTT)."""
    import errno
    import socket as _s
    ziel = "%s:%s" % (host or "?", port or 1883)
    n = getattr(e, "errno", None) or getattr(e, "winerror", None)
    t = str(e).lower()
    if not host:
        return "Die Adresse des MQTT-Servers fehlt. „Automatisch finden“ drücken oder eintragen."
    if isinstance(e, ConnectionRefusedError) or n in (10061, errno.ECONNREFUSED) or "refused" in t or "verweigert" in t:
        return ("Unter %s läuft kein MQTT-Server (Verbindung abgelehnt). Ist das die Adresse deines MQTT-Servers? "
                "Home Assistant selbst ist meist nicht der MQTT-Server." % ziel)
    if isinstance(e, (_s.timeout, TimeoutError)) or n in (10060, errno.ETIMEDOUT) or "timed out" in t:
        return "%s antwortet nicht. Stimmt die Adresse, und ist der Rechner im selben Netz bzw. im VPN?" % ziel
    if isinstance(e, _s.gaierror) or n in (11001, 11004):
        return "Den Namen „%s“ kennt das Netz nicht. Bitte die Adresse prüfen." % host
    if n in (10065, 10051, errno.EHOSTUNREACH, errno.ENETUNREACH):
        return "%s ist von diesem Rechner aus nicht erreichbar." % ziel
    if "not authorised" in t or "auth" in t or t.strip() == "5":
        return "Der MQTT-Server lehnt ab: Benutzer oder Passwort stimmen nicht."
    return "MQTT-Server %s: %s" % (ziel, str(e)[:90])


def _mqtt_vorschlag(pruefe=None):
    """MQTT-Server aus der schon verbundenen HA lesen (Integration 'mqtt': Titel = Broker-Adresse), nur Host/Port,
    nie Passwoerter; nur vorschlagen, wenn er Verbindungen annimmt. Kein fest eingebauter Server (Regel 1)."""
    import socket as _s
    import wallbox_quellen as wq
    url = _wb_ha_vorhanden()
    if not url:
        return {"quelle": None, "grund": "ha_nicht_angemeldet"}
    eintraege = wq._ha_http("GET", wq.basis_url(url) + "/api/config/config_entries/entry", _wb_ha_token(url)) or []
    ha_host = urllib.parse.urlsplit(url).hostname or ""
    pruefe = pruefe or (lambda h, p: _s.create_connection((h, p), 2).close())
    for x in eintraege:
        if not isinstance(x, dict) or x.get("domain") != "mqtt":
            continue
        t = str(x.get("title") or "").strip()
        host = ha_host if t.lower() in ("core-mosquitto", "mosquitto", "mosquitto broker", "localhost", "127.0.0.1", "homeassistant") else t
        if not re.fullmatch(r"[A-Za-z0-9.\-]{1,253}", host or ""):
            continue
        try:
            pruefe(host, 1883)
        except OSError:
            continue
        return {"quelle": "Home Assistant", "host": host, "port": 1883}
    return {"quelle": None, "grund": "nicht_gefunden"}


def _wb_ha_vorhanden():
    """Adresse einer schon bestehenden HA-Verbindung des Cockpits (Anmeldung, PV-Token, HA-Datenquelle), sonst ""."""
    if _CFG.get("ha_refresh") and _CFG.get("ha_oauth_url"):
        return _CFG["ha_oauth_url"]
    if _CFG.get("pv_token") and _CFG.get("pv_url"):
        return _CFG["pv_url"]
    if _CFG.get("ha_src_token") and _CFG.get("ha_src_url"):
        return _CFG["ha_src_url"]
    return ""


def _wb_auto():
    """Nur lesend: plausible Wallboxen in der schon verbundenen HA (fuer Einrichten-Knopf und Start-Hinweis)."""
    import wallbox_quellen as wq
    url = _wb_ha_vorhanden()
    if not url:
        return {"verbunden": False}
    try:
        r = wq.HaQuelle(url, _wb_ha_token(url), []).auto()
    except wq.WallboxFehler as e:
        return {"verbunden": True, "url": url, "fehler": e.code}
    return dict(r, verbunden=True, url=url)


def _wb_hinweis_pruefen(warte=30):
    """Einmal nach dem Start: ist eine Wallbox in HA zu sehen und noch nichts eingerichtet -> leiser Hinweis im Cockpit."""
    time.sleep(warte)
    try:
        if _wb_cfg().get("quelle") or _CFG.get("wallbox_hinweis_weg") or not _wb_ha_vorhanden():
            return
        g = _wb_auto().get("geraete") or []
        if g:
            _STATE["wallbox_hinweis"] = {"name": g[0]["name"], "anzahl": len(g)}
    except Exception:
        pass


# F-3: Diese Felder schickt der Assistent an /save - alles andere (Tokens aus Kopplungen, Freigaben,
# erlaubte_hosts, interne Merker) laesst sich ueber /save nicht setzen.
SAVE_FELDER = frozenset((
    "username", "password", "control_pin", "country_code", "time_zone", "language",
    "vin", "battery_kwh", "battery_kwh_hand", "model", "variante", "photo_data", "tyre_target", "features",
    "lan", "update_check", "count_optin", "show_price", "poll_min", "show_chargers",
    "charger_url", "charger_token", "planer", "planer_link", "disclaimer_ok", "planer_fahrzeug",
    "planer_fahrten", "kartenquelle", "karte", "modell3d", "byd_bild",
    "panoptes", "panoptes_url", "panoptes_code", "pv", "pv_url", "pv_token", "pv_entity",
    "ha", "ha_host", "ha_port", "ha_user", "ha_pass", "datenquelle",
    "ha_src_url", "ha_src_token", "ha_src_map", "sentry", "car_adb",
))


def _save_felder(c):
    """Nur bekannte Felder aus /save uebernehmen; Foto nur als echtes JPEG wie bei /photo/upload."""
    if not isinstance(c, dict):
        raise ValueError("Ungültige Einstellungen")
    c = {k: v for k, v in c.items() if k in SAVE_FELDER}
    if "model" in c or "variante" in c:                 # 1.26: Kennung speichern, Name nur zur Anzeige
        vid = gd.aus_name(c.get("variante") or c.get("model"))
        v = gd.variante(vid)
        c.pop("variante", None)
        if v:
            c["variante"], c["model"] = vid, v["name"]
        else:
            c.pop("model", None)
    if c.get("features") is not None and not isinstance(c["features"], dict):
        c.pop("features")
    if c.get("ha_src_map") is not None and not isinstance(c["ha_src_map"], dict):
        c.pop("ha_src_map")
    pd = c.get("photo_data") or ""
    if pd:
        import base64
        try:
            if not str(pd).startswith("data:image/jpeg;base64,"):
                raise ValueError
            inhalt = base64.b64decode(str(pd).split(",", 1)[1], validate=True)
            if not 100 <= len(inhalt) <= 1_500_000 or not inhalt.startswith(b"\xff\xd8\xff"):
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError("Das Foto ist ungültig oder zu groß") from None
    return c


def _mit_schema(url):
    """U-11: Adresse ohne http:// selbst ergaenzen; ohne Port bei http den Panoptes-Port 8180."""
    u = str(url or "").strip().rstrip("/")
    if not u or u.startswith(("http://", "https://")):
        ziel = u
    elif "://" in u:
        return u                                   # anderes Schema: unveraendert, wird danach abgelehnt
    else:
        ziel = "http://" + u
    if ziel.startswith("http://") and "/" not in ziel[7:] and ":" not in ziel[7:] and ziel[7:]:
        ziel += ":8180"
    return ziel


def _gleiche_adresse(a, b):
    a, b = str(a or "").strip().rstrip("/").lower(), str(b or "").strip().rstrip("/").lower()
    return bool(a) and a == b


def _gespeicherter_ha_src_token(url):
    """F-2: Gespeicherten HA-Token nur an die Adresse schicken, fuer die er eingetragen wurde."""
    import ha_finden
    if _CFG.get("ha_src_token") and url and ha_finden.normal(url) == ha_finden.normal(_CFG.get("ha_src_url") or ""):
        return _CFG["ha_src_token"]
    return ""


def _wb_ha_token(url):
    import ha_finden
    c = _wb_cfg()
    if _CFG.get("wallbox_ha_token") and ha_finden.normal(url) == ha_finden.normal((c.get("ha") or {}).get("url") or ""):
        return _CFG["wallbox_ha_token"]
    if _CFG.get("ha_src_token") and ha_finden.normal(url) == ha_finden.normal(_CFG.get("ha_src_url") or ""):
        return _CFG["ha_src_token"]               # HA ist schon die Datenquelle des Autos: dieselbe Verbindung
    try:
        return _ha_token(url)                     # „Mit Home Assistant anmelden“ aus den Einstellungen (gleiche Adresse)
    except Exception:
        import wallbox_quellen as wq
        raise wq.WallboxFehler("anmeldung", 502)


def _wb_quelle():
    import wallbox_quellen as wq
    c = _wb_cfg()
    if c.get("quelle") == "ha":
        h = c.get("ha") or {}
        return wq.HaQuelle(h.get("url"), _wb_ha_token(h.get("url")), h.get("ladepunkte"))
    if c.get("quelle") == "tuya":
        import tuya_lan
        from network_safety import private_ziel
        keys, geraete = _wb_tuya_keys(), []
        for g in (c.get("tuya") or {}).get("geraete") or []:
            try:
                ip = private_ziel(g.get("ip"), "Tuya")[1]
            except ValueError:
                raise wq.WallboxFehler("adresse_gesperrt")
            try:
                lan = tuya_lan.TuyaLan(ip, g.get("geraeteId"), (keys.get(g.get("schluessel")) or "").encode("latin-1"), g.get("version"))
            except tuya_lan.TuyaFehler as e:
                raise wq.WallboxFehler(e.code)
            geraete.append((g, lan))
        return wq.TuyaQuelle(geraete)
    raise wq.WallboxFehler("nicht_eingerichtet")


def _wb_status():
    q = _wb_quelle()
    frei = set(_CFG.get("wallbox_frei") or [])
    lps = q.ladepunkte()
    for lp in lps:
        lp["steuernFrei"] = lp["id"] in frei
    return lps


def _wb_einstellungen_speichern(b):
    """Pruefen und speichern. Geheimnisse: fehlt = behalten (nur gleiche Adresse/Geraete-ID), "" = loeschen, Text = neu."""
    import ha_finden
    import tuya_lan
    import wallbox_quellen as wq
    from network_safety import private_ziel
    alt = _wb_cfg()
    q = b.get("quelle") or None
    if q not in (None, "ha", "tuya"):
        raise wq.WallboxFehler("einstellung_ungueltig")
    neu = {"quelle": q, "ha": dict(alt.get("ha") or {}), "tuya": dict(alt.get("tuya") or {})}
    ha_token = _CFG.get("wallbox_ha_token") or ""
    keys = _wb_tuya_keys()
    if isinstance(b.get("ha"), dict):
        h = b["ha"]
        url = str(h.get("url") or "").strip()[:200]
        if url:
            wq.basis_url(url)                                        # nur private Adressen (§2)
        zu = [wq.pruefe_ha_zuordnung(z) for z in (h.get("ladepunkte") or [])[:4]]
        if len({z["schluessel"] for z in zu}) != len(zu):
            raise wq.WallboxFehler("einstellung_ungueltig")
        if "token" in h:
            ha_token = str(h.get("token") or "").strip()[:400]
        elif ha_finden.normal(url) != ha_finden.normal((alt.get("ha") or {}).get("url") or ""):
            ha_token = ""                                            # andere Adresse: altes Token verwerfen
        neu["ha"] = {"url": url, "ladepunkte": zu}
    if isinstance(b.get("tuya"), dict):
        alte_ids = {g.get("schluessel"): g.get("geraeteId") for g in (alt.get("tuya") or {}).get("geraete") or []}
        geraete, nkeys = [], {}
        for g in (b["tuya"].get("geraete") or [])[:4]:
            s = str(g.get("schluessel") or "")
            gid = str(g.get("geraeteId") or "").strip()
            ip = str(g.get("ip") or "").strip()
            v = str(g.get("version") or "3.3")
            if not wq.SCHLUESSEL.match(s) or not re.fullmatch(r"[A-Za-z0-9]{6,64}", gid) or v not in tuya_lan.VERSIONEN:
                raise wq.WallboxFehler("einstellung_ungueltig")
            try:
                private_ziel(ip, "Tuya")
            except ValueError:
                raise wq.WallboxFehler("adresse_gesperrt")
            modell = str(g.get("modell") or "")
            if modell and not wq.modell_zuordnung(wq.tabelle_laden(), modell):
                raise wq.WallboxFehler("einstellung_ungueltig")
            geraete.append({"schluessel": s, "titel": str(g.get("titel") or "").strip()[:40], "geraeteId": gid, "ip": ip,
                            "version": v, "modell": modell or None, "zuordnung": wq.pruefe_tuya_zuordnung(g.get("zuordnung"))})
            if "localKey" in g:
                k = str(g.get("localKey") or "")
                if k and (len(k) != 16 or not all(32 < ord(ch) < 127 for ch in k)):
                    raise wq.WallboxFehler("tuya_schluessel_format")
                if k:
                    nkeys[s] = k
            elif keys.get(s) and alte_ids.get(s) == gid:
                nkeys[s] = keys[s]                                   # gleiches Geraet: Schluessel behalten
        if len({g["schluessel"] for g in geraete}) != len(geraete):
            raise wq.WallboxFehler("einstellung_ungueltig")
        neu["tuya"] = {"geraete": geraete}
        keys = nkeys
    if _wb_fingerabdruck(neu) != _wb_fingerabdruck(alt):
        _CFG["wallbox_frei"] = []                                     # Quelle/Adresse/Geraet gewechselt: Freigaben weg
    _CFG["wallbox"] = neu
    _CFG["wallbox_ha_token"] = ha_token
    _CFG["wallbox_tuya_keys"] = json.dumps(keys) if keys else ""
    save_cfg(_CFG)


def _wb_einstellungen_lesen():
    import wallbox_quellen as wq
    c, keys = _wb_cfg(), _wb_tuya_keys()
    h = c.get("ha") or {}
    return {"quelle": c.get("quelle"),
            "ha": {"url": h.get("url") or "", "tokenGesetzt": bool(_CFG.get("wallbox_ha_token")), "ladepunkte": h.get("ladepunkte") or []},
            "tuya": {"geraete": [dict(g, localKeyGesetzt=bool(keys.get(g.get("schluessel")))) for g in (c.get("tuya") or {}).get("geraete") or []]},
            "freigaben": list(_CFG.get("wallbox_frei") or []),
            "ha_vorschlag_url": _CFG.get("ha_oauth_url") or _CFG.get("pv_url") or "", "ha_angemeldet": bool(_CFG.get("ha_refresh")),
            "ha_verbindung": _wb_ha_vorhanden(),
            "modelle": [{"id": m.get("id"), "name": m.get("name")} for m in wq.tabelle_laden().get("modelle") or []]}


# 1.29: Wallbox-Einrichtung vom Auto uebernehmen (Panoptes ab 0.1.43.41, wallbox_vom_auto.py). Nie still, Schluessel nie im
# Browser oder Log. Nur ueber die Cockpit-Kopplung (Art cockpit) - die Handy-Kopplung darf die Einrichtung nicht lesen.
_WB_VOM_AUTO = {"d": None, "bis": 0.0}          # Angebot OHNE Schluessel, 10 min im Speicher


def _wb_modelle_cache():
    return CFG_DIR / "wallbox-tuya-modelle.json"


def _wb_nur_handy():
    """Nur die Handy-Kopplung (Art handy, z. B. erstes Koppeln ueber die Bruecke): Panoptes gibt die Wallbox-Einrichtung
    nur an die Cockpit-Kopplung (Art cockpit) heraus."""
    h = _CFG.get("panoptes_handy_jwt")
    return bool(_CFG.get("panoptes") and h) and (_CFG.get("panoptes_jwt") == h or not (_CFG.get("panoptes_jwt") or _CFG.get("panoptes_code")))


def _handy_loesbar():
    """Darf "Steuern" hier entfernt werden? Nur, wenn danach noch gelesen werden kann: eigene Cockpit-Kopplung und direkter Weg."""
    import bruecke_client as bc
    return bool(_CFG.get("panoptes_handy_jwt") and _panoptes_gekoppelt() and not _wb_nur_handy()
                and _CFG.get("panoptes_url") != bc.NUR_BRUECKE)


def _handy_loesen():
    """Kopplung zum Steuern vergessen, samt dem Zugang ueber das Internet (der gehoert zu ihr). Lesen geht ueber die Cockpit-Kopplung weiter."""
    if not _handy_loesbar():
        return {"ok": False, "error": "Hier gibt es nichts zu entfernen."}
    for k in ("panoptes_handy_jwt",) + _BRUECKE_FELDER:
        _CFG.pop(k, None)
    save_cfg(_CFG)
    _PANOPTES.update(key=None, obj=None, aktiv=None, handy_kaputt="")
    _BR.update(versuch=0.0, grund="")
    _WB_VOM_AUTO.update(d=None, bis=0.0)
    _weg_einrichten()
    return {"ok": True}


_WB_NUR_HANDY = {"ok": True, "gekoppelt": True, "moeglich": False, "grund": "keine_cockpit_kopplung"}


def _wb_vom_auto_angebot(pv, frisch=False):
    import wallbox_vom_auto as wva
    if _wb_nur_handy():
        return dict(_WB_NUR_HANDY)
    if pv is None:
        return {"ok": True, "gekoppelt": False}
    if not frisch and _WB_VOM_AUTO["d"] is not None and time.time() < _WB_VOM_AUTO["bis"]:
        return _WB_VOM_AUTO["d"]
    try:
        r = wva.angebot(wva.einrichtung(pv), _wb_cfg(), _wb_tuya_keys(), _wb_fingerabdruck, _CFG.get("wallbox_vom_auto_weg") or "")
    except wva.Abholfehler as e:
        r = dict(_WB_NUR_HANDY) if e.code == "nur_cockpit" else {"ok": False, "gekoppelt": True, "grund": e.code}
    r["uebernommen"] = (_CFG.get("wallbox_vom_auto") or {}).get("zeit")
    _WB_VOM_AUTO.update(d=r, bis=time.time() + 600)
    return r


def _wb_vom_auto_post(pv, b):
    """-> (HTTP-Status, Antwort). aktion "uebernehmen" (ueberschreiben=True fuer eine andere vorhandene Einrichtung) | "spaeter"."""
    import wallbox_quellen as wq
    import wallbox_vom_auto as wva
    if _wb_nur_handy():
        return 200, dict(_WB_NUR_HANDY, ok=False)
    if pv is None:
        return 400, {"ok": False, "grund": "nicht_gekoppelt"}
    aktion = str(b.get("aktion") or "")
    if aktion not in ("uebernehmen", "spaeter"):
        return 400, {"ok": False, "grund": "einstellung_ungueltig"}
    _WB_VOM_AUTO.update(d=None, bis=0.0)
    try:
        d = wva.einrichtung(pv)                                   # frisch: nie ein zwischengespeicherter Schluessel
    except wva.Abholfehler as e:
        return 200, (dict(_WB_NUR_HANDY, ok=False) if e.code == "nur_cockpit" else {"ok": False, "grund": e.code})
    a = wva.angebot(d, _wb_cfg(), _wb_tuya_keys(), _wb_fingerabdruck, _CFG.get("wallbox_vom_auto_weg") or "")
    if not a.get("moeglich"):
        return 200, dict(a, ok=False)
    if aktion == "spaeter":
        _CFG["wallbox_vom_auto_weg"] = a["kennung"]
        save_cfg(_CFG)
        return 200, {"ok": True}
    if a.get("ueberschreibt") and b.get("ueberschreiben") is not True:
        return 409, {"ok": False, "grund": "ueberschreiben_bestaetigen", "alt_quelle": a.get("alt_quelle")}
    if a["quelle"] == "tuya":
        wq.CACHE = _wb_modelle_cache()
        wva.modelle_abgleichen(pv, cache=wq.CACHE)               # eine Liste: die im Auto; Fehler hier sind nicht fatal
    k = wva.koerper(d)
    del d
    try:
        _wb_einstellungen_speichern(k)                            # dieselbe Pruefung wie beim Eintippen; Geheimnis -> geheim.py
    except wq.WallboxFehler as e:
        return 200, {"ok": False, "grund": e.code}
    finally:
        k = None
    _CFG["wallbox_vom_auto"] = {"zeit": int(time.time()), "quelle": a["quelle"]}
    _CFG.pop("wallbox_vom_auto_weg", None)
    _CFG["wallbox_hinweis_weg"] = True
    save_cfg(_CFG)
    _STATE.pop("wallbox_hinweis", None)
    return 200, {"ok": True, "quelle": a["quelle"]}


def _ha_power_entities(url, token):
    """Fuer den Auswahl-Dialog: alle Sensoren, die nach Leistung aussehen.
    Filter wie HA selbst: device_class=power ODER Einheit W/kW."""
    out = []
    for e in _ha_get(url, token, "/api/states", 20):
        a = e.get("attributes") or {}
        if a.get("device_class") == "power" or a.get("unit_of_measurement") in ("W", "kW"):
            out.append({"id": e.get("entity_id"),
                        "name": a.get("friendly_name") or e.get("entity_id"),
                        "state": e.get("state"),
                        "unit": a.get("unit_of_measurement") or ""})
    out.sort(key=lambda x: x["name"].lower())
    return out


def _pv_loop():
    """Holt die PV-Leistung aus HA. Tut nichts ohne Haekchen."""
    while True:
        try:
            if _CFG.get("pv") and _CFG.get("pv_url") and (_CFG.get("pv_token") or _CFG.get("ha_refresh")) \
                    and _CFG.get("pv_entity"):
                d = _ha_get(_CFG["pv_url"], _ha_token(_CFG["pv_url"], _CFG.get("pv_token") or ""),
                            "/api/states/" + _CFG["pv_entity"])
                roh = d.get("state")
                a = d.get("attributes") or {}
                if roh not in ("unknown", "unavailable", None, ""):
                    w = float(roh)
                    if (a.get("unit_of_measurement") or "").lower() == "kw":
                        w *= 1000                      # immer in Watt rechnen
                    _STATE["pv_watt"] = round(w)
                    _STATE["pv_name"] = a.get("friendly_name") or _CFG["pv_entity"]
                    _STATE["pv_err"] = ""
                else:
                    _STATE["pv_err"] = "Sensor meldet '%s' — liefert dein HA gerade Werte?" % roh
        except Exception as e:
            m = str(e)
            if "401" in m or "403" in m:
                m = "Token abgelehnt — in HA neu erzeugen (Profil → Sicherheit)."
            elif "404" in m:
                m = "Sensor nicht gefunden — bitte in den Einstellungen neu auswählen."
            _STATE["pv_err"] = m[:110]
        time.sleep(60)


# ---------------------------------------------------------------- Home Assistant (optional)
# Nur aktiv, wenn im Assistenten angehakt. Sonst wird kein MQTT angefasst.
HA_SENSORS = {
    "odometer":        ("Kilometerstand", "km", "distance", "mdi:counter", "total_increasing"),
    "soc":             ("Ladezustand", "%", "battery", "mdi:battery", "measurement"),
    "real_range_km":   ("Echte Reichweite", "km", "distance", "mdi:map-marker-distance", "measurement"),
    "range_km":        ("Reichweite (BYD)", "km", "distance", "mdi:map-marker-distance", "measurement"),
    "consumption_avg": ("Verbrauch Schnitt", "kWh/100km", None, "mdi:lightning-bolt-outline", "measurement"),
    "charge_power":    ("Ladeleistung", "kW", "power", "mdi:ev-station", "measurement"),
    "temp_out":        ("Außentemperatur", "°C", "temperature", "mdi:thermometer", "measurement"),
    "tyre_fl":         ("Reifen VL", "kPa", "pressure", "mdi:car-tire-alert", "measurement"),
    "tyre_fr":         ("Reifen VR", "kPa", "pressure", "mdi:car-tire-alert", "measurement"),
    "tyre_rl":         ("Reifen HL", "kPa", "pressure", "mdi:car-tire-alert", "measurement"),
    "tyre_rr":         ("Reifen HR", "kPa", "pressure", "mdi:car-tire-alert", "measurement"),
    "gear":            ("Gang", None, None, "mdi:car-shift-pattern", None),
}
HA_BINARY = {
    "locked":       ("Zugesperrt", "lock", "mdi:lock"),
    "online":       ("Online", "connectivity", "mdi:car-connected"),
    "charging":     ("Lädt", "battery_charging", "mdi:battery-charging"),
    "plugged":      ("Angesteckt", "plug", "mdi:power-plug"),
    "doors_open":   ("Türen offen", "door", "mdi:car-door"),
    "windows_open": ("Fenster offen", "window", "mdi:window-open"),
    "klima_on":     ("Klima läuft", "running", "mdi:air-conditioner"),
    "battery_heat": ("Batterie heizt", "heat", "mdi:car-battery"),
}
_HA = {"cli": None, "ok": False, "err": ""}


def _ha_ids():
    """Eindeutig pro Fahrzeug — sonst kollidieren zwei Autos im selben HA."""
    v = (_CFG.get("vin") or "byd")[-6:].lower()
    return v, "evcockpit/%s" % v


def _ha_client(cid):
    import paho.mqtt.client as mqtt
    try:                                    # paho 2.x: VERSION2 (VERSION1 ist veraltet und meldet eine DeprecationWarning)
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid)
    except AttributeError:                  # paho 1.x kennt CallbackAPIVersion nicht
        return mqtt.Client(client_id=cid)


def _ha_discovery(cli):
    v, base = _ha_ids()
    dev = {"identifiers": ["evcockpit_%s" % v],
           "name": _CFG.get("model") or "BYD",
           "manufacturer": "BYD", "model": _CFG.get("model") or "",
           "sw_version": "EV-Cockpit %s" % VERSION}
    st, avail = base + "/state", base + "/availability"
    for k, (name, unit, dc, icon, sc) in HA_SENSORS.items():
        c = {"name": name, "unique_id": "evc_%s_%s" % (v, k), "state_topic": st,
             "value_template": "{{ value_json.%s }}" % k, "availability_topic": avail,
             "icon": icon, "device": dev}
        if unit: c["unit_of_measurement"] = unit
        if dc: c["device_class"] = dc
        if sc: c["state_class"] = sc
        cli.publish("homeassistant/sensor/evc_%s_%s/config" % (v, k), json.dumps(c), retain=True)
    for k, (name, dc, icon) in HA_BINARY.items():
        c = {"name": name, "unique_id": "evc_%s_%s" % (v, k), "state_topic": st,
             "value_template": "{{ value_json.%s }}" % k, "payload_on": "ON", "payload_off": "OFF",
             "availability_topic": avail, "device_class": dc, "icon": icon, "device": dev}
        cli.publish("homeassistant/binary_sensor/evc_%s_%s/config" % (v, k), json.dumps(c), retain=True)
    trk = {"name": "Standort", "unique_id": "evc_%s_loc" % v, "json_attributes_topic": st,
           "state_topic": base + "/tracker", "source_type": "gps",
           "availability_topic": avail, "device": dev}
    cli.publish("homeassistant/device_tracker/evc_%s_loc/config" % v, json.dumps(trk), retain=True)
    # Zwei Knoepfe statt Thermostat: das Auto hat KEINEN Innentemp-Fuehler, ein
    # HA-Thermostat braucht aber current_temperature. Waere also eine Luege.
    for key, name, icon in (("heat", "🔥 Heizen", "mdi:fire"),
                            ("cool", "❄️ Kühlen", "mdi:snowflake"),
                            ("off", "⏹️ Klima aus", "mdi:air-conditioner-off"),
                            ("batt_on", "🔋 Batterie vorheizen", "mdi:car-battery"),
                            ("batt_off", "🔋 Batterie-Heizung aus", "mdi:battery-off")):
        c = {"name": name, "unique_id": "evc_%s_%s" % (v, key), "command_topic": base + "/cmd/" + key,
             "icon": icon, "availability_topic": avail, "device": dev}
        cli.publish("homeassistant/button/evc_%s_%s/config" % (v, key), json.dumps(c), retain=True)


def _ha_on_connect(cli, u, f, rc, props=None):
    """paho 2 (VERSION2): rc ist ein ReasonCode, props kommt mit; paho 1: rc ist eine Zahl."""
    v, base = _ha_ids()
    fehler = bool(rc.is_failure) if hasattr(rc, "is_failure") else rc != 0
    _HA["ok"] = not fehler
    if fehler:
        _HA["err"] = "Der MQTT-Server weist ab (Code %s) – Benutzer oder Passwort prüfen." % getattr(rc, "value", rc)
        return
    _HA["err"] = ""
    _ha_discovery(cli)
    cli.publish(base + "/availability", "online", retain=True)
    for k in ("heat", "cool", "off", "batt_on", "batt_off"):
        cli.subscribe(base + "/cmd/" + k)


def _ha_on_msg(cli, u, m):
    a = m.topic.rsplit("/", 1)[-1]
    if a in ("heat", "cool", "off", "batt_on", "batt_off"):
        _run_cmd(a)                       # derselbe Weg wie die Knoepfe im Cockpit


def _ha_loop():
    """Haelt die Verbindung zum HA-Broker. Tut nichts ohne Haekchen."""
    while True:
        try:
            if not (_CFG.get("ha") and str(_CFG.get("ha_host") or "").strip()):
                if _CFG.get("ha"):
                    _HA["ok"], _HA["err"] = False, _mqtt_fehlertext(OSError("leer"), "")
                time.sleep(10); continue
            if _HA["cli"] is None:
                v, base = _ha_ids()
                c = _ha_client("evcockpit_" + v)
                c.on_connect = _ha_on_connect
                c.on_message = _ha_on_msg
                if _CFG.get("ha_user"):
                    c.username_pw_set(_CFG["ha_user"], _CFG.get("ha_pass") or "")
                c.will_set(base + "/availability", "offline", retain=True)
                c.connect(_CFG["ha_host"], int(_CFG.get("ha_port") or 1883), 60)
                c.loop_start()
                _HA["cli"] = c
        except Exception as e:
            _HA["ok"] = False
            _HA["err"] = _mqtt_fehlertext(e, _CFG.get("ha_host"), _CFG.get("ha_port"))[:200]
            _HA["cli"] = None
            time.sleep(30)
        time.sleep(10)


def _ha_publish(st):
    """Wird nach jedem erfolgreichen Abruf aufgerufen."""
    try:
        if not (_CFG.get("ha") and _HA["cli"] and _HA["ok"]):
            return
        v, base = _ha_ids()
        _HA["cli"].publish(base + "/state", json.dumps(st), retain=True)
        _HA["cli"].publish(base + "/availability", "online", retain=True)
        if st.get("latitude"):
            _HA["cli"].publish(base + "/tracker", "not_home", retain=True)
    except Exception:
        pass


def _ha_test(cfg):
    """Test-Knopf im Assistenten: einmal verbinden, sofort wieder trennen."""
    c = _ha_client("evcockpit_test")
    if cfg.get("ha_user"):
        c.username_pw_set(cfg["ha_user"], cfg.get("ha_pass") or "")
    c.connect(cfg["ha_host"], int(cfg.get("ha_port") or 1883), 10)
    c.disconnect()
    return True


# ---------------------------------------------------------------- Webserver

# ENERGY_PANEL (HTML-Baustein der Energie-Ansicht) steht in cockpit_seiten.py.


_ZUGANG = {"schluessel": None, "bremse": None}


def _zugang_schluessel():
    """Zugangsschluessel (F-1): einmal angelegt in CFG_DIR/zugang.key, bleibt ueber Neustarts."""
    import zugang
    if not _ZUGANG["schluessel"]:
        _ZUGANG["schluessel"] = zugang.schluessel_laden(CFG_DIR)
    return _ZUGANG["schluessel"]


def _zugang_sichern():
    """Nach dem Abmelden fehlt zugang.key, der offene Browser gilt aber weiter: beim neuen Einrichten denselben Schluessel ablegen."""
    import zugang
    try:
        zugang.schluessel_ablegen(CFG_DIR, _zugang_schluessel())
    except OSError:
        pass


def _zusatz_hosts():
    """Weitere Namen, unter denen das Cockpit erreichbar sein darf (z. B. Tailscale-Name, NAS-Name):
    Umgebung EVCOCKPIT_HOSTS oder Einstellung erlaubte_hosts (nur von Hand in config.json, nicht ueber /save)."""
    z = [x for x in str(os.environ.get("EVCOCKPIT_HOSTS") or "").split(",") if x.strip()]
    v = _CFG.get("erlaubte_hosts") or []
    if isinstance(v, str):
        v = v.split(",")
    return z + [str(x) for x in v if str(x).strip()]


def _lan_link():
    import zugang
    return zugang.link("http://%s:%d" % (lan_ip(), WEBPORT), _zugang_schluessel())


class H(BaseHTTPRequestHandler):
    # F-6: haengende Verbindungen nicht ewig offen halten
    timeout = 60

    def log_message(self, *a):
        pass

    def end_headers(self):
        # F-4: Schutz-Kopfzeilen fuer jede Antwort; einbetten nur in eigene Seiten
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Content-Security-Policy", "frame-ancestors 'self'; base-uri 'self'; form-action 'self'; object-src 'none'")
        self.send_header("Referrer-Policy", "same-origin")
        ck = getattr(self, "_set_cookie", None)
        if ck:
            self.send_header("Set-Cookie", ck)
            self._set_cookie = None
        super().end_headers()

    def _weiter(self, ziel, code=303):
        self.send_response(code)
        self.send_header("Location", ziel)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _port(self):
        srv = getattr(self, "server", None)
        return srv.server_address[1] if srv is not None else WEBPORT

    def _seitenaufruf(self):
        dest = (self.headers.get("Sec-Fetch-Dest") or "").lower()
        if dest:
            return dest in ("document", "iframe")
        return "text/html" in (self.headers.get("Accept") or "")

    def _body_verwerfen(self):
        """Body einer abgelehnten Anfrage lesen und verwerfen (bis 2 MB wie do_POST). Sonst liegen ungelesene Bytes im
        Socket, und Windows beendet die Verbindung beim Schliessen mit RST statt FIN - der Client sieht dann statt der
        401/403/421 "Verbindung abgebrochen" (wackliger Test test_alle_wege_ohne_schluessel_abgelehnt)."""
        try:
            rest = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            rest = -1
        if not 0 <= rest <= 2 * 1024 * 1024:
            self.close_connection = True
            return
        while rest > 0:
            b = self.rfile.read(min(65536, rest))
            if not b:
                break
            rest -= len(b)

    def _abgelehnt(self, code, text):
        self._body_verwerfen()
        self._send(json.dumps({"ok": False, "error": text, "anmelden": "/zugang"}), "application/json", code)
        return False

    def _tor(self, methode):
        """F-1: Host-Kopf, Herkunft und Zugangsschluessel pruefen. True = Anfrage darf weiter."""
        import zugang
        u = urllib.parse.urlparse(self.path)
        p = u.path
        if not zugang.host_erlaubt(self.headers.get("Host"), _zusatz_hosts()):
            return self._abgelehnt(421, "Unbekannter Host. Das Cockpit antwortet nur unter 127.0.0.1, localhost, "
                                         "IP-Adressen und dem Namen dieses Rechners. Weitere Namen: EVCOCKPIT_HOSTS=name1,name2")
        if p in zugang.OFFEN or p.startswith(zugang.OFFEN_PRAEFIX):
            return True
        key = _zugang_schluessel()
        port = self._port()
        herkunft = zugang.herkunft_ok(self.headers)
        if methode == "POST":
            if not herkunft:
                return self._abgelehnt(403, "Cross-origin request blocked")
            if p == "/zugang" or zugang.angemeldet(self.headers, key, port):
                return True                           # /zugang: Anmeldeformular, gebremst in _zugang_post
            return self._abgelehnt(401, "Nicht angemeldet")
        if p in zugang.RUECKWEGE:
            return True
        q = urllib.parse.parse_qs(u.query)
        if (q.get(zugang.PARAM) or [""])[0]:
            if zugang.gleich(q[zugang.PARAM][0], key):
                self._set_cookie = zugang.set_cookie(key, port)
                self._weiter(zugang.ohne_param(self.path))
                return False
            self._send(zugang.anmelde_seite("Der Schlüssel im Link stimmt nicht."), code=401)
            return False
        if p == "/zugang":
            self._send(zugang.anmelde_seite())
            return False
        if zugang.angemeldet(self.headers, key, port):
            if herkunft:
                return True
            if self._seitenaufruf():
                # Von einer fremden Seite verlinkt: nichts ausfuehren, nur ein Link zum Cockpit
                self._send('<!doctype html><meta charset=utf-8><body style="font:18px system-ui;padding:30px">'
                           '<a href="/">Zum EV-Cockpit</a></body>')
                return False
            return self._abgelehnt(403, "Cross-origin request blocked")
        if zugang.selbst_geoeffnet(self.headers, self.client_address[0] if self.client_address else ""):
            self._set_cookie = zugang.set_cookie(key, port)
            self._weiter(self.path)
            return False
        if self._seitenaufruf():
            self._send(zugang.anmelde_seite(), code=401)
            return False
        return self._abgelehnt(401, "Nicht angemeldet")

    def _zugang_post(self, raw):
        import zugang
        if _ZUGANG["bremse"] is None:
            _ZUGANG["bremse"] = zugang.Bremse()
        bremse = _ZUGANG["bremse"]
        ip = self.client_address[0] if self.client_address else ""
        if bremse.gesperrt(ip):
            return self._send(zugang.anmelde_seite("Zu viele Versuche – bitte 5 Minuten warten."), code=429)
        wert = (urllib.parse.parse_qs(raw).get(zugang.PARAM) or [""])[0].strip()
        if not wert:
            try:
                wert = str((json.loads(raw or "{}") or {}).get(zugang.PARAM) or "").strip()
            except (ValueError, AttributeError):
                wert = ""
        key = _zugang_schluessel()
        if not zugang.gleich(wert, key):
            bremse.fehler(ip)
            return self._send(zugang.anmelde_seite("Der Schlüssel stimmt nicht."), code=401)
        self._set_cookie = zugang.set_cookie(key, self._port())
        self._weiter("/")

    def _send(self, body, ctype="text/html; charset=utf-8", code=200):
        b = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def _waechter(self, p):
        """Waechter-Aufnahmen aus Panoptes (1.11): nur auf Anfrage des Browsers, Clip mit Range durchgereicht."""
        import waechter
        pv = _panoptes_obj() if _panoptes_gekoppelt() else None
        if p == "/waechter/liste":
            if pv is None:
                return self._send(json.dumps({"ok": False, "error": "Nicht mit Panoptes gekoppelt"}), "application/json")
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            g = lambda k: (q.get(k) or [""])[0]
            try:
                d = waechter.liste(pv, int(g("seite") or 1), g("datum"), g("art"))
                if d.get("ok") and g("tage"):
                    d["tage"] = waechter.tage(pv)
            except Exception as e:
                d = {"ok": False, "error": "Panoptes antwortet nicht (%s)" % type(e).__name__}
            return self._send(json.dumps(d), "application/json")
        art, rid = ("video" if p.startswith("/waechter/clip/") else "thumb"), p.rsplit("/", 1)[1]
        if pv is None or not waechter.ID.fullmatch(rid):
            return self._send(b"", "text/plain", 404)
        import panoptes_source as _ps
        if _ps.WEG is not None and _ps.WEG.aktiv == "bruecke":
            # Bilder und Videos gehen erst mit Panoptes 0.1.25 ueber die Bruecke (BRUECKE_MEDIEN); bis dahin nur direkt (Heimnetz/Tailscale)
            return self._send(b"", "text/plain", 404)
        if art == "thumb":
            b = _VORSCHAU.get(rid)
            if b is None:
                try:
                    r = waechter.oeffnen(pv, art, rid)
                    b = r.read(2 * 1024 * 1024)
                    r.close()
                except urllib.error.HTTPError as e:
                    return self._send(b"", "text/plain", e.code if e.code in (403, 404) else 503)
                except Exception:
                    return self._send(b"", "text/plain", 502)
                if len(_VORSCHAU) >= 40:
                    _VORSCHAU.pop(next(iter(_VORSCHAU)))
                _VORSCHAU[rid] = b
            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "private, max-age=600")
            self.end_headers()
            return self.wfile.write(b)
        try:
            r = waechter.oeffnen(pv, art, rid, self.headers.get("Range") or "")
        except urllib.error.HTTPError as e:
            return self._send(b"", "text/plain", e.code if e.code in (403, 404, 416) else 502)
        except Exception:
            return self._send(b"", "text/plain", 502)
        try:
            self.send_response(r.status)
            self.send_header("Content-Type", "video/mp4" if art == "video" else "image/jpeg")
            for k in ("Content-Length", "Content-Range", "Accept-Ranges"):
                if r.headers.get(k):
                    self.send_header(k, r.headers[k])
            self.send_header("Cache-Control", "private, max-age=600" if art == "thumb" else "no-store")
            self.end_headers()
            while True:
                b = r.read(65536)
                if not b:
                    break
                self.wfile.write(b)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass                                         # Browser hat abgebrochen (Sprung im Clip) - normal
        finally:
            r.close()

    def _wizard(self):
        opts = "".join('<option value="%s">%s</option>' % (c, c) for c in COUNTRIES)
        tzs = "".join('<option value="%s">%s</option>' % (t, t) for t in TIMEZONES)
        import html as _h
        mods = "".join('<option value="%s">%s</option>' % (_h.escape(v["id"]), _h.escape(
            v["name"] + ((" · " + gd.einheit(v["kwh"], 1, "kWh")) if v["kwh"] and v["id"] != gd.UNBEKANNT else "")))
            for v in gd.varianten())
        # Bestehende Einstellungen vorausfuellen, damit man spaeter z.B. nur ein Foto
        # nachreichen kann, ohne alles neu zu tippen. Passwort wird NICHT ausgeliefert.
        vor = {k: _CFG.get(k) for k in ("username", "country_code", "time_zone", "vin", "model",
                                        "battery_kwh", "battery_quelle", "battery_schaetzung", "battery_nenn", "tyre_target", "lan", "count_optin", "show_price",
                                        "poll_min", "sentry", "car_adb", "show_chargers", "charger_url", "update_check", "features",
                                        "planer", "planer_fahrzeug", "planer_fahrten", "karte", "modell3d", "byd_bild", "kartenquelle",
                                        "panoptes", "panoptes_url",
                                        "ha", "ha_host", "ha_port", "ha_user",
                                        "pv", "pv_url", "pv_entity",
                                        "datenquelle", "ha_src_url", "ha_src_map")}
        vor["model"] = _variante_id() or None             # Auswahl zeigt Kennungen; alte Namen ueber die Aliase
        vor["pan_gekoppelt"] = bool(_panoptes_gekoppelt())
        vor["handy_loesbar"] = _handy_loesbar()
        vor["has_pw"] = bool(_CFG.get("password"))
        vor["has_ha_src_token"] = bool(_CFG.get("ha_src_token"))
        vor["ha_angemeldet"] = bool(_CFG.get("ha_refresh"))
        vor["verknuepfung_moeglich"] = bool(_verknuepfung_ziel())
        vor["ha_oauth_url"] = _CFG.get("ha_oauth_url") or ""
        vor["has_charger_token"] = bool(_CFG.get("charger_token"))
        vor["has_planer_token"] = bool(_CFG.get("planer_token"))
        vor["planer_geraet"] = str(_CFG.get("planer_token") or "").startswith("g:")
        vor["has_panoptes_jwt"] = bool(_CFG.get("panoptes_jwt"))
        vor["disclaimer_ok"] = _CFG.get("disclaimer_version") == DISCLAIMER_VERSION
        vor["has_panoptes_code"] = bool(_CFG.get("panoptes_code"))
        vor["has_photo"] = PHOTO_FILE.exists()
        vor["vin_known"] = _CFG.get("vin") or ""
        html = (WIZARD.replace("__COUNTRIES__", opts).replace("__TZ__", tzs)
                .replace("__MODELS__", mods).replace("__KWHMAP__", _js({v["id"]: v["kwh"] for v in gd.varianten()}))
                .replace("__VOR__", _js(vor, ensure_ascii=False)))
        self._send(_i18n(html))

    def do_GET(self):
        if not self._tor("GET"):
            return
        p = urllib.parse.urlparse(self.path).path
        if p in THREE_DATEIEN:
            # three.js fuer das 3D-Auto aus dem Paket (MIT-Lizenz, Version 0.160.0, gegen npm geprueft)
            f = STATIC_DIR / p[len("/static/"):]
            return self._send(f.read_bytes(), THREE_DATEIEN[p]) if f.exists() else self._send(b"", "text/plain", 404)
        if p in ("/favicon.ico", "/apple-touch-icon.png"):
            f = STATIC_DIR / p[1:]
            return self._send(f.read_bytes(), ICONS[p[1:]]) if f.exists() else self._send(b"", "text/plain", 404)
        if p.startswith("/static/"):
            # Leaflet aus dem Paket ausliefern — bewusst kein CDN, damit niemand Drittes
            # mitbekommt, dass/wann du dein Auto anschaust.
            name = os.path.basename(p)
            f = STATIC_DIR / name
            if p.startswith("/static/fonts/") and re.fullmatch(r"(sora|manrope)-[4-7]00\.woff2", name):
                ff = STATIC_DIR / "fonts" / name
                if ff.exists():
                    return self._send(ff.read_bytes(), "font/woff2")
            if f.exists() and name in ICONS:
                return self._send(f.read_bytes(), ICONS[name])
            if f.exists() and name in ("leaflet.js", "leaflet.css", "maplibre-gl.js", "maplibre-gl.css",
                                       "pmtiles.js", "leaflet-maplibre-gl.js", "panoptes-karte-1.1.1.js"):
                self._send(f.read_bytes(),
                           "text/css" if name.endswith(".css") else "application/javascript")
            else:
                self._send(b"", "text/plain", 404)
        elif p == "/modell3d/info":
            # Gleiche 3D-Modelle wie Panoptes, nur unsere eigenen: aus dem Paket, neuere mit Zustimmung vom Community-Server
            try:
                import modell3d
                try:
                    m, mani, _ = _modell3d_wahl()
                except Exception as e:
                    print("3D-Modell: Verzeichnis nicht erreichbar:", type(e).__name__, e)
                    return self._send(json.dumps({"verfuegbar": False, "grund": "Modell-Verzeichnis nicht erreichbar (%s)"
                                                  % type(e).__name__}), "application/json")
                if not m:
                    name = _modell3d_id(mani) or _STATE.get("pan_modell")
                    if _CFG.get("modell3d") is not True or not name:      # ohne Zustimmung nicht auf dem Server gesucht
                        return self._send(json.dumps({"verfuegbar": False, "still": True}), "application/json")
                    return self._send(json.dumps({"verfuegbar": False, "grund": "Modell „%s“ ist gerade nicht verfügbar" % name}),
                                      "application/json")
                d = modell3d.info(m, mani.get("paintPresets") or [])
                pl = _STATE.get("pan_lack")
                d["farbe"] = (pl or {}).get("hex") or _CFG.get("lackfarbe") or ""      # echte Lackfarbe aus Panoptes, sonst die alte Wahl
                d["lackName"] = (pl or {}).get("name") or ""
                self._send(json.dumps(d), "application/json")
            except Exception as e:
                print("3D-Modell: Fehler:", type(e).__name__, e)
                self._send(json.dumps({"verfuegbar": False, "grund": type(e).__name__}), "application/json")
        elif p == "/modell3d/datei":
            try:
                self._send(_modell3d_datei(), "model/gltf-binary")
            except Exception as e:
                print("3D-Modell: Datei nicht geladen:", type(e).__name__, e)
                self._send(("Modell-Datei nicht geladen (%s)" % type(e).__name__).encode("utf-8"), "text/plain", 404)
        elif p == "/panoptes":
            self._send(_i18n(PANOPTES_SEITE))
        elif p == "/handy":
            self._send(_i18n(handy_verbinden.SEITE))
        elif p == "/tacho":
            self._send(_i18n(apps_display.TACHO_SEITE))
        elif p == "/launcher":
            self._send(_i18n(apps_display.LAUNCHER_SEITE))
        elif p == "/routenplaner":
            self._send(_i18n(planer_ansicht.SEITE))
        elif p == "/rp/favoriten":
            # 1.27: Favoriten des Autos (GET /api/orte, ohne Koordinaten) - nur auf dem Weg ueber das Auto
            fav = None
            if _route_ueber_auto():
                import auto_route as ar
                _weg_einrichten()
                fav = ar.favoriten(_CFG["panoptes_url"], _CFG["panoptes_handy_jwt"])
            self._send(json.dumps({"ok": True, "favoriten": fav or []}, ensure_ascii=False), "application/json")
        elif p == "/rp/vorgaben":
            # Was die Planer-Ansicht vorausfuellt: Start = Auto (nie die Ortung des PCs), Ladestand, Fahrzeug. Keine Koordinaten an den Browser.
            import route_planer as rp
            fzn = rp.fahrzeug_aus_laden(_LADEN["d"]) if _panoptes_gekoppelt() else None
            weg = "auto" if _route_ueber_auto() else ("planer" if _CFG.get("planer") and _CFG.get("planer_token") else "")
            self._send(json.dumps({"verbunden": bool(weg), "weg": weg, "auto": bool(_STATE.get("latitude")),
                                   "soc": _STATE.get("soc"), "fahrzeug": str(fzn or _CFG.get("planer_fahrzeug") or "")[:80]}, ensure_ascii=False),
                       "application/json")
        elif p == "/updates":
            self._send(_i18n(apps_display.UPDATES_SEITE))
        elif p == "/launcher/stand":
            self._send(json.dumps(apps_display.launcher_update_stand(_panoptes_obj() if _panoptes_gekoppelt() else None), ensure_ascii=False), "application/json")
        elif p == "/updates/fern":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            self._send(json.dumps(apps_display.fern_lesen(_panoptes_obj() if _panoptes_gekoppelt() else None, (q.get("sprache") or ["de"])[0]),
                                  ensure_ascii=False), "application/json")
        elif p == "/updates/cockpit":
            u = _STATE.get("update") or {}
            self._send(json.dumps({"version": VERSION, "pruefen": bool(_CFG.get("update_check")), "neu": u.get("version") or "",
                                   "was_neu": u.get("was_neu") or "", "url": u.get("url") or ""}, ensure_ascii=False), "application/json")
        elif p in ("/tacho/daten", "/launcher/daten"):
            # 1.23 Apps & Display: nur beim Oeffnen der Seite (bzw. alle 10 s, solange sie sichtbar ist) beim Auto nachfragen
            pv = _panoptes_obj() if _panoptes_gekoppelt() else None
            r = apps_display.tacho_lesen(pv) if p == "/tacho/daten" else apps_display.launcher_lesen(pv)
            self._send(json.dumps(r, ensure_ascii=False), "application/json")
        elif p == "/layout":
            self._send(json.dumps(anpassen.bereinigen(_CFG.get("layout"))), "application/json")
        elif p in ("/mehr", "/klassisch"):
            self._send(_i18n(neu_look.hub_html(VERSION, {"panoptes": _panoptes_gekoppelt(),
                                                          "steuern": bool(_CFG.get("panoptes_handy_jwt")) and _panoptes_gekoppelt()})))
        elif p in neu_look.SEITEN:
            # 1.21: Bereiche der frueheren alten Ansicht, je eine Seite im neuen Look
            stil = KARTE_STIL if _kartenquelle() == "community" else ""
            einw = {"fragen": _CFG.get("einwilligung_stand") != EINWILLIGUNG_STAND, "kartenquelle": _kartenquelle(),
                    "modell3d": _CFG.get("modell3d") is True}
            self._send(_i18n(neu_look.sektion_html(COCKPIT, p).replace("__KARTENSTIL__", stil).replace("__EINWILLIGUNG__", _js(einw))
                             .replace("<!--ENERGIE-PANEL-->", ENERGY_PANEL)))
        elif p == "/panoptes/einstellungen":
            # Alle Panoptes-Einstellungen, generisch aus dem Schema des Kerns (nur mit Kopplung)
            pv = _panoptes_verbindung()
            if pv is None:
                return self._send(json.dumps({"gekoppelt": False}), "application/json")
            try:
                from panoptes_source import einstellungen_lesen
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                d = einstellungen_lesen(pv, (q.get("sprache") or ["de"])[0])
                self._send(json.dumps(dict(d, gekoppelt=True)), "application/json")
            except Exception as e:
                from panoptes_source import KopplungAbgelaufen
                msg = ("Kopplung abgelaufen — in Panoptes „Gerät koppeln“ wählen und den neuen Code unter "
                       "Einstellungen → Datenquelle eintragen" if isinstance(e, KopplungAbgelaufen)
                       else "Panoptes im Auto nicht erreichbar (%s)" % type(e).__name__)
                self._send(json.dumps({"gekoppelt": True, "fehler": msg}), "application/json")
        elif p == "/about":
            self._send(_i18n(ABOUT.replace("__VERSION__", VERSION)))
        elif p == "/local/capabilities":
            self._send(json.dumps(_local_capabilities()), "application/json")
        elif p == "/waechter/liste" or p.startswith("/waechter/clip/") or p.startswith("/waechter/bild/"):
            self._waechter(p)
        elif p == "/clips" or p.startswith("/clips/"):
            # Clips von SD-Karte oder Ordner: nur am Rechner selbst, nur lesen, nichts geht ins Netz
            import clips_seite
            clips_seite.holen(self, p, _i18n)
        elif p in ("/laden/kosten", "/laden/ladungen"):
            # Kosten und Ladungen rechnet das Auto (Panoptes >= 0.1.10.1); hier nur durchgereicht, keine Koordinaten
            import ladenachfrage as ln
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            g = lambda k: (q.get(k) or [""])[0]
            try:
                pv = _panoptes_obj() if _panoptes_gekoppelt() else None
                if pv is None:
                    r = {"ok": False, "fehlt": True}
                elif p == "/laden/kosten":
                    r = ln.kosten(pv, g("zeitraum"))
                else:
                    r = ln.ladungen(pv, int(g("seite") or 0))
            except Exception as e:
                r = {"ok": False, "error": "Panoptes antwortet nicht (%s)" % type(e).__name__}
            self._send(json.dumps(r), "application/json")
        elif p in ("/fahrtenbuch", "/fahrtenbuch.csv"):
            # Fahrtenbuch: von Panoptes durchgereicht (lokal), nichts gespeichert, keine Koordinaten
            import fahrtenbuch
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            g = lambda k: (q.get(k) or [""])[0]
            pv = _panoptes_obj() if _panoptes_gekoppelt() else None
            try:
                if pv is None:
                    raise ValueError("Nicht mit Panoptes gekoppelt")
                if p == "/fahrtenbuch":
                    return self._send(json.dumps(fahrtenbuch.liste(pv, g("monat"), int(g("offset") or 0))), "application/json")
                d = fahrtenbuch.alle(pv, g("monat"))
                if not d.get("ok"):
                    return self._send("Panoptes erlaubt das Fahrtenbuch noch nicht (ab 0.1.9).", "text/plain; charset=utf-8", 403)
                b = ("\ufeff" + fahrtenbuch.csv(d["fahrten"], en=bool(g("en")))).encode("utf-8")   # BOM: Excel erkennt UTF-8
                self.send_response(200)
                self.send_header("Content-Type", "text/csv; charset=utf-8")
                self.send_header("Content-Disposition", 'attachment; filename="fahrtenbuch-%s.csv"' % re.sub(r"[^0-9-]", "", g("monat")))
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)
            except ValueError as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:120]}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": "Panoptes antwortet nicht (%s)" % type(e).__name__}), "application/json")
        elif p == "/sentry.jpg":
            try:
                self._send((CFG_DIR / "sentry.jpg").read_bytes(), "image/jpeg")
            except Exception:
                self._send(b"", "image/jpeg", 404)
        elif p == "/photo":
            try:
                self._send(PHOTO_FILE.read_bytes(), "image/jpeg")
            except Exception:
                self._send(b"", "image/jpeg", 404)
        elif p == "/vehicles/profiles":
            try:
                from vehicle_profiles import read_profiles, combine_profiles
                saved = read_profiles(CFG_DIR / "vehicles.json")
                if _CFG.get("vin") and not any(x["source"] == "byd" for x in saved):
                    saved.insert(0, {"id": "legacy_byd", "title": _CFG.get("model") or "BYD",
                                     "brand": "BYD", "source": "byd", "external_id": ""})
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                external = []
                if q.get("host"):
                    from evcc_backend import get_evcc_state
                    external = get_evcc_state(q["host"][0], int(q.get("port", ["7070"])[0]))["vehicles"]
                legacy = {**_STATE, "_features": _CFG.get("features") or {}}
                self._send(json.dumps({"vehicles": combine_profiles(saved, external, legacy)}), "application/json")
            except Exception as e:
                self._send(json.dumps({"error": str(e)[:160]}), "application/json", 400)
        elif p == "/energy/state":
            try:
                from evcc_backend import get_evcc_state
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                result = get_evcc_state(q["host"][0], int(q.get("port", ["7070"])[0]))
                from vehicle_profiles import read_profiles, combine_profiles
                saved = read_profiles(CFG_DIR / "vehicles.json")
                if _CFG.get("vin") and not any(x["source"] == "byd" for x in saved):
                    saved.insert(0, {"id": "legacy_byd", "title": _CFG.get("model") or "BYD",
                                     "brand": "BYD", "source": "byd", "external_id": ""})
                legacy = {**_STATE, "_features": _CFG.get("features") or {}}
                result["profiles"] = combine_profiles(saved, result["vehicles"], legacy)
                from evcc_backend import STEUERN_FREIGEGEBEN
                result["steuern_moeglich"] = bool(STEUERN_FREIGEGEBEN)
                import wallbox_steuern as ws
                gleich = _CFG.get("evcc_steuern_ziel") == ws.ziel_kennung(q["host"][0], int(q.get("port", ["7070"])[0]))
                result["steuern_erlaubt"] = list(_CFG.get("evcc_steuern") or []) if STEUERN_FREIGEGEBEN and gleich else []
                self._send(json.dumps(result), "application/json")
            except Exception as e:
                self._send(json.dumps({"error": str(e)[:160]}), "application/json", 400)
        elif p == "/camping":
            import camping
            try:
                pv = _panoptes_obj() if _panoptes_gekoppelt() else None
                d = _camping_lesen(pv, True) if pv is not None else None
                if d is None:
                    return self._send(json.dumps({"ok": True, "vorhanden": False}), "application/json")
                liste = []
                try:
                    liste, _ = camping.einstellungen(pv)
                except Exception:
                    pass
                self._send(json.dumps({"ok": True, "vorhanden": True, "status": camping.anzeige(d), "einstellungen": liste}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "fehler": "Panoptes antwortet gerade nicht."}), "application/json")
        elif p == "/wallbox/auto":
            # Wallbox automatisch einrichten: vorhandene HA-Verbindung mitnutzen, Vorschlag je Geraet (nur lesend)
            try:
                neu = "neu=1" in (urllib.parse.urlparse(self.path).query or "")
                if _wb_cfg().get("quelle") and not neu:
                    return self._send(json.dumps({"ok": True, "eingerichtet": True}), "application/json")
                self._send(json.dumps({"ok": True, "ha": _wb_auto()}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": "Suche fehlgeschlagen (%s)" % type(e).__name__}), "application/json")
        elif p == "/wallbox/einstellungen":
            self._send(json.dumps(_wb_einstellungen_lesen()), "application/json")
        elif p == "/wallbox/vom-auto":
            # 1.29: Einrichtung aus dem Auto anbieten (nur Anzeige, nie der Schluessel)
            try:
                frisch = "neu=1" in (urllib.parse.urlparse(self.path).query or "")
                self._send(json.dumps(_wb_vom_auto_angebot(_panoptes_obj_kopplung(), frisch)), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "gekoppelt": True, "grund": "nicht_erreichbar"}), "application/json")
        elif p == "/panoptes/update":
            try:
                self._send(json.dumps(_update_status()), "application/json")
            except Exception:
                self._send(json.dumps({"sichtbar": False}), "application/json")
        elif p == "/panoptes/fahrzeugbild":
            # Offizielles BYD-Fahrzeugbild (Panoptes 0.1.43.25): liegt nur im Auto, das Cockpit holt es dort (direkt oder ueber
            # die Bruecke) und haelt es 1 h im Speicher. Nie von BYD, nie auf die Platte.
            bild = _fahrzeugbild()
            if bild:
                self._send(bild[0], bild[1])
            else:
                self._send(b"", "text/plain", 404)
        elif p == "/panoptes/ladeplan":
            # Ladeplan aus Panoptes (ab 0.1.20) nur lesen. "zu alt" nur bei 404; 401/403 heisst "Zugriff fehlt", nicht "zu alt".
            try:
                pv = _panoptes_obj()
                if pv is None:
                    return self._send(json.dumps({"ok": False, "grund": "nicht_gekoppelt"}), "application/json")
                try:
                    d = pv._get("/api/ladeplan")
                except urllib.error.HTTPError as e:
                    g = "zu_alt" if e.code == 404 else "zugriff" if e.code in (401, 403) else "fehler"
                    return self._send(json.dumps({"ok": False, "grund": g, "code": e.code}), "application/json")
                if not isinstance(d, dict) or d.get("ok") is not True:
                    return self._send(json.dumps({"ok": False, "grund": "fehler"}), "application/json")
                self._send(json.dumps({"ok": True, "einstellungen": d.get("einstellungen") or {}, "zustand": d.get("zustand") or {},
                                       "tarif": d.get("tarif") or {}}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "grund": "fehler", "error": type(e).__name__}), "application/json")
        elif p == "/wallbox/status":
            # Nur lesend; Tuya: eine kurze LAN-Verbindung je Geraet. Wallbox-Daten gehen an keinen unserer Server (Regel 2).
            import wallbox_quellen as wq
            try:
                if not _wb_cfg().get("quelle"):
                    return self._send(json.dumps({"ok": True, "quelle": None, "ladepunkte": []}), "application/json")
                self._send(json.dumps({"ok": True, "quelle": _wb_cfg()["quelle"], "ladepunkte": _wb_status()}), "application/json")
            except wq.WallboxFehler as e:
                self._send(json.dumps({"ok": False, "quelle": _wb_cfg().get("quelle"), "fehler": e.code}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "quelle": _wb_cfg().get("quelle"), "fehler": "nicht_erreichbar"}), "application/json")
        elif p == "/energy/protokoll":
            import wallbox_steuern as ws
            self._send(json.dumps({"eintraege": ws.protokoll_lesen(CFG_DIR / "wallbox_protokoll.jsonl")}), "application/json")
        elif p == "/karten":
            # Meine Ladekarten: Tarifliste (oeffentlich, 1 h zwischengespeichert) + eigene Auswahl beim Planer
            try:
                from planer_bridge import tarife, meine_karten
                if time.time() - _TARIFE["t"] > 3600 or not _TARIFE["d"]:
                    _TARIFE.update(t=time.time(), d=tarife())
                an = bool(_CFG.get("planer") and _CFG.get("planer_token"))
                meine, fehler = None, ""
                if an:
                    try:
                        meine = meine_karten(_CFG["planer_token"])
                    except Exception as e:
                        an, fehler = False, ("Planer-Link ungültig oder abgelaufen — bitte in den Einstellungen neu eintragen"
                                             if "401" in str(e) else "Planer nicht erreichbar (%s)" % type(e).__name__)
                if meine is not None and meine != _CFG.get("planer_karten"):
                    _CFG["planer_karten"] = meine
                    save_cfg(_CFG)
                self._send(json.dumps({"an": an, "tarife": _TARIFE["d"], "meine": meine, "fehler": fehler}),
                           "application/json")
            except Exception as e:
                self._send(json.dumps({"an": False, "fehler": "Planer nicht erreichbar (%s)" % type(e).__name__}),
                           "application/json")
        elif p == "/planer/route":
            # Bereitliegende Route + Rueckmeldung aus dem Auto (liest nur, Schluessel bleibt hier)
            try:
                if not (_CFG.get("planer") and _CFG.get("planer_token")):
                    return self._send(json.dumps({"an": False}), "application/json")
                jetzt = time.time()
                if jetzt - _ROUTE["t"] > 30:
                    from planer_bridge import route_kurz
                    _ROUTE.update(t=jetzt, d=route_kurz(_CFG["planer_token"], _planer_kennung()), fehler="")
                self._send(json.dumps({"an": True, "route": _ROUTE["d"], "fehler": _ROUTE["fehler"]}), "application/json")
            except Exception as e:
                # Fehler NICHT zwischenspeichern: der naechste Abruf fragt wieder (der Browser fragt hoechstens alle 30 s)
                import route_planer
                _ROUTE["t"] = 0.0
                self._send(json.dumps({"an": True, "route": _ROUTE["d"], "fehler": route_planer.grund(e)}), "application/json")
        elif p == "/ha/anmelden":
            # Weiter zu HAs Anmeldeseite; client_id = Adresse, unter der der Browser dieses Cockpit sieht
            import ha_finden
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            ha = ha_finden.normal((q.get("url") or [""])[0])
            if not re.match(r"^https?://[^/\s]+$", ha):
                return self._send("Ungültige Adresse", "text/plain; charset=utf-8", 400)
            basis = "http://%s/" % (self.headers.get("Host") or "127.0.0.1:%d" % WEBPORT)
            st = ha_finden.neuer_state()
            for k in [k for k, v in _HA_ANMELDUNG.items() if time.time() - v[2] > 600]:
                _HA_ANMELDUNG.pop(k, None)
            _HA_ANMELDUNG[st] = (ha, basis, time.time())
            self.send_response(302)
            self.send_header("Location", ha_finden.anmelde_url(ha, basis, basis + "ha/callback", st))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", "0")
            self.end_headers()
        elif p == "/ha/callback":
            import ha_finden
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            st, code = (q.get("state") or [""])[0], (q.get("code") or [""])[0]
            ha, cid, t0 = _HA_ANMELDUNG.pop(st, ("", "", 0))
            try:
                if not ha or not code or time.time() - t0 > 600:
                    raise ValueError("Anmeldung abgelaufen oder unbekannt – bitte im Cockpit neu starten")
                d = ha_finden.code_tauschen(ha, code, cid)
                _CFG.update(ha_oauth_url=ha, ha_client_id=cid, ha_refresh=d["refresh_token"])
                if not _CFG.get("pv_url"):
                    _CFG["pv_url"] = ha
                save_cfg(_CFG)
                text, ok = "✅ Mit Home Assistant verbunden. Dieses Fenster kannst du schließen.", "true"
            except Exception as e:
                text, ok = "⚠️ " + str(e)[:160], "false"
            self._send('<!doctype html><meta charset=utf-8><body style="font:16px system-ui;background:#071A2B;color:#EAF6F8;'
                       'padding:30px">%s<script>try{window.opener&&window.opener.postMessage({ha:%s},location.origin)}catch(e){}'
                       'setTimeout(function(){if(%s)window.close()},1500)</script>' % (__import__("html").escape(text), ok, ok))
        elif p == "/ha/status":
            self._send(json.dumps({"angemeldet": bool(_CFG.get("ha_refresh")), "url": _CFG.get("ha_oauth_url") or ""}),
                       "application/json")
        elif p == "/zugang/qr":
            # QR-Code mit dem Heimnetz-Link samt Zugangsschluessel (nur angemeldet, nur im Heimnetz-Modus)
            if not _CFG.get("lan"):
                return self._send(b"", "text/plain", 404)
            import qr_klein
            self._send(qr_klein.svg(qr_klein.matrix(_lan_link())), "image/svg+xml")
        elif p == "/data":
            if "sichtbar=1" in (urllib.parse.urlparse(self.path).query or ""):
                _tab_sichtbar()
            d = dict(_STATE)
            d["abfrage"] = abfrage_status()
            d["show_price"] = _preis_erlaubt(False)
            d["tarif_art"] = _tarif_art(False)
            if _panoptes_gekoppelt() and _CAMPING["d"] is not None:
                d["camping"] = {"da": True, "aktiv": bool(_CAMPING["d"].get("aktiv"))}
            if _STATE.get("_poll_ts"):
                d["daten_alter_s"] = max(0, int(time.time() - _STATE["_poll_ts"]))
            # Entfernungen IMMER aus der aktuellen Position rechnen — sonst zeigt die Liste
            # nach dem Losfahren noch die Entfernungen vom alten Standort.
            _la, _lo = _STATE.get("latitude"), _STATE.get("longitude")
            if _la and _lo and d.get("chargers"):
                _f = []
                for _c in d["chargers"]:
                    _c = dict(_c)
                    _c["km"] = round(_dist_km(_la, _lo, _c["lat"], _c["lon"]), 1)
                    _f.append(_c)
                d["chargers"] = sorted(_f, key=lambda x: x["km"])
            d["photo"] = _CFG.get("photo") or ""
            import geheim
            d["geheim_warnung"] = geheim.WARNUNG              # Rueckfall ohne Schluesselbund: ehrlich sagen
            d["model"] = _CFG.get("model") or "Elektrofahrzeug"
            d["battery_kwh"] = _CFG.get("battery_kwh") or _modell_kwh()
            _v = gd.variante(_variante_id()) or {}
            d["variante"] = _v.get("id") or ""
            d["modell_name"], d["variante_name"] = _v.get("modell") or "", _v.get("variante") or ""
            d["battery_quelle"] = _CFG.get("battery_quelle") or ""
            if _panoptes_gekoppelt() and _LADEN["d"]:
                import route_planer
                d["laden"] = route_planer.laden_anzeige(_LADEN["d"])
            if _panoptes_gekoppelt() and _NACHFRAGE["d"]:
                import ladenachfrage
                d["nachfrage"] = ladenachfrage.anzeige(_NACHFRAGE["d"])
            d["reifen"] = _reifen_urteil(_STATE)
            d["fahrzeugbild"] = _fahrzeugbild_da()
            d["byd_bild"] = _CFG.get("byd_bild") is True     # eigenes 3D-Modell vor BYD-Bild (Alfred 27.12.); das alte "bild_3d" zaehlt nicht mehr
            d["features"] = _CFG.get("features") or {}
            # Kein eigenes Foto -> welche Silhouette passt zum Modell?
            if not d["photo"]:
                d["silhouette"] = gd.silhouette(_variante_id())
            # Heimnetz: Link mit Zugangsschluessel (nur angemeldete Browser sehen ihn), damit Tablet/Handy hineinkommen
            d["lan_url"] = _lan_link() if _CFG.get("lan") else ""
            d["sentry_on"] = bool(_CFG.get("sentry"))
            d["panoptes_an"] = _panoptes_gekoppelt()
            import panoptes_source as _ps
            d["weg"] = (_ps.WEG.aktiv if _ps.WEG is not None else "") if _panoptes_gekoppelt() else ""
            d["bruecke_hinweis"] = _bruecke_hinweis()
            d["weg_fehler"] = (_ps.WEG.letzter_fehler if _ps.WEG is not None else "") if d["weg"] != "direkt" else ""
            d["handy_an"] = bool(_CFG.get("panoptes_handy_jwt")) and _panoptes_gekoppelt()
            d["panoptes_web"] = (_CFG.get("panoptes_url") or "").rstrip("/") if _panoptes_gekoppelt() else ""
            d["planer"] = dict(_PLANER.status if _PLANER else {},
                               an=bool(_CFG.get("planer") and _CFG.get("planer_token")))
            if _MSG["text"] and time.time() - _MSG["ts"] < 120:
                d["_msg"] = _MSG["text"]
            self._send(json.dumps(d), "application/json")
        elif p == "/setup" or not _CFG.get("vin"):
            self._wizard()
        else:
            # Startseite "Mein Auto" (1.20): eine Seite im Panoptes-Look; alles Weitere: "Alle Funktionen" (Panoptes) und "Mehr"
            import html as _html
            import mein_auto_seite
            stil = KARTE_STIL if _kartenquelle() == "community" else ""       # nur mit Einwilligung (Regel 2)
            web = (_CFG.get("panoptes_url") or "").rstrip("/") if _panoptes_gekoppelt() else ""
            self._send(_i18n(mein_auto_seite.seite(stil, _html.escape(web, quote=True), COCKPIT)))

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if not self._tor("POST"):
            return
        try:
            ln = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return self._send(json.dumps({"error": "Invalid Content-Length"}), "application/json", 400)
        if ln < 0 or ln > 2 * 1024 * 1024:
            return self._send(json.dumps({"error": "Request body too large"}), "application/json", 413)
        raw = self.rfile.read(ln).decode("utf-8") if ln else "{}"
        if u.path == "/zugang":
            return self._zugang_post(raw)
        if u.path in ("/laden/antwort", "/laden/spaeter", "/laden/kein-preis"):
            try:
                import ladenachfrage as ln
                if not _panoptes_gekoppelt() or _panoptes_obj() is None:
                    raise ValueError("Nur mit Panoptes gekoppelt")
                w = json.loads(raw or "{}")
                if u.path == "/laden/antwort":
                    pfad, body = "/api/laden/nachfrage", ln.antwort_body(w)
                else:
                    pfad, body = "/api/laden/nachfrage/" + u.path.rsplit("/", 1)[1], ln.id_body(w)
                pv = _panoptes_obj()
                r = ln.ergebnis(pv.senden(pfad, body))
                ln.cache_leeren()
                _nachfrage_lesen(pv, jetzt_gleich=True)
                return self._send(json.dumps(r), "application/json")
            except ValueError as e:
                return self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json")
            except Exception:
                return self._send(json.dumps({"ok": False, "error": "Panoptes gerade nicht erreichbar"}), "application/json")
        if u.path in ("/clips/oeffnen", "/clips/schliessen", "/clips/kopieren", "/clips/abbrechen"):
            import clips_seite
            return clips_seite.absenden(self, u.path, raw)
        if u.path in ("/camping/an", "/camping/rueckmeldung", "/camping/weiter", "/camping/einstellungen", "/camping/plan"):
            # Camping (Panoptes-Funktion im Auto): nur ueber die gekoppelte Panoptes-API, nur auf Klick. Keine eigene Heizlogik,
            # kein BYD-Cloud-Befehl. Ob wirklich geheizt wird (statt Probelauf), entscheidet der Heizweg in Panoptes.
            import camping
            try:
                pv = _panoptes_obj() if _panoptes_gekoppelt() else None
                if pv is None:
                    raise ValueError("Panoptes ist nicht gekoppelt")
                b = json.loads(raw or "{}")
                if u.path == "/camping/an":
                    r = camping.an_aus(pv, bool(b.get("an")))
                elif u.path == "/camping/rueckmeldung":
                    r = camping.rueckmeldung(pv, str(b.get("art") or ""))
                elif u.path == "/camping/weiter":
                    r = camping.weiter(pv)
                elif u.path == "/camping/einstellungen":
                    r = camping.speichern(pv, b.get("werte") if isinstance(b.get("werte"), dict) else {})
                else:
                    d0 = _camping_lesen(pv, True)
                    if not (d0 and "geplant" in d0):
                        r = {"ok": False, "text": "Planen braucht eine neuere Panoptes-Version (0.1.17)."}
                    elif b.get("loeschen"):
                        r = camping.plan_loeschen(pv)
                    else:
                        r = camping.plan_senden(pv, b.get("start"), b.get("ende"))
                _camping_lesen(pv, True)
                return self._send(json.dumps(r), "application/json")
            except ValueError as e:
                return self._send(json.dumps({"ok": False, "text": str(e)[:120]}), "application/json")
            except Exception:
                return self._send(json.dumps({"ok": False, "text": "Panoptes antwortet gerade nicht."}), "application/json")
        if u.path == "/wallbox/tuya/suchen":
            # Nur lauschen (UDP 6666/6667/7000), nichts senden; den local_key liefert ein Rundruf nie
            import tuya_finden
            try:
                r = tuya_finden.suchen(6.0)
            except Exception as e:
                r = {"geraete": [], "fehler": type(e).__name__}
            ha = _wb_auto() if _wb_ha_vorhanden() else {"verbunden": False}
            r["tuya_in_ha"] = ha.get("tuya_in_ha")
            r["ha_wallboxen"] = len(ha.get("geraete") or [])
            return self._send(json.dumps(dict(r, ok=True)), "application/json")
        if u.path == "/wallbox/vom-auto":
            # 1.29: nur auf Klick; eine andere vorhandene Einrichtung nur nach zweiter Bestaetigung (409). Nichts davon ins Log.
            try:
                b = json.loads(raw or "{}")
                st, r = _wb_vom_auto_post(_panoptes_obj_kopplung(), b if isinstance(b, dict) else {})
            except Exception as e:
                st, r = 200, {"ok": False, "grund": "nicht_erreichbar"}
            return self._send(json.dumps(r), "application/json", st)
        if u.path == "/wallbox/hinweis-weg":
            _CFG["wallbox_hinweis_weg"] = True
            save_cfg(_CFG)
            _STATE.pop("wallbox_hinweis", None)
            return self._send(json.dumps({"ok": True}), "application/json")
        if u.path in ("/wallbox/einstellungen", "/wallbox/ha/vorschlag", "/wallbox/freigabe", "/wallbox/steuern"):
            # WALLBOX_VERTRAG v1.1 §5 (wie evcc): Freigabe je Ladepunkt, Bestaetigung serverseitig (409 + Einmal-Kennung),
            # Werte vor der Rueckfrage geprueft (400), Zuruecklesen, Protokoll ohne Adressen/Schluessel.
            import wallbox_quellen as wq
            import wallbox_steuern as ws
            prot = CFG_DIR / "wallbox_protokoll.jsonl"
            try:
                b = json.loads(raw or "{}")
                if u.path == "/wallbox/einstellungen":
                    _wb_einstellungen_speichern(b)
                    return self._send(json.dumps(dict(_wb_einstellungen_lesen(), ok=True)), "application/json")
                if u.path == "/wallbox/ha/vorschlag":
                    url = str(b.get("url") or "")
                    tok = str(b.get("token") or "") or _wb_ha_token(url)
                    return self._send(json.dumps(wq.HaQuelle(url, tok, []).vorschlag()), "application/json")
                lid, quelle = str(b.get("ladepunkt") or "")[:80], _wb_cfg().get("quelle") or ""
                frei = list(_CFG.get("wallbox_frei") or [])
                if u.path == "/wallbox/freigabe" and not b.get("an"):
                    _CFG["wallbox_frei"] = [x for x in frei if x != lid]
                    save_cfg(_CFG)
                    ws.protokoll(prot, quelle, lid, "freigabe", False, "uebernommen")
                    return self._send(json.dumps({"ok": True, "freigaben": _CFG["wallbox_frei"]}), "application/json")
                if u.path == "/wallbox/steuern" and lid not in frei:
                    return self._send(json.dumps({"ok": False, "grund": "nicht_freigegeben",
                                                  "error": "Steuern ist für diesen Ladepunkt nicht freigeschaltet"}), "application/json", 403)
                q = _wb_quelle()
                lp = next((x for x in q.ladepunkte() if x["id"] == lid), None)
                if lp is None:
                    raise wq.WallboxFehler("ladepunkt_unbekannt", 404)
                if u.path == "/wallbox/freigabe":
                    if lp.get("art") != "wallbox":
                        raise wq.WallboxFehler("keine_wallbox")
                    if lp.get("zuordnung") == "unbekannt":
                        raise wq.WallboxFehler("tuya_zuordnung_fehlt")
                    aktion, wert = "freigeben", True
                else:
                    aktion = str(b.get("aktion") or "")
                    wert = wq.pruefe_wert(lp, aktion, b.get("wert"))
                k = ws.schluessel(lid, lp["titel"], aktion, wert)
                if not ws.einloesen(b.get("bestaetigung"), k):
                    return self._send(json.dumps({"ok": False, "grund": "bestaetigung_noetig", "bestaetigung": ws.frage(k),
                                                  "gueltigMs": ws.GUELTIG_S * 1000,
                                                  "frage": {"ladepunkt": lid, "titel": lp["titel"], "aktion": aktion, "wert": wert,
                                                            "text": ws.frage_text(lp["titel"], aktion, wert)}}), "application/json", 409)
                if aktion == "freigeben":
                    _CFG["wallbox_frei"] = [x for x in frei if x != lid] + [lid]
                    save_cfg(_CFG)
                    ws.protokoll(prot, quelle, lid, "freigabe", True, "uebernommen")
                    return self._send(json.dumps({"ok": True, "freigaben": _CFG["wallbox_frei"]}), "application/json")
                try:
                    r = q.steuern(lid, aktion, wert)
                except wq.WallboxFehler as e:
                    ws.protokoll(prot, quelle, lid, aktion, wert, "fehler:" + e.code)
                    raise
                ws.protokoll(prot, quelle, lid, aktion, wert, {True: "uebernommen", False: "abweichend"}.get(r["uebernommen"], "unbekannt"))
                r["ladepunkt"]["steuernFrei"] = True
                return self._send(json.dumps(dict(r, ok=True)), "application/json")
            except wq.WallboxFehler as e:
                return self._send(json.dumps({"ok": False, "grund": e.code, "error": e.code}), "application/json", e.status)
            except Exception as e:
                return self._send(json.dumps({"ok": False, "grund": "fehler", "error": str(e)[:160]}), "application/json", 400)
        if u.path == "/verknuepfung":
            # Nur auf Klick: Desktop-Verknuepfung "EV-Cockpit" auf Start.bat mit dem Logo (static/ev-cockpit.ico), Windows
            ok, text = _verknuepfung_anlegen()
            return self._send(json.dumps({"ok": ok, "error": "" if ok else text}), "application/json")
        if u.path == "/preis":
            try:
                an = bool(json.loads(raw or "{}").get("an"))
                _CFG["show_price"] = an
                save_cfg(_CFG)
                _preis_schalten(an)
                return self._send(json.dumps({"ok": True, "show_price": an}), "application/json")
            except Exception as e:
                return self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json", 400)
        if u.path == "/layout":
            # Anordnung der Startseite (nur Aussehen, kein Fahrzeugbefehl): bereinigt speichern
            try:
                _CFG["layout"] = anpassen.bereinigen(json.loads(raw or "{}"))
                save_cfg(_CFG)
                return self._send(json.dumps({"ok": True}), "application/json")
            except Exception as e:
                return self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json", 400)
        if u.path == "/updates/fern/starten":
            # UPDATE_API_CLIENTS.md: nur nach dem Ja der Rueckfrage auf der Seite, nur die angebotene Version; Regeln prueft Panoptes
            nutzer_aktion()
            try:
                w = json.loads(raw or "{}")
                w = w if isinstance(w, dict) else {}
            except Exception:
                w = {}
            r = apps_display.fern_starten(_panoptes_obj() if _panoptes_gekoppelt() else None, w.get("was"), w.get("version"),
                                          w.get("bestaetigt"), w.get("mobil"), w.get("sprache") or "de")
            return self._send(json.dumps(r, ensure_ascii=False), "application/json")
        if u.path in ("/tacho/waehlen", "/tacho/normal", "/launcher/speichern", "/launcher/standard", "/launcher/oeffnen"):
            # 1.23 Apps & Display: Tacho-Auswahl und Launcher-Layout ueber die Kopplung (Rechte tacho/launcher, nur der Besitzer schaltet sie ein).
            # Nur Anzeigen im Auto, nie ein Fahrzeugbefehl; nur auf Klick.
            pv = _panoptes_obj() if _panoptes_gekoppelt() else None
            try:
                w = json.loads(raw or "{}")
                w = w if isinstance(w, dict) else {}
            except Exception:
                w = {}
            if u.path == "/tacho/waehlen":
                r = apps_display.tacho_waehlen(pv, w.get("id"))
            elif u.path == "/tacho/normal":
                r = apps_display.tacho_normal(pv)
            elif u.path == "/launcher/speichern":
                r = apps_display.launcher_speichern(pv, w.get("layout"), w.get("basis"))
            elif u.path == "/launcher/standard":
                r = apps_display.launcher_standard(pv)
            else:
                r = apps_display.launcher_oeffnen(pv)
            return self._send(json.dumps(r, ensure_ascii=False), "application/json")
        if u.path == "/handy/qr/anfrage":
            # Neue Handy-Kopplung (QR): erlaubt wird nur am Auto/in Telegram; hier nur anfragen und die Pruefzahl zeigen
            try:
                import panoptes_source as ps
                pv = _panoptes_obj_kopplung()       # 1.23: nur die Cockpit-Kopplung darf das (Art cockpit)
                if pv is None:
                    return self._send(json.dumps({"ok": False, "text": "Erst mit Panoptes verbinden (Mehr → Einstellungen)."}), "application/json")
                pz = ps.neue_pruefzahl()
                r = handy_verbinden.anfragen(pv, ps.geraetename(), pz)
                if r.get("ok"):
                    _QR_ANFRAGE.update(id=r["id"], bis=time.time() + 700)
                    r["pruefzahl"] = pz
                return self._send(json.dumps(r), "application/json")
            except Exception as e:
                return self._send(json.dumps({"ok": False, "text": "Panoptes antwortet nicht (%s). Bitte noch einmal versuchen." % type(e).__name__}), "application/json")
        if u.path == "/panoptes/update/starten":
            nutzer_aktion()
            try:
                v = str(json.loads(raw or "{}").get("version") or "")
                return self._send(json.dumps(_update_starten(v)), "application/json")
            except Exception:
                return self._send(json.dumps({"ok": False, "text": "Das hat nicht geklappt."}), "application/json")
        if u.path == "/handy/qr/status":
            try:
                pv = _panoptes_obj_kopplung()       # 1.23: nur die Cockpit-Kopplung darf das (Art cockpit)
                aid = (json.loads(raw or "{}").get("id") or "")
                if pv is None or aid != _QR_ANFRAGE.get("id") or time.time() > _QR_ANFRAGE.get("bis", 0):
                    return self._send(json.dumps({"status": "abgelaufen"}), "application/json")
                r = handy_verbinden.status(pv, aid)
                if r["status"] != "wartet":
                    _QR_ANFRAGE.update(id="")
                return self._send(json.dumps(r), "application/json")
            except Exception:
                return self._send(json.dumps({"status": "fehler"}), "application/json")
        if u.path == "/bruecke/einrichten":
            nutzer_aktion()
            r = _bruecke_einrichten()
            _BR["grund"] = r["grund"]
            return self._send(json.dumps(r), "application/json")
        if u.path == "/jetzt":
            nutzer_aktion(auch_cloud=True)
            return self._send(json.dumps({"ok": True}), "application/json")
        if u.path == "/abfrage":
            try:
                c = json.loads(raw or "{}")
                for feld, key in (("geparkt", "abfrage_geparkt"), ("fahrt", "abfrage_fahrt")):
                    if feld in c:
                        v = int(c[feld])
                        if v not in ABFRAGE_WAHL:
                            raise ValueError("Ungültiger Takt")
                        _CFG[key] = v
                save_cfg(_CFG)
                nutzer_aktion()
                return self._send(json.dumps({"ok": True, "abfrage": abfrage_status()}), "application/json")
            except Exception as e:
                return self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json", 400)
        if u.path in ("/energy/steuern-erlauben", "/energy/steuern"):
            # WALLBOX_VERTRAG §5: nur ueber evcc, nur einzeln freigegebene Ladepunkte, Bestaetigung serverseitig
            # (409 + Einmal-Kennung 30 s), Zuruecklesen, Protokoll ohne URL/Token. evcc macht Phasen, Stroeme, Schutz.
            import wallbox_steuern as ws
            prot = CFG_DIR / "wallbox_protokoll.jsonl"

            def rueckfrage(lp, titel, aktion, wert, k):
                return self._send(json.dumps({"ok": False, "grund": "bestaetigung_noetig", "bestaetigung": ws.frage(k),
                                              "gueltigMs": ws.GUELTIG_S * 1000,
                                              "frage": {"ladepunkt": "evcc:%d" % lp, "titel": titel, "aktion": aktion, "wert": wert,
                                                        "text": ws.frage_text(titel, aktion, wert)}}), "application/json", 409)
            try:
                from evcc_backend import STEUERN_FREIGEGEBEN, set_loadpoint, pruefe_wert, get_evcc_state, validate_evcc_address
                if not STEUERN_FREIGEGEBEN:
                    raise PermissionError("Wallbox steuern kommt nach dem Praxistest")
                b = json.loads(raw or "{}")
                host, port = str(b.get("host") or ""), int(b.get("port") or 7070)
                validate_evcc_address(host, port)
                lp, titel = int(b.get("lp")), str(b.get("titel") or "")[:60]
                if not 1 <= lp <= 20:
                    raise ValueError("Invalid loadpoint")
                ziel = ws.ziel_kennung(host, port)
                if _CFG.get("evcc_steuern") and _CFG.get("evcc_steuern_ziel") != ziel:
                    _CFG["evcc_steuern"] = []            # anderer Host: alle Freigaben weg (§2)
                    save_cfg(_CFG)
                frei, sch, lpid = list(_CFG.get("evcc_steuern") or []), "%d:%s" % (lp, titel), "evcc:%d" % lp
                if u.path == "/energy/steuern-erlauben":
                    an = bool(b.get("an"))
                    if an:
                        punkte = get_evcc_state(host, port).get("loadpoints") or []
                        if len(punkte) < lp:
                            raise ValueError("Ladepunkt nicht gefunden")
                        if punkte[lp - 1].get("art") != "wallbox":
                            return self._send(json.dumps({"ok": False, "grund": "keine_wallbox",
                                                          "error": "Heizung oder Gerät – wird nie gesteuert"}), "application/json", 400)
                        k = ws.schluessel(lp, titel, "freigeben", True)
                        if not ws.einloesen(b.get("bestaetigung"), k):
                            return rueckfrage(lp, titel, "freigeben", True, k)
                    frei = [x for x in frei if x != sch] + ([sch] if an else [])
                    _CFG["evcc_steuern"], _CFG["evcc_steuern_ziel"] = frei, ziel
                    save_cfg(_CFG)
                    ws.protokoll(prot, "evcc", lpid, "freigabe", an, "uebernommen")
                    return self._send(json.dumps({"ok": True, "steuern_erlaubt": frei}), "application/json")
                if sch not in frei or _CFG.get("evcc_steuern_ziel") != ziel:
                    return self._send(json.dumps({"ok": False, "grund": "nicht_freigegeben",
                                                  "error": "Steuern ist für diesen Ladepunkt nicht freigeschaltet"}), "application/json", 403)
                mode, lim = b.get("mode"), b.get("limit_soc")
                if isinstance(lim, float) and lim.is_integer():
                    lim = int(lim)
                pruefe_wert(mode, lim)                   # Werte vor der Rueckfrage pruefen (400 statt 409)
                aktion, wert = ("modus", mode) if mode is not None else ("ziel", lim)
                k = ws.schluessel(lp, titel, aktion, wert)
                if not ws.einloesen(b.get("bestaetigung"), k):
                    return rueckfrage(lp, titel, aktion, wert, k)
                try:
                    r = set_loadpoint(host, port, lp, mode=mode, limit_soc=lim)
                except Exception as e:
                    ws.protokoll(prot, "evcc", lpid, aktion, wert, "fehler:" + type(e).__name__)
                    raise
                ws.protokoll(prot, "evcc", lpid, aktion, wert, "uebernommen" if r["ok"] else "abweichend")
                r["uebernommen"] = r["ok"]
                self._send(json.dumps(r), "application/json")
            except PermissionError as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json", 403)
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json", 400)
        elif u.path == "/rp/stand":
            # 1.27.0: Stand der Planung bzw. der Route im Auto (plan_vorschau_stand / route_stand; zaehlen beim Auto nicht zum Ratenlimit)
            try:
                import auto_route as ar
                if not _route_ueber_auto():
                    raise ValueError("Das Auto ist nicht gekoppelt.")
                was = json.loads(raw or "{}").get("was")
                if was == "plan":
                    r = _route_frage({"aktion": "plan_vorschau_stand"})
                    if not r["ok"]:
                        raise ValueError(ar.satz(r["grund"]))
                    if r["status"] == "fehler" and r.get("grund") == "planer_alt" and _RP2.get("weg") == "auto" and _RP2.get("ziel"):
                        return self._send(json.dumps(_route_direkt()), "application/json")   # wie die Handy-App: das Auto plant selbst
                    if r["status"] == "fehler":
                        return self._send(json.dumps({"ok": True, "status": "fehler", "error": ar.satz(r.get("grund"))}, ensure_ascii=False), "application/json")
                    if r["status"] == "bereit" and isinstance(r.get("ergebnis"), dict):
                        e = planer_ansicht.ergebnis(r["ergebnis"])
                        e["plan_id"] = r.get("plan_id") or e.get("plan_id")
                        zn = _RP2.get("zn") if _RP2.get("weg") == "auto" else ""
                        e["start"]["name"] = e["start"].get("name") or "Mein Auto"
                        e["ziel"]["name"] = e["ziel"].get("name") or zn or ""
                        _RP2.update(weg="auto", e=e, zn=zn, t=time.time())
                        return self._send(json.dumps({"ok": True, "status": "bereit", "plan": e, "reicht": planer_ansicht.reicht(e)}, ensure_ascii=False),
                                          "application/json")
                    return self._send(json.dumps({"ok": True, "status": "keiner" if r["status"] == "keiner" else "plant"}), "application/json")
                if was == "route":
                    r = _route_frage({"aktion": "route_stand"})
                    if not r["ok"]:
                        raise ValueError(ar.satz(r["grund"]))
                    a = {"ok": True, "status": r["status"]}
                    if r["status"] == "fehler":
                        a.update(error=ar.satz(r.get("grund")), neu=r.get("grund") in ("plan_abgelaufen", "plan_unbekannt"))
                    if r["status"] == "bereit":
                        _ROUTE["t"] = 0
                        a.update({k: r[k] for k in ("titel", "km") if k in r})
                    return self._send(json.dumps(a, ensure_ascii=False), "application/json")
                raise ValueError("was: plan oder route")
            except ValueError as e:
                return self._send(json.dumps({"ok": False, "error": str(e)[:200]}, ensure_ascii=False), "application/json")
        elif u.path in ("/rp/plan", "/rp/an-auto"):
            # 1.24 Planer-Ansicht (PLANER_VERTRAG.md): nur auf Tipp, hoechstens 10/min und eine laufende Planung; Schluessel bleibt hier
            nutzer_aktion()
            try:
                if _route_ueber_auto():
                    # 1.27.0 (V-4): wie die Handy-App - das Auto plant mit seiner Position, seinem Akku und seinen Vorlieben
                    import auto_route as ar
                    w = json.loads(raw or "{}")
                    if u.path == "/rp/plan":
                        z = w.get("ziel") if isinstance(w.get("ziel"), list) and len(w.get("ziel")) == 2 else [None, None]
                        zw = [dict(name=v.get("name"), lat=v.get("lat"), lon=v.get("lon")) if isinstance(v, dict) else None
                              for v in (w.get("zwischen") or [])] if isinstance(w.get("zwischen") or [], list) else [None]
                        ziel = {"ort_id": w["ziel_ort_id"]} if w.get("ziel_ort_id") else {"name": w.get("ziel_name"), "lat": z[0], "lon": z[1]}
                        body = ar.plan_vorschau_body(ziel, zw)             # Favorit nur als {ort_id}: das Auto loest auf
                        _RP2.clear()
                        _RP2.update(weg="auto", zn=str(w.get("ziel_name") or "")[:80], ziel=body["ziel"], zw=body.get("zwischenziele"), t=time.time())
                        r = _route_frage(body)
                        if not r["ok"] and r["grund"] == "aktion":         # Panoptes ohne plan_vorschau -> Weg A
                            return self._send(json.dumps(_route_direkt()), "application/json")
                        if not r["ok"] and r["grund"] != "laeuft_schon":
                            raise ValueError(ar.satz(r["grund"]))
                        return self._send(json.dumps({"ok": True, "weg": "auto", "status": "plant"}), "application/json")
                    e = _RP2.get("e") if _RP2.get("weg") == "auto" else None
                    if not e or time.time() - _RP2["t"] > 7200:
                        raise ValueError("Bitte zuerst eine Route berechnen")
                    if not e.get("fahrbar"):
                        raise ValueError("So kommst du nicht ans Ziel. Bitte ein anderes Ziel oder einen Zwischenstopp wählen.")
                    r = _route_frage(ar.route_body(e.get("plan_id")))
                    if not r["ok"]:
                        raise ValueError(ar.satz(r["grund"]))
                    _ROUTE["t"] = 0
                    return self._send(json.dumps({"ok": True, "weg": "auto", "status": "plant"}), "application/json")
                if not (_CFG.get("planer") and _CFG.get("planer_token")):
                    raise ValueError("Erst mit dem Routenplaner verbinden (Einstellungen → Extras)")
                import route_planer as rp
                tok, w = _CFG["planer_token"], json.loads(raw or "{}")
                if u.path == "/rp/plan":
                    pos = (_STATE.get("latitude"), _STATE.get("longitude")) if _STATE.get("latitude") else None
                    fz = rp.fahrzeug_aus_laden(_LADEN["d"]) if _panoptes_gekoppelt() else None
                    body = rp.anfrage_body(w, pos, _STATE.get("soc"), fz or _planer_profil(tok), _planer_kennung())
                    body = rp.mit_laden(body, (_LADEN["d"] or {}) if _panoptes_gekoppelt() else {})
                    body.update(ausgabe="kompakt", geometrie="kurz")
                    nein = _RP_BREMSE.los()
                    if nein:
                        raise ValueError(nein)
                    try:
                        d = rp.planen_roh(tok, body)
                    finally:
                        _RP_BREMSE.fertig()
                    sn = (str(w.get("start_name") or "") if w.get("start") else "Mein Auto")[:80]
                    zn = str(w.get("ziel_name") or "")[:80]
                    if d.get("vertrag") == planer_ansicht.VERTRAG:
                        e, k = planer_ansicht.ergebnis(d), None
                    else:                                # Planer noch ohne "kompakt": bisherige Kurzform umrechnen
                        k = rp.kurz(d)
                        e = planer_ansicht.aus_alt(k, sn, zn)
                    for o, n in ((e["start"], sn), (e["ziel"], zn)):
                        o["name"] = o.get("name") or n
                    _RP2.clear()
                    _RP2.update(e=e, k=k, start=body["start"], ziel=body["ziel"], fahrzeug=body["fahrzeug"], sn=sn, zn=zn, t=time.time())
                    return self._send(json.dumps({"ok": True, "plan": e, "reicht": planer_ansicht.reicht(e)}, ensure_ascii=False), "application/json")
                if not _RP2.get("e") or time.time() - _RP2["t"] > 7200:
                    raise ValueError("Bitte zuerst eine Route berechnen")
                if not _RP2["e"].get("fahrbar"):
                    raise ValueError("So kommst du nicht ans Ziel. Bitte ein anderes Ziel oder einen Zwischenstopp wählen.")
                if _RP2["e"].get("plan_id"):
                    d = rp.an_auto_plan_id(tok, _RP2["e"]["plan_id"], _planer_kennung())
                else:
                    d = rp.an_auto(tok, rp.fuer_auto(_RP2["k"], _RP2["start"], _RP2["ziel"], _RP2["sn"], _RP2["zn"], _RP2["fahrzeug"]), _planer_kennung())
                _ROUTE["t"] = 0
                return self._send(json.dumps({"ok": True, "gueltig_bis": d.get("gueltig_bis")}), "application/json")
            except ValueError as e:
                return self._send(json.dumps({"ok": False, "error": str(e)[:200]}, ensure_ascii=False), "application/json")
            except Exception as e:
                import route_planer
                return self._send(json.dumps({"ok": False, "error": route_planer.grund(e)}, ensure_ascii=False), "application/json")
        elif u.path == "/route/orte":
            # Ortssuche des Routenplaners (wie die Handy-App): nur der Suchtext geht raus. Mit Planer-Kopplung mit Schluessel,
            # sonst ohne (die Suche ist beim Planer offen) - Nutzer mit gekoppeltem Auto brauchen keine eigene Planer-Kopplung.
            try:
                import route_planer as rp
                tok = _CFG.get("planer_token") if _CFG.get("planer") else ""
                self._send(json.dumps({"ok": True, "orte": rp.orte(tok or "", json.loads(raw or "{}").get("q"))}), "application/json")
            except ValueError as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json")
            except Exception as e:
                import route_planer
                self._send(json.dumps({"ok": False, "error": route_planer.grund(e)}), "application/json")
        elif u.path == "/karten":
            try:
                if not (_CFG.get("planer") and _CFG.get("planer_token")):
                    raise ValueError("Erst mit dem Routenplaner verbinden (Einstellungen → Extras)")
                from planer_bridge import setze_karten
                meine = setze_karten(_CFG["planer_token"], json.loads(raw).get("karten") or [])
                _CFG["planer_karten"] = meine
                save_cfg(_CFG)
                self._send(json.dumps({"ok": True, "meine": meine}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json")
        elif u.path == "/modell3d/farbe":
            try:
                hexf = str(json.loads(raw).get("farbe") or "")
                if not re.fullmatch(r"#[0-9A-Fa-f]{6}", hexf):
                    raise ValueError("Farbe als #RRGGBB")
                _CFG["lackfarbe"] = hexf.upper()
                save_cfg(_CFG)
                self._send(json.dumps({"ok": True, "farbe": _CFG["lackfarbe"]}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:120]}), "application/json")
        elif u.path == "/panoptes/einstellungen":
            # Speichern: nur geaenderte, erlaubte Felder (nurLesendExtern NIE), dann zuruecklesen.
            pv = _panoptes_verbindung()
            try:
                if pv is None:
                    raise ValueError("Panoptes ist nicht gekoppelt")
                import einstellungen
                from panoptes_source import einstellungen_lesen, einstellungen_schreiben
                b = json.loads(raw)
                sprache = b.get("sprache") or "de"
                stand = einstellungen_lesen(pv, sprache)
                body, lokal = einstellungen.vorbereiten(stand["schema"], stand["werte"], b.get("werte") or {},
                                                        b.get("bestaetigt") or [])
                antwort = {"ok": not lokal, "fehler": dict(lokal), "gespeichert": {}}
                if body["werte"]:
                    if b.get("etag") and b["etag"] != (stand["werte"] or {}).get("etag"):
                        antwort = {"ok": False, "grund": "veraltet", "fehler": dict(lokal), "gespeichert": {}}
                    else:
                        r = einstellungen_schreiben(pv, body)
                        if r.get("_status") == 409:
                            antwort = {"ok": False, "grund": "veraltet", "fehler": dict(lokal), "gespeichert": {}}
                        else:
                            antwort = {"ok": bool(r.get("ok")) and not lokal, "gespeichert": r.get("gespeichert") or {},
                                       "fehler": dict(lokal, **(r.get("fehler") or {}))}
                antwort["neu"] = einstellungen_lesen(pv, sprache)        # zuruecklesen
                self._send(json.dumps(antwort), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "grund": str(e)[:160]}), "application/json")
        elif u.path == "/live/umkreis":
            # Live-Belegung fuer die Community-Karte: nur mit Haekchen "Ladesaeulen" und Community-Karte.
            # Der Planer bekommt nur den auf ~5 km gerundeten Kartenmittelpunkt, per POST (kein Log).
            leer = json.dumps({"stationen": [], "live_quellen": []})
            if not _CFG.get("show_chargers") or _kartenquelle() != "community":
                return self._send(leer, "application/json")
            try:
                d = _LIVE.abfrage(json.loads(raw), karten=_CFG.get("planer_karten") or ())
                self._send(json.dumps(d), "application/json")
            except Exception:
                self._send(leer, "application/json")
        elif u.path == "/energy/discover":
            try:
                from device_hub import automatic_lan_network, discover
                payload = json.loads(raw)
                network = payload.get("cidr") or automatic_lan_network()
                found = discover(network)
                self._send(json.dumps({"found": [{k: v for k, v in item.items() if k != "data"} for item in found]}), "application/json")
            except Exception as e:
                self._send(json.dumps({"error": str(e)[:160]}), "application/json", 400)
        elif u.path == "/photo/upload":
            try:
                import base64
                photo = json.loads(raw).get("photo", "")
                if not photo.startswith("data:image/jpeg;base64,"):
                    raise ValueError("Bitte eine normale Bilddatei auswählen")
                content = base64.b64decode(photo.split(",", 1)[1], validate=True)
                if not 100 <= len(content) <= 1_500_000 or not content.startswith(b"\xff\xd8\xff"):
                    raise ValueError("Das Foto ist ungültig oder zu groß")
                CFG_DIR.mkdir(parents=True, exist_ok=True)
                tmp = PHOTO_FILE.with_suffix(".tmp")
                tmp.write_bytes(content)
                os.replace(tmp, PHOTO_FILE)
                _CFG["photo"] = "/photo"
                save_cfg(_CFG)
                self._send(json.dumps({"ok": True}), "application/json")
            except (ValueError, TypeError, json.JSONDecodeError) as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:140]}), "application/json", 400)
        elif u.path == "/vehicles/profiles":
            try:
                from vehicle_profiles import write_profiles
                payload = json.loads(raw)
                profiles = write_profiles(CFG_DIR / "vehicles.json", payload["profiles"])
                self._send(json.dumps({"ok": True, "profiles": profiles}), "application/json")
            except (KeyError, ValueError, TypeError, json.JSONDecodeError) as e:
                self._send(json.dumps({"error": str(e)[:160]}), "application/json", 400)
        elif u.path == "/detect":
            try:
                vs = asyncio.run(_fetch_vehicles(json.loads(raw)))
                if not vs:
                    self._send(json.dumps({"ok": False, "error": "Keine Fahrzeuge gefunden — stimmen Login/Land?"}),
                               "application/json")
                else:
                    self._send(json.dumps({"ok": True, "vehicles": vs}), "application/json")
            except Exception as e:
                blocked = _auth_failure(e)
                if blocked:
                    _STATE["_auth_blocked"] = True
                self._send(json.dumps({"ok": False, "error": _friendly(e),
                                       "auth_blocked": blocked}), "application/json")
        elif u.path == "/ha/suchen":
            # Nur im eigenen Netz: mDNS + homeassistant.local + schon bekannte Adressen
            import ha_finden
            bek = [_CFG.get("pv_url"), _CFG.get("ha_src_url"), _CFG.get("ha_oauth_url"),
                   ("http://%s:8123" % _CFG["ha_host"]) if _CFG.get("ha_host") else ""]
            try:
                self._send(json.dumps(dict(ha_finden.suchen(bek), ok=True)), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": "Suche fehlgeschlagen (%s)" % type(e).__name__}), "application/json")
        elif u.path == "/pv_entities":
            try:
                c = json.loads(raw)
                lst = _ha_power_entities(c["pv_url"], _ha_token(c["pv_url"], c.get("pv_token") or ""))
                self._send(json.dumps({"ok": True, "entities": lst}), "application/json")
            except Exception as e:
                m = str(e)
                if "401" in m or "403" in m:
                    m = "Token abgelehnt — stimmt er? (HA: Profil → Sicherheit → Token erstellen)"
                elif "refused" in m.lower() or "timed out" in m.lower():
                    m = "Kein Kontakt zu Home Assistant — Adresse richtig? (z.B. http://192.168.0.10:8123)"
                self._send(json.dumps({"ok": False, "error": m[:140]}), "application/json")
        elif u.path == "/caps":
            try:
                c = json.loads(raw)
                lst = asyncio.run(_fetch_caps(c, c["vin"]))
                self._send(json.dumps({"ok": True, "features": lst}), "application/json")
            except Exception as e:
                blocked = _auth_failure(e)
                if blocked:
                    _STATE["_auth_blocked"] = True
                self._send(json.dumps({"ok": False, "error": _friendly(e),
                                       "auth_blocked": blocked}), "application/json")
        elif u.path == "/ha_test":
            c = {}
            try:
                c = json.loads(raw or "{}")
                if not str(c.get("ha_host") or "").strip():
                    raise ValueError("leer")
                _ha_test(c)
                self._send(json.dumps({"ok": True}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": _mqtt_fehlertext(e, str(c.get("ha_host") or "").strip(), c.get("ha_port"))}),
                           "application/json")
        elif u.path == "/mqtt/vorschlag":
            try:
                self._send(json.dumps(_mqtt_vorschlag()), "application/json")
            except Exception as e:
                self._send(json.dumps({"quelle": None, "grund": "fehler", "error": type(e).__name__}), "application/json")
        elif u.path == "/haquelle/vorschlag":
            # Assistent: Sensoren in Home Assistant finden und passende vorschlagen (nur lesen)
            try:
                import ha_quelle
                b = json.loads(raw)
                url = (b.get("url") or "").strip() or _CFG.get("ha_src_url", "")
                token = (b.get("token") or "").strip() or _gespeicherter_ha_src_token(url)
                if not (url and token):
                    raise ValueError("Bitte Adresse und Zugriffs-Token eintragen")
                v = ha_quelle.vorschlag(ha_quelle.hole_states(url, token))
                gesp = _CFG.get("ha_src_map") or {}
                for f, x in v.items():
                    if gesp.get(f) and any(k["id"] == gesp[f] for k in x["kandidaten"]):
                        x["wahl"] = gesp[f]          # beim Aendern die eigene Wahl behalten
                self._send(json.dumps({"ok": True, "felder": v}), "application/json")
            except urllib.error.HTTPError as e:
                self._send(json.dumps({"ok": False, "error": "Home Assistant lehnt ab (%s) — Token prüfen" % e.code}),
                           "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": ("Home Assistant nicht erreichbar: %s" % e)[:160]}),
                           "application/json")
        elif u.path == "/einwilligung":
            # Regel 2: Kartenquelle und 3D-Modell ausdruecklich waehlen (einmaliger Hinweis bzw. direkt in der Karte)
            try:
                c = json.loads(raw or "{}")
                if "kartenquelle" in c:
                    if c["kartenquelle"] not in ("keine", "osm", "community"):
                        raise ValueError("unbekannte Kartenquelle")
                    _CFG["kartenquelle"] = c["kartenquelle"]
                    _CFG["karte"] = "community" if c["kartenquelle"] == "community" else "osm"
                if "modell3d" in c:
                    _CFG["modell3d"] = c["modell3d"] is True
                _CFG["einwilligung_stand"] = EINWILLIGUNG_STAND
                save_cfg(_CFG)
                self._send(json.dumps({"ok": True}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:120]}), "application/json")
        elif u.path == "/panoptes/anfrage":
            # Kopplung per Anfrage (KOPPLUNG_ANFRAGE.md v1.1): Pruefzahl zeigen, erlaubt wird in Telegram/Web/Display
            try:
                import panoptes_source as ps
                c = json.loads(raw or "{}")
                url = _mit_schema((c.get("url") or _CFG.get("panoptes_url") or "").strip().rstrip("/"))
                if not url.startswith(("http://", "https://")):
                    raise ValueError("Bitte die Adresse des Autos eintragen (z. B. 192.168.1.50 oder 100.x.x.x)")
                pz, geraet = ps.neue_pruefzahl(), ps.geraetename()
                try:
                    r = ps.kopplung_anfrage(url, geraet, pz)
                except Exception as e:
                    raise ValueError("Panoptes unter dieser Adresse nicht erreichbar (%s). Auto an, Adresse richtig?" % type(e).__name__)
                if not r["ok"]:
                    raise ValueError(_KOPPLUNG_GRUND.get(r["grund"], "Panoptes lehnt die Anfrage ab (%s)" % r["grund"]))
                _PAN_ANFRAGE.update(url=url, id=r["id"], bis=time.time() + 130)
                self._send(json.dumps({"ok": True, "pruefzahl": pz, "geraet": geraet, "webseite": url + "/system.html"}),
                           "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:220]}), "application/json")
        elif u.path == "/panoptes/handy/anfrage":
            # Zum Steuern (Vorheizen, Klima aus, Zusperren) einmal als Fernbedienung koppeln - Erlauben in Panoptes (Telegram/Web/Display)
            try:
                import panoptes_source as ps
                if not _panoptes_gekoppelt():
                    raise ValueError("Erst mit Panoptes verbinden.")
                url = _CFG["panoptes_url"].rstrip("/")
                pz, geraet = ps.neue_pruefzahl(), ps.geraetename()
                try:
                    r = ps.kopplung_anfrage(url, geraet, pz, art="handy")
                except Exception as e:
                    raise ValueError("Panoptes nicht erreichbar (%s)." % type(e).__name__)
                if not r["ok"]:
                    raise ValueError(_KOPPLUNG_GRUND.get(r["grund"], "Panoptes lehnt die Anfrage ab (%s)" % r["grund"]))
                _HANDY_ANFRAGE.update(url=url, id=r["id"], bis=time.time() + 130)
                self._send(json.dumps({"ok": True, "pruefzahl": pz, "geraet": geraet}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:220]}), "application/json")
        elif u.path == "/panoptes/handy/pruefen":
            try:
                import panoptes_source as ps
                v = ps.handy_vorhanden(_CFG["panoptes_url"], _CFG.get("panoptes_jwt", "")) if _panoptes_gekoppelt() else None
                self._send(json.dumps({"ok": True, "vorhanden": v}), "application/json")
            except Exception:
                self._send(json.dumps({"ok": True, "vorhanden": None}), "application/json")
        elif u.path == "/panoptes/handy/status":
            try:
                import panoptes_source as ps
                if not _HANDY_ANFRAGE.get("id"):
                    raise ValueError("Keine offene Anfrage.")
                try:
                    r = ps.kopplung_status(_HANDY_ANFRAGE["url"], _HANDY_ANFRAGE["id"])
                except Exception:
                    r = {"status": "wartet"}
                st = r["status"]
                if st == "wartet" and time.time() > _HANDY_ANFRAGE["bis"]:
                    st = "abgelaufen"
                if st == "erlaubt":
                    _HANDY_ANFRAGE.update(id="")
                    _CFG["panoptes_handy_jwt"] = r["jwt"]
                    save_cfg(_CFG)
                    return self._send(json.dumps({"ok": True, "status": "erlaubt"}), "application/json")
                if st != "wartet":
                    _HANDY_ANFRAGE.update(id="")
                    raise ValueError(_KOPPLUNG_STATUS.get(st, _KOPPLUNG_STATUS["fehler"]))
                self._send(json.dumps({"ok": True, "status": "wartet"}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "status": "fehler", "error": str(e)[:220]}), "application/json")
        elif u.path == "/panoptes/handy/aus":
            self._send(json.dumps(_handy_loesen()), "application/json")
        elif u.path == "/panoptes/anfrage/status":
            try:
                import panoptes_source as ps
                if not _PAN_ANFRAGE.get("id"):
                    raise ValueError("Keine offene Anfrage. Bitte „Mit Panoptes verbinden“ drücken.")
                try:
                    r = ps.kopplung_status(_PAN_ANFRAGE["url"], _PAN_ANFRAGE["id"])
                except Exception:
                    r = {"status": "wartet"}               # kurz nicht erreichbar: weiter warten bis zum Ablauf
                st = r["status"]
                if st == "wartet" and time.time() > _PAN_ANFRAGE["bis"]:
                    st = "abgelaufen"
                if st == "erlaubt":
                    url = _PAN_ANFRAGE["url"]
                    _PAN_ANFRAGE.update(id="")
                    _PAN_TEST.update(url=url, jwt=r["jwt"], verbraucht=True, kopplung_id=r.get("kopplungId", ""), bruecke=None)
                    soc = None
                    try:
                        from panoptes_source import Panoptes
                        soc = (Panoptes(url, "", r["jwt"]).lies() or {}).get("soc")
                    except Exception:
                        pass
                    return self._send(json.dumps({"ok": True, "status": "erlaubt", "soc": soc, "url": url}), "application/json")
                if st != "wartet":
                    _PAN_ANFRAGE.update(id="")
                    raise ValueError(_KOPPLUNG_STATUS.get(st, _KOPPLUNG_STATUS["fehler"]))
                self._send(json.dumps({"ok": True, "status": "wartet"}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "status": "fehler", "error": str(e)[:220]}), "application/json")
        elif u.path == "/planer/verbinden":
            # Mit dem Routenplaner verbinden ohne Abtippen (API §6): Code + Link, Mensch erlaubt auf /ev/verbinden
            try:
                import planer_bridge as pb
                import panoptes_source as ps
                try:
                    r = pb.geraet_start(ps.geraetename())
                except Exception as e:
                    raise ValueError("Routenplaner nicht erreichbar (%s). Später nochmal versuchen." % type(e).__name__)
                _PLANER_NEU.update(poll=r["pollId"], token="", bis=time.time() + r["ablauf_s"])
                self._send(json.dumps({"ok": True, "code": r["code"], "link": r["link"], "ablauf_s": r["ablauf_s"]}),
                           "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:220]}), "application/json")
        elif u.path == "/planer/verbinden/status":
            try:
                import planer_bridge as pb
                if not _PLANER_NEU.get("poll"):
                    raise ValueError("Keine offene Verbindung. Bitte „Mit Routenplaner verbinden“ drücken.")
                try:
                    r = pb.geraet_abholen(_PLANER_NEU["poll"])
                except Exception:
                    r = {"status": "wartet"}
                st = "wartet" if r["status"] == "fehler" else r["status"]
                if st == "wartet" and time.time() > _PLANER_NEU["bis"]:
                    st = "abgelaufen"
                if st == "erlaubt":
                    _PLANER_NEU.update(poll="", token=r["token"])
                    return self._send(json.dumps({"ok": True, "status": "erlaubt"}), "application/json")
                if st != "wartet":
                    _PLANER_NEU.update(poll="")
                    raise ValueError({"abgelehnt": "Auf dem Routenplaner abgelehnt.",
                                      "abgelaufen": "Nicht rechtzeitig bestätigt (10 Minuten). Bitte nochmal verbinden."}
                                     .get(st, "Unerwartete Antwort vom Routenplaner. Bitte nochmal verbinden."))
                self._send(json.dumps({"ok": True, "status": "wartet"}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "status": "fehler", "error": str(e)[:220]}), "application/json")
        elif u.path == "/panoptes/test":
            try:
                from panoptes_source import Panoptes
                c = json.loads(raw or "{}")
                url = (c.get("url") or _CFG.get("panoptes_url") or "").strip()
                code = code_roh = (c.get("code") or _CFG.get("panoptes_code") or "").strip()
                from panoptes_source import aus_kopplungslink, kopplungslink_v2
                from panoptes_source import einmal_zugang_aus_link as ps_einmal
                lk = aus_kopplungslink(code)
                v2 = None if lk else kopplungslink_v2(code)
                if lk:
                    url, code = lk
                if v2 and not v2["code"]:
                    raise ValueError("Dieser Link ist für andere Geräte. Bitte in Panoptes bei „Alles verbinden“ auch das EV-Cockpit auswählen und den neuen Link einfügen.")
                if v2:
                    # U-11: neuer Kopplungslink (QR v2) - wie die Handy-App erst die direkten Adressen aus dem Link probieren
                    code, kandidaten = v2["code"], v2["urls"]
                    if url and _mit_schema(url) not in kandidaten:
                        kandidaten = [_mit_schema(url)] + kandidaten
                    url, pt, st = (kandidaten or [""])[0], None, None
                    for k in kandidaten:
                        url, pt = k, Panoptes(k, code, "")
                        st = pt.lies()
                        if st or pt.code_verbraucht or pt.letzter_fehler in ("kopplung_abgelaufen", "nicht_angemeldet"):
                            break
                    if not st and not (pt and (pt.code_verbraucht or pt.letzter_fehler in ("kopplung_abgelaufen", "nicht_angemeldet"))):
                        # 1.28 (Rest von U-11): kein direkter Weg - wie die Handy-App erst einmal nur ueber die Bruecke koppeln
                        einmal = ps_einmal(code_roh)
                        if not einmal:
                            raise ValueError(PANOPTES_NUR_UNTERWEGS)
                        self._send(json.dumps(_erstkopplung_bruecke(einmal, code, kandidaten)), "application/json")
                        return
                else:
                    url = _mit_schema(url)
                    if not url.startswith(("http://", "https://")):
                        raise ValueError("Bitte die Adresse des Autos eintragen (z. B. 192.168.1.50 oder 100.x.x.x)")
                    pt = Panoptes(url, code, "" if code else _CFG.get("panoptes_jwt", ""))
                    st = pt.lies()
                if not st:
                    if pt.letzter_fehler == "kopplung_abgelaufen":
                        raise ValueError("Kopplung abgelaufen — in Panoptes „Gerät koppeln“ wählen und den neuen Code eintragen")
                    raise ValueError("Keine Antwort mit Daten — Auto an? Adresse und Kopplungs-Code (10 min gültig, einmal verwendbar) richtig?")
                _PAN_TEST.update(url=url, jwt=pt.jwt, verbraucht=pt.code_verbraucht, kopplung_id="", bruecke=None)
                self._send(json.dumps({"ok": True, "soc": st.get("soc"), "url": url}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json")
        elif u.path == "/planer/fahrzeuge":
            try:
                import planer_bridge as pb
                c = json.loads(raw or "{}")
                tok = pb.token_aus_link(c.get("link", "")) or _PLANER_NEU.get("token") or _CFG.get("planer_token", "")
                if not tok:
                    raise ValueError("Bitte zuerst „Mit Routenplaner verbinden“")
                if not pb.pruefe_token(tok):
                    raise ValueError("Der Planer kennt diesen Link nicht - bitte den persönlichen Link aus der E-Mail nehmen")
                liste = pb.fahrzeuge(tok)
                vid = gd.aus_name(c.get("model")) or _variante_id()
                vorschlag = pb.passendes_profil(liste, (gd.variante(vid) or {}).get("name") or c.get("model") or _CFG.get("model"),
                                                float(c.get("battery_kwh") or _CFG.get("battery_kwh") or 0), vid)
                self._send(json.dumps({"ok": True, "fahrzeuge": liste, "vorschlag": vorschlag}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json")
        elif u.path == "/save":
            try:
                c = _save_felder(json.loads(raw))
                quelle = c.get("datenquelle") or "byd"
                if quelle not in ("byd", "ha", "panoptes"):
                    raise ValueError("Unbekannte Datenquelle")
                c["datenquelle"] = quelle
                if c.get("panoptes_url") and c["panoptes_url"] != _CFG.get("panoptes_url"):
                    c["panoptes_url"] = _mit_schema(c["panoptes_url"])      # gespeicherte Adresse bleibt, wie sie ist
                if quelle != "byd" and not c.get("vin"):
                    # Ohne BYD-Konto keine VIN: lokale Zufallskennung (nie eine echte VIN)
                    alt = str(_CFG.get("vin") or "")
                    c["vin"] = alt if alt.startswith("lokal-") else "lokal-" + uuid.uuid4().hex[:10]
                if not c.get("vin"):
                    raise ValueError("VIN fehlt")
                if not c.get("ha_src_token"):
                    c["ha_src_token"] = _gespeicherter_ha_src_token(c.get("ha_src_url") or "")
                if quelle == "ha":
                    if not (c.get("ha_src_url") and c.get("ha_src_token")):
                        raise ValueError("Für Home Assistant bitte Adresse und Zugriffs-Token eintragen")
                    if not (c.get("ha_src_map") or {}).get("soc"):
                        raise ValueError("Bitte in Home Assistant den Sensor für den Akku (%) auswählen")
                if quelle == "panoptes":
                    c["panoptes"] = True
                # Passwortfeld leer gelassen -> gespeichertes Passwort behalten
                if not c.get("password") and _CFG.get("password"):
                    c["password"] = _CFG["password"]
                if not c.get("control_pin") and _CFG.get("control_pin"):
                    c["control_pin"] = _CFG["control_pin"]
                # F-2/F-3: gespeicherte Geheimnisse nur fuer dieselbe Adresse behalten - nie an eine neue schicken
                for geheim, adresse in (("ha_pass", "ha_host"), ("pv_token", "pv_url"),
                                        ("charger_token", "charger_url"), ("panoptes_code", "panoptes_url")):
                    if not c.get(geheim) and _CFG.get(geheim) and _gleiche_adresse(c.get(adresse), _CFG.get(adresse)):
                        c[geheim] = _CFG[geheim]
                if c.get("panoptes_url") == _CFG.get("panoptes_url") and _CFG.get("panoptes_jwt") \
                        and c.get("panoptes_code") == _CFG.get("panoptes_code"):
                    c["panoptes_jwt"] = _CFG["panoptes_jwt"]
                if c.get("panoptes_url") == _CFG.get("panoptes_url"):
                    for k in ("panoptes_kopplung_id", "panoptes_erneuert", "panoptes_handy_jwt"):
                        if _CFG.get(k):
                            c[k] = _CFG[k]
                if c.get("panoptes_url") and c.get("panoptes_url").rstrip("/") == _PAN_TEST.get("url", "").rstrip("/") \
                        and _PAN_TEST.get("jwt"):
                    c["panoptes_jwt"] = _PAN_TEST["jwt"]          # beim Test bzw. per erlaubter Anfrage gekoppelt
                    c["panoptes_erneuert"] = time.time()
                    if _PAN_TEST.get("kopplung_id"):
                        c["panoptes_kopplung_id"] = _PAN_TEST["kopplung_id"]   # zum Widerrufen
                    if _PAN_TEST.get("verbraucht"):
                        c["panoptes_code"] = ""                    # einmal verwendbar - nicht aufheben
                    if _PAN_TEST.get("bruecke"):
                        # 1.28: ueber die Bruecke gekoppelt (Art handy): derselbe Zugang liest und steuert, dazu der eigene Bruecken-Zugang
                        c["panoptes_handy_jwt"] = _PAN_TEST["jwt"]
                        c.update(_PAN_TEST["bruecke"])
                        _PANOPTES["handy_kaputt"] = ""
                if c.get("panoptes") and not (c.get("panoptes_url") and (c.get("panoptes_code") or c.get("panoptes_jwt"))):
                    raise ValueError("Für Panoptes bitte zuerst „Mit Panoptes verbinden“ (oder unter „Erweitert“ den Kopplungs-Code)")
                from planer_bridge import token_aus_link
                link = c.pop("planer_link", "") or ""
                c["planer_token"] = token_aus_link(link) or _PLANER_NEU.get("token") or ("" if link else _CFG.get("planer_token", ""))
                if c.get("planer") and not c["planer_token"]:
                    raise ValueError("Bitte zuerst „Mit Routenplaner verbinden“ (oder unter „Erweitert“ den persönlichen Link)")
                if c.get("kartenquelle") not in ("keine", "osm", "community"):
                    c["kartenquelle"] = "keine"
                c["einwilligung_stand"] = EINWILLIGUNG_STAND          # im Assistenten ausdruecklich gewaehlt
                # Hinweise (Haftung) im ersten Schritt bestaetigt: Version + Zeitpunkt merken
                if c.pop("disclaimer_ok", None) is not True:
                    raise ValueError("Bitte im ersten Schritt die Hinweise bestätigen")
                c["disclaimer_version"] = DISCLAIMER_VERSION
                c["disclaimer_zeit"] = (_CFG.get("disclaimer_zeit") if _CFG.get("disclaimer_version") == DISCLAIMER_VERSION
                                        else None) or time.time()
                # Foto als Datei ablegen (nicht in die config.json quetschen)
                pd = c.pop("photo_data", "") or ""
                if pd.startswith("data:image"):
                    import base64
                    CFG_DIR.mkdir(parents=True, exist_ok=True)
                    PHOTO_FILE.write_bytes(base64.b64decode(pd.split(",", 1)[1]))
                    c["photo"] = "/photo"
                elif PHOTO_FILE.exists():
                    c["photo"] = "/photo"          # vorhandenes Foto behalten
                # Zufalls-ID nur anlegen, wenn wirklich mitgezaehlt werden soll
                if c.get("count_optin"):
                    c["install_id"] = _CFG.get("install_id") or uuid.uuid4().hex[:16]
                else:
                    c.pop("install_id", None)      # Haekchen weg -> ID weg ...
                    if _CFG.get("install_id"):
                        c["_ping_loeschen"] = _CFG["install_id"]   # ... und beim Server loeschen lassen
                if _CFG.get("_ping_loeschen") and not c.get("_ping_loeschen"):
                    c["_ping_loeschen"] = _CFG["_ping_loeschen"]
                # Planer-Kennung des Autos bleibt dieselbe, sonst saehe der Planer nach jedem Speichern
                # ein "neues" Auto. Nur bei anderem Fahrzeug (VIN) eine neue.
                if _CFG.get("planer_auto") and c.get("vin") == _CFG.get("vin"):
                    c["planer_auto"] = _CFG["planer_auto"]
                for k in ABFRAGE_STD:                 # im Cockpit eingestellt, nicht im Assistenten
                    if k in _CFG and k not in c:
                        c[k] = _CFG[k]
                # Akku-kWh: von Hand eingetippt -> bleibt; unveraendert -> Herkunft behalten; sonst Listenwert
                if c.pop("battery_kwh_hand", False):
                    c["battery_quelle"] = "manuell"
                elif abs(float(c.get("battery_kwh") or 0) - float(_CFG.get("battery_kwh") or 0)) < 0.05 \
                        and _CFG.get("battery_quelle"):
                    for k in ("battery_quelle", "battery_schaetzung", "battery_nenn"):
                        if _CFG.get(k) is not None:
                            c[k] = _CFG[k]
                else:
                    c.pop("battery_quelle", None)
                for k in ("ha_refresh", "ha_oauth_url", "ha_client_id"):   # 'Mit Home Assistant anmelden' behalten
                    if _CFG.get(k) and k not in c:
                        c[k] = _CFG[k]
                c.pop("auth_blocked", None)       # bewusstes Speichern erlaubt genau einen neuen Versuch
                gleiches_auto = c.get("vin") == _CFG.get("vin")
                # In die bestehende Config mischen: was das Formular nicht kennt (lackfarbe, evcc_steuern, sentry_sec,
                # _last_ping ...) bleibt. Bewusst entfernte Schluessel bleiben entfernt.
                weg = {k for k in ("install_id", "battery_quelle", "auth_blocked") if k not in c}
                if "battery_quelle" in weg:
                    weg |= {"battery_schaetzung", "battery_nenn"}
                c = dict({k: v for k, v in _CFG.items() if k not in weg}, **c)
                save_cfg(c)
                load_cfg()
                _zugang_sichern()
                _STATE.clear()
                if gleiches_auto:                   # letzte bekannte Werte (mit ihrem Alter) statt leerer Seite
                    _STATE.update({k: v for k, v in load_cache().items() if v is not None})
                nutzer_aktion(auch_cloud=True)      # und gleich neu beim Auto nachfragen
                threading.Thread(target=ping_optin, daemon=True).start()
                self._send(json.dumps({"ok": True}), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:160]}), "application/json")
        elif u.path == "/cmd":
            nutzer_aktion()
            a = (urllib.parse.parse_qs(u.query).get("a") or [""])[0]
            if a in ERLAUBTE_BEFEHLE and a not in NIE:     # Aufsperren gibt es nie (Alfred, 21.10.)
                try:
                    wunsch = float((urllib.parse.parse_qs(u.query).get("t") or [""])[0] or 0) or None
                except ValueError:
                    wunsch = None
                _run_cmd(a, wunsch if a in ("heat", "heat_defrost") else None)
                self._send(json.dumps({"ok": True}), "application/json")
            else:
                self._send(json.dumps({"ok": False}), "application/json")
        elif u.path == "/logout":
            try:
                self._send(json.dumps(_abmelden(), ensure_ascii=False), "application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)[:120]}), "application/json")
        else:
            self._send(json.dumps({"ok": False}), "application/json", 404)


# Speicherzustaende mit Zugangs- oder Fahrzeugdaten; beim Abmelden zurueck auf den Stand direkt nach dem Start
_LEER = {n: copy.deepcopy(globals()[n]) for n in (
    "_CFG", "_STATE", "_MSG", "_BILD_URLS", "_PANOPTES", "_PANOPTES_K", "_PAN_TEST", "_HANDY_ANFRAGE", "_PAN_ANFRAGE", "_PLANER_NEU",
    "_BR", "_QR_ANFRAGE", "_UPD", "_LETZT", "_LADEN", "_NACHFRAGE", "_VORSCHAU", "_CAMPING", "_ROUTE", "_PAN_ID", "_RP2", "_PROFIL",
    "_TARIF", "_BILD", "_HA_ANMELDUNG", "_WB_VOM_AUTO", "_TAKT")}


def _abmelden():
    """Alles vergessen: Schluesselbund, Dateien, Arbeitsspeicher. -> {ok, fehler: [nicht geloescht], bleibt: [von hier nicht loeschbar]}"""
    global _HA_ZUGANG, _PLANER
    import abmelden
    import geheim
    import ladenachfrage
    import panoptes_source as ps
    alt = dict(_CFG)
    bleibt = abmelden.bleibt(alt)
    kennung = alt.get("install_id") or alt.get("_ping_loeschen")
    if kennung and not _ping_id_loeschen(kennung):
        bleibt.append(abmelden.PING_BLEIBT)
    with _SPEICHER_LOCK:                                  # kein Faden schreibt dazwischen
        for t in threading.enumerate():
            if t is not threading.current_thread():
                _ABGEMELDET.add(t)
        for n, leer in _LEER.items():
            globals()[n].clear()
            globals()[n].update(copy.deepcopy(leer))
        ladenachfrage._CACHE.clear()
        ps._STUFE_CACHE.update(t=0.0, url="", ok=False)
        _HA_ZUGANG = None
        if _PLANER is not None:
            _PLANER = type(_PLANER)(speicher=(_PLANER.laden, _PLANER.speichern))
        _weg_einrichten()                                 # ohne Zugang: Bruecken-Sitzung zu
        fehler = abmelden.dateien_loeschen(CFG_DIR)
        fehler += ["Schlüsselbund: " + k for k in geheim.alles_loeschen(_profil_id())]
    cli, _HA["cli"], _HA["ok"] = _HA["cli"], None, False
    if cli is not None:
        try:
            cli.loop_stop()
            cli.disconnect()
        except Exception:
            pass
    return {"ok": not fehler, "fehler": fehler, "bleibt": bleibt}


def main():
    global BIND
    load_cfg()
    # Haekchen "auch im Heimnetz" aus dem Assistenten; ENV schlaegt alles (fuer NAS/Profis)
    if not os.environ.get("EVCOCKPIT_BIND"):
        BIND = "0.0.0.0" if _CFG.get("lan") else "127.0.0.1"
    threading.Thread(target=_poller, daemon=True).start()
    threading.Thread(target=ping_optin, daemon=True).start()   # tut nichts ohne Einwilligung
    threading.Thread(target=_price_loop, daemon=True).start()  # tut nichts ohne Haekchen
    import wallbox_quellen as _wq
    if _wb_modelle_cache().exists():
        _wq.CACHE = _wb_modelle_cache()                     # 1.29: Modellliste vom Auto, sonst die mitgelieferte
    threading.Thread(target=_wb_hinweis_pruefen, daemon=True).start()   # einmal: Wallbox in HA zu sehen? nur lesend
    threading.Thread(target=_sentry_loop, daemon=True).start() # tut nichts ohne Haekchen
    threading.Thread(target=_charger_loop, daemon=True).start()# tut nichts ohne Haekchen
    threading.Thread(target=_ha_loop, daemon=True).start()     # tut nichts ohne Haekchen
    threading.Thread(target=_pv_loop, daemon=True).start()     # tut nichts ohne Haekchen
    threading.Thread(target=_update_loop, daemon=True).start() # tut nichts ohne Haekchen
    threading.Thread(target=_planer_loop, daemon=True).start() # tut nichts ohne Haekchen
    local = "http://127.0.0.1:%d/" % WEBPORT
    print("=" * 60, flush=True)
    print("  EV-Cockpit laeuft:   " + local, flush=True)
    if BIND == "0.0.0.0":
        # F-1: andere Geraete brauchen den Zugangsschluessel - Link steht nur in diesem Fenster und im Cockpit
        print("  Tablet/Handy im WLAN: " + _lan_link(), flush=True)
        print("  (Der Link enthaelt deinen Zugangsschluessel - nicht weitergeben.)", flush=True)
    print("  Deine Daten liegen auf DIESEM Rechner. Weiter gibt das Cockpit nur, was du angehakt hast.", flush=True)
    if not _CFG.get("vin"):
        print("  -> Der Browser oeffnet sich, der Assistent fuehrt dich durch.", flush=True)
    print("  Beenden: dieses Fenster schliessen (oder Strg+C)", flush=True)
    print("=" * 60, flush=True)
    try:
        server = ThreadingHTTPServer((BIND, WEBPORT), H)
    except OSError:
        # F-5: Port belegt - meist laeuft das Cockpit schon. Klarer Satz statt Python-Fehlertext.
        print("", flush=True)
        print("  Das EV-Cockpit laeuft schon (oder ein anderes Programm nutzt Port %d)." % WEBPORT, flush=True)
        print("  Oeffne im Browser: " + local, flush=True)
        print("  Anderen Port waehlen: Umgebungsvariable EVCOCKPIT_PORT, z. B. 8100.", flush=True)
        try:
            import webbrowser
            webbrowser.open(local)
        except Exception:
            pass
        try:
            input("  Zum Schliessen Enter druecken ... ")
        except Exception:
            pass
        return
    try:
        import webbrowser
        import zugang
        webbrowser.open(zugang.link(local, _zugang_schluessel()))   # F-1: Browser bekommt das Zugangs-Cookie
    except Exception:
        pass
    server.serve_forever()


if __name__ == "__main__":
    main()
