"""Tests 3D-Modelle (kein Netz)."""
import hashlib
import json
import os
import socket
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import modell3d as m3

_ALT = os.environ.get("EVCOCKPIT_CFGDIR")
os.environ["EVCOCKPIT_CFGDIR"] = tempfile.mkdtemp()
try:
    import evcockpit as ev
finally:
    if _ALT is None:
        os.environ.pop("EVCOCKPIT_CFGDIR", None)
    else:
        os.environ["EVCOCKPIT_CFGDIR"] = _ALT

HIER = os.path.dirname(os.path.abspath(__file__))
GLB = b"glTF" + b"\x00" * 100
GLB_ALT = b"glTF" + b"\x01" * 100
SHA = hashlib.sha256(GLB).hexdigest()
SHA_ALT = hashlib.sha256(GLB_ALT).hexdigest()


def eigen(mid, name, datei, aliases=(), **mehr):
    return dict({"id": mid, "name": name, "aliases": list(aliases), "file": datei, "sha256": SHA, "verfuegbar": True,
                 "license": "eigenes Modell", "licenseUrl": None, "author": "Panoptes (Eigenbau)",
                 "attribution": "Eigenes 3D-Modell für Panoptes", "paintMeshHint": "bodypaint"}, **mehr)


MANI = {"version": 21, "models": [
    eigen("seagull", "BYD Seagull", "seagull.glb", ["dolphin-surf"]),
    eigen("seal", "BYD Seal", "eigen-seal.glb"),
    eigen("sealion5-dmi", "BYD Sealion 5 DM-i", "eigen-song-pro.glb", ["Sealion 5"]),
    eigen("denza-b5", "Denza B5", "eigen-denza-b5.glb"),
    {"id": "han", "name": "BYD Han", "file": None, "verfuegbar": False, "license": "eigenes Modell"},
    eigen("boese", "Böse", "../../etc/passwd"),
    eigen("atto3", "BYD Atto 3", "atto3.glb", license="CC-BY-4.0", author="Fremd"),
    eigen("tang", "BYD Tang", "tang.glb", license="CC0-1.0"),
]}
MANI_ALT = {"version": 19, "models": [
    {"id": "seagull", "name": "BYD Seagull", "file": "seagull.glb", "sha256": SHA_ALT, "verfuegbar": True,
     "license": "CC-BY-4.0", "author": "Fremd"}]}


class TestZuordnung(unittest.TestCase):
    def test_modelle(self):
        self.assertEqual(m3.modell_id("BYD Dolphin Surf / Seagull (Comfort/Design)"), "seagull")
        self.assertEqual(m3.modell_id("BYD Dolphin (Comfort/Design)"), "dolphin")
        self.assertEqual(m3.modell_id("BYD Seal U EV (Design)"), "seal-u")
        self.assertEqual(m3.modell_id("BYD Seal (Excellence/AWD)"), "seal")
        self.assertEqual(m3.modell_id("BYD Atto 3"), "atto3")
        self.assertEqual(m3.modell_id("Anderes / unbekannt"), "")

    def test_nie_ein_fremdes_auto(self):
        # frueher Teiltreffer: Sealion 5 -> Sealion 7, Seal 6 -> Seal, Dolphin G -> Dolphin, Seal U DM-i -> Seal U
        for n in ("BYD Sealion 5 DM-i", "BYD Seal 6 DM-i", "Dolphin G DM-i", "BYD Seal U DM-i", "", None):
            self.assertEqual(m3.modell_id(n), "", n)
        self.assertEqual(m3.modell_id("Sealion 5", MANI), "sealion5-dmi")
        self.assertEqual(m3.modell_id("byd sealion 5 dm-i", MANI), "sealion5-dmi")
        self.assertEqual(m3.modell_id("Denza B5", MANI), "denza-b5")
        self.assertEqual(m3.modell_id("Denza B8", MANI), "")

    def test_nur_ladbare_eigene(self):
        self.assertEqual(m3.eintrag(MANI, "seagull")["file"], "seagull.glb")
        self.assertEqual(m3.eintrag(MANI, "seal")["file"], "eigen-seal.glb")
        for mid in ("han", "boese", "gibtsnicht", "atto3", "tang"):      # nicht da, Pfad, unbekannt, fremd, alter Eigenbau
            self.assertIsNone(m3.eintrag(MANI, mid), mid)
        self.assertIsNone(m3.eintrag(MANI_ALT, "seagull"))

    def test_info(self):
        i = m3.info(m3.eintrag(MANI, "seagull"))
        self.assertEqual((i["license"], i["paint"]), ("eigenes Modell", "bodypaint"))
        json.dumps(i)


