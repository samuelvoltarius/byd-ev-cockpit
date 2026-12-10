"""Rundgang 08.12. U-11 (Einrichtung) und U-14 (Cockpit mit Daten von Panoptes 0.1.43.36).

Musterdaten wie im Demo-Profil des Kerns: /api/vehicle/state liefert Reifen und Klima, /api/mqtt/telemetry fehlt."""
import os
import re
import tempfile
import unittest
from pathlib import Path

import panoptes_source as ps
import cockpit_quelle  # noqa: E402  (Quelltext von evcockpit.py samt cockpit_texte/cockpit_seiten)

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

QUELLE = cockpit_quelle.lesen()
SEITE = Path(ev.__file__).with_name("mein_auto_seite.py").read_text(encoding="utf-8")

# Auszug aus assets/demo/vehicle_state.json und launcher_summary.json (Kern 0.1.43.36)
FAHRZEUG = {"success": True, "doors": {"overall": 1}, "doorOpen": {"lf": False, "rf": False},
            "odometer": {"totalKm": 6647.0},
            "climate": {"acOn": False, "insideTempC": 13.0, "outsideTempC": 12.0, "klimaSollwertC": 21.0},
            "tyres": {"fl": {"kPa": 251, "available": True}, "fr": {"kPa": 250, "available": True},
                      "rl": {"kPa": 247, "available": True}, "rr": {"kPa": 248, "available": True}, "available": True}}
UEBERSICHT = {"range": {"socPct": 86, "elecKm": 262}, "state": {"gear": "P", "locked": True},
              "charging": {"active": False}, "env": {"tempC": 12}, "battery": {"socPct": 86, "usableKwh": 42.1, "healthPct": 97.4}}
GPS = {"hasLocation": True, "location": {"lat": 47.0707, "lng": 15.4395}}       # Graz


class FakeHttp:
    def __init__(self):
        self.pfade = []

    def __call__(self, url, daten=None, jwt="", timeout=None, methode=None):
        pfad = url.split("8180", 1)[1]
        self.pfade.append(pfad)
        if pfad.startswith("/auth/"):
            return {"success": True, "jwt": "j"}
        if pfad == "/api/mqtt/telemetry":
            raise OSError("404")                   # Demo-Profil: keine Telemetrie
        return {"/api/launcher/v1/summary": UEBERSICHT, "/api/gps": GPS, "/api/vehicle/state": FAHRZEUG}.get(pfad, {})


class TestFahrzeugzustand(unittest.TestCase):
    def test_reifen_und_klima_aus_vehicle_state(self):
        st = ps.aus_fahrzeugzustand(FAHRZEUG)
        self.assertEqual(st, {"tyre_fl": 251, "tyre_fr": 250, "tyre_rl": 247, "tyre_rr": 248,
                              "klima_on": "OFF", "temp_in": 13.0, "temp_out": 12.0})
        self.assertNotIn("klima_soll", st)          # Skala im Block nicht eindeutig -> nie raten

    def test_unbrauchbares_weglassen(self):
        st = ps.aus_fahrzeugzustand({"tyres": {"available": False, "fl": {"kPa": 250}},
                                     "climate": {"acOn": "ja", "insideTempC": 999}})
        self.assertEqual(st, {})
        st = ps.aus_fahrzeugzustand({"tyres": {"fl": {"kPa": 0, "available": True}, "fr": {"kPa": 240, "available": False}}})
        self.assertEqual(st, {})
        self.assertEqual(ps.aus_fahrzeugzustand(None), {})

    def test_lies_ohne_telemetrie_liefert_reifen_und_klima(self):
        h = FakeHttp()
        p = ps.Panoptes("http://127.0.0.1:8180", "123456", http=h, uhr=lambda: 10000.0)
        st = p.lies()
        for k, v in (("tyre_fl", 251), ("tyre_rl", 247), ("klima_on", "OFF"), ("temp_in", 13.0), ("locked", "ON")):
            self.assertEqual(st.get(k), v, k)
        self.assertEqual(st.get("usable_kwh"), 42.1)
        self.assertAlmostEqual(st.get("akku_nenn"), 43.2, places=1)
        # zweite Runde ohne neue Abfrage von /api/vehicle/state: Werte bleiben (sonst Kachel abwechselnd leer)
        n = h.pfade.count("/api/vehicle/state")
        st2 = p.lies()
        self.assertEqual(h.pfade.count("/api/vehicle/state"), n)
        self.assertEqual(st2.get("tyre_fl"), 251)
        self.assertEqual(st2.get("klima_on"), "OFF")

    def test_telemetrie_hat_vorrang(self):
        class MitTelemetrie(FakeHttp):
            def __call__(self, url, *a, **k):
                if url.endswith("/api/mqtt/telemetry"):
                    return {"success": True, "telemetry": {"soc": 50, "lat": 47.07, "lon": 15.44, "ac_on": 1, "tyre_p_fl": 230}}
                return super().__call__(url, *a, **k)
        st = ps.Panoptes("http://127.0.0.1:8180", "1", http=MitTelemetrie(), uhr=lambda: 10000.0).lies()
        self.assertEqual(st["klima_on"], "ON")
        self.assertEqual(st["tyre_fl"], 230)
        self.assertEqual(st["tyre_fr"], 250)


