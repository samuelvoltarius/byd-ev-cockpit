"""1.27.0 (V-4/F-8 "Das Auto ist die Mitte"): Routen gehen ueber das Auto wie in der Handy-App.

Geprueft: die Anfragen entsprechen den Vertragsbeispielen (gemeinsam/vertraege/auto-handy), das Cockpit schickt nie eine Position,
nur die vier Routen-Aktionen gehen ueber diesen Weg, und der ganze Ablauf planen -> Stand -> Ins Auto (plan_id) -> Stand laeuft
gegen ein nachgebautes Auto. Ohne gekoppeltes Auto bleibt der alte Planer-Weg (Rueckfall)."""
import http.client
import json
import os
import tempfile
import threading
import unittest
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import auto_route as ar
import zugang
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

V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gemeinsam", "vertraege", "auto-handy")
PID = "p_" + "0123456789abcdef" * 2
GRAZ = {"name": "Graz", "lat": 47.0707, "lon": 15.4395}


def beispiel(name):
    with open(os.path.join(V, name), encoding="utf-8") as f:
        return json.loads(f.read().replace("p_<32 hex>", PID))


def typ(w):
    return "zahl" if isinstance(w, (int, float)) and not isinstance(w, bool) else type(w).__name__


class Vertrag(unittest.TestCase):
    def pruefe(self, gesendet, datei):
        soll = beispiel(datei)
        for k, w in gesendet.items():
            self.assertIn(k, soll, "%s: Feld %r steht nicht im Vertrag" % (datei, k))
            self.assertEqual(typ(w), typ(soll[k]), "%s: Feld %r" % (datei, k))
        self.assertEqual(gesendet["aktion"], soll["aktion"])

    def test_plan_vorschau_wie_im_vertrag(self):
        b = ar.plan_vorschau_body(GRAZ, [{"ort_id": "o_arbeit"}, {"name": "Leoben", "lat": 47.38, "lon": 15.09}])
        self.pruefe(b, "plan-vorschau.anfrage.json")
        self.assertEqual(b["ziel"], GRAZ)
        self.assertEqual(b["zwischenziele"][0], {"ort_id": "o_arbeit"})          # Favorit nur als Kennung
        for o in [b["ziel"]] + b["zwischenziele"]:
            for k in o:
                self.assertIn(k, ("name", "lat", "lon", "ort_id"))
        self.assertNotIn("zwischenziele", ar.plan_vorschau_body(GRAZ))         # keine = Feld weglassen (wie die Handy-App)

    def test_nie_eine_position_des_cockpits(self):
        b = json.dumps(ar.plan_vorschau_body(GRAZ))
        for k in ("start", "position", "soc", "fahrzeug", "von"):
            self.assertNotIn('"%s"' % k, b)

    def test_falsche_angaben(self):
        for z in (None, {}, {"lat": 91, "lon": 0}, {"lat": 0, "lon": 0}, {"lat": "47", "lon": 15}, {"ort_id": "../x"}, {"lat": True, "lon": 1}):
            with self.assertRaises(ValueError):
                ar.plan_vorschau_body(z)
        with self.assertRaises(ValueError):
            ar.plan_vorschau_body(GRAZ, [GRAZ] * 6)
        with self.assertRaises(ValueError):
            ar.plan_vorschau_body(GRAZ, [None])

    def test_route_mit_plan_id_wie_im_vertrag(self):
        b = ar.route_body(PID)
        self.pruefe(b, "route.anfrage.json")
        self.assertEqual(b, beispiel("route.anfrage.json"))
        for p in ("", None, "x_1234", "p_../..", "p_" + "a" * 90):
            with self.assertRaises(ValueError):
                ar.route_body(p)

    def test_stand_antwort_lesen(self):
        d = beispiel("plan-vorschau-stand.antwort.json")
        r = ar.frage("http://auto", "jwt", {"aktion": "plan_vorschau_stand"}, http=lambda *a, **k: d)
        self.assertEqual((r["ok"], r["status"], r["plan_id"]), (True, "bereit", PID))
        import planer_ansicht
        e = planer_ansicht.ergebnis(r["ergebnis"])
        self.assertEqual((e["plan_id"], e["km"], e["akku"]["soc_ankunft"], e["fahrbar"]), (PID, 302.7, 23, True))

    def test_fehler_antwort_lesen(self):
        r = ar.frage("http://auto", "jwt", {"aktion": "route_stand"}, http=lambda *a, **k: beispiel("aktion-fehler.antwort.json"))
        self.assertEqual(r, {"ok": False, "grund": "nicht_erlaubt"})
        self.assertIn("Route", ar.satz("nicht_erlaubt"))


