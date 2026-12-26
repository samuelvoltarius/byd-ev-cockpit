# -*- coding: utf-8 -*-
"""Clips am PC auswerten: Ordner oder SD-Karte mit Panoptes-Aufnahmen einlesen, filtern, Parkplaetze zusammenfassen, kopieren.

Grundregeln (test_clips_archiv.py prueft sie):
- Quelle nur lesen. Dieses Modul oeffnet Dateien im geoeffneten Ordner ausschliesslich zum Lesen; es loescht, verschiebt und
  aendert dort nichts. Geschrieben wird nur beim Kopieren, nur in den Zielordner, nie ueber eine vorhandene Datei.
- Der Zielordner darf nicht im geoeffneten Ordner und nicht im App-Ordner (Panoptes/SurfMate) der Karte liegen.
- Der Browser kennt nur Kennungen (Hash). Pfade kommen immer aus dem eigenen Verzeichnis, Verknuepfungen werden nicht verfolgt.
- Nichts geht ins Netz, nichts wird gespeichert (Verzeichnis nur im Speicher). Koordinaten bleiben hier: die Seite bekommt nur
  "Parkplatz 3" und den Ortsnamen, den das Auto schon dazugeschrieben hat.

Dateien, wie Panoptes sie schreibt (Zeit im Namen = Ortszeit des Autos):
  event_JJJJMMTT_HHMMSS.mp4       Waechter          cam[N]_... Fahrt     proximity_... Annaeherung   ereignis_... Bremsen/Stoss
  replay_... Rueckblick           dvr_... Dashcam   verbunden_... zusammengefuegt      (jeweils auch mit _2, _3 am Ende)
  <stamm>.json                    Erkanntes (events, actors, stats), Standort (geo), Halt (parkingSessionId), Vorschaubild
  <stamm>.ausloeser.json          warum ein Ereignis-Clip entstand (bremsen, stoss, schleudern, ueberschlag ...)
  <stamm>.jpg, <stamm>.srt        Vorschaubild, Untertitel
"""
import filecmp
import hashlib
import json
import math
import os
import re
import secrets
import shutil
import stat
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

NAME = re.compile(r"(cam\d{0,3}|event|proximity|ereignis|replay|dvr|verbunden)_(\d{8})_(\d{6})(?:_\d{1,4})?\.mp4", re.ASCII)
ARTEN = {"event": "waechter", "cam": "fahrt", "proximity": "annaeherung", "ereignis": "ereignis", "replay": "rueckblick",
         "dvr": "dashcam", "verbunden": "verbunden"}
KLASSEN = {"person": "person", "vehicle": "auto", "car": "auto", "bike": "rad", "animal": "tier"}
AUSLOESER = ("bremsen", "stoss", "bewegung", "person", "manuell", "sonstiges", "schleudern", "ueberschlag")
WAS = ("person", "auto", "rad", "tier", "stoss", "bremsen", "schleudern")
KAMERAS = ("front", "right", "rear", "left")
APP_ORDNER = ("panoptes", "surfmate")
BEGLEIT = (".json", ".ausloeser.json", ".srt", ".jpg")

MAX_CLIPS = 50000
MAX_TIEFE = 8
MAX_ORDNER = 20000
MAX_JSON = 8 * 1024 * 1024
MAX_BILD = 4 * 1024 * 1024
RADIUS_M = 80.0             # so weit streut GPS an einem Stellplatz; naeher zusammen = derselbe Parkplatz
MAX_UNGENAU_M = 150.0
SEITE = 60


class Fehler(Exception):
    """Erwartbarer Fehler; str(e) ist ein Textschluessel (clips.f.*)."""


# ---------------------------------------------------------------- kleine Leser fuer fremde Daten
def _dict(v):
    return v if isinstance(v, dict) else {}


def _liste(v):
    return v if isinstance(v, list) else []


def _zahl(v, von, bis):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        v = float(v)
    except OverflowError:
        return None
    return v if math.isfinite(v) and von <= v <= bis else None


def _anzahl(v):
    z = _zahl(v, 0, 9999)
    return int(z) if z is not None else 0


def _text(v, n):
    return re.sub(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]+", " ", v).strip()[:n] if isinstance(v, str) else ""


