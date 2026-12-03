"""1.25: Fahrzeugbild als Ersatz von BYD (nur byd.auto, keine Weiterleitung, Zwischenspeicher)."""
import asyncio
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("EVCOCKPIT_CFGDIR", tempfile.mkdtemp(prefix="evc-bild-"))

import fahrzeugbild as fb  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 40


class Adresse(unittest.TestCase):
    def test_nur_https_byd_auto(self):
        self.assertTrue(fb.url_erlaubt("https://cdn.byd.auto/pic/a.png"))
        self.assertTrue(fb.url_erlaubt("https://byd.auto/a.png"))
        for u in ("http://cdn.byd.auto/a.png", "https://byd.auto.evil.com/a.png", "https://evilbyd.auto/a.png",
                  "https://user@cdn.byd.auto/a.png", "https://cdn.byd.auto:8443/a.png", "", None, "https://x/" + "a" * 600):
            self.assertFalse(fb.url_erlaubt(u), u)

    def test_aus_fahrzeug(self):
        class V:
            pic_main_url = ""
            raw = {"cfPic": {"picMainUrl": "https://cdn.byd.auto/m.png"}}
        self.assertEqual(fb.url_aus_fahrzeug(V()), "https://cdn.byd.auto/m.png")
        self.assertEqual(fb.url_aus_fahrzeug({"picMainUrl": "https://evil.com/m.png"}), "")


class Laden(unittest.TestCase):
    def test_art(self):
        self.assertEqual(fb.art(PNG), "image/png")
        self.assertIsNone(fb.art(b"<html>......."))

    def test_laden_prueft_inhalt(self):
        class R:
            status = 200
            def __init__(s, d): s.d = d
            def read(s, n): return s.d[:n]
            def __enter__(s): return s
            def __exit__(s, *a): pass

        class O:
            def __init__(s, d): s.d = d
            def open(s, req, timeout=0): return R(s.d)
        self.assertEqual(fb.laden("https://cdn.byd.auto/a.png", O(PNG)), (PNG, "image/png"))
        self.assertIsNone(fb.laden("https://cdn.byd.auto/a.png", O(b"<html>nope</html>")))
        self.assertIsNone(fb.laden("https://evil.com/a.png", O(PNG)))

    def test_holen_zwischenspeicher(self):
        d = Path(tempfile.mkdtemp())
        geladen = []
        lader = lambda u: geladen.append(u) or (PNG, "image/png")
        u = "https://cdn.byd.auto/a.png"
        self.assertEqual(fb.holen(d, u, uhr=lambda: 1000, lader=lader), (PNG, "image/png"))
        self.assertEqual(fb.holen(d, u, uhr=lambda: 2000, lader=lader), (PNG, "image/png"))
        self.assertEqual(len(geladen), 1)                               # zweites Mal aus dem Speicher
        fb.holen(d, u, uhr=lambda: 1000 + fb.NEU_NACH_S + 1, lader=lader)
        self.assertEqual(len(geladen), 2)                               # nach 30 Tagen neu
        self.assertEqual(fb.holen(d, u, uhr=lambda: 9e9, lader=lambda u: None), (PNG, "image/png"))   # Fehler: altes Bild bleibt


class Cockpit(unittest.TestCase):
    def test_nachtragen_hoechstens_woechentlich_ohne_realtime(self):
        import evcockpit as ev
        gesichert = dict(ev._CFG)
        aufrufe = []

        class V:
            vin = "LGXCE0000GRAZ0001"
            pic_main_url = "https://cdn.byd.auto/m.png"

        class B:
            async def get_vehicles(s):
                aufrufe.append("get_vehicles")
                return [V()]
        try:
            ev._CFG.clear()
            ev._CFG.update(vin=V.vin)
            asyncio.run(ev._bild_url_nachtragen(B(), V.vin, uhr=lambda: 10**9))
            self.assertEqual(ev._CFG["byd_bild_url"], "https://cdn.byd.auto/m.png")
            ev._CFG.pop("byd_bild_url")
            asyncio.run(ev._bild_url_nachtragen(B(), V.vin, uhr=lambda: 10**9 + 3600))
            self.assertEqual(aufrufe, ["get_vehicles"])                 # innerhalb einer Woche kein zweiter Abruf
        finally:
            ev._CFG.clear()
            ev._CFG.update(gesichert)


if __name__ == "__main__":
    unittest.main()
