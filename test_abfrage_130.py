"""1.30: Wer schaut hin, wie oft wird gefragt? Startseite meldet sich als sichtbar, Pause und "nur manuell" gelten auch fuer den
Rueckfall auf die BYD-Cloud, ↻ wirkt auch dort, und ein nicht erreichbares Panoptes wird immer seltener gefragt."""
import os
import re
import tempfile
import time
import unittest
from unittest import mock

_D = tempfile.mkdtemp()
_ALT = os.environ.get("EVCOCKPIT_CFGDIR")
os.environ["EVCOCKPIT_CFGDIR"] = _D
try:
    import evcockpit as ev
finally:
    if _ALT is None:
        os.environ.pop("EVCOCKPIT_CFGDIR", None)
    else:
        os.environ["EVCOCKPIT_CFGDIR"] = _ALT
import abfrage_js
import mein_auto_seite

GEKOPPELT = {"vin": "x", "username": "a@b.c", "password": "p", "panoptes": True, "panoptes_url": "http://10.0.0.2:8180",
             "panoptes_jwt": "J", "datenquelle": "panoptes"}
NUR_CLOUD = {"vin": "x", "username": "a@b.c", "password": "p", "datenquelle": "byd"}


class Stop(BaseException):
    """Beendet den Poller im Test (er faengt nur Exception)."""


class Basis(unittest.TestCase):
    def setUp(self):
        for d in (ev._CFG, ev._STATE):
            p = mock.patch.dict(d, {}, clear=True)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.dict(ev._TAKT, {"sichtbar_ts": 0.0, "schnell_bis": 0.0, "fehler": 0, "cloud_ts": 0.0,
                                       "cloud_abstand": 0.0, "cloud_wunsch": False})
        p.start()
        self.addCleanup(p.stop)
        ev._WECKER.clear()
        self.addCleanup(ev._WECKER.clear)


class Seiten(unittest.TestCase):
    def test_beide_ansichten_nutzen_dieselbe_abfrage(self):
        start = mein_auto_seite.seite(cockpit=ev.COCKPIT)
        for name, h in (("Startseite", start), ("Cockpit", ev.COCKPIT)):
            self.assertEqual(h.count("function evcAbfrage(o)"), 1, name)
            self.assertEqual(re.findall(r"fetch\('/data[^,]*", h), ["fetch('/data?sichtbar='+(document.hidden?0:1)"], name)
            self.assertNotIn("@@ABFRAGE_JS@@", h)

    def test_abstand_haelt_die_sichtbarkeit_am_leben(self):
        self.assertLess(abfrage_js.MAX_ABSTAND_MS / 1000 + 5, ev.SICHTBAR_FRIST)
        self.assertIn("Math.min(%d,o.abstand())" % abfrage_js.MAX_ABSTAND_MS, abfrage_js.ABFRAGE_JS)


class Takt(Basis):
    def test_nach_fehlern_strecken(self):
        self.assertEqual([ev.takt_nach_fehlern(60, n) for n in range(7)], [60, 60, 120, 240, 480, 600, 600])
        self.assertEqual(ev.takt_nach_fehlern(1800, 5), 1800)             # laenger eingestellt bleibt
        ev._TAKT.update(sichtbar_ts=time.time(), fehler=3)
        ev._STATE["charging"] = "ON"
        self.assertEqual(ev._panoptes_takt(), 240)
        ev.nutzer_aktion()                                                # ↻: Zaehler auf null, Schnellphase
        self.assertEqual((ev._TAKT["fehler"], ev._panoptes_takt()), (0, ev.ABFRAGE_SCHNELL_S))

    def test_wieder_sichtbar_setzt_zurueck(self):
        ev._TAKT["fehler"] = 4
        ev._tab_sichtbar()
        self.assertEqual(ev._TAKT["fehler"], 0)
        ev._TAKT["fehler"] = 4
        ev._tab_sichtbar()                                                # durchgehend sichtbar: Streckung bleibt
        self.assertEqual(ev._TAKT["fehler"], 4)

    def test_cloud_rueckfall_kennt_pause_und_nur_manuell(self):
        jetzt = time.time()
        ev._CFG.update(GEKOPPELT)
        self.assertFalse(ev._cloud_rueckfall_faellig(jetzt))              # kein Tab offen
        ev._TAKT["sichtbar_ts"] = jetzt
        self.assertTrue(ev._cloud_rueckfall_faellig(jetzt))
        ev._CFG["abfrage_geparkt"] = 0
        self.assertFalse(ev._cloud_rueckfall_faellig(jetzt))              # nur manuell
        ev._TAKT["cloud_wunsch"] = True
        self.assertTrue(ev._cloud_rueckfall_faellig(jetzt))               # ↻
        ev._TAKT["cloud_ts"] = jetzt - ev.CLOUD_MIN_S + 5
        self.assertFalse(ev._cloud_rueckfall_faellig(jetzt))              # aber nie oefter als der Mindestabstand
        ev._TAKT.update(cloud_wunsch=False, cloud_ts=jetzt - 400, cloud_abstand=900)
        ev._CFG["abfrage_geparkt"] = 5
        self.assertFalse(ev._cloud_rueckfall_faellig(jetzt))              # schlafendes Auto: weiter 15 Min. Ruhe


