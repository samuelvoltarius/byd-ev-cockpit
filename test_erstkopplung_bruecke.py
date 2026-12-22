# -*- coding: utf-8 -*-
"""1.28 (Rest von U-11): erstes Koppeln NUR ueber die Bruecke - Kopplungslink v2 ohne erreichbare Adresse, wie die Handy-App
(AppLogik.einmalZugang / koppelnUeberInternet). Gegen den ECHTEN Bruecken-Server (wie test_bruecke_client) und eine nachgebaute
Auto-Seite, die /auth/kopplung und /api/handy/v1/bruecke beantwortet und prueft, dass der Handy-Schluessel der Anmeldung derselbe
ist wie im Handshake. Kein echtes Auto."""
import base64
import hashlib
import http.client
import json
import threading
import time
import unittest
from http.server import ThreadingHTTPServer
from unittest import mock

import bruecke_client as bc
import evcockpit as ev
import noise_rein as nr
import panoptes_source as ps
import zugang
from test_bruecke_client import AutoAttrappe, Dienst, b64, geheimnis, server


def link(d):
    return "https://byd.serveone.at/p/#k=" + base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")


K32 = b64(b"\x01" * 32)


class Merker:
    """'erlaubte Handy-Schluessel' fuer die Auto-Attrappe: beim Einmal-Zugang kennt das Auto H noch nicht - es nimmt jeden und merkt ihn."""

    def __init__(self, fest=()):
        self.fest, self.gesehen = set(fest), []

    def __contains__(self, h):
        self.gesehen.append(h)
        return True if not self.fest else h in self.fest


class Lesen(unittest.TestCase):
    def test_einmal_zugang_aus_link(self):
        z = ps.einmal_zugang_aus_link(link({"v": 2, "c": "K4711x", "b": {"p": K32, "a": K32, "z": K32}}))
        self.assertEqual(z, {"p": K32, "a_pub": K32, "g_handy": K32, "server": bc.STANDARD_SERVER})
        z = ps.einmal_zugang_aus_link(link({"v": 2, "c": "K4711x", "b": {"p": K32, "a": K32, "z": K32, "s": "https://x.example/bruecke/"}}))
        self.assertEqual(z["server"], "https://x.example/bruecke")

    def test_ohne_oder_kaputter_einmal_zugang(self):
        for b in ({}, {"p": K32, "a": K32}, {"p": "P", "a": "A", "z": "Z"}, {"p": K32, "a": K32, "z": K32, "s": "http://fremd.example"}):
            self.assertIsNone(ps.einmal_zugang_aus_link(link({"v": 2, "c": "K4711x", "u": ["http://10.0.0.2:8180"], "b": b})), b)
        self.assertIsNone(ps.einmal_zugang_aus_link("482913"))

    def test_nur_bruecke_hat_keinen_direktweg(self):
        aufrufe = []
        w = bc.Weg(bc.NUR_BRUECKE, object(), lambda *a, **k: aufrufe.append(a), lambda *a, **k: aufrufe.append(a))
        self.assertFalse(w._direkt_moeglich())
        w2 = bc.Weg("http://10.0.0.2:8180", object(), None, None)
        self.assertTrue(w2._direkt_moeglich())


