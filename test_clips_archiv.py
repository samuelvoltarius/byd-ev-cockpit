# -*- coding: utf-8 -*-
"""Clips am PC: Einlesen, Filter, Parkplaetze, Kopieren, Webwege. Alle Dateien sind kuenstlich, Standorte erfunden (mitten im Meer).

Wichtigste Zusage: Im geoeffneten Ordner wird nie geschrieben, umbenannt oder geloescht. Geprueft auf zwei Wegen: Abbild vorher/nachher
(Inhalt und Zeitstempel) und ein Mithoerer auf alle Dateizugriffe des Python-Laufs."""
import hashlib
import http.client
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import ThreadingHTTPServer
from unittest import mock

import clips_archiv as ca
import clips_seite as cs
import evcockpit as ev
import textschluessel as ts
import zugang

JPG = b"\xff\xd8\xff\xe0" + b"kuenstlich" * 20

# ---- Mithoerer: jeder schreibende Dateizugriff unterhalb von WACHE["ordner"] landet in WACHE["funde"]
WACHE = {"ordner": None, "funde": []}


def _mithoerer(ereignis, args):
    o = WACHE["ordner"]
    if not o or ereignis not in ("open", "os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.utime", "os.truncate", "os.chmod", "os.link", "os.symlink"):
        return
    if ereignis == "open":
        modus, flags = args[1], args[2] or 0
        if not (set(modus or "") & set("wax+") or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)):
            return
    for a in args[:2] if ereignis in ("os.rename", "os.link", "os.symlink") else args[:1]:
        if isinstance(a, str) and os.path.normcase(os.path.abspath(a)).startswith(o):
            WACHE["funde"].append((ereignis, a))


sys.addaudithook(_mithoerer)


def kasten(typ, inhalt=b""):
    return struct.pack(">I", 8 + len(inhalt)) + typ + inhalt


def mp4(codec=b"avc1", fuellung=2000, moov=True):
    return kasten(b"ftyp", b"isom0000") + kasten(b"mdat", b"\x00" * fuellung) + (kasten(b"moov", kasten(b"trak", codec)) if moov else b"")


def side(lat=None, lng=None, person=0, auto=0, halt=None, ort=None, **mehr):
    d = {"version": 3, "durationMs": 12400, "events": [], "actors": [],
         "stats": {"motion": 1, "personCount": person, "vehicleCount": auto, "peakSeverity": "ALERT" if person else "NOTICE"}}
    if person:
        d["actors"].append({"class": "person", "isStaticForTimeline": False, "cameras": ["front"]})
        d["events"].append({"start": 2000, "end": 5000, "type": "person", "cameras": ["front", "left"]})
    if auto:
        d["actors"].append({"class": "vehicle", "isStaticForTimeline": False})
    if lat is not None:
        d["geo"] = {"start": {"lat": lat, "lng": lng, "accuracy": 8.0}}
    if ort:
        d.setdefault("geo", {})["place"] = {"city": ort}
    if halt:
        d["parkingSessionId"] = halt
    d.update(mehr)
    return d