class TestAkku(unittest.TestCase):
    def test_auto_schlaegt_falsche_modellwahl(self):
        # Rundgang: im Assistenten "Active" (30,1) gewaehlt, Auto meldet 42,1 -> Auto gilt
        self.assertEqual(ev.akku_vom_auto(42.1, None, "BYD Dolphin Surf / Seagull (Active)"), (42.1, None))
        self.assertEqual(ev.akku_vom_auto(42.1, 43.2, "BYD Dolphin Surf / Seagull (Active)"), (42.1, 43.2))

    def test_deckel_bei_passendem_modell(self):
        # Schaetzung ueber 100 % SOH: hoechstens die Nennkapazitaet
        self.assertEqual(ev.akku_vom_auto(44.0, None, "BYD Dolphin Surf / Seagull (Comfort/Design)"), (43.2, 43.2))
        self.assertEqual(ev.akku_vom_auto(44.0, 43.2, None), (43.2, 43.2))

    def test_nenn_aus_gesundheit(self):
        self.assertEqual(ps.akku_aus_uebersicht({"battery": {"usableKwh": 42.1, "healthPct": 97.4}}),
                         {"usable_kwh": 42.1, "akku_nenn": 43.2})
        self.assertEqual(ps.akku_aus_uebersicht({"battery": {"usableKwh": 42.1}}), {"usable_kwh": 42.1})
        self.assertEqual(ps.akku_aus_uebersicht({"battery": {"usableKwh": 3}}), {})


class TestEinrichtung(unittest.TestCase):
    def test_adresse_ohne_schema(self):
        self.assertEqual(ev._mit_schema("192.168.1.50"), "http://192.168.1.50:8180")
        self.assertEqual(ev._mit_schema("100.64.1.2:8180"), "http://100.64.1.2:8180")
        self.assertEqual(ev._mit_schema("https://auto.ts.net"), "https://auto.ts.net")
        self.assertEqual(ev._mit_schema("ftp://x"), "ftp://x")
        self.assertEqual(ev._mit_schema(""), "")

    def test_karten_ganz_anklickbar(self):
        self.assertIn("e.target.closest('.chk')", QUELLE)
        self.assertIn(".chk{cursor:pointer}", QUELLE)

    def test_sprung_nach_oben_sofort(self):
        i = QUELLE.index("function go(n){")
        teil = QUELLE[i:QUELLE.index("\n}", i)]
        self.assertIn("window.scrollTo(0,0)", teil)
        self.assertNotIn("smooth", teil)

    def test_konto_warnung_nur_im_byd_weg(self):
        s1 = QUELLE[QUELLE.index("<!-- ============ 1: WICHTIG"):QUELLE.index("<!-- ============ 2: DATENQUELLE")]
        self.assertNotIn("byd2box", s1)
        self.assertNotIn("id=ack ", s1)
        byd = QUELLE[QUELLE.index("<div class=card id=srcbyd>"):QUELLE.index("<!-- ============ 3: DEIN AUTO")]
        self.assertIn("id=byd2box", byd)
        self.assertIn("id=ack ", byd)

    def test_fachoptionen_eingeklappt(self):
        s5 = QUELLE[QUELLE.index("<div class=pan data-p=5>"):QUELLE.index("<button onclick=\"save()\"")]
        mehr = s5[s5.index("<details id=extramehr"):]
        for feld in ("id=ha ", "id=pv ", "id=sentry "):
            self.assertIn(feld, mehr)
        self.assertNotIn("id=lan>", mehr)

    def test_reifendruck_in_bar(self):
        self.assertIn("Reifendruck-Sollwert (bar, optional)", QUELLE)
        self.assertIn("b.tyre_target=barZuKpa(", QUELLE)


class TestStartseite(unittest.TestCase):
    def test_ohne_verbindung_hinweis(self):
        self.assertIn("Noch nicht mit dem Auto verbunden.", SEITE)
        self.assertIn('href="/setup"', SEITE[SEITE.index("function freshness()"):])

    def test_alte_werte_bei_fehler(self):
        f = SEITE[SEITE.index("function freshness()"):SEITE.index("setInterval(freshness")]
        self.assertTrue(re.search(r"weg=!!S\._err\|\|\(S\.panoptes_an&&S\.panoptes_erreichbar===false\)", f))

    def test_klima_kopf_nur_bei_bekanntem_wert(self):
        self.assertIn("s.klima_on==='OFF'?__T('Klima aus'):''", SEITE)


if __name__ == "__main__":
    unittest.main()
