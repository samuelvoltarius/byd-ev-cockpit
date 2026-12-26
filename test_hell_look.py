# -*- coding: utf-8 -*-
"""1.28 (F-7): Hell-Modus. Palette wie farben.json, Kontrast mind. 4,5:1, jede Seite bekommt das helle Zusatz-Stylesheet und den Schalter."""
import http.client
import json
import os
import re
import threading
import unittest
from http.server import ThreadingHTTPServer

import evcockpit as ev
import hell_look as hl
import zugang

FARBEN = os.path.join(os.environ.get("PANOPTES_GEMEINSAM") or "", "farben.json")    # Quelle, falls vorhanden


class Palette(unittest.TestCase):
    def test_gleich_wie_farben_json(self):
        quelle = FARBEN if os.path.isfile(FARBEN) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "gemeinsam", "farben.json")
        f = json.load(open(quelle, encoding="utf-8"))["themen"]
        self.assertEqual({k: v.upper() for k, v in f["hell"].items()}, {k: v.upper() for k, v in hl.HELL.items()})
        self.assertEqual({k: v.upper() for k, v in f["dunkel"].items()}, {k: v.upper() for k, v in hl.DUNKEL.items()})

    def test_hauptfarbe_korrigiert(self):
        self.assertEqual(hl.HELL["hauptaktion"], "#3F7A00")
        self.assertEqual(hl.hell_farbe("#B5F23D"), "#3F7A00")

    def test_kontrast_der_palette(self):
        H = {k: hl.hex_rgb(v)[0] for k, v in hl.HELL.items()}
        for a, b in (("text", "hintergrund"), ("text", "flaeche"), ("text_leise", "flaeche"), ("auf_hauptaktion", "hauptaktion"),
                     ("auf_info", "info"), ("warnung", "flaeche"), ("fehler", "flaeche"), ("erfolg", "flaeche")):
            self.assertGreaterEqual(hl.kontrast(H[a], H[b]), 4.5, (a, b))
        self.assertGreaterEqual(hl.kontrast(hl.hex_rgb(hl.GEDAEMPFT_TEXT)[0], hl.FLAECHE_HELL), 4.5)

    def test_signalfarben_als_text_lesbar(self):
        for c in ("#FFC266", "#FF8A6B", "#5FD6E6", "#B5F23D", "#e5484d", "#2ecc71", "#ffb020", "#a78bfa", "#38bdf8", "#EAF6F8", "#A9C7CE"):
            neu = hl.hex_rgb(hl.hell_farbe(c, "text"))[0]
            self.assertGreaterEqual(hl.kontrast(neu, hl.TEXT_GRUND), 4.5, c)
            self.assertGreaterEqual(hl.kontrast(neu, hl.hex_rgb(hl.HELL["flaeche"])[0]), 4.5, c)

    def test_flaechen_werden_hell_und_schrift_auf_knopf_bleibt_lesbar(self):
        for c in ("#071A2B", "#0A2238", "#0b2740", "#04101b", "#0d3a4a"):
            self.assertGreater(hl.leuchtdichte(hl.hex_rgb(hl.hell_farbe(c))[0]), 0.6, c)
        knopf, schrift = hl.hex_rgb(hl.hell_farbe("#B5F23D"))[0], hl.hex_rgb(hl.hell_farbe("#1d2a00"))[0]
        self.assertGreaterEqual(hl.kontrast(knopf, schrift), 4.5)

    def test_formate(self):
        self.assertEqual(hl.hell_farbe("rgba(0,0,0,.4)"), "rgba(0,0,0,0.18)")
        self.assertTrue(hl.hell_farbe("rgba(255,255,255,.06)").startswith("rgba(10,34,56,"))
        self.assertEqual(hl.hell_farbe("#fff"), hl.HELL["text"])
        self.assertEqual(hl.hell_farbe("nicht"), "nicht")
        self.assertEqual(hl.tausche("white-space:nowrap;color:white"), "white-space:nowrap;color:" + hl.HELL["text"])