class TestDatei(unittest.TestCase):
    def test_laden_pruefen_zwischenspeichern(self):
        calls = []
        with tempfile.TemporaryDirectory() as d:
            for _ in range(2):
                p = m3.datei(m3.eintrag(MANI, "seal"), d, hole=lambda u: calls.append(u) or GLB)
                self.assertEqual(Path(p).read_bytes(), GLB)
            self.assertEqual(calls, ["https://byd.serveone.at/tiles/models/eigen-seal.glb"])   # nur einmal geladen

    def test_altes_modell_gleichen_namens_wird_ersetzt(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "seagull.glb").write_bytes(GLB_ALT)
            self.assertEqual(Path(m3.datei(m3.eintrag(MANI, "seagull"), d, hole=lambda u: GLB)).read_bytes(), GLB)

    def test_falsche_pruefsumme_wird_nicht_gespeichert(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                m3.datei(m3.eintrag(MANI, "seagull"), d, hole=lambda u: b"kaputt")
            self.assertEqual(os.listdir(d), [])

    def test_aufraeumen(self):
        with tempfile.TemporaryDirectory() as d:
            for n, b in (("seagull.glb", GLB), ("eigen-seal.glb", GLB_ALT), ("seal.glb", GLB_ALT), ("atto3.glb", GLB), ("notiz.txt", b"x")):
                Path(d, n).write_bytes(b)
            self.assertEqual(sorted(m3.aufraeumen(MANI, d)), ["atto3.glb", "eigen-seal.glb", "seal.glb"])
            self.assertEqual(sorted(os.listdir(d)), ["notiz.txt", "seagull.glb"])
        self.assertEqual(m3.aufraeumen(MANI, d), [])                     # Ordner fehlt


class TestManifest(unittest.TestCase):
    def test_frisch_und_offline(self):
        antworten = [MANI_ALT, MANI]

        def hole(url):
            if not antworten:
                raise OSError("offline")
            return json.dumps(antworten.pop(0)).encode()
        m = m3.Manifest(hole=hole, uhr=lambda: 0.0)
        self.assertEqual(m.get()["version"], 19)
        self.assertEqual(m.get()["version"], 19)
        self.assertEqual(m.get(frisch=True)["version"], 21)
        self.assertEqual(m.get(frisch=True)["version"], 21)             # offline: das letzte gilt weiter
        with self.assertRaises(OSError):
            m3.Manifest(hole=hole).get()


class TestServer(unittest.TestCase):
    """/modell3d/info und /modell3d/datei mit nachgestelltem Community-Server."""

    def setUp(self):
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.dir = tempfile.mkdtemp()
        self.manifeste, self.dateien = [MANI], {"seagull.glb": GLB, "eigen-seal.glb": GLB, "eigen-song-pro.glb": GLB}

        def hole(url, timeout=30):
            n = url.rsplit("/", 1)[1]
            if n == "manifest.json":
                return json.dumps(self.manifeste.pop(0) if len(self.manifeste) > 1 else self.manifeste[0]).encode()
            return self.dateien[n]
        self.cfg, self.state = dict(ev._CFG), dict(ev._STATE)
        for p in (mock.patch.object(ev, "MODELL_DIR", Path(self.dir)), mock.patch.object(ev._MANIFEST, "m", m3.Manifest(hole=hole)),
                  mock.patch.object(m3.datei, "__defaults__", (hole,)), mock.patch.dict(m3._PAKET, d={"models": []})):   # hier: nichts im Paket
            p.start()
            self.addCleanup(p.stop)
        ev._CFG.update(modell3d=True, variante="seal/design-rwd")
        ev._STATE.update(pan_modell_id="", pan_modell="", pan_lack=None)

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        for ziel, alt in ((ev._CFG, self.cfg), (ev._STATE, self.state)):
            ziel.clear()
            ziel.update(alt)

    def hole(self, pfad):
        with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:%d%s" % (self.srv.server_address[1], pfad),
                                                           headers={__import__("zugang").KOPF: ev._zugang_schluessel()})) as r:
            return r.read()

    def info(self):
        return json.loads(self.hole("/modell3d/info"))

    def test_eigenes_modell(self):
        i = self.info()
        self.assertEqual((i["id"], i["license"]), ("seal", "eigenes Modell"))
        self.assertEqual(self.hole("/modell3d/datei"), GLB)

    def test_auto_geht_vor_wahl(self):
        ev._STATE["pan_modell"] = "BYD Sealion 5 DM-i"                   # nur Name, keine Kennung
        self.assertEqual(self.info()["id"], "sealion5-dmi")
        ev._STATE["pan_modell_id"] = "denza-b8"                          # nicht im Manifest: kein Ersatzauto
        self.assertFalse(self.info()["verfuegbar"])
        with self.assertRaises(urllib.error.HTTPError):
            self.hole("/modell3d/datei")

    def test_servertausch_waehrend_das_cockpit_laeuft(self):
        ev._CFG["variante"] = "seagull/active"
        self.manifeste = [MANI_ALT, MANI]
        Path(self.dir, "seagull.glb").write_bytes(GLB_ALT)               # altes Modell im Zwischenspeicher
        Path(self.dir, "seal.glb").write_bytes(GLB_ALT)
        self.assertFalse(self.info()["verfuegbar"])                      # altes Manifest: fremdes Modell nie zeigen
        self.assertEqual(self.hole("/modell3d/datei"), GLB)
        self.assertEqual(os.listdir(self.dir), ["seagull.glb"])
        self.assertTrue(self.info()["verfuegbar"])