class Frage(unittest.TestCase):
    def test_nur_die_vier_routen_aktionen(self):
        gesendet = []
        h = lambda *a, **k: gesendet.append(a) or {"ok": True}
        for akt in ("klima_an", "zusperren", "aufsperren", "hupe", "licht", None):
            self.assertEqual(ar.frage("http://auto", "jwt", {"aktion": akt}, http=h)["grund"], "nicht_erlaubt")
        self.assertEqual(gesendet, [])
        self.assertEqual(ar.frage("http://auto", "", {"aktion": "route_stand"}, http=h)["grund"], "nicht_angemeldet")
        for akt in ar.AKTIONEN:
            self.assertTrue(ar.frage("http://auto/", "jwt", {"aktion": akt}, http=h)["ok"])
        self.assertEqual(gesendet[0][0], "http://auto/api/handy/v1/aktion")

    def test_fehlerwege(self):
        import panoptes_source as ps

        def wirf(e):
            def h(*a, **k):
                raise e
            return h
        self.assertEqual(ar.frage("u", "j", {"aktion": "route"}, http=wirf(ps.NichtAngemeldet()))["grund"], "nicht_angemeldet")
        for code, g in ((404, "aktion"), (429, "ratenlimit"), (500, "keine_antwort")):
            e = urllib.error.HTTPError("u", code, "x", {}, None)
            self.assertEqual(ar.frage("u", "j", {"aktion": "route"}, http=wirf(e))["grund"], g)
        self.assertEqual(ar.frage("u", "j", {"aktion": "route"}, http=wirf(OSError()))["grund"], "keine_antwort")
        self.assertEqual(ar.frage("u", "j", {"aktion": "route"}, http=lambda *a, **k: {"_status": 403})["grund"], "nicht_erlaubt")
        self.assertEqual(ar.frage("u", "j", {"aktion": "route"}, http=lambda *a, **k: {"ok": False, "grund": "<b>x"})["grund"], "unbekannt")

    def test_antwort_wird_geprueft(self):
        r = ar.frage("u", "j", {"aktion": "route_stand"}, http=lambda *a, **k: {
            "ok": True, "status": "bereit", "titel": "Graz <script>", "km": 191.44, "plan_id": "p_<x>", "grund": "x" * 99})
        self.assertEqual(r, {"ok": True, "status": "bereit", "titel": "Graz  script", "km": 191.4})
        self.assertEqual(ar.frage("u", "j", {"aktion": "route"}, http=lambda *a, **k: {"ok": True, "status": "?"})["status"], "plant")

    def test_jeder_grund_aus_dem_vertrag_hat_einen_satz(self):
        for g in ("ort_unbekannt", "werte", "zu_viele_zwischenziele", "kein_planer", "keine_position", "laeuft_schon", "zu_oft",
                  "netz", "planer_recht_fehlt", "planer_fehler", "planer", "planer_alt", "zu_gross", "intern",
                  "plan_abgelaufen", "plan_unbekannt", "nicht_erlaubt", "aktion"):
            self.assertIn(g, ar.GRUND_TEXT, g)
        self.assertIn("xyz", ar.satz("xyz"))


