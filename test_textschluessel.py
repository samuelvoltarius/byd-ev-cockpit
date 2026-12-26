# -*- coding: utf-8 -*-
"""1.28 (F-7): Textschluessel-Geruest. Rahmen und Einrichtung laufen ueber Schluessel; die alten _I18N-Uebersetzungen bleiben heil."""
import http.client
import os
import re
import threading
import unittest
from http.server import ThreadingHTTPServer

import evcockpit as ev
import textschluessel as ts
import zugang
import cockpit_quelle  # noqa: E402  (Quelltext von evcockpit.py samt cockpit_texte/cockpit_seiten)

HIER = os.path.dirname(os.path.abspath(__file__))


class Geruest(unittest.TestCase):
    def test_jeder_schluessel_hat_alle_sprachen(self):
        for k, e in ts.TEXTE.items():
            self.assertRegex(k, r"^[a-z_]+(\.[a-z0-9_]+)+$", k)
            for s in ts.SPRACHEN:
                self.assertTrue((e.get(s) or "").strip(), (k, s))
            self.assertEqual(set(re.findall(r"\{(\w+)\}", e["de"])), set(re.findall(r"\{(\w+)\}", e["en"])), k)

    def test_t(self):
        self.assertEqual(ts.t("einrichtung.weiter"), "Weiter →")
        self.assertEqual(ts.t("einrichtung.weiter", "en"), "Next →")
        self.assertEqual(ts.t("einrichtung.weiter", "fr"), "Weiter →")          # fehlende Sprache: Deutsch
        self.assertEqual(ts.t("gibt.es.nicht"), "gibt.es.nicht")                # fehlender Schluessel faellt auf
        self.assertEqual(ts.t("einrichtung.panoptes.verbunden", "en", soc=61), "Connected — battery 61 %")

    def test_fuellen(self):
        h = ts.fuellen('<h1 id=x data-t=einrichtung.titel></h1><b data-t="rahmen.mehr">schon da</b>'
                       '<button data-t-aria-label=rahmen.mehr aria-label="fest"></button><input data-t-placeholder=rahmen.mehr />')
        self.assertIn("<h1 id=x data-t=einrichtung.titel>EV-Cockpit einrichten</h1>", h)
        self.assertIn(">schon da</b>", h)                                       # nur leere Elemente
        self.assertIn('aria-label="fest"', h)                                   # vorhandenes Attribut bleibt
        self.assertIn('placeholder="Mehr"/>', h)

    def test_alte_uebersetzungen_bleiben_und_passen(self):
        self.assertEqual(ev._I18N["Weiter →"], "Next →")
        self.assertTrue(ev._I18N["BYD ist beschäftigt. Läuft deine BYD-App mit DEMSELBEN Account? Bitte einen zweiten Account als Zusatznutzer verwenden."])
        for de, en in ts.fuer_i18n().items():
            self.assertEqual(ev._I18N[de], en, de)                              # Schluessel und alter Weg sagen dasselbe
        self.assertIn("window.__K=", ev.I18N_HEAD)
        self.assertIn("__KSetzen(document.body)", ev.I18N_BODY)
        self.assertLess(ev.I18N_BODY.index("__KSetzen(document.body)"), ev.I18N_BODY.index("swap(document.body)"))

    def test_jeder_benutzte_schluessel_existiert(self):
        benutzt = set()
        for n in ("evcockpit.py", "cockpit_texte.py", "cockpit_seiten.py", "mein_auto_seite.py", "neu_look.py", "hell_look.py", "clips_seite.py"):
            q = open(os.path.join(HIER, n), encoding="utf-8").read()
            benutzt |= set(re.findall(r"data-t(?:-[a-z-]+)?=([a-z_]+(?:\.[a-z0-9_]+)+)", q))
            benutzt |= set(re.findall(r"__K\('([a-z_]+(?:\.[a-z0-9_]+)+)'", q))
            benutzt |= {"%s%d" % (p, i) for p in re.findall(r"__K\('([a-z_.]+\.)'\+n\)", q) for i in range(1, 6)}
        self.assertGreater(len(benutzt), 25)
        self.assertEqual(sorted(benutzt - set(ts.TEXTE)), [])

    def test_rahmen_und_einrichtung_umgestellt(self):
        self.assertIn("__K('rahmen.mein_auto')", ev.RAHMEN_JS)
        q = cockpit_quelle.lesen()
        for k in ("einrichtung.titel", "einrichtung.schritt.1", "einrichtung.weiter", "einrichtung.zurueck", "einrichtung.fertig",
                  "einrichtung.einverstanden", "einrichtung.alle_hinweise"):
            self.assertIn("data-t=" + k, q)
        self.assertNotIn(">Weiter →</button>", q)


class Seite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port, cls.key = cls.srv.server_address[1], ev._zugang_schluessel()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_einrichtung_ausgeliefert_mit_deutschem_text(self):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        c.request("GET", "/setup", headers={"Host": "127.0.0.1:%d" % self.port, zugang.KOPF: self.key})
        h = c.getresponse().read().decode("utf-8")
        c.close()
        self.assertIn("data-t=einrichtung.titel>EV-Cockpit einrichten</h1>", h)
        self.assertIn('data-t=einrichtung.weiter>Weiter →</button>', h)
        self.assertNotRegex(h, r"data-t=[\w.]+></")                            # kein leeres Schluessel-Element


if __name__ == "__main__":
    unittest.main()