class Poller(Basis):
    def lauf(self, cfg, panoptes=False):
        """Ein Durchgang des Pollers ohne Netz -> (Cloud-Abfragen, Art des Wartens)."""
        ev._CFG.update(cfg)
        cloud, warten = [], []

        def lauf(co):
            co.close()
            cloud.append(1)
            return {"soc": 50}, True

        def ende(art):
            def w(*a, **k):
                warten.append((art, a, k))
                raise Stop()
            return w
        with mock.patch.dict("sys.modules", {"pybyd": mock.MagicMock()}), mock.patch.object(ev, "_panoptes_runde", lambda c: panoptes), \
                mock.patch.object(ev.asyncio, "run", lauf), mock.patch.object(ev, "save_cache", lambda c: None), \
                mock.patch.object(ev, "load_cache", lambda: {}), mock.patch.object(ev, "_ha_publish", lambda s: None), \
                mock.patch.object(ev, "_warte_panoptes", ende("panoptes")), mock.patch.object(ev, "_warte_weckbar", ende("weckbar")):
            with self.assertRaises(Stop):
                ev._poller()
        return len(cloud), warten

    def test_gekoppelt_ohne_zuschauer_keine_cloud(self):
        n, w = self.lauf(GEKOPPELT)
        self.assertEqual((n, w[0][0]), (0, "panoptes"))
        self.assertEqual(ev._TAKT["fehler"], 1)

    def test_gekoppelt_mit_zuschauer_cloud_als_rueckfall(self):
        ev._TAKT["sichtbar_ts"] = time.time()
        n, w = self.lauf(GEKOPPELT)
        self.assertEqual((n, w[0][0]), (1, "panoptes"))
        self.assertEqual(ev._TAKT["cloud_abstand"], 300)

    def test_nur_cloud_bleibt_wie_es_war(self):
        n, w = self.lauf(NUR_CLOUD)                                       # kein Tab offen: trotzdem im gewohnten Takt
        self.assertEqual((n, w), (1, [("weckbar", (300,), {"cloud": True})]))

    def test_panoptes_antwortet_wieder(self):
        ev._TAKT.update(fehler=5, cloud_wunsch=True)
        n, _ = self.lauf(GEKOPPELT, panoptes=True)
        self.assertEqual((n, ev._TAKT["fehler"], ev._TAKT["cloud_wunsch"]), (0, 0, False))


class Wecken(Basis):
    def warte(self, *a, **k):
        t = time.time()
        ev._warte_weckbar(*a, **k)
        return time.time() - t

    def test_knopf_weckt(self):
        ev.nutzer_aktion(auch_cloud=True)
        self.assertLess(self.warte(30, cloud=True), 5)
        ev.nutzer_aktion()
        self.assertLess(self.warte(30), 5)

    def test_befehl_weckt_die_cloud_nicht(self):
        """Eine Cloud-Abfrage direkt neben einem Fernbefehl kollidiert (6024)."""
        ev.nutzer_aktion()
        self.assertGreaterEqual(self.warte(2, cloud=True), 2)

    def test_mindestabstand(self):
        ev._TAKT["cloud_ts"] = time.time()
        ev.nutzer_aktion(auch_cloud=True)
        self.assertGreaterEqual(self.warte(2, cloud=True), 2)


if __name__ == "__main__":
    unittest.main()