class Basis(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="evc-clips-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.karte = os.path.join(self.tmp, "karte", "Panoptes")
        self.ziel = os.path.join(self.tmp, "ziel")
        os.makedirs(self.karte)
        os.mkdir(self.ziel)

    def lege(self, rel, inhalt=None):
        p = os.path.join(self.karte, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(mp4() if inhalt is None else inhalt if isinstance(inhalt, bytes) else json.dumps(inhalt).encode("utf-8"))
        return p

    def auf(self, pfad=None):
        a = ca.Archiv()
        a.oeffnen(pfad or self.karte, warten=True)
        self.assertTrue(a.stand["fertig"], a.stand)
        return a

    def abbild(self):
        aus = {}
        for w, _o, ds in os.walk(self.karte):
            for d in ds:
                p = os.path.join(w, d)
                with open(p, "rb") as f:
                    aus[p] = (hashlib.sha256(f.read()).hexdigest(), os.stat(p).st_mtime_ns)
        return aus

    def wache(self):
        WACHE.update(ordner=os.path.normcase(os.path.abspath(self.karte)), funde=[])
        self.addCleanup(WACHE.update, ordner=None)


class Einlesen(Basis):
    def test_dateinamen(self):
        for n, art in (("event_20300102_030405.mp4", "waechter"), ("cam_20300102_030405.mp4", "fahrt"), ("cam2_20300102_030405_3.mp4", "fahrt"),
                       ("proximity_20300102_030405.mp4", "annaeherung"), ("ereignis_20300102_030405.mp4", "ereignis"),
                       ("replay_20300102_030405.mp4", "rueckblick"), ("dvr_20300102_030405.mp4", "dashcam"), ("verbunden_20300102_030405_2.mp4", "verbunden")):
            self.assertEqual(ca.name_lesen(n)[0], art, n)
            self.assertEqual(ca.name_lesen(n)[1].isoformat(), "2030-01-02T03:04:05")
        for n in ("urlaub.mp4", "event_20301302_030405.mp4", "event_20300102_990405.mp4", "event_20300102_030405.mp4.tmp", "event_20300102_030405.mp4\n",
                  "event_20300102_030405.broken", "xevent_20300102_030405.mp4", "event_٢٠٣٠٠١٠٢_030405.mp4"):
            self.assertIsNone(ca.name_lesen(n), n)

    def test_felder_und_keine_koordinaten_nach_aussen(self):
        self.lege("surveillance/event_20300102_030405.mp4")
        self.lege("surveillance/event_20300102_030405.json", side(1.5, -30.5, person=2, auto=1, ort="Musterstadt", halt="h1", heroThumbnail="event_20300102_030405.jpg"))
        self.lege("surveillance/event_20300102_030405.jpg", JPG)
        a = self.auf()
        d = a.suche()
        c = d["clips"][0]
        self.assertEqual((c["art"], c["was"], c["personen"], c["dauer"], c["ort"], c["bild"], c["schwere"]),
                         ("waechter", ["person", "auto"], 2, 12, "Musterstadt", True, 1))
        alles = json.dumps([d, a.lage(), a.details(c["id"])])
        for geheim in ("30.5", '"lat"', '"lng"', "_punkt", "_rel"):
            self.assertNotIn(geheim, alles)
        self.assertEqual(a.bild(c["id"]), JPG)
        self.assertEqual(a.details(c["id"])["marken"], [{"was": "person", "von": 2.0, "bis": 5.0, "kameras": ["front", "left"]}])

    def test_geparkte_autos_zaehlen_nicht_stehende_personen_schon(self):
        s = {"actors": [{"class": "vehicle", "isStaticForTimeline": True}, {"class": "bike", "lowConfFarNotice": True}, {"class": "person", "isStatic": True}]}
        self.assertEqual(ca.auswerten("event_20300102_030405.mp4", 9999, s, None)["was"], ["person"])
        alt = {"version": 2, "stats": {"person": 0, "car": 3, "motion": 5}}                       # alte Datei ohne actors
        self.assertEqual(ca.auswerten("event_20300102_030405.mp4", 9999, alt, None)["was"], ["auto"])
        self.assertEqual(ca.auswerten("event_20300102_030405.mp4", 9999, {"events": [{"t": 1, "class": "person"}]}, None)["was"], ["person"])

    def test_ausloeser(self):
        self.lege("ereignis/ereignis_20300102_030405.mp4")
        self.lege("ereignis/ereignis_20300102_030405.ausloeser.json", {"v": 1, "zeit": 1, "art": "stoss", "kmh": 31.6})
        self.lege("ereignis/ereignis_20300103_030405.mp4")
        self.lege("ereignis/ereignis_20300103_030405.ausloeser.json", {"v": 1, "zeit": 1, "art": "<b>", "kmh": "schnell"})
        neu, alt = self.auf().suche()["clips"]
        self.assertEqual((alt["was"], alt["grund"], alt["kmh"]), (["stoss"], "stoss", 32))
        self.assertEqual((neu["was"], neu["grund"], neu["kmh"]), ([], "", None))

    def test_kaputte_dateien_halten_nichts_auf(self):
        kaputt = {1: b"", 2: b"{", 3: b"\xff\xfe\x00", 4: b"[1,2]", 5: b"[" * 200000, 6: b'{"stats":[],"actors":{"a":1},"geo":"x","events":7,"durationMs":1e999}',
                  7: b'{"actors":[null,3,{"class":["x"]}],"geo":{"start":{"lat":"47","lng":true}},"parkingSessionId":{"a":1},"heroThumbnail":[1]}',
                  8: b'{"durationMs":' + b"9" * 5000 + b"}", 9: b'{"geo":{"start":{"lat":NaN,"lng":Infinity},"place":[]},"stats":{"personCount":-4}}'}
        for i, b in kaputt.items():
            self.lege("s/event_2030010%d_000000.mp4" % i, b"" if i == 1 else None)
            self.lege("s/event_2030010%d_000000.json" % i, b)
            self.lege("s/event_2030010%d_000000.ausloeser.json" % i, b)
        a = self.auf()
        clips = a.suche()["clips"]
        self.assertEqual(len(clips), 9)
        for c in clips:
            self.assertEqual((c["was"], c["platz"], c["dauer"]), ([], "", None), c["name"])
            a.details(c["id"])
        self.assertTrue(all(c["daten_kaputt"] for c in clips if c["zeit"][8:10] in ("01", "02", "03", "04", "05")))
        self.assertTrue(clips[-1]["leer"])

    def test_mp4_pruefen(self):
        def p(b):
            return ca.mp4_pruefen(self.lege("x.bin", b))
        self.assertEqual(p(mp4()), {"spielbar": True, "codec": "h264"})
        self.assertEqual(p(mp4(b"hvc1")), {"spielbar": True, "codec": "h265"})
        for b in (b"", b"kein video" * 50, mp4(moov=False), mp4()[:-5], kasten(b"ftyp") + b"\x00\x00\x00\x03moov", b"\x00\x00\x00\x01ftyp" + b"\xff" * 8):
            self.assertFalse(p(b)["spielbar"], b[:20])
        self.assertFalse(ca.mp4_pruefen(os.path.join(self.tmp, "fehlt"))["spielbar"])

    def test_ordner_eingaben(self):
        for x in (None, "", "karte", "..", "a\x00b", os.path.join(self.tmp, "fehlt"), 7):
            with self.assertRaises(ca.Fehler):
                ca.ordner_pruefen(x)
        self.assertEqual(ca.ordner_pruefen(' "%s" ' % self.karte), self.karte)
        self.assertEqual(ca.vorschlaege([os.path.dirname(self.karte)]), [])                  # Ordner heisst nur so
        os.mkdir(os.path.join(self.karte, "surveillance"))
        self.assertEqual(ca.vorschlaege([os.path.dirname(self.karte), self.tmp]), [self.karte])
        self.assertEqual([o["name"] for o in ca.unterordner(os.path.dirname(self.karte))["ordner"]], ["Panoptes"])

    def test_neuer_ordner_ersetzt_den_alten_lauf(self):
        self.lege("event_20300102_030405.mp4")
        a = self.auf()
        alt = a.clips[0]["id"]
        a.oeffnen(self.ziel, warten=True)
        self.assertEqual((a.clips, a.video(alt)), ([], None))
        a.schliessen()
        self.assertEqual(a.lage()["ordner"], "")


class Ausbruch(Basis):
    def test_nur_eigene_kennungen(self):
        self.lege("event_20300102_030405.mp4")
        geheim = os.path.join(self.tmp, "geheim.mp4")
        with open(geheim, "wb") as f:
            f.write(mp4())
        a = self.auf()
        for x in ("", "..", "../geheim.mp4", "..%2fgeheim.mp4", geheim, "event_20300102_030405.mp4", None, "0" * 16):
            self.assertIsNone(a.video(x), x)
            self.assertIsNone(a.bild(x), x)
            with self.assertRaises(ca.Fehler):
                a.details(x)

    def test_vorschaubild_nur_aus_demselben_ordner(self):
        with open(os.path.join(self.tmp, "karte", "fremd.jpg"), "wb") as f:
            f.write(JPG)
        for i, b in enumerate(("../fremd.jpg", "..\\fremd.jpg", os.path.join(self.tmp, "karte", "fremd.jpg"), "event_20300101_000000.json", "x/../../fremd.jpg")):
            self.lege("event_2030010%d_000000.mp4" % (i + 1))
            self.lege("event_2030010%d_000000.json" % (i + 1), side(heroThumbnail=b))
        a = self.auf()
        for c in a.clips:
            self.assertFalse(c["bild"])
            self.assertIsNone(a.bild(c["id"]))

    def test_kein_jpeg_wird_nicht_als_bild_ausgeliefert(self):
        self.lege("event_20300102_030405.mp4")
        self.lege("event_20300102_030405.jpg", b"<script>alert(1)</script>")
        a = self.auf()
        self.assertIsNone(a.bild(a.clips[0]["id"]))

    def verknuepfe(self, ziel, name):
        if os.name == "nt":                                          # Junction geht ohne Sonderrechte
            r = subprocess.run(["cmd", "/c", "mklink", "/J", name, ziel], capture_output=True, stdin=subprocess.DEVNULL)
            if r.returncode:
                self.skipTest("mklink geht hier nicht")
        else:
            os.symlink(ziel, name)

    def test_verknuepfungen_werden_nicht_verfolgt(self):
        draussen = os.path.join(self.tmp, "draussen")
        os.mkdir(draussen)
        with open(os.path.join(draussen, "event_20300109_000000.mp4"), "wb") as f:
            f.write(mp4())
        self.lege("s/event_20300102_030405.mp4")
        self.verknuepfe(draussen, os.path.join(self.karte, "raus"))
        self.verknuepfe(self.karte, os.path.join(self.karte, "s", "kreis"))
        a = self.auf()
        self.assertEqual([c["name"] for c in a.clips], ["event_20300102_030405.mp4"])
        # Ordner nach dem Einlesen gegen eine Verknuepfung nach draussen getauscht: Kennung liefert nichts mehr
        shutil.rmtree(os.path.join(draussen, "x"), True)
        with open(os.path.join(draussen, "event_20300102_030405.mp4"), "wb") as f:
            f.write(mp4())
        os.rename(os.path.join(self.karte, "s"), os.path.join(self.karte, "s_alt"))
        self.verknuepfe(draussen, os.path.join(self.karte, "s"))
        self.assertIsNone(a.video(a.clips[0]["id"]))

    def test_ziel_nie_bei_den_originalen(self):
        self.lege("surveillance/event_20300102_030405.mp4")
        os.mkdir(os.path.join(self.karte, "recordings"))
        a = self.auf(os.path.join(self.karte, "surveillance"))
        ids = [a.clips[0]["id"]]
        for z in (self.karte, os.path.join(self.karte, "surveillance"), os.path.join(self.karte, "recordings"), os.path.join(self.karte, "neu"),
                  os.path.join(self.ziel, "..", "karte", "Panoptes", "neu")):
            with self.assertRaises(ca.Fehler) as f:
                a.kopieren(ids, z, warten=True)
            self.assertEqual(str(f.exception), "clips.f.ziel_quelle")
        self.verknuepfe(self.karte, os.path.join(self.tmp, "schleichweg"))
        with self.assertRaises(ca.Fehler):
            a.kopieren(ids, os.path.join(self.tmp, "schleichweg"), warten=True)
        self.assertFalse(os.path.exists(os.path.join(self.karte, "neu")))
        for z in ("", "ziel", None, os.path.join(self.tmp, "a", "b", "c"), "x\x00y"):
            with self.assertRaises(ca.Fehler):
                a.kopieren(ids, z, warten=True)
        with self.assertRaises(ca.Fehler):
            a.kopieren(["../x", 5, None], self.ziel, warten=True)


class OriginaleBleiben(Basis):
    def fuellen(self):
        for i in range(1, 6):
            s = "surveillance/event_2030010%d_030405" % i
            self.lege(s + ".mp4", mp4(fuellung=3000 + i))
            self.lege(s + ".json", side(2.0, -30.0, person=1))
            self.lege(s + ".jpg", JPG)
            self.lege(s + ".srt", b"1\n")

    def test_alles_benutzen_nichts_veraendert(self):
        self.fuellen()
        vorher = self.abbild()
        self.wache()
        a = self.auf()
        ids = a.suche(nur_ids=True)["ids"]
        for i in ids:
            a.details(i)
            self.assertTrue(a.bild(i))
            self.assertTrue(a.video(i))
        a.kopieren(ids, self.ziel, True, warten=True)
        self.assertEqual((a.kopie["kopiert"], a.kopie["fehlgeschlagen"], a.kopie["laeuft"]), (5, [], False))
        a.kopieren(ids, self.ziel, True, warten=True)                                     # zweites Mal: alles schon da
        self.assertEqual((a.kopie["kopiert"], a.kopie["schon_da"]), (0, 5))
        a.schliessen()
        self.assertEqual(WACHE["funde"], [])
        self.assertEqual(self.abbild(), vorher)
        self.assertEqual(len(os.listdir(self.ziel)), 20)
        for p, (summe, zeit) in vorher.items():
            k = os.path.join(self.ziel, os.path.basename(p))
            with open(k, "rb") as f:
                self.assertEqual(hashlib.sha256(f.read()).hexdigest(), summe)

    def test_mithoerer_hoert_wirklich_mit(self):
        self.wache()
        p = self.lege("probe.txt", b"x")
        os.rename(p, p + "2")
        os.remove(p + "2")
        self.assertEqual({f[0] for f in WACHE["funde"]} & {"open", "os.rename", "os.remove"}, {"open", "os.rename", "os.remove"})

    def test_ohne_begleitdaten_nur_das_video(self):
        self.fuellen()
        a = self.auf()
        a.kopieren([a.clips[0]["id"]], self.ziel, warten=True)
        self.assertEqual(os.listdir(self.ziel), ["event_20300105_030405.mp4"])

    def test_vorhandenes_im_ziel_bleibt(self):
        self.fuellen()
        z = os.path.join(self.ziel, "event_20300105_030405.mp4")
        with open(z, "wb") as f:
            f.write(b"etwas anderes")
        a = self.auf()
        a.kopieren([a.clips[0]["id"]], self.ziel, True, warten=True)
        with open(z, "rb") as f:
            self.assertEqual(f.read(), b"etwas anderes")
        self.assertEqual(sorted(os.listdir(self.ziel)), ["event_20300105_030405.mp4"] + ["event_20300105_030405_2" + e for e in (".jpg", ".json", ".mp4", ".srt")])

    def test_abbruch_und_fehler_lassen_keine_reste(self):
        self.fuellen()
        vorher = self.abbild()
        a = self.auf()
        a._kopie_stopp = mock.Mock(is_set=mock.Mock(side_effect=[False, False, True]), clear=lambda: None)
        a.kopieren([a.clips[0]["id"]], self.ziel, warten=True)
        self.assertTrue(a.kopie["abgebrochen"])
        self.assertEqual(os.listdir(self.ziel), [])
        a._kopie_stopp = threading.Event()
        with mock.patch.object(ca.os, "fsync", side_effect=OSError(28, "voll")):
            a.kopieren(a.suche(nur_ids=True)["ids"], self.ziel, warten=True)
        self.assertEqual((a.kopie["fehler"], a.kopie["laeuft"]), ("clips.f.platz", False))
        self.assertEqual(os.listdir(self.ziel), [])
        self.assertEqual(self.abbild(), vorher)

    def test_zu_wenig_platz(self):
        self.fuellen()
        a = self.auf()
        with mock.patch.object(ca.shutil, "disk_usage", return_value=mock.Mock(free=1000)), self.assertRaises(ca.Fehler) as f:
            a.kopieren([a.clips[0]["id"]], self.ziel, warten=True)
        self.assertEqual(str(f.exception), "clips.f.platz")

    def test_karte_abgezogen(self):
        self.fuellen()
        a = self.auf()
        cid = a.clips[0]["id"]
        os.rename(self.karte, self.karte + "_weg")
        self.assertIsNone(a.video(cid))
        with self.assertRaises(ca.Fehler):
            a.details(cid)
        a.kopieren([cid], self.ziel, warten=True)
        self.assertEqual((a.kopie["kopiert"], len(a.kopie["fehlgeschlagen"])), (0, 1))


def clip(name="event_20300102_120000.mp4", **k):
    return ca.auswerten(name, 5000, side(**k), None)


class FilterUndPlaetze(unittest.TestCase):
    def test_filter(self):
        cs_ = [clip("event_20300101_233000.mp4", person=1, ort="A"), clip("event_20300102_003000.mp4", auto=1, ort="B"),
               clip("cam_20300102_120000.mp4"), clip("event_20300103_120000.mp4", person=1, auto=1)]

        def f(**k):
            return [cs_.index(c) for c in ca.filtern(cs_, **k)]
        self.assertEqual(f(), [0, 1, 2, 3])
        self.assertEqual(f(was=["person"]), [0, 3])
        self.assertEqual(f(was=["person", "auto"]), [0, 1, 3])
        self.assertEqual(f(was=["quatsch"]), [0, 1, 2, 3])
        self.assertEqual(f(art="fahrt"), [2])
        self.assertEqual(f(ort="o:A"), [0])
        self.assertEqual(f(ort="ohne"), [2, 3])
        self.assertEqual(f(von="2030-01-02", bis="2030-01-02"), [1, 2])
        self.assertEqual(f(uvon="22:00", ubis="06:00"), [0, 1])                     # ueber Mitternacht
        self.assertEqual(f(uvon="12:00"), [0, 2, 3])
        self.assertEqual(f(ubis="06:00"), [1])
        self.assertEqual(f(von="gestern", uvon="25:99"), [0, 1, 2, 3])

    def test_plaetze(self):
        m = 1 / 111195.0                                                            # ein Meter in Breitengrad
        c = [clip("event_20300101_080000.mp4", lat=1.0, lng=-30.0, halt="h1", ort="Musterstadt", person=1),
             clip("event_20300101_090000.mp4", lat=1.0 + 40 * m, lng=-30.0, halt="h1", ort="Musterstadt"),
             clip("event_20300101_100000.mp4", halt="h1"),                          # ohne Standort, aber derselbe Halt
             clip("event_20300105_080000.mp4", lat=1.0 - 60 * m, lng=-30.0, halt="h2", ort="Musterstadt"),
             clip("event_20300106_080000.mp4", lat=1.0, lng=-30.0),                 # ohne Halt: Kalendertag zaehlt
             clip("event_20300107_080000.mp4", lat=1.0 + 300 * m, lng=-30.0),       # 300 m weiter: anderer Platz
             clip("cam_20300107_090000.mp4", lat=1.0, lng=-30.0),                   # Fahrt: kein Parkplatz
             clip("event_20300108_080000.mp4")]
        p = ca.plaetze_bilden(c)
        self.assertEqual([(x["id"], x["clips"], x["besuche"], x["personen"], x["ort"]) for x in p], [("p1", 5, 3, 1, "Musterstadt"), ("p2", 1, 1, 0, "")])
        self.assertEqual([x["platz"] for x in c], ["p1", "p1", "p1", "p1", "p1", "p2", "", ""])
        self.assertNotIn("m", p[0])

    def test_standorte_die_keine_sind(self):
        for k in ({"lat": 0.0, "lng": 0.0}, {"lat": 91, "lng": 5}, {"lat": True, "lng": 1}, {"lat": "1", "lng": "2"}):
            self.assertIsNone(clip(**k)["_punkt"], k)
        s = side(1.0, 2.0)
        s["geo"]["start"]["accuracy"] = 900
        self.assertIsNone(ca.auswerten("event_20300102_120000.mp4", 1, s, None)["_punkt"])

    def test_datumsgrenze(self):
        self.assertLess(ca.abstand_m((1.0, 179.9999), (1.0, -179.9999)), 30)

    def test_range(self):
        for k, soll in ((None, None), ("", None), ("bytes=0-", (0, 99)), ("bytes=10-19", (10, 19)), ("bytes=90-500", (90, 99)), ("bytes=-10", (90, 99)),
                        ("bytes=-500", (0, 99)), ("bytes=100-", False), ("bytes=-0", False), ("bytes=9-3", None), ("bytes=1-2,5-6", None), ("bytes=-", None), ("zeilen=1-2", None)):
            self.assertEqual(ca.bereich(k, 100), soll, k)
        self.assertEqual(ca.bereich("bytes=0-", 0), False)


class Gross(Basis):
    def test_viele_clips(self):
        """4000 Clips mit Begleitdaten: vollstaendig, seitenweise, Suche schnell (grosszuegige Grenze fuer langsame Testrechner)."""
        b = mp4(fuellung=1100)
        for i in range(4000):
            s = "s%d/event_2030%02d%02d_%02d%02d00" % (i % 4, 1 + i // 700, 1 + i // 28 % 25, i % 24, i // 24 % 60)
            self.lege("%s_%d.mp4" % (s, i % 1000), b)
            self.lege("%s_%d.json" % (s, i % 1000), side(1.0 + (i % 37) * 0.01, -30.0, person=i % 2))
        a = self.auf()
        n = len(a.clips)
        self.assertGreater(n, 3900)
        self.assertEqual(len(a.plaetze), 37)
        t = time.perf_counter()
        for _ in range(10):
            d = a.suche(was=["person"], uvon="22:00", ubis="05:00")
        self.assertLess((time.perf_counter() - t) / 10, 0.5)
        self.assertLessEqual(len(d["clips"]), ca.SEITE)
        self.assertLess(len(json.dumps(d)), 60000)
        gesehen = [c["id"] for s in range(1, a.suche()["seiten"] + 1) for c in a.suche(s)["clips"]]
        self.assertEqual((len(gesehen), len(set(gesehen))), (n, n))
        self.assertEqual(gesehen, a.suche(nur_ids=True)["ids"])

    def test_obergrenze_wird_gesagt(self):
        for i in range(5):
            self.lege("event_2030010%d_000000.mp4" % (i + 1))
        with mock.patch.object(ca, "MAX_CLIPS", 3):
            a = self.auf()
        self.assertEqual((len(a.clips), a.stand["gekuerzt"]), (3, True))


class Webwege(Basis):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port, cls.key = cls.srv.server_address[1], ev._zugang_schluessel()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def setUp(self):
        super().setUp()
        self.addCleanup(cs.ARCHIV.schliessen)

    def ruf(self, weg, body=None, key=True, **kopf):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        k = {"Host": "127.0.0.1:%d" % self.port}
        if key:
            k[zugang.KOPF] = self.key
        k.update({a.replace("_", "-"): b for a, b in kopf.items()})
        c.request("GET" if body is None else "POST", weg, None if body is None else json.dumps(body), k)
        r = c.getresponse()
        b = r.read()
        c.close()
        return r, b

    def test_ablauf(self):
        inhalt = mp4()
        self.lege("event_20300102_030405.mp4", inhalt)
        self.lege("event_20300102_030405.jpg", JPG)
        self.assertEqual(json.loads(self.ruf("/clips/oeffnen", {"pfad": self.karte})[1]), {"ok": True})
        for _ in range(100):
            l = json.loads(self.ruf("/clips/lage")[1])
            if l["fertig"]:
                break
            time.sleep(0.05)
        self.assertEqual((l["ordner"], l["anzahl"], l["arten"]), (self.karte, 1, {"waechter": 1}))
        cid = json.loads(self.ruf("/clips/liste?art=waechter")[1])["clips"][0]["id"]
        r, b = self.ruf("/clips/video/" + cid)
        self.assertEqual((r.status, b, r.headers["Content-Type"]), (200, inhalt, "video/mp4"))
        r, b = self.ruf("/clips/video/" + cid, Range="bytes=4-9")
        self.assertEqual((r.status, b, r.headers["Content-Range"]), (206, inhalt[4:10], "bytes 4-9/%d" % len(inhalt)))
        self.assertEqual(self.ruf("/clips/video/" + cid, Range="bytes=999999-")[0].status, 416)
        self.assertEqual(self.ruf("/clips/bild/" + cid)[1], JPG)
        self.assertTrue(json.loads(self.ruf("/clips/clip?id=" + cid)[1])["spielbar"])
        for x in ("..%2f..%2fgeheim", "../../x", "", "%00", cid + "/.."):
            self.assertEqual(self.ruf("/clips/video/" + x)[0].status, 404, x)
        self.assertEqual(json.loads(self.ruf("/clips/kopieren", {"ids": [cid], "ziel": self.karte})[1])["fehler"], "clips.f.ziel_quelle")

    def test_ungueltige_anfragen(self):
        self.assertEqual(self.ruf("/clips/oeffnen", [1])[0].status, 400)
        for b in ({}, {"pfad": 5}, {"pfad": "nicht da"}):
            self.assertEqual(json.loads(self.ruf("/clips/oeffnen", b)[1]), {"ok": False, "fehler": "clips.f.ordner"})
        self.assertEqual(json.loads(self.ruf("/clips/liste?seite=-3&ort=%00&von=x")[1])["treffer"], 0)
        self.assertEqual(self.ruf("/clips/gibtsnicht")[0].status, 404)

    def test_nur_mit_schluessel_und_nur_am_rechner(self):
        wege = ["/clips/lage", "/clips/start", "/clips/ordner?pfad=", "/clips/liste", "/clips/clip?id=x", "/clips/bild/x", "/clips/video/x"]
        for w in wege:
            self.assertEqual(self.ruf(w, key=False)[0].status, 401, w)
            self.assertEqual(self.ruf(w, Host="192.168.1.20:%d" % self.port)[0].status, 403, w)       # Name von aussen (auch hinter einem Weiterleiter)
        self.assertEqual(self.ruf("/clips/lage", Origin="https://boese.example")[0].status, 403)
        with mock.patch.object(ev.H, "address_string", lambda s: ""), mock.patch.object(cs.zugang, "client_lokal", return_value=False):
            for w in wege:
                self.assertEqual(self.ruf(w)[0].status, 403, w)
            for w in ("/clips/oeffnen", "/clips/schliessen", "/clips/kopieren", "/clips/abbrechen"):
                self.assertEqual(self.ruf(w, {"pfad": self.karte})[0].status, 403, w)
            r, b = self.ruf("/clips")
            self.assertEqual(r.status, 403)
            self.assertIn(ts.t("clips.nur_hier"), b.decode("utf-8"))
            self.assertNotIn("/clips/oeffnen", b.decode("utf-8"))

    def test_alle_fehlertexte_vorhanden(self):
        import re
        hier = os.path.dirname(os.path.abspath(__file__))
        q = "".join(open(os.path.join(hier, n), encoding="utf-8").read() for n in ("clips_archiv.py", "clips_seite.py"))
        for k in set(re.findall(r"""["'](clips\.[a-z_0-9.]*[a-z0-9_])["']""", q)):
            self.assertIn(k, ts.TEXTE)
        for vorne, werte in (("clips.was.", ca.WAS), ("clips.art.", ca.ARTEN.values()), ("clips.grund.", ca.AUSLOESER), ("clips.kamera.", ca.KAMERAS)):
            for w in werte:
                self.assertIn(vorne + w, ts.TEXTE)


if __name__ == "__main__":
    unittest.main()