def json_lesen(pfad, grenze=MAX_JSON):
    """dict, None (gibt es nicht) oder False (kaputt, zu gross, nicht lesbar). Wirft nie."""
    try:
        with open(pfad, "rb") as f:
            b = f.read(grenze + 1)
    except FileNotFoundError:
        return None
    except OSError:
        return False
    if len(b) > grenze:
        return False
    try:
        d = json.loads(b.decode("utf-8-sig", "replace"))
    except (ValueError, RecursionError):
        return False
    return d if isinstance(d, dict) else False


def name_lesen(name):
    """(Art, Zeit als datetime) aus dem Dateinamen oder None."""
    m = NAME.fullmatch(name)
    if not m:
        return None
    try:
        zeit = datetime.strptime(m.group(2) + m.group(3), "%Y%m%d%H%M%S")
    except ValueError:
        return None
    return ARTEN["cam" if m.group(1).startswith("cam") else m.group(1)], zeit


# ---------------------------------------------------------------- Begleitdaten auswerten (rein)
def _klassen(side):
    """Was im Bild war - dieselbe Regel wie die Aufnahmen-Liste im Auto: geparkte Autos und ferne Fehltreffer zaehlen nicht,
    stehende Personen schon. Alte Dateien ohne "actors": die Zaehler aus "stats" bzw. die Arten in "events"."""
    aus = set()
    actors = side.get("actors")
    if isinstance(actors, list):
        for a in actors[:500]:
            a = _dict(a)
            c = str(a.get("class") or "").lower()
            starr = a.get("isStaticForTimeline", a.get("isStatic")) is True
            if (starr and c != "person") or a.get("lowConfFarNotice") is True:
                continue
            aus.add(KLASSEN.get(c))
    else:
        st = _dict(side.get("stats"))
        aus |= {k for f, k in KLASSEN.items() if _anzahl(st.get(f))}
        aus |= {KLASSEN.get(str(_dict(e).get("type") or _dict(e).get("class") or "").lower()) for e in _liste(side.get("events"))[:5000]}
    st = _dict(side.get("stats"))
    aus |= {k for f, k in (("personCount", "person"), ("vehicleCount", "auto"), ("bikeCount", "rad"), ("animalCount", "tier"))
            if _anzahl(st.get(f))}
    return aus - {None}


def _punkt(geo):
    """(lat, lng) des ersten brauchbaren Standorts oder None."""
    for k in ("start", "peak", "end"):
        p = _dict(geo.get(k))
        la, ln = _zahl(p.get("lat"), -90, 90), _zahl(p.get("lng"), -180, 180)
        if la is None or ln is None or (abs(la) < 0.001 and abs(ln) < 0.001):
            continue
        if (_zahl(p.get("accuracy"), 0, 1e9) or 0) > MAX_UNGENAU_M:
            continue
        return la, ln
    return None


def _ortsname(geo):
    p = _dict(geo.get("place"))
    teil, stadt = _text(p.get("district"), 80), _text(p.get("city"), 80)
    if teil and stadt and teil != stadt:
        return "%s, %s" % (teil, stadt)
    return teil or stadt or _text(p.get("displayName"), 80)


def auswerten(name, groesse, side, ausl):
    """Ein Clip als Eintrag. Felder mit _ davor bleiben auf dem Server. side/ausl: Ergebnis von json_lesen."""
    art, zeit = name_lesen(name)
    s, a = _dict(side), _dict(ausl)
    st, geo = _dict(s.get("stats")), _dict(s.get("geo"))
    was = _klassen(s)
    grund = a.get("art") if a.get("art") in AUSLOESER else ""
    if grund in ("stoss", "bremsen"):
        was.add(grund)
    elif grund in ("schleudern", "ueberschlag"):
        was.add("schleudern")
    elif grund == "person":
        was.add("person")
    dauer = _zahl(s.get("durationMs"), 1, 6 * 3600 * 1000)
    kmh = _zahl(a.get("kmh"), 0, 399)
    halt = s.get("parkingSessionId")
    return {"name": name, "art": art, "zeit": zeit.isoformat(), "groesse": groesse, "was": [w for w in WAS if w in was],
            "personen": _anzahl(st.get("personCount")), "autos": _anzahl(st.get("vehicleCount")),
            "schwere": {"ALERT": 1, "CRITICAL": 2}.get(st.get("peakSeverity"), 0),
            "nah": st.get("peakProximity") in ("CLOSE", "VERY_CLOSE"),
            "dauer": int(dauer / 1000 + .5) if dauer else None, "grund": grund, "kmh": round(kmh) if kmh is not None else None,
            "ort": _ortsname(geo), "platz": "", "leer": groesse < 1024, "daten_kaputt": side is False or ausl is False,
            "_punkt": _punkt(geo), "_halt": halt if isinstance(halt, str) and re.fullmatch(r"[A-Za-z0-9_\-]{1,64}", halt) else "",
            "_bild": s.get("heroThumbnail") if isinstance(s.get("heroThumbnail"), str) else ""}