@unittest.skipIf(server is None, "Bruecken-Server (F:\\panoptes-community) nicht gefunden")
class MitEchtemServer(unittest.TestCase):
    def setUp(self):
        self.d = Dienst()
        self.addCleanup(self.d.stop)
        self.p, _ = geheimnis()
        self.g_auto, g_hash = geheimnis()
        self.d.rest("POST", "/bruecke/v1/postfach", {"p": self.p, "g_hash": g_hash})
        self.auto_s = nr.schluesselpaar()
        self.z, z_hash = geheimnis()                             # Einmal-Zugang aus dem QR
        self.d.rest("POST", "/bruecke/v1/postfach/%s/zugang" % self.p, {"g_handy_hash": z_hash}, g=self.g_auto)
        self.server = "http://127.0.0.1:%d/bruecke" % self.d.port
        self.einmal = bc.einmal_zugang({"p": self.p, "a": b64(self.auto_s[1]), "z": self.z, "s": self.server})
        self.merker = Merker()
        self.anmeldung = {}

    def routen(self, code="K4711x", a_pub=None, grund=None):
        def r(req):
            body = json.loads(req.get("b") or "{}")
            if req["p"] == "/auth/kopplung":
                if body.get("code") != code or body.get("art") != "handy":
                    return 401, {"content-type": "application/json"}, json.dumps({"success": False})
                return 200, {"content-type": "application/json"}, json.dumps({"success": True, "jwt": "jwt-handy", "kopplungId": "k-7"})
            if req["p"] == "/api/handy/v1/bruecke":
                auth = {k.lower(): v for k, v in req["h"].items()}.get("authorization")
                if auth != "Bearer jwt-handy":
                    return 401, {}, "{}"
                if grund:
                    return 409, {"content-type": "application/json"}, json.dumps({"ok": False, "grund": grund})
                # Das Auto prueft: derselbe Schluessel wie im Handshake dieses Kanals
                if body.get("h_pub") != self.merker.gesehen[-1]:
                    return 400, {"content-type": "application/json"}, json.dumps({"ok": False, "grund": "schluessel"})
                self.anmeldung.update(body)
                zh = hashlib.sha256(bc.b64u_ent(body["g_handy"])).hexdigest()
                self.d.rest("POST", "/bruecke/v1/postfach/%s/zugang" % self.p, {"g_handy_hash": zh}, g=self.g_auto)
                return 200, {"content-type": "application/json"}, json.dumps(
                    {"ok": True, "bruecke": {"p": self.p, "a_pub": a_pub or b64(self.auto_s[1]), "server": self.server}})
            if req["p"] == "/api/mqtt/telemetry":
                return 200, {"content-type": "application/json"}, json.dumps({"soc": 64})
            return 404, {}, "{}"
        return r

    def auto(self, **kw):
        a = AutoAttrappe(self.d.port, self.p, self.g_auto, self.auto_s, self.merker, self.routen(**kw))
        a.start()
        self.assertTrue(a.bereit.wait(5))
        time.sleep(0.3)
        self.addCleanup(lambda: setattr(a, "stop", True))
        return a

    def test_erstkopplung_ganz_und_danach_eigener_zugang(self):
        a = self.auto()
        r = bc.erstkopplung(self.einmal, "K4711x", "Cockpit-Test")
        self.assertEqual((r["jwt"], r["kopplung_id"]), ("jwt-handy", "k-7"))
        f = r["felder"]
        self.assertEqual(sorted(f), sorted(ev._BRUECKE_FELDER))
        self.assertTrue(all(f.values()))
        self.assertEqual(f["bruecke_a_pub"], self.einmal["a_pub"])
        self.assertNotEqual(f["bruecke_g_handy"], self.z)                      # eigener Zugang, nicht der Einmal-Zugang
        self.assertEqual(f["bruecke_h_pub"], self.anmeldung["h_pub"])
        self.assertEqual(self.merker.gesehen[-1], f["bruecke_h_pub"])         # derselbe H im Handshake
        self.assertEqual([q["p"] for q in a.gesehen], ["/auth/kopplung", "/api/handy/v1/bruecke"])
        self.assertEqual(json.loads(a.gesehen[0]["b"])["code"], "K4711x")
        # Mit dem gespeicherten eigenen Zugang geht es danach weiter
        self.merker.fest = {f["bruecke_h_pub"]}
        b = bc.Bruecke({k[len("bruecke_"):]: v for k, v in f.items()})
        self.addCleanup(b.schliessen)
        self.assertEqual(json.loads(b.anfrage("GET", "/api/mqtt/telemetry", timeout=8)["b"]), {"soc": 64})

    def test_falscher_code(self):
        self.auto(code="anders")
        with self.assertRaises(bc.BrueckeFehler) as e:
            bc.erstkopplung(self.einmal, "K4711x", "x")
        self.assertEqual(e.exception.grund, "code")

    def test_anderer_autoschluessel_als_im_qr(self):
        self.auto(a_pub=K32)
        with self.assertRaises(bc.BrueckeFehler) as e:
            bc.erstkopplung(self.einmal, "K4711x", "x")
        self.assertEqual(e.exception.grund, "falscher_schluessel")

    def test_unterwegs_am_auto_aus(self):
        self.auto(grund="bruecke_aus")
        with self.assertRaises(bc.BrueckeFehler) as e:
            bc.erstkopplung(self.einmal, "K4711x", "x")
        self.assertEqual(e.exception.grund, "bruecke_aus")
        self.assertIn("unterwegs", str(e.exception))

    def test_einmal_zugang_unbekannt_heisst_qr_alt(self):
        self.auto()
        falsch = dict(self.einmal, g_handy=geheimnis()[0])
        with self.assertRaises(bc.BrueckeFehler) as e:
            bc.erstkopplung(falsch, "K4711x", "x", timeout=6)
        self.assertEqual(e.exception.grund, "qr_alt")


