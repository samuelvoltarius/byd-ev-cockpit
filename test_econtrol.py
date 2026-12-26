"""Pflichtangaben der E-Control: Wortlaut, Logo, Link und alle Stellen mit Ladesaeulen (Bedingungen gelesen 26.12.2026).
Der Wortlaut ist vorgegeben - darum steht er hier ein zweites Mal."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

import cockpit_seiten
import cockpit_texte
import econtrol
import planer_ansicht

HAFTUNG = "Die Dateneingaben der angegebenen Standorte und Informationen werden ausschließlich durch die Betreiber der Ladepunkte direkt und selbst vorgenommen. Diese Betreiber haben die Möglichkeit, die Informationen tagesaktuell zu halten. Für die Richtigkeit, Vollständigkeit und Aktualität der von den Betreibern selbst vorgenommenen Angaben kann keine Haftung übernommen werden. Für Schäden, die sich aus fehlerhaften Inhalten oder Handlungen ergeben, welche im Vertrauen auf die Richtigkeit des Inhaltes gemacht wurden, übernimmt die E-Control keine Haftung"


class Pflichtangaben(unittest.TestCase):
    def test_wortlaut_logo_link(self):
        self.assertEqual(econtrol.QUELLE, "Datenquelle: E-Control")
        self.assertEqual(econtrol.HAFTUNG, HAFTUNG)
        k = econtrol.kasten("x")
        self.assertIn(HAFTUNG, k)
        self.assertIn('href="https://www.e-control.at"', k)
        self.assertEqual(cockpit_texte.ICONS["e-control-logo.png"], "image/png")
        logo = Path(__file__).parent / "static" / "e-control-logo.png"
        self.assertEqual(logo.read_bytes()[:4], b"\x89PNG")

    def test_auf_allen_seiten_mit_saeulen(self):
        seite = next(v for v in vars(cockpit_seiten).values() if isinstance(v, str) and "id=chglist" in v)
        for s, ids in ((seite, ("ec_karte", "ec_liste")), (planer_ansicht.SEITE, ("ec_plan",))):
            self.assertNotIn("@@EC", s)
            self.assertEqual(s.count("function ecText("), 1)
            for i in ids:
                self.assertEqual(s.count("<div id=%s " % i), 1, i)
                self.assertIn("ecKasten('%s'," % i, s)

    @unittest.skipUnless(shutil.which("node"), "kein node")
    def test_schreibweisen(self):
        ein = ["E-Control (AT)", "E-Control (Österreich)", "E-Control (live)", "Datenquelle: E-Control",
               "Live-Belegung: DE: EnBW AG (CC BY 4.0) · AT: E-Control Ladestellenverzeichnis (live) (E-Control, Nutzung laut Schnittstellenbedingungen)"]
        aus = subprocess.run(["node", "-e", econtrol.JS + "console.log(JSON.stringify(%s.map(ecText)))" % json.dumps(ein)],
                             stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", check=True).stdout
        self.assertEqual(json.loads(aus), ["Datenquelle: E-Control"] * 4 +
                         ["Live-Belegung: DE: EnBW AG (CC BY 4.0) · AT: Datenquelle: E-Control"])


if __name__ == "__main__":
    unittest.main()
