"""U-11 (1.27.0): Kopplungslink v2 aus Panoptes (QR, .../p/#k=<base64url JSON>) wie die Handy-App lesen und die direkten
Adressen aus dem Link probieren. Ohne Netz: Panoptes wird durch eine Attrappe ersetzt."""
import base64
import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest import mock

import evcockpit as ev
import panoptes_source as ps
import zugang


def link(d, vorne="https://byd.serveone.at/p/"):
    return vorne + "#k=" + base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")


class Lesen(unittest.TestCase):
    def test_v2_mit_adressen(self):
        r = ps.kopplungslink_v2(link({"v": 2, "c": "K4711x", "u": ["http://100.64.1.2:8180", "http://192.168.1.50:8180/", "ftp://x"],
                                      "b": {"p": "P", "a": "A", "z": "Z"}}))
        self.assertEqual(r, {"code": "K4711x", "urls": ["http://100.64.1.2:8180", "http://192.168.1.50:8180"], "bruecke": True})

    def test_v2_nur_bruecke_und_ohne_einmal(self):
        self.assertEqual(ps.kopplungslink_v2(link({"v": 2, "c": "abcd", "b": {"p": "P", "a": "A", "z": "Z"}})),
                         {"code": "abcd", "urls": [], "bruecke": True})
        self.assertEqual(ps.kopplungslink_v2(link({"v": 2, "c": "abcd", "u": ["http://10.0.0.2:8180"], "b": {}})),
                         {"code": "abcd", "urls": ["http://10.0.0.2:8180"], "bruecke": False})

    def test_alles_verbinden_nimmt_nur_den_cockpit_code(self):
        d = {"v": 2, "c": "HANDY1", "u": ["http://10.0.0.2:8180"], "b": {"p": "P", "a": "A", "z": "Z"},
             "g": {"cockpit": "COCKPIT1", "homeassistant": "HA1234"}}
        soll = {"code": "COCKPIT1", "urls": ["http://10.0.0.2:8180"], "bruecke": False}
        self.assertEqual(ps.kopplungslink_v2(link(d)), soll)
        self.assertIsNone(ps.einmal_zugang_aus_link(link(d)))          # der Einmal-Zugang gehoert dem Handy
        ohne_handy = {k: v for k, v in d.items() if k not in ("c", "b")}
        self.assertEqual(ps.kopplungslink_v2(link(ohne_handy)), soll)
        self.assertEqual(ps.kopplungslink_v2(link({**d, "g": {"homeassistant": "HA1234"}}))["code"], "")
        self.assertIsNone(ps.kopplungslink_v2(link({**d, "g": {"cockpit": "a b"}})))

    def test_kaputt_oder_fremd(self):
        for t in ("", "482913", "https://x/#k=@@@", link({"v": 1, "c": "abcd", "u": ["http://a"]}),
                  link({"v": 2, "c": "a b", "u": ["http://a"]}), link({"v": 2, "c": "abcd"}),
                  link({"v": 2, "c": "abcd", "u": ["javascript:alert(1)"]}), "https://x/#k=" + "A" * 5000):
            self.assertIsNone(ps.kopplungslink_v2(t), t[:40])
        # alter Link bleibt beim alten Leser
        self.assertIsNone(ps.kopplungslink_v2("http://100.1.2.3:8180/system.html#koppeln=482913"))
        self.assertEqual(ps.aus_kopplungslink("http://100.1.2.3:8180/system.html#koppeln=482913"), ("http://100.1.2.3:8180", "482913"))


class Attrappe:
    """Wie panoptes_source.Panoptes, ohne Netz: nur ERREICHBAR antwortet; CODE ist der richtige Code."""
    ERREICHBAR, CODE, versuche = "", "", []

    def __init__(self, url, code, jwt):
        self.url, self.code, self.jwt = url, code, jwt
        self.code_verbraucht, self.letzter_fehler = False, ""

    def lies(self):
        Attrappe.versuche.append((self.url, self.code))
        if self.url != Attrappe.ERREICHBAR:
            return None                                    # nicht erreichbar: Code bleibt unverbraucht
        if self.code != Attrappe.CODE:
            self.letzter_fehler = "nicht_angemeldet"
            return None
        self.code_verbraucht, self.jwt = True, "jwt-neu"
        return {"soc": 61}


class Handler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port, cls.key = cls.srv.server_address[1], ev._zugang_schluessel()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_link_nur_fuer_andere_geraete_verbraucht_nichts(self):
        d = self.frage({"code": link({"v": 2, "c": "HANDY1", "u": ["http://10.0.0.2:8180"], "g": {"homeassistant": "HA1234"}})})
        self.assertFalse(d["ok"])
        self.assertIn("Alles verbinden", d["error"])
        self.assertEqual(Attrappe.versuche, [])

    def setUp(self):
        Attrappe.versuche = []
        self.p = mock.patch.object(ps, "Panoptes", Attrappe)
        self.p.start()

    def tearDown(self):
        self.p.stop()

    def frage(self, body):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request("POST", "/panoptes/test", body=json.dumps(body).encode(),
                  headers={"Host": "127.0.0.1:%d" % self.port, zugang.KOPF: self.key, "Content-Type": "application/json"})
        d = json.loads(c.getresponse().read())
        c.close()
        return d

    def test_zweite_adresse_antwortet(self):
        Attrappe.ERREICHBAR, Attrappe.CODE = "http://192.168.1.50:8180", "K4711x"
        d = self.frage({"url": "", "code": link({"v": 2, "c": "K4711x", "u": ["http://100.64.1.2:8180", "http://192.168.1.50:8180"],
                                                "b": {"p": "P", "a": "A", "z": "Z"}})})
        self.assertEqual(d, {"ok": True, "soc": 61, "url": "http://192.168.1.50:8180"})
        self.assertEqual(Attrappe.versuche, [("http://100.64.1.2:8180", "K4711x"), ("http://192.168.1.50:8180", "K4711x")])

    def test_falscher_code_stoppt_sofort(self):
        Attrappe.ERREICHBAR, Attrappe.CODE = "http://100.64.1.2:8180", "anders"
        d = self.frage({"code": link({"v": 2, "c": "K4711x", "u": ["http://100.64.1.2:8180", "http://192.168.1.50:8180"]})})
        self.assertFalse(d["ok"])
        self.assertIn("Kopplungs-Code", d["error"])
        self.assertEqual(len(Attrappe.versuche), 1)       # nicht mit demselben Code weiter herumprobieren

    def test_nur_unterwegs_klarer_satz(self):
        Attrappe.ERREICHBAR = "http://niemand"
        for lk in (link({"v": 2, "c": "K4711x", "b": {"p": "P", "a": "A", "z": "Z"}}),
                   link({"v": 2, "c": "K4711x", "u": ["http://100.64.1.2:8180"], "b": {"z": "Z"}})):
            d = self.frage({"code": lk})
            self.assertEqual(d, {"ok": False, "error": ev.PANOPTES_NUR_UNTERWEGS})

    def test_eingetragene_adresse_zuerst(self):
        Attrappe.ERREICHBAR, Attrappe.CODE = "http://10.0.0.9:8180", "K4711x"
        d = self.frage({"url": "10.0.0.9:8180", "code": link({"v": 2, "c": "K4711x", "u": ["http://100.64.1.2:8180"]})})
        self.assertTrue(d["ok"])
        self.assertEqual(Attrappe.versuche, [("http://10.0.0.9:8180", "K4711x")])


if __name__ == "__main__":
    unittest.main()