class Handler(unittest.TestCase):
    """/panoptes/test und /save im Cockpit: ohne erreichbare Adresse wird ueber die Bruecke gekoppelt und alles gespeichert."""

    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port, cls.key = cls.srv.server_address[1], ev._zugang_schluessel()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def frage(self, pfad, body):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request("POST", pfad, body=json.dumps(body).encode(),
                  headers={"Host": "127.0.0.1:%d" % self.port, zugang.KOPF: self.key, "Content-Type": "application/json"})
        d = json.loads(c.getresponse().read())
        c.close()
        return d

    FELDER = {"bruecke_p": K32, "bruecke_a_pub": K32, "bruecke_server": "https://byd.serveone.at/bruecke",
              "bruecke_h_priv": K32, "bruecke_h_pub": K32, "bruecke_g_handy": K32}

    def test_ohne_adresse_ueber_die_bruecke_und_speichern(self):
        aufrufe = []

        def erst(einmal, code, name, **kw):
            aufrufe.append((einmal, code))
            return {"jwt": "jwt-handy", "kopplung_id": "k-7", "felder": dict(self.FELDER)}
        lk = link({"v": 2, "c": "K4711x", "b": {"p": K32, "a": K32, "z": K32}})
        with mock.patch.object(bc, "erstkopplung", erst), mock.patch.object(ev, "nutzer_aktion", lambda **k: None), \
                mock.patch.object(ev, "ping_optin", lambda: None):
            d = self.frage("/panoptes/test", {"url": "", "code": lk})
            self.assertEqual(d, {"ok": True, "soc": None, "url": bc.NUR_BRUECKE, "bruecke": True})
            self.assertEqual(aufrufe[0][1], "K4711x")
            self.assertEqual(aufrufe[0][0]["g_handy"], K32)
            alt = dict(ev._CFG)
            self.addCleanup(lambda: (ev.save_cfg(alt), ev.load_cfg()))
            s = self.frage("/save", {"datenquelle": "panoptes", "panoptes_url": d["url"], "panoptes_code": "", "disclaimer_ok": True})
            self.assertTrue(s.get("ok"), s)
        cfg = ev.load_cfg() or ev._CFG
        self.assertEqual(cfg.get("panoptes_url"), bc.NUR_BRUECKE)
        self.assertEqual(cfg.get("panoptes_handy_jwt"), "jwt-handy")
        self.assertEqual(cfg.get("panoptes_jwt"), "jwt-handy")
        self.assertEqual(cfg.get("panoptes_kopplung_id"), "k-7")
        self.assertEqual(cfg.get("panoptes_code"), "")
        for k, v in self.FELDER.items():
            self.assertEqual(cfg.get(k), v, k)
        self.assertTrue(ev._panoptes_gekoppelt())
        self.assertIsNotNone(ev._bruecke_zugang())
        self.assertEqual(ev._bruecke_hinweis(), "")

    def test_fehler_der_bruecke_in_klartext(self):
        def erst(*a, **kw):
            raise bc.BrueckeFehler("qr_alt")
        lk = link({"v": 2, "c": "K4711x", "b": {"p": K32, "a": K32, "z": K32}})
        with mock.patch.object(bc, "erstkopplung", erst):
            d = self.frage("/panoptes/test", {"url": "", "code": lk})
        self.assertEqual(d, {"ok": False, "error": bc.GRUND_TEXT["qr_alt"]})

    def test_ohne_einmal_zugang_bleibt_der_alte_satz(self):
        d = self.frage("/panoptes/test", {"url": "", "code": link({"v": 2, "c": "K4711x", "b": {"p": "P", "a": "A", "z": "Z"}})})
        self.assertEqual(d, {"ok": False, "error": ev.PANOPTES_NUR_UNTERWEGS})


if __name__ == "__main__":
    unittest.main()