# ---------------------------------------------------------------- Parkplaetze (rein)
def abstand_m(a, b):
    """Meter zwischen zwei (lat, lng)."""
    la1, la2 = math.radians(a[0]), math.radians(b[0])
    dl = math.radians(b[1] - a[1])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dl / 2) ** 2
    return 12742000.0 * math.asin(min(1.0, math.sqrt(h)))


def plaetze_bilden(clips):
    """Waechter-Clips (das Auto stand) zu Stellplaetzen zusammenfassen; traegt clip["platz"] ein und gibt die Liste zurueck.
    Clips ohne Standort bekommen den Platz ihres Halts (parkingSessionId). Besuch = ein Halt, ohne Halt-Kennung ein Kalendertag."""
    zeile = 0.001                                                    # Breitengrad-Streifen, rund 111 m (groesser als der Radius)
    streifen, gruppen, je_halt = {}, [], {}
    stand = [c for c in clips if c["art"] == "waechter"]
    for c in sorted(stand, key=lambda c: (c["zeit"], c["name"])):
        c["platz"] = ""
        p = c["_punkt"]
        if not p:
            continue
        z = math.floor(p[0] / zeile)
        beste = min(((abstand_m(p, g["m"]), i, g) for dz in (-1, 0, 1) for i, g in enumerate(streifen.get(z + dz, ()))),
                    default=None, key=lambda t: t[:2])
        if beste and beste[0] <= RADIUS_M:
            g = beste[2]
        else:
            g = {"m": p, "clips": []}
            gruppen.append(g)
            streifen.setdefault(z, []).append(g)
        g["clips"].append(c)
        if c["_halt"]:
            je_halt.setdefault(c["_halt"], g)
    for c in stand:
        if not c["_punkt"] and c["_halt"] in je_halt:
            je_halt[c["_halt"]]["clips"].append(c)
    plaetze = []
    for g in gruppen:
        cs = g["clips"]
        mit = {c["zeit"][:10] for c in cs if c["_halt"]}
        besuche = {c["_halt"] for c in cs if c["_halt"]} | {c["zeit"][:10] for c in cs if not c["_halt"]} - mit
        orte = Counter(c["ort"] for c in cs if c["ort"])
        plaetze.append({"ort": orte.most_common(1)[0][0] if orte else "", "clips": len(cs), "besuche": len(besuche),
                        "personen": sum("person" in c["was"] for c in cs),
                        "erster": min(c["zeit"] for c in cs), "letzter": max(c["zeit"] for c in cs), "_c": cs})
    plaetze.sort(key=lambda p: (-p["besuche"], -p["clips"], p["erster"]))
    for nr, p in enumerate(plaetze, 1):
        p["id"], p["nr"] = "p%d" % nr, nr
        for c in p.pop("_c"):
            c["platz"] = p["id"]
    return plaetze


# ---------------------------------------------------------------- Filtern (rein)
_TAG, _UHR = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII), re.compile(r"([01]\d|2[0-3]):[0-5]\d", re.ASCII)


def filtern(clips, was=(), art="", ort="", von="", bis="", uvon="", ubis=""):
    """was: eines davon genuegt. ort: "p3" (Parkplatz), "o:Name", "ohne". von/bis: Tag. uvon/ubis: Uhrzeit, auch ueber Mitternacht.
    Unbrauchbare Werte gelten als nicht gesetzt."""
    was = {w for w in was if w in WAS}
    von, bis = (x if _TAG.fullmatch(x or "") else "" for x in (von, bis))
    uvon, ubis = (x if _UHR.fullmatch(x or "") else "" for x in (uvon, ubis))
    a, b = uvon or "00:00", ubis or "24:00"
    aus = []
    for c in clips:
        tag, uhr = c["zeit"][:10], c["zeit"][11:16]
        if was and not was.intersection(c["was"]) or art and c["art"] != art or von and tag < von or bis and tag > bis:
            continue
        if (uvon or ubis) and not ((a <= uhr <= b) if a <= b else (uhr >= a or uhr <= b)):
            continue
        if ort and not (not c["ort"] and not c["platz"] if ort == "ohne" else c["ort"] == ort[2:] if ort.startswith("o:") else c["platz"] == ort):
            continue
        aus.append(c)
    return aus


