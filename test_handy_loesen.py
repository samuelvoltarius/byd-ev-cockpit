"""1.30: "Steuern ueber Panoptes entfernen" (/panoptes/handy/aus) vergisst die Handy-Kopplung samt Zugang ueber das Internet."""
import os
import tempfile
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
import bruecke_client as bc
import panoptes_source as ps

BEIDE = {"vin": "x", "panoptes": True, "panoptes_url": "http://10.0.0.2:8180", "panoptes_jwt": "LESEN", "panoptes_handy_jwt": "STEUERN"}


class Loesen(unittest.TestCase):
    def setUp(self):
        self.gespeichert = []
        for p in (mock.patch.dict(ev._CFG, BEIDE, clear=True), mock.patch.dict(ev._PANOPTES, {}), mock.patch.dict(ev._WEG, {"key": None}),
                  mock.patch.dict(ev._BR, {}), mock.patch.object(ps, "WEG", None),
                  mock.patch.object(ev, "save_cfg", lambda c: self.gespeichert.append(dict(c)))):
            p.start()
            self.addCleanup(p.stop)

    def test_steuern_weg_lesen_bleibt(self):
        z = bc.neue_schluessel()
        ev._CFG.update({"bruecke_" + k: v for k, v in dict(z, p="P", a_pub="A", server=bc.STANDARD_SERVER).items()})
        self.assertEqual(ev._panoptes_obj().jwt, "STEUERN")
        self.assertIsNotNone(ps.WEG)
        self.assertEqual(ev._handy_loesen(), {"ok": True})
        self.assertEqual(self.gespeichert[-1], {k: v for k, v in BEIDE.items() if k != "panoptes_handy_jwt"})
        self.assertIsNone(ps.WEG)                                   # kein Weg ueber das Internet mehr
        self.assertEqual(ev._panoptes_obj().jwt, "LESEN")
        self.assertFalse(ev._handy_loesbar())

    def test_nicht_wenn_danach_nichts_mehr_ginge(self):
        for aenderung in ({"panoptes_jwt": "STEUERN"}, {"panoptes_jwt": ""}, {"panoptes_handy_jwt": ""}, {"panoptes_url": bc.NUR_BRUECKE}):
            with mock.patch.dict(ev._CFG, aenderung):
                self.assertFalse(ev._handy_loesbar(), aenderung)
                self.assertFalse(ev._handy_loesen()["ok"])
        self.assertEqual(self.gespeichert, [])

    def test_knopf_auf_der_seite_und_uebersetzt(self):
        self.assertIn("if(VOR.handy_loesbar)", ev.WIZARD)
        self.assertIn("/panoptes/handy/aus", ev.WIZARD)
        self.assertIn("Steuern über Panoptes entfernen", ev._I18N)


if __name__ == "__main__":
    unittest.main()
