"""Q-4 (Cockpit-Teil): ALLE Admin- und Steuerwege ohne Schluessel -> abgelehnt, und es passiert nichts.

Die Wege werden nicht von Hand gelistet, sondern aus dem Quelltext von evcockpit.H geholt (Python-AST statt Suchmuster):
jeder Vergleich des Pfads in do_GET/do_POST (``p == "/x"``, ``p in ("/a", "/b")``, ``u.path == ...``, ``p.startswith(...)``).
Ein neuer Weg ist damit automatisch mitgeprueft. Offen sind nur die ausdruecklich offenen Wege aus zugang.py.
Geprueft je Weg: ohne Schluessel 401 (POST und GET), fremde Herkunft trotz Schluessel 403 (POST), fremder Host 421
(auch mit Schluessel). Waehrend der abgelehnten Anfragen darf kein Befehl ans Auto, an die Wallbox oder den Planer gehen."""
import ast
import http.client
import json
import os
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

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

QUELLE = cockpit_quelle.lesen()
OFFEN_GET = set(zugang.OFFEN) | set(zugang.RUECKWEGE) | {"/zugang"}


def _ist_pfad(n):
    """p, path oder u.path / self.path (der Pfad der Anfrage)."""
    return (isinstance(n, ast.Name) and n.id in ("p", "path", "pfad")) or (isinstance(n, ast.Attribute) and n.attr == "path")