def oeffentlich(c):
    return {k: v for k, v in c.items() if not k.startswith("_")}


# ---------------------------------------------------------------- Pfade
def _echt(p):
    return os.path.normcase(os.path.realpath(p))


def liegt_in(pfad, ordner):
    """True, wenn pfad (nach Aufloesen aller Verknuepfungen) der Ordner selbst ist oder darin liegt."""
    p, o = _echt(pfad), _echt(ordner)
    return p == o or p.startswith(o.rstrip(os.sep) + os.sep)


def schutzbereich(wurzel):
    """Der App-Ordner der Karte, wenn der geoeffnete Ordner darin liegt, sonst der geoeffnete Ordner selbst."""
    w = oben = os.path.realpath(wurzel)
    while os.path.dirname(w) != w:
        if os.path.basename(w).lower() in APP_ORDNER:
            oben = w
        w = os.path.dirname(w)
    return oben


def ordner_pruefen(pfad):
    """Vollstaendiger Pfad eines vorhandenen Ordners oder Fehler."""
    pfad = str(pfad or "").strip().strip('"')
    if re.fullmatch(r"[A-Za-z]:", pfad):
        pfad += os.sep
    if not pfad or "\x00" in pfad or not os.path.isabs(pfad) or not os.path.isdir(pfad):
        raise Fehler("clips.f.ordner")
    return os.path.normpath(pfad)


def _verknuepfung(e):
    """Symlink oder Windows-Junction: beides nie verfolgen (kann aus dem Ordner hinaus oder im Kreis fuehren)."""
    if e.is_symlink():
        return True
    tag = getattr(e.stat(follow_symlinks=False), "st_reparse_tag", 0)
    return bool(tag) and tag == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", -1)


def _uebergehen(name):
    return name.startswith((".", "$")) or name.lower() in ("system volume information", "lost.dir")


def laufwerke():
    """Eingebaute und steckbare Laufwerke. Netzlaufwerke nicht: ein schlafender Server wuerde die Seite aufhalten."""
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        maske = k.GetLogicalDrives()
        alle = ["%s:\\" % chr(65 + i) for i in range(26) if maske >> i & 1]
        return [d for d in alle if k.GetDriveTypeW(ctypes.c_wchar_p(d)) in (2, 3) and os.path.isdir(d)]
    aus = ["/"]
    for basis in ("/media", "/run/media", "/mnt", "/Volumes"):
        try:
            for e in sorted(os.scandir(basis), key=lambda e: e.name):
                if e.is_dir():
                    aus.append(e.path)
                    if basis in ("/media", "/run/media"):            # /media/<benutzer>/<karte>
                        aus += sorted(x.path for x in os.scandir(e.path) if x.is_dir())
        except OSError:
            pass
    return aus


def vorschlaege(wurzeln=None):
    """App-Ordner mit Aufnahmen, die auf einem Laufwerk direkt in der obersten Ebene liegen."""
    aus = []
    for w in laufwerke() if wurzeln is None else wurzeln:
        for n in ("Panoptes", "SurfMate"):
            p = os.path.join(w, n)
            if any(os.path.isdir(os.path.join(p, u)) for u in ("surveillance", "recordings", "proximity")):
                aus.append(p)
    return aus


def unterordner(pfad):
    """Zum Durchklicken: nur Ordnernamen, keine Dateien. Leerer Pfad = Laufwerke."""
    if not str(pfad or "").strip():
        return {"pfad": "", "eltern": None, "ordner": [{"name": p, "pfad": p} for p in laufwerke()]}
    p = ordner_pruefen(pfad)
    namen = []
    try:
        with os.scandir(p) as it:
            for e in it:
                try:
                    if not _uebergehen(e.name) and e.is_dir(follow_symlinks=False) and not _verknuepfung(e):
                        namen.append(e.name)
                except OSError:
                    continue
                if len(namen) >= 2000:
                    break
    except OSError:
        raise Fehler("clips.f.lesen")
    eltern = os.path.dirname(p)
    return {"pfad": p, "eltern": "" if eltern == p else eltern,
            "ordner": [{"name": n, "pfad": os.path.join(p, n)} for n in sorted(namen, key=str.lower)]}