class Auto(BaseHTTPRequestHandler):
    """Nachgebautes Panoptes: /api/handy/v1/aktion mit den Routen-Aktionen (Antworten wie im Vertrag)."""
    anfragen = []
    modus = ""          # "" normal, "alt" = kennt plan_vorschau nicht, "planer_alt" = Planer zu alt fuer die Vorschau

    def log_message(self, *a):
        pass

    def antworte(self, d):
        raw = json.dumps(d).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        Auto.anfragen.append((self.path, self.headers.get("Authorization"), None))
        if self.path == "/api/orte":           # Handy-Kopplung: nur Favoriten, ohne Koordinaten (Kern 0.1.38.10)
            return self.antworte({"liste": [{"id": "o_arbeit", "name": "Arbeit", "eigenschaften": {"favorit": True}},
                                            {"id": "o_alt", "name": "Alt", "eigenschaften": {"favorit": False}},
                                            {"id": "../x", "name": "Kaputt"}]})
        self.antworte({})

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        Auto.anfragen.append((self.path, self.headers.get("Authorization"), b))
        a = b.get("aktion")
        if a == "plan_vorschau":
            d = {"ok": False, "grund": "aktion"} if Auto.modus == "alt" else {"ok": True, "status": "plant"}
        elif a == "plan_vorschau_stand":
            d = {"ok": True, "status": "fehler", "code": "planer_alt"} if Auto.modus == "planer_alt" else beispiel("plan-vorschau-stand.antwort.json")
        elif a == "route":
            d = {"ok": True, "status": "plant"} if b.get("plan_id") == PID or b.get("ziel") else {"ok": False, "grund": "plan_unbekannt"}
        elif a == "route_stand":
            d = {"ok": True, "status": "bereit", "titel": "Graz", "km": 302.7}
        else:
            d = {"ok": False, "grund": "aktion"}
        self.antworte(d)


