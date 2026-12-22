"""1.30: "Abmelden" loescht wirklich alles, was das Cockpit auf dem Rechner angelegt hat, und sagt ehrlich, was bleibt."""
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import abmelden
import geheim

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


class Abmelden(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.ping = []
        self.ping_ok = True
        for ziel, name, wert in ((ev, "CFG_DIR", self.dir), (ev, "CFG_FILE", self.dir / "config.json"),
                                 (ev, "CACHE_FILE", self.dir / "cache.json"),
                                 (ev, "_ping_id_loeschen", lambda k: (self.ping.append(k), self.ping_ok)[1]),
                                 (geheim, "WARNUNG", "")):
            p = mock.patch.object(ziel, name, wert)
            p.start()
            self.addCleanup(p.stop)
        for n in ev._LEER:
            p = mock.patch.dict(getattr(ev, n), {}, clear=False)
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(ev._ABGEMELDET.clear)

    def fuellen(self):
        for n in abmelden.DATEIEN:
            (self.dir / n).write_text("x", "utf-8")
        for n in ("config.json.12.34.neu", "fahrzeugbild.bin.neu", "planer_faktor.tmp", "vehicles.json.tmp"):
            (self.dir / n).write_text("x", "utf-8")
        (self.dir / "modelle").mkdir()
        (self.dir / "modelle" / "auto.glb").write_text("x", "utf-8")
        (self.dir / "notiz-vom-nutzer.txt").write_text("bleibt", "utf-8")

    def test_alle_dateien_weg_fremdes_bleibt(self):
        self.fuellen()
        r = ev._abmelden()
        self.assertEqual(r, {"ok": True, "fehler": [], "bleibt": []})
        self.assertEqual([f.name for f in self.dir.iterdir()], ["notiz-vom-nutzer.txt"])

    def test_jede_datei_des_cockpits_ist_erfasst(self):
        """Neue Datei im Einstellungsordner? Dann gehoert sie auch in die Liste."""
        import re
        q = open(ev.__file__, encoding="utf-8").read()
        namen = set(re.findall(r'CFG_DIR / "([^"]+)"', q))
        self.assertGreater(len(namen), 8)
        self.assertEqual(namen - set(abmelden.DATEIEN + abmelden.ORDNER), set())

    def test_speicher_leer_und_ehrlich_was_bleibt(self):
        ev._CFG.update(vin="x", panoptes_url="http://10.0.0.2:8180", panoptes_jwt="J", planer_token="T", ha=True, install_id="abc")
        ev._STATE.update(latitude=48.3, soc=50)
        ev._VORSCHAU["a"] = b"bild"
        ev._PAN_TEST["jwt"] = "J"
        self.ping_ok = False
        r = ev._abmelden()
        self.assertEqual(self.ping, ["abc"])
        self.assertEqual((ev._CFG, ev._STATE, ev._VORSCHAU, ev._PAN_TEST["jwt"]), ({}, {}, {}, ""))
        self.assertEqual(len(r["bleibt"]), 4)                      # Auto, Planer, Home Assistant, Zaehldienst
        for satz in r["bleibt"]:
            self.assertIn(satz, ev._I18N)

    def test_ohne_zaehlung_kein_kontakt(self):
        ev._CFG.update(vin="x")
        self.assertEqual(ev._abmelden()["bleibt"], [])
        self.assertEqual(self.ping, [])

    def test_alter_faden_schreibt_nichts_zurueck(self):
        weiter, fertig = threading.Event(), threading.Event()

        def alt():
            weiter.wait(5)
            ev.save_cfg({"password": "alt"})
            ev.save_cache({"soc": 1})
            fertig.set()
        threading.Thread(target=alt, daemon=True).start()
        ev._CFG["vin"] = "x"
        ev._abmelden()
        weiter.set()
        self.assertTrue(fertig.wait(5))
        self.assertEqual(list(self.dir.iterdir()), [])
        ev.save_cfg({"layout": {}})                                # eine neue Anfrage (Assistent) darf wieder speichern
        self.assertTrue((self.dir / "config.json").exists())

    def test_nicht_loeschbares_wird_genannt(self):
        self.fuellen()
        echt = Path.unlink

        def unlink(p, *a, **k):
            if p.name == "sentry.jpg":
                raise PermissionError("offen")
            return echt(p, *a, **k)
        with mock.patch.object(Path, "unlink", unlink):
            r = ev._abmelden()
        self.assertEqual((r["ok"], r["fehler"]), (False, ["sentry.jpg"]))

    def test_schluesselbund_wird_geleert_und_nachgesehen(self):
        bund = {("P", "password"): "a", ("P", "bruecke_p"): "b", ("anderes", "password"): "bleibt"}
        with mock.patch.object(geheim, "backend", lambda: "secretservice"), \
                mock.patch.object(geheim, "_kc_loeschen", lambda p, f: bund.pop((p, f), None) if f != "bruecke_p" else None), \
                mock.patch.object(geheim, "_kc_lesen", lambda p, f: bund.get((p, f))):
            self.assertEqual(geheim.alles_loeschen("P"), ["bruecke_p"])
        self.assertEqual(bund[("anderes", "password")], "bleibt")

    def test_zugang_bleibt_im_offenen_browser_gueltig(self):
        import zugang
        zugang.schluessel_ablegen(self.dir, "k" * 32)
        zugang.schluessel_ablegen(self.dir, "z" * 32)              # vorhandener Schluessel wird nie ersetzt
        self.assertEqual(zugang.schluessel_laden(self.dir), "k" * 32)


if __name__ == "__main__":
    unittest.main()