def kopierziel():
    """Vorschlag fuer den Zielordner (wird erst beim Kopieren angelegt)."""
    heim = os.path.expanduser("~")
    for n in ("Videos", "Movies"):
        if os.path.isdir(os.path.join(heim, n)):
            heim = os.path.join(heim, n)
            break
    return os.path.join(heim, "Panoptes-Clips")


# ---------------------------------------------------------------- MP4 kurz ansehen
def mp4_pruefen(pfad):
    """{"spielbar": True/False, "codec": "h264"/"h265"/""}. Liest nur Kaestchen-Koepfe und das Inhaltsverzeichnis (moov), nie das Bild."""
    aus = {"spielbar": False, "codec": ""}
    try:
        ende = os.path.getsize(pfad)
        with open(pfad, "rb") as f:
            pos, ftyp = 0, False
            for _ in range(1000):
                f.seek(pos)
                k = f.read(16)
                if len(k) < 8:
                    break
                n, typ, kopf = int.from_bytes(k[:4], "big"), k[4:8], 8
                if n == 1 and len(k) == 16:
                    n, kopf = int.from_bytes(k[8:], "big"), 16
                elif n == 0:
                    n = ende - pos
                if n < kopf or pos + n > ende:                       # abgeschnitten (Karte gezogen, Strom weg)
                    break
                ftyp |= typ == b"ftyp"
                if typ == b"moov":
                    f.seek(pos + kopf)
                    m = f.read(min(n - kopf, 32 * 1024 * 1024))
                    aus["spielbar"] = ftyp and b"trak" in m
                    aus["codec"] = "h265" if b"hvc1" in m or b"hev1" in m else "h264" if b"avc1" in m or b"avc3" in m else ""
                    break
                pos += n
    except OSError:
        pass
    return aus