def _texte(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, str):
        return [n.value]
    if isinstance(n, (ast.Tuple, ast.List, ast.Set)):
        return [e.value for e in n.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
    return []


def wege_aus_code():
    """-> {"GET": {pfad}, "POST": {pfad}}, Praefixe als pfad + "x". Nur aus der Klasse H (der Webserver)."""
    baum = ast.parse(QUELLE)
    h = next(n for n in baum.body if isinstance(n, ast.ClassDef) and n.name == "H")
    wege = {}
    for f in h.body:
        if not (isinstance(f, ast.FunctionDef) and f.name.startswith("do_")):
            continue
        m = wege.setdefault(f.name[3:], set())
        for n in ast.walk(f):
            if isinstance(n, ast.Compare) and _ist_pfad(n.left) and isinstance(n.ops[0], (ast.Eq, ast.In)):
                m.update(t for t in _texte(n.comparators[0]) if t.startswith("/"))
            elif (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "startswith"
                  and _ist_pfad(n.func.value) and n.args):
                m.update(t + "x" for t in _texte(n.args[0]) if t.startswith("/"))
    return wege


WEGE = wege_aus_code()


class Auszug(unittest.TestCase):
    def test_findet_die_bekannten_steuerwege(self):
        """Damit der Test nicht still leer laeuft: die bekannten Steuer- und Admin-Wege muessen gefunden werden."""
        self.assertEqual(set(WEGE), {"GET", "POST"})          # nur GET/POST; andere Methoden gibt es nicht (501)
        for p in ("/cmd", "/save", "/wallbox/steuern", "/energy/steuern", "/camping/an", "/rp/plan", "/rp/an-auto", "/rp/stand",
                  "/route/orte", "/karten", "/zugang"):
            self.assertIn(p, WEGE["POST"], p)
        for p in ("/data", "/setup", "/routenplaner", "/rp/vorgaben", "/fahrtenbuch.csv", "/waechter/bild/x"):
            self.assertIn(p, WEGE["GET"], p)
        self.assertGreater(len(WEGE["POST"]), 50)
        self.assertGreater(len(WEGE["GET"]), 50)

    def test_mindestens_so_viel_wie_die_alte_liste(self):
        import test_zugang
        get, post = test_zugang._wege()
        self.assertLessEqual(get - {"/", "/api/x"}, WEGE["GET"] | {"/"})
        self.assertLessEqual(post, WEGE["POST"])

    def test_offen_ist_nur_das_noetigste(self):
        """Ohne Schluessel offen: Icons, /static/, Anmeldeseite, HA-Rueckweg - kein POST-Weg ausser der Anmeldung."""
        self.assertEqual(OFFEN_GET, {"/favicon.ico", "/apple-touch-icon.png", "/ha/callback", "/zugang"})
        self.assertEqual(zugang.OFFEN_PRAEFIX, ("/static/",))


class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port = cls.srv.server_address[1]
        cls.key = ev._zugang_schluessel()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        """Alles, was nach aussen schalten koennte, wird mitgeschrieben: abgelehnte Anfragen duerfen nichts davon ausloesen."""
        import auto_route
        import panoptes_source as ps
        import route_planer as rp
        self.ausgeloest, self.alt = [], []

        def merke(name):
            return lambda *a, **k: self.ausgeloest.append(name) or {"ok": False, "grund": "test"}
        for mod, name in ((ps, "handy_aktion"), (auto_route, "frage"), (rp, "planen"), (rp, "planen_roh"), (rp, "an_auto"),
                          (rp, "an_auto_plan_id"), (ev, "set_loadpoint"), (ev, "nutzer_aktion"), (ev, "save_cfg")):
            if hasattr(mod, name):
                self.alt.append((mod, name, getattr(mod, name)))
                setattr(mod, name, merke(name))

    def tearDown(self):
        for mod, name, f in self.alt:
            setattr(mod, name, f)

    def req(self, methode, pfad, kopf=None, body=b"{}"):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        h = {"Host": "127.0.0.1:%d" % self.port, "Content-Type": "application/json"}
        h.update(kopf or {})
        c.request(methode, pfad, body=body if methode == "POST" else None, headers=h)
        r = c.getresponse()
        r.read()
        c.close()
        return r.status

    def test_post_ohne_schluessel_401(self):
        for p in sorted(WEGE["POST"] - {"/zugang"}):
            for body in (b"{}", json.dumps({"a": "lock", "vin": "x", "mode": "now", "ziel": [47.07, 15.44]}).encode()):
                self.assertEqual(self.req("POST", p, body=body), 401, "POST " + p)
                self.assertEqual(self.req("POST", p + "?a=lock&zugang=falsch", body=body), 401, "POST " + p + "?…")
        self.assertEqual(self.ausgeloest, [])

    def test_post_falscher_schluessel_401(self):
        for p in sorted(WEGE["POST"] - {"/zugang"}):
            self.assertEqual(self.req("POST", p, {zugang.KOPF: "x" * len(self.key)}), 401, p)
            self.assertEqual(self.req("POST", p, {"Cookie": "%s=%s" % (zugang.cookie_name(self.port), "y" * 40)}), 401, p)
        self.assertEqual(self.ausgeloest, [])

    def test_post_fremde_herkunft_403_auch_mit_schluessel(self):
        for p in sorted(WEGE["POST"]):
            for k in ({"Origin": "https://boese.example"}, {"Sec-Fetch-Site": "cross-site"}, {"Origin": "null"}):
                self.assertEqual(self.req("POST", p, dict(k, **{zugang.KOPF: self.key})), 403, "%s %s" % (p, k))
        self.assertEqual(self.ausgeloest, [])

    def test_get_ohne_schluessel_401(self):
        for p in sorted(WEGE["GET"] - OFFEN_GET):
            if p.startswith(zugang.OFFEN_PRAEFIX):
                continue
            self.assertEqual(self.req("GET", p), 401, "GET " + p)
        self.assertEqual(self.ausgeloest, [])

    def test_fremder_host_421(self):
        for m in ("GET", "POST"):
            for p in sorted(WEGE[m]):
                self.assertEqual(self.req(m, p, {"Host": "boese.example:%d" % self.port, zugang.KOPF: self.key}), 421, m + " " + p)
        self.assertEqual(self.ausgeloest, [])

    def test_andere_methoden_gibt_es_nicht(self):
        for m in ("PUT", "DELETE", "PATCH"):
            for p in ("/cmd", "/save", "/rp/an-auto", "/wallbox/steuern"):
                self.assertEqual(self.req(m, p, {zugang.KOPF: self.key}), 501, m + " " + p)
        self.assertEqual(self.ausgeloest, [])


if __name__ == "__main__":
    unittest.main()
