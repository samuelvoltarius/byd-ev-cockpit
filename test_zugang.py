"""Rundgang 08.12. F-1 bis F-4: Zugangsschutz des Cockpit-Webservers.

Kern: ALLE Steuer- und Datenwege ohne Zugangsschluessel -> abgelehnt; fremder Host -> 421;
fremde Herkunft trotz Schluessel -> abgelehnt; HA-Token nur an die eingetragene Adresse;
/save nimmt nur bekannte Felder."""
import http.client
import json
import os
import re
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


def _wege():
    """Alle festen Pfade aus do_GET und do_POST (aus dem Quelltext gelesen, damit neue Wege mitgeprueft werden)."""
    i, j = QUELLE.index("    def do_GET(self):"), QUELLE.index("    def do_POST(self):")
    k = QUELLE.index("\ndef ", j)
    get = set(re.findall(r'p == "(/[^"]*)"', QUELLE[i:j])) | {"/", "/api/x"}
    post = set(re.findall(r'u\.path == "(/[^"]*)"', QUELLE[j:k]))
    for t in re.findall(r'u\.path in \(([^)]*)\)', QUELLE[j:k]):
        post |= set(re.findall(r'"(/[^"]*)"', t))
    return get, post


class TestBausteine(unittest.TestCase):
    def test_host(self):
        for h in ("127.0.0.1:8099", "localhost:8099", "[::1]:8099", "192.168.1.20:8099", "100.64.1.2:8099", "app.localhost"):
            self.assertTrue(zugang.host_erlaubt(h), h)
        for h in ("", "boese.example:8099", "127.0.0.1.nip.io:8099", "localhost.boese.example", "evil"):
            self.assertFalse(zugang.host_erlaubt(h), h)
        self.assertTrue(zugang.host_erlaubt("mein-nas:8099", ["mein-nas"]))
        alt = zugang.eigene_namen
        zugang.eigene_namen = lambda: {"mein-pc", "mein-pc.local"}
        try:
            self.assertTrue(zugang.host_erlaubt("mein-pc.tail1234.ts.net:8099"))
            self.assertTrue(zugang.host_erlaubt("mein-pc.local:8099"))
            for h in ("fremd.tail1234.ts.net", "mein-pc.ts.net", "x.mein-pc.tail1.ts.net", "mein-pc.tail1.ts.net.boese.example"):
                self.assertFalse(zugang.host_erlaubt(h), h)
        finally:
            zugang.eigene_namen = alt

    def test_herkunft(self):
        h = {"Host": "127.0.0.1:8099"}
        self.assertTrue(zugang.herkunft_ok(h))
        self.assertTrue(zugang.herkunft_ok(dict(h, Origin="http://127.0.0.1:8099", **{"Sec-Fetch-Site": "same-origin"})))
        self.assertFalse(zugang.herkunft_ok(dict(h, Origin="https://boese.example")))
        self.assertFalse(zugang.herkunft_ok(dict(h, Origin="null")))
        self.assertFalse(zugang.herkunft_ok(dict(h, **{"Sec-Fetch-Site": "cross-site"})))
        self.assertFalse(zugang.herkunft_ok(dict(h, **{"Sec-Fetch-Site": "same-site"})))
        self.assertFalse(zugang.herkunft_ok(dict(h, Referer="https://boese.example/seite")))

    def test_selbst_geoeffnet_nur_lokal_und_getippt(self):
        nav = {"Host": "127.0.0.1:8099", "Sec-Fetch-Site": "none", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}
        self.assertTrue(zugang.selbst_geoeffnet(nav, "127.0.0.1"))
        self.assertFalse(zugang.selbst_geoeffnet(nav, "192.168.1.30"))                    # anderes Geraet
        self.assertFalse(zugang.selbst_geoeffnet(dict(nav, Host="192.168.1.20:8099"), "127.0.0.1"))
        self.assertFalse(zugang.selbst_geoeffnet(dict(nav, **{"Sec-Fetch-Site": "cross-site"}), "127.0.0.1"))
        self.assertFalse(zugang.selbst_geoeffnet({"Host": "127.0.0.1:8099"}, "127.0.0.1"))  # curl/Skript

    def test_schluessel_bleibt_und_ist_privat(self):
        d = tempfile.mkdtemp()
        a = zugang.schluessel_laden(d)
        self.assertGreaterEqual(len(a), 24)
        self.assertEqual(a, zugang.schluessel_laden(d))
        self.assertNotEqual(a, zugang.schluessel_laden(tempfile.mkdtemp()))

    def test_bremse(self):
        b = zugang.Bremse(max_fehler=3, fenster=60)
        for _ in range(3):
            self.assertFalse(b.gesperrt("1.2.3.4", 100))
            b.fehler("1.2.3.4", 100)
        self.assertTrue(b.gesperrt("1.2.3.4", 120))
        self.assertFalse(b.gesperrt("1.2.3.4", 200))

    def test_ohne_param(self):
        self.assertEqual(zugang.ohne_param("/?zugang=abc"), "/")
        self.assertEqual(zugang.ohne_param("/setup?zugang=abc&x=1"), "/setup?x=1")


class TestServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port = cls.srv.server_address[1]
        cls.key = ev._zugang_schluessel()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def req(self, methode, pfad, kopf=None, body=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        h = {"Host": "127.0.0.1:%d" % self.port}
        h.update(kopf or {})
        daten = json.dumps(body).encode() if body is not None else (b"{}" if methode == "POST" else None)
        if daten is not None:
            h.setdefault("Content-Type", "application/json")
        c.request(methode, pfad, body=daten, headers=h)
        r = c.getresponse()
        inhalt = r.read()
        c.close()
        return r.status, dict(r.getheaders()), inhalt

    def mit_key(self, **extra):
        return dict({zugang.KOPF: self.key}, **extra)

    def test_alle_wege_ohne_schluessel_abgelehnt(self):
        get, post = _wege()
        self.assertGreater(len(post), 50)
        offen = zugang.RUECKWEGE | {"/zugang"}
        for p in sorted(get - offen):
            st, _, _ = self.req("GET", p)
            self.assertEqual(st, 401, "GET " + p)
        for p in sorted(post - {"/zugang"}):
            st, _, b = self.req("POST", p, body={})
            self.assertEqual(st, 401, "POST " + p)
            self.assertIn(b"Nicht angemeldet", b)

    def test_abgelehnt_liest_den_body(self):
        """Abgelehnte POSTs mit grossem Body: die 401/403 kommt an, statt "Verbindung abgebrochen" (RST, weil der
        Server den Body nicht gelesen hatte). Vor dem Fix bei 300 KB etwa 3 von 100 Anfragen."""
        groesse = b"{" + b" " * 300000 + b"}"
        for i in range(40):
            for kopf, soll in (({}, 401), ({"Origin": "https://boese.example"}, 403)):
                c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
                h = {"Host": "127.0.0.1:%d" % self.port, "Content-Type": "application/json"}
                h.update(kopf)
                c.request("POST", "/save", body=groesse, headers=h)
                r = c.getresponse()
                r.read()
                c.close()
                self.assertEqual(r.status, soll)

    def test_steuerwege_mit_fremder_herkunft_abgelehnt(self):
        for p in ("/cmd?a=lock", "/wallbox/steuern", "/route/an-auto", "/rp/an-auto", "/energy/steuern", "/save", "/camping/an"):
            for k in ({"Origin": "https://boese.example"}, {"Sec-Fetch-Site": "cross-site"},
                      {"Referer": "https://boese.example/x"}, {"Origin": "null"}):
                st, _, _ = self.req("POST", p, self.mit_key(**k), body={})
                self.assertEqual(st, 403, "%s %s" % (p, k))

    def test_daten_mit_fremder_herkunft_abgelehnt(self):
        for p in ("/data", "/fahrtenbuch", "/wallbox/status"):
            st, _, _ = self.req("GET", p, self.mit_key(**{"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Dest": "empty"}))
            self.assertEqual(st, 403, p)

    def test_fremder_host_421_auch_mit_schluessel(self):
        for m, p in (("GET", "/data"), ("POST", "/cmd?a=lock"), ("GET", "/zugang"), ("GET", "/ha/callback")):
            st, _, _ = self.req(m, p, self.mit_key(Host="boese.example:%d" % self.port))
            self.assertEqual(st, 421, p)

    def test_mit_schluessel_erlaubt(self):
        st, _, b = self.req("GET", "/data", self.mit_key())
        self.assertEqual(st, 200)
        self.assertIn("abfrage", json.loads(b))

    def test_link_mit_schluessel_setzt_cookie_und_entfernt_ihn(self):
        st, h, _ = self.req("GET", "/setup?zugang=" + self.key + "&x=1")
        self.assertEqual(st, 303)
        self.assertEqual(h.get("Location"), "/setup?x=1")
        ck = h.get("Set-Cookie", "")
        self.assertIn("HttpOnly", ck)
        self.assertIn("SameSite=Strict", ck)
        wert = ck.split(";", 1)[0]
        st, _, _ = self.req("GET", "/data", {"Cookie": wert})
        self.assertEqual(st, 200)
        st, _, _ = self.req("GET", "/data", {"Cookie": zugang.cookie_name(self.port) + "=falsch"})
        self.assertEqual(st, 401)

    def test_falscher_link_kein_cookie(self):
        st, h, _ = self.req("GET", "/?zugang=falsch")
        self.assertEqual(st, 401)
        self.assertNotIn("Set-Cookie", h)

    def test_lesezeichen_am_selben_rechner(self):
        nav = {"Sec-Fetch-Site": "none", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document", "Accept": "text/html"}
        st, h, _ = self.req("GET", "/", nav)
        self.assertEqual(st, 303)
        self.assertIn(zugang.cookie_name(self.port) + "=", h.get("Set-Cookie", ""))
        # Ohne die Kopfzeilen eines getippten Aufrufs: Anmeldeseite, kein Cookie
        st, h, b = self.req("GET", "/", {"Accept": "text/html"})
        self.assertEqual(st, 401)
        self.assertNotIn("Set-Cookie", h)
        self.assertIn("Zugangsschlüssel".encode(), b)

    def test_anmeldung_formular_und_bremse(self):
        alt = ev._ZUGANG["bremse"]
        ev._ZUGANG["bremse"] = zugang.Bremse(max_fehler=2, fenster=60)
        try:
            c = {"Content-Type": "application/x-www-form-urlencoded"}
            for _ in range(2):
                st, _, _ = self.req("POST", "/zugang", c, body=None)
                self.assertEqual(st, 401)
            st, _, _ = self.req("POST", "/zugang", c)
            self.assertEqual(st, 429)
            ev._ZUGANG["bremse"] = zugang.Bremse()
            h = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
            h.request("POST", "/zugang", body="zugang=" + self.key,
                      headers=dict(c, Host="127.0.0.1:%d" % self.port))
            r = h.getresponse()
            r.read()
            self.assertEqual(r.status, 303)
            self.assertIn("SameSite=Strict", r.getheader("Set-Cookie") or "")
            h.close()
        finally:
            ev._ZUGANG["bremse"] = alt

    def test_ha_rueckweg_ohne_cookie_erreichbar(self):
        st, _, b = self.req("GET", "/ha/callback?state=x&code=y", {"Sec-Fetch-Site": "cross-site"})
        self.assertEqual(st, 200)
        self.assertIn("abgelaufen".encode(), b)          # unbekannter state -> nichts gespeichert

    def test_statische_dateien_offen(self):
        st, _, _ = self.req("GET", "/favicon.ico")
        self.assertIn(st, (200, 404))

    def test_schutzkopfzeilen(self):
        for m, p, k in (("GET", "/data", self.mit_key()), ("GET", "/", {})):
            _, h, _ = self.req(m, p, k)
            self.assertEqual(h.get("X-Content-Type-Options"), "nosniff")
            self.assertIn("frame-ancestors 'self'", h.get("Content-Security-Policy", ""))
            self.assertEqual(h.get("X-Frame-Options"), "SAMEORIGIN")

    def test_ha_token_nur_an_eingetragene_adresse(self):
        """F-2: leeres Token + fremde Adresse -> gespeicherter Token wird NICHT verwendet."""
        import ha_quelle
        gesehen = []
        alt_hole, alt_cfg = ha_quelle.hole_states, dict(ev._CFG)
        ha_quelle.hole_states = lambda url, token: gesehen.append((url, token)) or []
        ev._CFG.update(ha_src_url="http://192.168.1.5:8123", ha_src_token="GESPEICHERT")
        try:
            st, _, b = self.req("POST", "/haquelle/vorschlag", self.mit_key(), {"url": "http://boese.example:8123", "token": ""})
            self.assertFalse(json.loads(b)["ok"])
            self.assertEqual(gesehen, [])
            self.req("POST", "/haquelle/vorschlag", self.mit_key(), {"url": "http://192.168.1.5:8123/", "token": ""})
            self.assertEqual(gesehen, [("http://192.168.1.5:8123/", "GESPEICHERT")])
        finally:
            ha_quelle.hole_states = alt_hole
            ev._CFG.clear()
            ev._CFG.update(alt_cfg)


class TestSaveFelder(unittest.TestCase):
    def test_nur_bekannte_felder(self):
        c = ev._save_felder({"vin": "lokal-1", "lan": True, "erlaubte_hosts": ["boese.example"], "panoptes_jwt": "x",
                             "ha_refresh": "y", "wallbox_ha_token": "z", "wallbox": {"freigaben": 1}, "planer_token": "t",
                             "_ping_loeschen": "p", "features": "kaputt"})
        self.assertEqual(c, {"vin": "lokal-1", "lan": True})

    def test_wizard_felder_alle_erlaubt(self):
        """Jedes Feld, das der Assistent an /save schickt, steht in der Liste (sonst ginge eine Einstellung still verloren)."""
        i = QUELLE.index("async function save(){")
        teil = QUELLE[QUELLE.index("function body(){return {"):QUELLE.index("function vorfuellen()")] + QUELLE[i:QUELLE.index("fetch('/save'", i)]
        felder = set(re.findall(r"\bb\.([a-z_0-9]+)\s*=", teil)) | set(re.findall(r"\b([a-z_]+):\s*[a-z]+\.value", teil))
        self.assertTrue(felder)
        self.assertEqual(felder - ev.SAVE_FELDER, set())

    def test_foto_wird_geprueft(self):
        with self.assertRaises(ValueError):
            ev._save_felder({"photo_data": "data:image/svg+xml;base64,PHN2Zz4="})
        with self.assertRaises(ValueError):
            ev._save_felder({"photo_data": "data:image/jpeg;base64,AAAA"})

    def test_geheimnis_nicht_an_neue_adresse(self):
        self.assertTrue(ev._gleiche_adresse("http://a:1/", "http://A:1"))
        self.assertFalse(ev._gleiche_adresse("http://b:1", "http://a:1"))
        self.assertFalse(ev._gleiche_adresse("", ""))


class TestJsonImSkript(unittest.TestCase):
    def test_kein_script_ende(self):
        self.assertNotIn("</", ev._js({"a": "</script><script>alert(1)</script>"}))
        self.assertEqual(json.loads(ev._js({"a": "<&>"})), {"a": "<&>"})

    def test_update_link_nur_eigene_seite(self):
        self.assertEqual(ev._update_link("javascript:alert(1)"), "https://byd.serveone.at/ev-cockpit/")
        self.assertEqual(ev._update_link("https://boese.example/"), "https://byd.serveone.at/ev-cockpit/")
        self.assertEqual(ev._update_link("https://byd.serveone.at/ev-cockpit/"), "https://byd.serveone.at/ev-cockpit/")


if __name__ == "__main__":
    unittest.main()