class TestPaket(TestServer):
    """Mitgelieferte Modelle: ohne Netz und ohne Zustimmung."""

    def setUp(self):
        super().setUp()
        self.anfragen = []

        def netz(url, timeout=30):
            self.anfragen.append(url)
            raise OSError("kein Netz")
        echt = socket.socket.connect

        def verbinden(s, ziel):
            if ziel[0] != "127.0.0.1":
                self.anfragen.append(ziel)
                raise OSError("kein Netz")
            return echt(s, ziel)
        for p in (mock.patch.dict(m3._PAKET, d=None), mock.patch.object(ev._MANIFEST, "m", m3.Manifest(hole=netz)),
                  mock.patch.object(m3.datei, "__defaults__", (netz,)), mock.patch.object(socket.socket, "connect", verbinden)):
            p.start()
            self.addCleanup(p.stop)
        ev._CFG.pop("modell3d", None)

    def soll(self, mid):
        m = m3.eintrag(m3.paket(), mid)
        return Path(m3.PAKET_ORDNER, m["file"]).read_bytes()

    def test_eigenes_modell(self):
        """Startseite ohne Netz und ohne Erlaubnis: eigenes Auto da, keine Anfrage nach aussen."""
        ev._CFG.update(vin="lokal-demo", configured=True)
        self.assertTrue(b"async function evcAuto3d(" in self.hole("/"))
        self.assertIs(json.loads(self.hole("/data")).get("byd_bild"), False)
        i = self.info()
        self.assertEqual((i["verfuegbar"], i["id"], i["license"]), (True, "seal", "eigenes Modell"))
        self.assertEqual(self.hole("/modell3d/datei"), self.soll("seal"))
        self.assertEqual(self.anfragen, [])

    def test_alle_autos_im_paket_ohne_netz(self):
        for zustimmung in (None, False, True):                           # auch mit Haken: Bekanntes nie vom Server
            ev._CFG["modell3d"] = zustimmung
            for m in m3.paket()["models"]:
                ev._STATE["pan_modell_id"] = m["id"]
                self.assertEqual(self.info()["id"], m["id"])
                self.assertEqual(self.hole("/modell3d/datei"), self.soll(m["id"]))
        self.assertEqual(len(m3.paket()["models"]), 31)
        self.assertEqual(self.anfragen, [])

    def test_auto_geht_vor_wahl(self):
        ev._STATE["pan_modell"] = "BYD Sealion 5 DM-i"
        self.assertEqual(self.info()["id"], "sealion5-dmi")
        self.assertEqual(self.anfragen, [])

    def test_servertausch_waehrend_das_cockpit_laeuft(self):
        """Alte Dateien im Zwischenspeicher verdraengen das Paketmodell nicht und werden geloescht."""
        for n in ("seagull.glb", "eigen-seal.glb", "seal.glb"):
            Path(self.dir, n).write_bytes(GLB_ALT)
        for variante, mid in (("seagull/active", "seagull"), ("seal/design-rwd", "seal")):
            ev._CFG["variante"] = variante
            self.assertEqual(self.hole("/modell3d/datei"), self.soll(mid))
        self.assertEqual(os.listdir(self.dir), [])

    def test_neueres_auto_nur_mit_zustimmung_vom_server(self):
        neu = {"version": 30, "models": [eigen("neu9", "BYD Neu 9", "eigen-neu9.glb"), eigen("seal", "BYD Seal", "eigen-seal.glb")]}

        def netz(url, timeout=30):
            self.anfragen.append(url)
            return json.dumps(neu).encode() if url.endswith("manifest.json") else GLB
        with mock.patch.object(ev._MANIFEST, "m", m3.Manifest(hole=netz)), mock.patch.object(m3.datei, "__defaults__", (netz,)):
            ev._STATE["pan_modell_id"] = "neu9"
            self.assertEqual(self.info(), {"verfuegbar": False, "still": True})
            with self.assertRaises(urllib.error.HTTPError):
                self.hole("/modell3d/datei")
            self.assertEqual(self.anfragen, [])
            ev._CFG["modell3d"] = True
            for wer in ({"pan_modell_id": "neu9"}, {"pan_modell_id": "", "pan_modell": "BYD Neu 9"}):      # Kennung oder nur Name
                ev._STATE.update(wer)
                self.assertEqual(self.info()["id"], "neu9")
                self.assertEqual(self.hole("/modell3d/datei"), GLB)
            self.assertEqual(self.anfragen, [m3.MANIFEST_URL, m3.BASIS_URL + "eigen-neu9.glb"])

    def test_server_weg_bei_neuerem_auto(self):
        ev._CFG["modell3d"] = True
        ev._STATE["pan_modell_id"] = "neu9"
        self.assertIn("nicht erreichbar", self.info()["grund"])

    def test_beschaedigtes_paketmodell_wird_nicht_gezeigt(self):
        m = dict(m3.eintrag(m3.paket(), "seal"), sha256="0" * 64)
        with self.assertRaises(ValueError):
            m3.paket_datei(m)

    def test_texte_ehrlich(self):
        self.assertIn("ohne Internet angezeigt, auch ohne diesen Haken", ev.WIZARD)
        self.assertNotIn("Lädt einmal das 3D-Modell deines Autos", ev.WIZARD)
        for t in ("🚗 Neuere 3D-Modelle laden", "Modelle neuerer Autos vom Community-Server laden"):
            self.assertIn(t, ev._I18N)