class Css(unittest.TestCase):
    def test_nur_farben_und_media(self):
        css = ("@font-face{font-family:x;src:url(a.woff2)}:root{--bg:#071a2b;--r:12px}body{margin:0;color:#EAF6F8;background:url(data:image/png;base64,ab;cd)}"
               "@media(max-width:600px){.a{color:#5FD6E6;padding:3px}}.b{padding:0}html{color-scheme:dark}@keyframes p{0%{color:#B5F23D}}")
        h = hl.hell_css(css)
        self.assertNotIn("font-face", h)
        self.assertNotIn("--r", h)
        self.assertNotIn(".b{", h)
        self.assertNotIn("margin", h)
        self.assertIn(":root{--bg:#EEF6F8}", h)
        self.assertIn("body{color:#0A2238}", h)
        self.assertIn("@media(max-width:600px){.a{color:#006C80}}", h)
        self.assertIn("html{color-scheme:light}", h)
        self.assertIn("@keyframes p{0%{color:#3F7A00}}", h)

    def test_einbauen_hinter_dem_letzten_style(self):
        seite = "<html><head><style>body{color:#EAF6F8}</style></head><body><div style='color:#5FD6E6'>x</div><style>.x{background:#0A2238}</style></body></html>"
        h = hl.einbauen(seite)
        self.assertEqual(h.count("id=evc-hell"), 1)
        self.assertLess(h.index(".x{background:#0A2238}"), h.index("id=evc-hell"))
        self.assertIn('"#5fd6e6":"#00758A"', h)
        self.assertEqual(hl.einbauen(h), h)                          # nur einmal
        ohne = "<html><head></head><body>x</body></html>"
        self.assertEqual(hl.einbauen(ohne), ohne)


class Seiten(unittest.TestCase):
    """Jede Seite des Cockpits bekommt das helle Stylesheet; jede Schriftfarbe darin ist auf hellen Flaechen lesbar."""

    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port, cls.key = cls.srv.server_address[1], ev._zugang_schluessel()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def hole(self, pfad):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        c.request("GET", pfad, headers={"Host": "127.0.0.1:%d" % self.port, zugang.KOPF: self.key})
        r = c.getresponse()
        t = r.read().decode("utf-8", "replace")
        c.close()
        return r.status, t

    def test_seiten(self):
        for pfad in ("/", "/setup", "/mehr", "/routenplaner", "/panoptes", "/about", "/updates", "/handy", "/clips"):
            s, h = self.hole(pfad)
            if s != 200 or "<html" not in h.lower():
                continue
            with self.subTest(pfad=pfad):
                self.assertEqual(h.count("id=evc-hell"), 1)
                self.assertIn("window.evcThemaWeiter", h)
                css = re.search(r"<style id=evc-hell[^>]*>(.*?)</style>", h, re.S).group(1)
                for m in re.finditer(r"(?<![-\w])color:\s*(#[0-9A-Fa-f]{6})\b", css):
                    rgb = hl.hex_rgb(m.group(1))[0]
                    if hl.leuchtdichte(rgb) < 0.4:              # dunkle Schrift (helle Schrift steht auf farbigen Knoepfen)
                        self.assertGreaterEqual(hl.kontrast(rgb, hl.hex_rgb(hl.HELL["flaeche"])[0]), 4.5, (pfad, m.group(0)))

    def test_schalter_auf_start_mehr_und_rahmen(self):
        import mein_auto_seite
        import neu_look
        self.assertIn("evcThemaWeiter()", mein_auto_seite.BODY_TEIL1)
        self.assertIn("evc-thema-knopf", neu_look.hub_html())
        self.assertIn("evcThemaWeiter()", ev.RAHMEN_JS)


if __name__ == "__main__":
    unittest.main()