# ---------------------------------------------------------------- Das geoeffnete Archiv
class Archiv:
    """Ein geoeffneter Ordner. Einlesen und Kopieren laufen im Hintergrund; das Verzeichnis wird erst fertig ausgetauscht."""

    def __init__(self):
        self._schloss = threading.RLock()
        self._lauf = 0                          # zaehlt hoch; ein alter Lauf merkt daran, dass er aufhoeren soll
        self._leeren()
        self.kopie = {"laeuft": False}
        self._kopie_stopp = threading.Event()

    def _leeren(self):
        self.wurzel, self.clips, self.plaetze, self._id = "", [], [], {}
        self.stand = {"laeuft": False, "gefunden": 0, "gelesen": 0, "fertig": False, "fehler": "", "gekuerzt": False,
                      "nicht_lesbar": 0}

    # ---- Einlesen
    def oeffnen(self, pfad, warten=False):
        p = ordner_pruefen(pfad)
        with self._schloss:
            self._lauf += 1
            lauf = self._lauf
            self._leeren()
            self.wurzel, self.stand["laeuft"] = p, True
        t = threading.Thread(target=self._einlesen, args=(p, lauf, self.stand), daemon=True)
        t.start()
        if warten:
            t.join()

    def schliessen(self):
        with self._schloss:
            self._lauf += 1
            self._leeren()

    def _einlesen(self, wurzel, lauf, stand):
        try:
            funde = self._suchen(wurzel, lauf, stand)
            if funde is None:
                return

            def lesen(f):
                if self._lauf != lauf:
                    return None
                rel, groesse, da = f
                ordner, name = os.path.split(os.path.join(wurzel, rel))
                stamm = name[:-4]
                try:
                    c = auswerten(name, groesse, *(json_lesen(os.path.join(ordner, stamm + e)) if stamm + e in da else None
                                                   for e in (".json", ".ausloeser.json")))
                except Exception:                                     # ein kaputter Clip haelt nie den ganzen Ordner auf
                    c = auswerten(name, groesse, False, None)
                b = c["_bild"] if c["_bild"] in da and c["_bild"].lower().endswith(".jpg") else stamm + ".jpg"
                c["_bild"] = os.path.join(os.path.dirname(rel), b) if b in da else ""
                c["bild"] = bool(c["_bild"])
                c["ordner"] = os.path.dirname(rel).replace(os.sep, "/")
                c["_rel"], c["id"] = rel, hashlib.sha256(rel.encode("utf-8", "surrogatepass")).hexdigest()[:16]
                stand["gelesen"] += 1                                 # nur Anzeige, Genauigkeit unwichtig
                return c

            with ThreadPoolExecutor(6) as pool:
                clips = [c for c in pool.map(lesen, funde) if c]
            clips.sort(key=lambda c: (c["zeit"], c["name"], c["ordner"]), reverse=True)
            plaetze = plaetze_bilden(clips)
            with self._schloss:
                if self._lauf == lauf:
                    self.clips, self.plaetze, self._id = clips, plaetze, {c["id"]: c for c in clips}
                    stand.update(laeuft=False, fertig=True, gelesen=len(clips))
        except Exception as e:
            print("Clips einlesen:", type(e).__name__)
            stand.update(laeuft=False, fehler="clips.f.lesen")

    def _suchen(self, wurzel, lauf, stand):
        """[(relativer Pfad, Groesse, Dateinamen im selben Ordner)]"""
        funde, stapel, ordner = [], [("", 0)], 0
        while stapel:
            rel, tiefe = stapel.pop()
            if self._lauf != lauf:
                return None
            ordner += 1
            if ordner > MAX_ORDNER:
                stand["gekuerzt"] = True
                break
            clips, da = [], set()
            try:
                with os.scandir(os.path.join(wurzel, rel)) as it:
                    for e in it:
                        try:
                            if _verknuepfung(e):
                                continue
                            if e.is_dir(follow_symlinks=False):
                                if not _uebergehen(e.name):
                                    if tiefe < MAX_TIEFE:
                                        stapel.append((os.path.join(rel, e.name), tiefe + 1))
                                    else:
                                        stand["gekuerzt"] = True
                            elif e.is_file(follow_symlinks=False):
                                if e.name.endswith((".json", ".jpg", ".srt")):
                                    da.add(e.name)
                                elif name_lesen(e.name):
                                    clips.append((os.path.join(rel, e.name), e.stat(follow_symlinks=False).st_size))
                        except OSError:
                            stand["nicht_lesbar"] += 1
            except OSError:
                if not rel:
                    raise
                stand["nicht_lesbar"] += 1
            funde += [(r, g, da) for r, g in clips]
            stand["gefunden"] = len(funde)
            if len(funde) >= MAX_CLIPS:
                stand["gekuerzt"] = True
                return funde[:MAX_CLIPS]
        return funde

    # ---- Abfragen
    def lage(self):
        """Stand samt Auswahl fuer die Filter."""
        with self._schloss:
            d = dict(self.stand, ordner=self.wurzel, kopie=dict(self.kopie))
            if not self.stand["fertig"]:
                return d
            arten, was = Counter(c["art"] for c in self.clips), Counter(w for c in self.clips for w in c["was"])
            d.update(anzahl=len(self.clips), groesse=sum(c["groesse"] for c in self.clips), arten=arten, was=was,
                     orte=[{"name": n, "clips": z} for n, z in Counter(c["ort"] for c in self.clips if c["ort"]).most_common(200)],
                     ohne_ort=sum(not c["ort"] and not c["platz"] for c in self.clips), plaetze=self.plaetze,
                     von=self.clips[-1]["zeit"][:10] if self.clips else "", bis=self.clips[0]["zeit"][:10] if self.clips else "")
            return d

    def suche(self, seite=1, nur_ids=False, **f):
        with self._schloss:
            clips = self.clips
        treffer = filtern(clips, **f)
        d = {"treffer": len(treffer), "groesse": sum(c["groesse"] for c in treffer)}
        if nur_ids:
            return dict(d, ids=[c["id"] for c in treffer])
        seite = max(1, seite)
        return dict(d, seite=seite, seiten=-(-len(treffer) // SEITE), clips=[oeffentlich(c) for c in treffer[(seite - 1) * SEITE:seite * SEITE]])

    def _pfad(self, cid, feld="_rel"):
        """Pfad zu einer Kennung; None, wenn unbekannt, weg oder inzwischen eine Verknuepfung nach draussen."""
        with self._schloss:
            c, wurzel = self._id.get(cid), self.wurzel
        if not c or not c.get(feld):
            return None
        p = os.path.join(wurzel, c[feld])
        try:
            if os.path.islink(p) or not os.path.isfile(p) or not liegt_in(p, wurzel):
                return None
        except OSError:
            return None
        return p

    def video(self, cid):
        return self._pfad(cid)

    def bild(self, cid):
        """Vorschaubild als Bytes oder None (fehlt, zu gross, kein JPEG)."""
        p = self._pfad(cid, "_bild")
        if not p:
            return None
        try:
            with open(p, "rb") as f:
                b = f.read(MAX_BILD + 1)
        except OSError:
            return None
        return b if b[:3] == b"\xff\xd8\xff" and len(b) <= MAX_BILD else None

    def details(self, cid):
        """Ein Clip samt Zeitleiste (Sekunden im Video) und Zustand der Datei."""
        with self._schloss:
            c = self._id.get(cid)
        if not c:
            raise Fehler("clips.f.weg")
        p = self._pfad(cid)
        if not p:
            raise Fehler("clips.f.weg")
        side, marken = json_lesen(p[:-4] + ".json") if not os.path.islink(p[:-4] + ".json") else None, []
        for e in _liste(_dict(side).get("events"))[:20000]:
            e = _dict(e)
            k = KLASSEN.get(str(e.get("type") or "").lower())
            s, z = _zahl(e.get("start"), 0, 6 * 3600000), _zahl(e.get("end"), 0, 6 * 3600000)
            if k and s is not None:
                marken.append({"was": k, "von": round(s / 1000, 1), "bis": round(max(s, z or s) / 1000, 1),
                               "kameras": [x for x in KAMERAS if x in _liste(e.get("cameras"))]})
                if len(marken) >= 300:
                    break
        return dict(oeffentlich(c), marken=marken, **mp4_pruefen(p))

    # ---- Kopieren
    def kopieren(self, ids, ziel, begleit=False, warten=False):
        """Kopiert die Auswahl im Hintergrund. Nie ueberschreiben, nie in den Quellbereich."""
        ids = list(dict.fromkeys(i for i in _liste(ids) if isinstance(i, str)))
        with self._schloss:
            if self.kopie.get("laeuft"):
                raise Fehler("clips.f.kopie_laeuft")
            auswahl, wurzel = [(i, self._id[i]) for i in ids if i in self._id], self.wurzel
            if not auswahl:
                raise Fehler("clips.f.nichts")
            ziel = str(ziel or "").strip().strip('"')
            if not ziel or "\x00" in ziel or not os.path.isabs(ziel):
                raise Fehler("clips.f.ziel")
            ziel = os.path.normpath(ziel)
            if liegt_in(ziel, schutzbereich(wurzel)):
                raise Fehler("clips.f.ziel_quelle")
            if not os.path.isdir(ziel):
                try:
                    os.mkdir(ziel)                                    # hoechstens eine Ebene, Tippfehler legen keinen Baum an
                except OSError:
                    raise Fehler("clips.f.ziel")
            summe = sum(c["groesse"] for _i, c in auswahl)
            try:
                if shutil.disk_usage(ziel).free < summe + 50 * 1024 * 1024:
                    raise Fehler("clips.f.platz")
            except OSError:
                raise Fehler("clips.f.ziel")
            self._kopie_stopp.clear()
            self.kopie = k = {"laeuft": True, "anzahl": len(auswahl), "fertig": 0, "kopiert": 0, "schon_da": 0, "fehlgeschlagen": [],
                              "bytes": 0, "summe": summe, "ziel": ziel, "abgebrochen": False, "fehler": ""}
            quellen = [(c["name"], self._pfad(i)) for i, c in auswahl]
        t = threading.Thread(target=self._kopie_lauf, args=(quellen, ziel, begleit is True, k), daemon=True)
        t.start()
        if warten:
            t.join()

    def kopie_abbrechen(self):
        self._kopie_stopp.set()

    def _kopie_lauf(self, quellen, ziel, begleit, k):
        try:
            for name, p in quellen:
                if self._kopie_stopp.is_set():
                    k["abgebrochen"] = True
                    break
                try:
                    if not p:
                        raise FileNotFoundError
                    neu = _gruppe_kopieren(p, ziel, begleit, self._kopie_stopp, k)
                    k["kopiert" if neu else "schon_da"] += 1
                except _Abbruch:
                    k["abgebrochen"] = True
                    break
                except OSError as e:
                    if len(k["fehlgeschlagen"]) < 200:
                        k["fehlgeschlagen"].append(name)
                    if e.errno == 28 or getattr(e, "winerror", 0) == 112:          # Datentraeger voll
                        k["fehler"] = "clips.f.platz"
                        break
                k["fertig"] += 1
        except Exception as e:
            print("Clips kopieren:", type(e).__name__)
            k["fehler"] = "clips.f.kopie"
        finally:
            k["laeuft"] = False


class _Abbruch(Exception):
    pass


def _gruppe_kopieren(quelle, ziel, begleit, stopp, k):
    """Ein Clip (mit Begleitdateien) unter gleichem Namen; ist der im Ziel anders belegt, mit _2, _3 ... False = schon alles da."""
    stamm = quelle[:-4]
    teile = [(quelle, ".mp4")]
    if begleit:
        teile += [(stamm + e, e) for e in BEGLEIT if os.path.isfile(stamm + e) and not os.path.islink(stamm + e)]
    basis = os.path.join(ziel, os.path.basename(stamm))
    for n in range(1, 1000):
        neu = basis + ("" if n == 1 else "_%d" % n)
        offen = [(q, neu + e) for q, e in teile if not os.path.lexists(neu + e)]
        belegt = [(q, neu + e) for q, e in teile if os.path.lexists(neu + e)]
        if all(os.path.isfile(z) and filecmp.cmp(q, z, shallow=False) for q, z in belegt):
            break
    else:
        raise OSError("kein freier Name")
    for q, z in offen:
        _datei_kopieren(q, z, stopp, k)
    return bool(offen)


def _datei_kopieren(quelle, ziel, stopp, k):
    """Quelle nur lesen; erst <name>.<zufall>.teil neu anlegen, dann umbenennen ohne zu ueberschreiben."""
    teil = "%s.%s.teil" % (ziel, secrets.token_hex(4))
    n = 0
    with open(quelle, "rb") as f:
        st = os.fstat(f.fileno())
        with open(teil, "xb") as g:
            try:
                while True:
                    if stopp.is_set():
                        raise _Abbruch
                    b = f.read(1024 * 1024)
                    if not b:
                        break
                    g.write(b)
                    n += len(b)
                    k["bytes"] += len(b)
                g.flush()
                os.fsync(g.fileno())
                if n != st.st_size or os.path.getsize(teil) != n:
                    raise OSError("unvollstaendig")
            except BaseException:
                g.close()
                os.unlink(teil)                                       # nur die eben selbst angelegte Teildatei
                raise
    try:
        os.utime(teil, ns=(st.st_atime_ns, st.st_mtime_ns))
    except OSError:
        pass
    try:
        if os.name == "nt":
            os.rename(teil, ziel)                                     # Windows: scheitert, wenn es das Ziel schon gibt
        else:
            try:
                os.link(teil, ziel)                                   # scheitert ebenso; danach nur den zweiten Namen entfernen
                os.unlink(teil)
            except FileExistsError:
                raise
            except OSError:                                           # Dateisystem ohne harte Links (FAT, exFAT)
                if os.path.lexists(ziel):
                    raise FileExistsError(ziel)
                os.rename(teil, ziel)
    except OSError:
        if os.path.lexists(teil):
            os.unlink(teil)
        raise


# ---------------------------------------------------------------- Range (Springen im Video)
def bereich(kopf, groesse):
    """'bytes=a-b' -> (von, bis einschliesslich), None = ganze Datei, False = nicht erfuellbar (416)."""
    m = re.fullmatch(r"bytes=(\d{0,18})-(\d{0,18})", (kopf or "").strip(), re.ASCII)
    if not m or not (m.group(1) or m.group(2)):
        return None
    if not m.group(1):
        n = min(int(m.group(2)), groesse)
        return (groesse - n, groesse - 1) if n else False
    a, b = int(m.group(1)), int(m.group(2)) if m.group(2) else groesse - 1
    if m.group(2) and b < a:
        return None
    return (a, min(b, groesse - 1)) if a < groesse else False