class TestLizenztexte(unittest.TestCase):
    def lies(self, *n):
        with open(os.path.join(HIER, *n), encoding="utf-8") as f:
            return f.read()

    def test_keine_fremden_automodelle_mehr_genannt(self):
        for n in ("README.md", "README.de.md", "DRITTANBIETER.txt", "cockpit_seiten.py", "cockpit_texte.py", "mein_auto_seite.py", "modell3d.py"):
            t = self.lies(n)
            for w in ("Nazh", "sketchfab", "MODELLE_LIZENZEN", "CC0"):
                self.assertNotIn(w, t, n)

    def test_lizenzseite_in_beiden_sprachen(self):
        import re
        h = ev.ABOUT[ev.ABOUT.index("id=lizenzen"):]
        self.assertIn("an Fotos von Wikimedia Commons vermessen", h)
        eigennamen = {"three.js", "Draco", "Leaflet", ": BSD-2-Clause.", "MapLibre GL JS", ",", "PMTiles", ": BSD-3-Clause.", "MapLibre GL Leaflet",
                      ": ISC.", "fflate", ": MIT.", "Sora", "Manrope", ": SIL Open Font License 1.1.", "Datenquelle: E-Control", ".", "DRITTANBIETER.txt"}
        for t in re.findall(r">([^<]+)<", h):
            t = " ".join(t.split())
            if t and t not in eigennamen:
                self.assertIn(t, ev._I18N)

    def test_mitgelieferte_teile_stehen_in_der_liste(self):
        t = self.lies("DRITTANBIETER.txt")
        for w in ("Leaflet 1.9.4", "MapLibre GL JS 4.7.1", "pmtiles", "fflate", "maplibre-gl-leaflet", "three.js 0.160.0", "Draco", "Sora, Manrope",
                  "Copyright 2021 Protomaps LLC", "Arjun Barrett", "Volodymyr Agafonkin", "MapLibre contributors"):
            self.assertIn(w, t)
        self.assertIn("Apache License", self.lies("static", "three", "examples", "jsm", "libs", "draco", "LICENSE"))

    def test_karten_der_startseite_nennen_openstreetmap(self):
        t = self.lies("mein_auto_seite.py")
        self.assertEqual(t.count("new maplibregl.Map("), t.count("quelleZeigen(") - 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