class Ablauf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.auto = ThreadingHTTPServer(("127.0.0.1", 0), Auto)
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        for s in (cls.auto, cls.srv):
            threading.Thread(target=s.serve_forever, daemon=True).start()
        cls.port = cls.srv.server_address[1]
        cls.key = ev._zugang_schluessel()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.auto.shutdown()

    def setUp(self):
        self.alt = dict(ev._CFG)
        Auto.anfragen.clear()
        Auto.modus = ""
        ev._RP2.clear()

    def tearDown(self):
        ev._CFG.clear()
        ev._CFG.update(self.alt)

    def koppeln(self):
        ev._CFG.update(panoptes=True, panoptes_url="http://127.0.0.1:%d" % self.auto.server_address[1], panoptes_code="test",
                       panoptes_handy_jwt="handy-jwt")
        for k in ("planer", "planer_token") + ev._BRUECKE_FELDER:
            ev._CFG.pop(k, None)

    def req(self, methode, pfad, body=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        h = {"Host": "127.0.0.1:%d" % self.port, zugang.KOPF: self.key, "Content-Type": "application/json"}
        c.request(methode, pfad, body=json.dumps(body).encode() if body is not None else None, headers=h)
        r = c.getresponse()
        d = json.loads(r.read() or b"{}")
        c.close()
        return r.status, d

    def test_ueber_das_auto_planen_und_schicken(self):
        self.koppeln()
        st, v = self.req("GET", "/rp/vorgaben")
        self.assertEqual((st, v["verbunden"], v["weg"]), (200, True, "auto"))
        st, d = self.req("POST", "/rp/plan", {"ziel": [GRAZ["lat"], GRAZ["lon"]], "ziel_name": "Graz", "start": [1, 2], "start_name": "x",
                                              "zwischen": [{"name": "Leoben", "lat": 47.38, "lon": 15.09}]})
        self.assertEqual(d, {"ok": True, "weg": "auto", "status": "plant"})
        pfad, auth, b = Auto.anfragen[-1]
        self.assertEqual((pfad, auth), ("/api/handy/v1/aktion", "Bearer handy-jwt"))
        self.assertEqual(b, {"aktion": "plan_vorschau", "ziel": GRAZ, "geometrie": "kurz",
                             "zwischenziele": [{"name": "Leoben", "lat": 47.38, "lon": 15.09}]})   # kein eigener Start, keine Position
        st, d = self.req("POST", "/rp/stand", {"was": "plan"})
        self.assertEqual((d["status"], d["plan"]["plan_id"], d["plan"]["ziel"]["name"], d["reicht"]["stufe"]), ("bereit", PID, "Graz", "ja"))
        st, d = self.req("POST", "/rp/an-auto", {})
        self.assertEqual(d, {"ok": True, "weg": "auto", "status": "plant"})
        self.assertEqual(Auto.anfragen[-1][2], {"aktion": "route", "plan_id": PID})     # GENAU dieser Plan
        st, d = self.req("POST", "/rp/stand", {"was": "route"})
        self.assertEqual(d, {"ok": True, "status": "bereit", "titel": "Graz", "km": 302.7})
        self.assertEqual([a[2]["aktion"] for a in Auto.anfragen], ["plan_vorschau", "plan_vorschau_stand", "route", "route_stand"])

    def test_favoriten_des_autos_als_ort_id(self):
        self.koppeln()
        st, d = self.req("GET", "/rp/favoriten")
        self.assertEqual(d["favoriten"], [{"ort_id": "o_arbeit", "name": "Arbeit"}])   # nur echte Favoriten, gueltige Kennung
        self.assertEqual(Auto.anfragen[-1][:2], ("/api/orte", "Bearer handy-jwt"))
        st, d = self.req("POST", "/rp/plan", {"ziel": None, "ziel_ort_id": "o_arbeit", "ziel_name": "Arbeit"})
        self.assertEqual(d["status"], "plant")
        self.assertEqual(Auto.anfragen[-1][2]["ziel"], {"ort_id": "o_arbeit"})          # nur die Kennung, das Auto loest auf
        st, d = self.req("POST", "/rp/plan", {"ziel_ort_id": "../etc", "ziel_name": "x"})
        self.assertFalse(d["ok"])

    def test_favoriten_ohne_auto_leer(self):
        ev._CFG.pop("panoptes_handy_jwt", None)
        st, d = self.req("GET", "/rp/favoriten")
        self.assertEqual(d, {"ok": True, "favoriten": []})
        self.assertEqual(Auto.anfragen, [])

    def test_weg_a_wenn_das_auto_keine_vorschau_kennt(self):
        self.koppeln()
        Auto.modus = "alt"
        st, d = self.req("POST", "/rp/plan", {"ziel": [GRAZ["lat"], GRAZ["lon"]], "ziel_name": "Graz"})
        self.assertEqual(d, {"ok": True, "weg": "auto", "status": "direkt"})
        self.assertEqual(Auto.anfragen[-1][2], {"aktion": "route", "ziel": GRAZ})        # wie PanoptesApi.route: ohne Vorschau

    def test_weg_a_wenn_der_planer_zu_alt_ist(self):
        self.koppeln()
        Auto.modus = "planer_alt"
        self.req("POST", "/rp/plan", {"ziel_ort_id": "o_arbeit", "ziel_name": "Arbeit", "zwischen": [{"name": "Leoben", "lat": 47.38, "lon": 15.09}]})
        st, d = self.req("POST", "/rp/stand", {"was": "plan"})
        self.assertEqual(d["status"], "direkt")
        self.assertEqual(Auto.anfragen[-1][2], {"aktion": "route", "ziel": {"ort_id": "o_arbeit"},
                                                "zwischenziele": [{"name": "Leoben", "lat": 47.38, "lon": 15.09}]})
        self.assertEqual([a[2]["aktion"] for a in Auto.anfragen], ["plan_vorschau", "plan_vorschau_stand", "route"])

    def test_ins_auto_erst_nach_einem_plan(self):
        self.koppeln()
        st, d = self.req("POST", "/rp/an-auto", {})
        self.assertFalse(d["ok"])
        self.assertIn("zuerst", d["error"])
        self.assertEqual(Auto.anfragen, [])

    def test_ohne_auto_und_ohne_planer_nicht_verbunden(self):
        for k in ("panoptes_handy_jwt", "planer", "planer_token"):
            ev._CFG.pop(k, None)
        st, v = self.req("GET", "/rp/vorgaben")
        self.assertEqual((v["verbunden"], v["weg"]), (False, ""))
        st, d = self.req("POST", "/rp/stand", {"was": "plan"})
        self.assertFalse(d["ok"])
        st, d = self.req("POST", "/rp/plan", {"ziel": [47.07, 15.44], "ziel_name": "Graz"})
        self.assertFalse(d["ok"])
        self.assertIn("Routenplaner", d["error"])
        self.assertEqual(Auto.anfragen, [])

    def test_ohne_auto_bleibt_der_planer_weg(self):
        for k in ("panoptes_handy_jwt",):
            ev._CFG.pop(k, None)
        ev._CFG.update(planer=True, planer_token="g:" + "b" * 64)
        st, v = self.req("GET", "/rp/vorgaben")
        self.assertEqual((v["verbunden"], v["weg"]), (True, "planer"))

    def test_die_alte_zweite_oberflaeche_ist_weg(self):
        src = cockpit_quelle.lesen()
        for w in ('"/route/plan"', '"/route/an-auto"', "_RPLAN", "function rPlanen"):
            self.assertNotIn(w, src)
        self.assertIn('href="/routenplaner"', src)


if __name__ == "__main__":
    unittest.main()
