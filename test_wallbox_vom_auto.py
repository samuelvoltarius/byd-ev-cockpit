# -*- coding: utf-8 -*-
"""1.29: Wallbox-Einrichtung vom Auto uebernehmen (Panoptes ab 0.1.43.41, Vertrag wallbox-einrichtung/1).

Nur mit einer gefaelschten Panoptes-Antwort - kein Auto, kein Netz. Die Antwortformen folgen
WallboxEinrichtung.ausfuhr/modelle und WallboxApiHandler (Panoptes 0.1.43.41/42).
"""
import contextlib
import copy
import http.client
import io
import json
import logging
import tempfile
import threading
import unittest
import urllib.error
from http.server import ThreadingHTTPServer
from pathlib import Path

import evcockpit as ev
import geheim
import wallbox_quellen as wq
import wallbox_vom_auto as wva
import zugang

SCHLUESSEL = "Ab3$kL9!pQ2#xZ7&"          # 16 Zeichen, nur fuer diesen Test erfunden
EIGENE_SHA = wva.sha256_lf(wq.TABELLE.read_text("utf-8"))


def tuya_antwort(geteilt=True, mit_key=True, ip="192.168.1.30", gid="bf9988776655443322"):
    g = {"schluessel": "garage", "titel": "Garage", "geraeteId": gid, "ip": ip, "version": "3.3",
         "modell": "qccdz-standard", "zuordnung": None, "localKeyGesetzt": True}
    if geteilt and mit_key:
        g["localKey"] = SCHLUESSEL
    return {"ok": True, "vertrag": "wallbox-einrichtung/1", "quelle": "tuya", "eingerichtet": True,
            "schluesselGeteilt": geteilt, "tuya": {"zugang": "lan", "geraete": [g]},
            "modelle": {"pfad": "/api/wallbox/modelle", "tuyaVersion": 1, "tuyaSha256": EIGENE_SHA}}


def ha_antwort(geteilt=True):
    return {"ok": True, "vertrag": "wallbox-einrichtung/1", "quelle": "ha", "eingerichtet": True, "schluesselGeteilt": geteilt,
            "ha": {"url": "http://192.168.1.10:8123", "ladepunkte": [
                {"schluessel": "wallbox", "titel": "Wallbox", "laedt": "binary_sensor.wallbox_laedt",
                 "leistung": "sensor.wallbox_leistung", "strom": "select.wallbox_ladestrom"}]},
            "modelle": {"pfad": "/api/wallbox/modelle"}}


def modelle_antwort(sha=EIGENE_SHA, extra=None):
    t = json.loads(wq.TABELLE.read_text("utf-8"))
    if extra:
        t["modelle"].append(extra)
    return {"ok": True, "tuya": t, "tuyaSha256": sha, "modbus": {"modelle": []}, "modbusSha256": "0" * 64}


class FalschesPanoptes:
    """Wie panoptes_source.Panoptes._get: 403/409 kommen als dict mit _status, 404 als HTTPError."""

    def __init__(self, einrichtung, modelle=None):
        self.antworten = {wva.PFAD_EINRICHTUNG: einrichtung, wva.PFAD_MODELLE: modelle or modelle_antwort()}
        self.abrufe = []

    def _get(self, pfad):
        self.abrufe.append(pfad)
        a = self.antworten[pfad]
        if isinstance(a, Exception):
            raise a
        return copy.deepcopy(a)


class Modul(unittest.TestCase):
    def fp(self, k):
        return ev._wb_fingerabdruck(k)

    def test_tuya_ohne_freigabe_angebot_mit_hinweis(self):
        # Panoptes bei Schalter aus: Geraet vollstaendig, localKeyGesetzt=true, aber kein localKey, schluesselGeteilt=false
        a = wva.angebot(tuya_antwort(geteilt=False), {"quelle": None}, {}, self.fp)
        self.assertTrue(a["moeglich"])
        self.assertIsNone(a["grund"])
        self.assertEqual(a["hinweis"], "Im Auto unter Wallbox → Weitergeben erlauben")
        self.assertFalse(a["geraete"][0]["schluessel"])

    def test_tuya_ohne_schluessel_im_auto_kein_hinweis(self):
        d = tuya_antwort(geteilt=False)
        d["tuya"]["geraete"][0]["localKeyGesetzt"] = False                       # im Auto gar kein Schluessel: nichts zurueckgehalten
        self.assertIsNone(wva.angebot(d, {"quelle": None}, {}, self.fp)["hinweis"])

    def test_ha_ohne_freigabe_wird_angeboten(self):
        # Panoptes bei Quelle HA und Schalter aus: 200, ha.url + ha.ladepunkte vollstaendig, schluesselGeteilt=false
        a = wva.angebot(ha_antwort(geteilt=False), {"quelle": None}, {}, self.fp)
        self.assertEqual((a["moeglich"], a["grund"], a["hinweis"], a["freigegeben"]), (True, None, None, False))
        self.assertEqual(a["ha"], {"url": "http://192.168.1.10:8123", "ladepunkte": ["Wallbox"]})

    def test_angebot_traegt_nie_den_schluessel(self):
        a = wva.angebot(tuya_antwort(), {"quelle": None}, {}, self.fp)
        self.assertTrue(a["moeglich"])
        self.assertFalse(a["ueberschreibt"])
        self.assertTrue(a["geraete"][0]["schluessel"])
        self.assertNotIn(SCHLUESSEL, json.dumps(a))

    def test_koerper_traegt_den_schluessel_ohne_geheimnis_nicht(self):
        k = wva.koerper(tuya_antwort())
        self.assertEqual(k["tuya"]["geraete"][0]["localKey"], SCHLUESSEL)
        self.assertNotIn(SCHLUESSEL, json.dumps(wva.ohne_geheimnis(k)))
        self.assertEqual(k["tuya"]["geraete"][0]["localKey"], SCHLUESSEL)        # Original unveraendert

    def test_nicht_uebernehmbare_quellen(self):
        d = dict(tuya_antwort(), quelle="evcc", tuya=None, evcc={"url": "http://192.168.1.20:7070", "apiKeyGesetzt": True})
        self.assertEqual(wva.angebot(d, {}, {}, self.fp)["grund"], "quelle_nicht_uebernehmbar")
        d = tuya_antwort()
        d["tuya"]["zugang"] = "cloud"
        self.assertEqual(wva.angebot(d, {}, {}, self.fp)["grund"], "tuya_cloud")
        d = {"ok": True, "vertrag": "wallbox-einrichtung/1", "quelle": None, "eingerichtet": False, "schluesselGeteilt": True}
        self.assertEqual(wva.angebot(d, {}, {}, self.fp)["grund"], "im_auto_nicht_eingerichtet")

    def test_regeln_wie_in_home_assistant(self):
        """Gleiche Pruefwerte wie in der HA-Integration: Adresse, Protokoll, Geraete-ID."""
        def grund(**feld):
            d = tuya_antwort()
            d["tuya"]["geraete"][0].update(feld)
            return wva.angebot(d, {}, {}, self.fp)["grund"]
        for ip in ("10.0.0.1", "172.31.255.254", "192.168.0.1", "100.64.0.1", "100.127.255.254", "wallbox-beispiel.local"):
            self.assertIsNone(grund(ip=ip), ip)
        for ip in ("", None, "127.0.0.1", "0.0.0.0", "169.254.1.1", "172.32.0.1", "100.63.255.255", "100.128.0.1", "192.0.2.1", "fd00::1"):
            self.assertEqual(grund(ip=ip), "adresse_gesperrt", ip)
        for v in ("3.3", "3.4", "3.5", "", None):
            self.assertIsNone(grund(version=v), v)
        for v in ("3.1", "3.2", "3.6"):
            self.assertEqual(grund(version=v), "tuya_protokoll", v)
        for gid in ("aaaaaa", "z" * 64):
            self.assertIsNone(grund(geraeteId=gid), gid)
        for gid in ("aaaaa", "a" * 65, "mit-strich", ""):
            self.assertEqual(grund(geraeteId=gid), "einstellung_ungueltig", gid)

    def test_name_nur_mit_privater_adresse(self):
        from network_safety import private_ziel
        def dns(*ips):
            return lambda *a: [(0, 0, 0, "", (ip, 0)) for ip in ips]
        self.assertEqual(private_ziel("wallbox", aufloesen=dns("192.168.0.7")), ("http", "192.168.0.7"))
        for ips in (("127.0.0.1",), ("203.0.113.7",), ("192.168.0.7", "203.0.113.7")):
            with self.assertRaises(ValueError):
                private_ziel("wallbox", aufloesen=dns(*ips))

    def test_fehler_der_kopplung(self):
        f = urllib.error.HTTPError("http://auto", 404, "nicht da", {}, io.BytesIO(b""))
        for antwort, code in ((f, "zu_alt"), ({"ok": False, "grund": "nur_cockpit_oder_ha", "_status": 403}, "nur_cockpit"),
                              ({"ok": False, "_status": 403}, "zugriff"), (ConnectionError("weg"), "nicht_erreichbar"),
                              ({"ok": True, "vertrag": "wallbox-einrichtung/2"}, "vertrag"), ([], "antwort_ungueltig")):
            with self.assertRaises(wva.Abholfehler) as e:
                wva.einrichtung(FalschesPanoptes(antwort))
            self.assertEqual(e.exception.code, code)

    def test_gleiche_einrichtung_wird_nicht_erneut_angeboten(self):
        alt = {"quelle": "tuya", "tuya": {"geraete": [{"schluessel": "garage", "geraeteId": "bf9988776655443322", "ip": "192.168.1.30"}]}}
        self.assertTrue(wva.angebot(tuya_antwort(), alt, {"garage": "x" * 16}, self.fp)["gleich"])
        self.assertFalse(wva.angebot(tuya_antwort(), alt, {}, self.fp)["gleich"])           # Schluessel fehlt hier noch
        a = wva.angebot(tuya_antwort(ip="192.168.1.31"), alt, {"garage": "x" * 16}, self.fp)
        self.assertFalse(a["gleich"])
        self.assertTrue(a["ueberschreibt"])

    def test_ha_gleich_trotz_anderem_format(self):
        k = wva.koerper(ha_antwort())
        alt = {"quelle": "ha", "ha": {"url": "http://192.168.1.10:8123",
                                      "ladepunkte": [wq.pruefe_ha_zuordnung(z) for z in k["ha"]["ladepunkte"]]}}
        self.assertTrue(wva.angebot(ha_antwort(), alt, {}, self.fp)["gleich"])


class Uebernahme(unittest.TestCase):
    def setUp(self):
        self.alt = (ev._CFG, ev.save_cfg, ev.CFG_DIR, wq.CACHE, dict(ev._STATE))
        self.tmp = tempfile.TemporaryDirectory()
        ev._CFG = {}
        ev.CFG_DIR = Path(self.tmp.name)
        self.gespeichert = []
        ev.save_cfg = lambda c: self.gespeichert.append(json.dumps(c))
        wq.CACHE = None
        ev._WB_VOM_AUTO.update(d=None, bis=0.0)

    def tearDown(self):
        ev._CFG, ev.save_cfg, ev.CFG_DIR, wq.CACHE = self.alt[:4]
        ev._STATE.clear()
        ev._STATE.update(self.alt[4])
        ev._WB_VOM_AUTO.update(d=None, bis=0.0)
        self.tmp.cleanup()

    def uebernehmen(self, pv, **b):
        out, err, log = io.StringIO(), io.StringIO(), io.StringIO()
        h = logging.StreamHandler(log)
        logging.getLogger().addHandler(h)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                st, r = ev._wb_vom_auto_post(pv, dict({"aktion": "uebernehmen"}, **b))
        finally:
            logging.getLogger().removeHandler(h)
        for t in (out.getvalue(), err.getvalue(), log.getvalue(), json.dumps(r)):
            self.assertNotIn(SCHLUESSEL, t)                                     # nie im Log, nie in der Antwort
        return st, r

    def test_tuya_mit_freigabe_einmal_uebernommen(self):
        pv = FalschesPanoptes(tuya_antwort())
        a = ev._wb_vom_auto_angebot(pv, True)
        self.assertTrue(a["moeglich"])
        self.assertNotIn(SCHLUESSEL, json.dumps(a))
        self.assertEqual(ev._CFG, {})                                           # Anzeigen allein aendert nichts
        st, r = self.uebernehmen(pv)
        self.assertEqual((st, r["ok"], r["quelle"]), (200, True, "tuya"))
        g = ev._CFG["wallbox"]["tuya"]["geraete"][0]
        self.assertEqual((g["geraeteId"], g["ip"], g["modell"], g["version"]), ("bf9988776655443322", "192.168.1.30", "qccdz-standard", "3.3"))
        self.assertNotIn("localKey", g)                                         # Schluessel nie in der Wallbox-Konfiguration ...
        self.assertEqual(json.loads(ev._CFG["wallbox_tuya_keys"]), {"garage": SCHLUESSEL})   # ... sondern im Geheimnis-Feld
        self.assertIn("wallbox_tuya_keys", geheim.FELDER)                       # = DPAPI/Schluesselbund wie jedes Geheimnis
        self.assertEqual(ev._CFG["wallbox_frei"], [])                           # Steuern bleibt eine eigene Freigabe
        self.assertEqual(ev._CFG["wallbox_vom_auto"]["quelle"], "tuya")
        self.assertEqual(ev._wb_einstellungen_lesen()["tuya"]["geraete"][0]["localKeyGesetzt"], True)
        self.assertNotIn(SCHLUESSEL, json.dumps(ev._wb_einstellungen_lesen()))
        self.assertTrue(ev._wb_vom_auto_angebot(pv, True)["gleich"])           # danach nicht noch einmal anbieten

    def test_tuya_ohne_freigabe_ohne_schluessel_uebernommen_hinweis_bleibt(self):
        pv = FalschesPanoptes(tuya_antwort(geteilt=False))
        self.assertEqual(ev._CFG, {})                                           # nur Anzeigen aendert nichts
        st, r = self.uebernehmen(pv)
        self.assertTrue(r["ok"])
        self.assertEqual(ev._CFG["wallbox"]["tuya"]["geraete"][0]["geraeteId"], "bf9988776655443322")
        self.assertEqual(ev._CFG["wallbox_tuya_keys"], "")                      # kein Schluessel vom Auto
        a = ev._wb_vom_auto_angebot(pv, True)
        self.assertTrue(a["gleich"])
        self.assertEqual(a["hinweis"], "Im Auto unter Wallbox → Weitergeben erlauben")   # Hinweis bleibt, bis der Schluessel da ist
        pv.antworten[wva.PFAD_EINRICHTUNG] = tuya_antwort()                     # Besitzer erlaubt das Weitergeben
        a = ev._wb_vom_auto_angebot(pv, True)
        self.assertEqual((a["gleich"], a["hinweis"]), (False, None))
        self.uebernehmen(pv)
        self.assertEqual(json.loads(ev._CFG["wallbox_tuya_keys"]), {"garage": SCHLUESSEL})

    def test_ha_ohne_freigabe_uebernommen(self):
        st, r = self.uebernehmen(FalschesPanoptes(ha_antwort(geteilt=False)))
        self.assertEqual((st, r["ok"], r["quelle"]), (200, True, "ha"))
        self.assertEqual(ev._CFG["wallbox"]["ha"]["url"], "http://192.168.1.10:8123")
        self.assertEqual(ev._CFG["wallbox_ha_token"], "")

    def test_nur_handy_kopplung_kurzer_hinweis(self):
        pv = FalschesPanoptes(tuya_antwort())
        ev._CFG.update(panoptes=True, panoptes_url="http://192.168.1.5:8180", panoptes_jwt="j.w.t", panoptes_handy_jwt="j.w.t")
        a = ev._wb_vom_auto_angebot(pv, True)
        self.assertEqual((a["gekoppelt"], a["moeglich"], a["grund"]), (True, False, "keine_cockpit_kopplung"))
        self.assertEqual(pv.abrufe, [])                                         # gar nicht erst beim Auto gefragt
        self.assertEqual(ev._wb_vom_auto_post(pv, {"aktion": "uebernehmen"})[1]["grund"], "keine_cockpit_kopplung")
        self.assertNotIn("wallbox", ev._CFG)
        ev._CFG["panoptes_jwt"] = "c.o.ckpit"                                    # eigene Cockpit-Kopplung dazu: wieder normal
        self.assertTrue(ev._wb_vom_auto_angebot(pv, True)["moeglich"])

    def test_panoptes_403_falsche_art_gleicher_hinweis(self):
        pv = FalschesPanoptes({"ok": False, "grund": "nur_cockpit_oder_ha", "_status": 403})
        self.assertEqual(ev._wb_vom_auto_angebot(pv, True)["grund"], "keine_cockpit_kopplung")
        self.assertEqual(ev._wb_vom_auto_post(pv, {"aktion": "uebernehmen"})[1]["grund"], "keine_cockpit_kopplung")

    def test_nie_still_ueberschreiben(self):
        ev._CFG.update(wallbox={"quelle": "tuya", "tuya": {"geraete": [{"schluessel": "wallbox", "titel": "Alt", "geraeteId": "aaaaaa111111",
                                                                        "ip": "192.168.1.99", "version": "3.4", "modell": None, "zuordnung": None}]}},
                       wallbox_tuya_keys=json.dumps({"wallbox": "z" * 16}), wallbox_frei=["tuya:wallbox"])
        vorher = copy.deepcopy(ev._CFG)
        pv = FalschesPanoptes(tuya_antwort())
        self.assertTrue(ev._wb_vom_auto_angebot(pv, True)["ueberschreibt"])
        st, r = self.uebernehmen(pv)
        self.assertEqual((st, r["grund"]), (409, "ueberschreiben_bestaetigen"))
        self.assertEqual(ev._CFG, vorher)
        self.assertEqual(self.gespeichert, [])
        st, r = self.uebernehmen(pv, ueberschreiben=True)
        self.assertTrue(r["ok"])
        self.assertEqual(ev._CFG["wallbox"]["tuya"]["geraete"][0]["geraeteId"], "bf9988776655443322")
        self.assertEqual(json.loads(ev._CFG["wallbox_tuya_keys"]), {"garage": SCHLUESSEL})
        self.assertEqual(ev._CFG["wallbox_frei"], [])                           # andere Box: alte Freigaben weg

    def test_spaeter_blendet_das_angebot_aus(self):
        pv = FalschesPanoptes(tuya_antwort())
        st, r = ev._wb_vom_auto_post(pv, {"aktion": "spaeter"})
        self.assertTrue(r["ok"])
        self.assertNotIn("wallbox", ev._CFG)
        self.assertTrue(ev._wb_vom_auto_angebot(pv, True)["spaeter"])
        pv.antworten[wva.PFAD_EINRICHTUNG] = tuya_antwort(ip="192.168.1.31")    # andere Einrichtung im Auto: wieder anbieten
        self.assertFalse(ev._wb_vom_auto_angebot(pv, True)["spaeter"])

    def test_nicht_gekoppelt_und_unbekannte_aktion(self):
        self.assertEqual(ev._wb_vom_auto_post(None, {"aktion": "uebernehmen"})[1]["grund"], "nicht_gekoppelt")
        self.assertEqual(ev._wb_vom_auto_angebot(None), {"ok": True, "gekoppelt": False})
        self.assertEqual(ev._wb_vom_auto_post(FalschesPanoptes(tuya_antwort()), {"aktion": "loeschen"})[0], 400)

    def test_ha_ohne_token_vom_auto(self):
        st, r = self.uebernehmen(FalschesPanoptes(ha_antwort()))
        self.assertTrue(r["ok"])
        h = ev._CFG["wallbox"]["ha"]
        self.assertEqual(h["url"], "http://192.168.1.10:8123")
        self.assertEqual(h["ladepunkte"][0]["strom"], "select.wallbox_ladestrom")
        self.assertEqual(ev._CFG["wallbox_ha_token"], "")                       # das Token gibt das Auto nie heraus
        self.assertEqual(ev._CFG["wallbox"]["quelle"], "ha")

    def test_ungueltige_geraete_daten_werden_abgelehnt(self):
        st, r = self.uebernehmen(FalschesPanoptes(tuya_antwort(ip="8.8.8.8")))   # nur Heimnetz
        self.assertEqual(r["grund"], "adresse_gesperrt")
        st, r = self.uebernehmen(FalschesPanoptes(tuya_antwort(gid="x;rm")))
        self.assertEqual(r["grund"], "einstellung_ungueltig")
        self.assertNotIn("wallbox", ev._CFG)

    def test_modellliste_vom_auto(self):
        neu = {"id": "neue-box", "name": "Neue Box", "dp": {"schalter": {"dp": "1"}}}
        pv = FalschesPanoptes(dict(tuya_antwort(), tuya=dict(tuya_antwort()["tuya"], geraete=[
            dict(tuya_antwort()["tuya"]["geraete"][0], modell="neue-box")])), modelle_antwort(sha="f" * 64, extra=neu))
        st, r = self.uebernehmen(pv)
        self.assertTrue(r["ok"], r)
        cache = ev.CFG_DIR / "wallbox-tuya-modelle.json"
        self.assertTrue(cache.exists())
        self.assertIn("neue-box", [m["id"] for m in wq.tabelle_laden()["modelle"]])
        self.assertEqual(ev._CFG["wallbox"]["tuya"]["geraete"][0]["modell"], "neue-box")
        wq.CACHE = None
        self.assertNotIn("neue-box", [m["id"] for m in wq.tabelle_laden()["modelle"]])   # Rueckfall: mitgelieferte Liste

    def test_gleiche_modellliste_kein_cache(self):
        cache = ev.CFG_DIR / "wallbox-tuya-modelle.json"
        self.assertEqual(wva.modelle_abgleichen(FalschesPanoptes(tuya_antwort()), cache=cache), "gleich")
        self.assertFalse(cache.exists())
        kaputt = FalschesPanoptes(tuya_antwort(), {"ok": True, "tuya": {"modelle": "nein"}, "tuyaSha256": "1"})
        self.assertEqual(wva.modelle_abgleichen(kaputt, cache=cache), "antwort_ungueltig")
        self.assertFalse(cache.exists())


class Seite(unittest.TestCase):
    """Ueber den echten Cockpit-Server: GET zeigt nur das Angebot, POST uebernimmt; der Schluessel geht nie an den Browser."""

    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), ev.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port, cls.key = cls.srv.server_address[1], ev._zugang_schluessel()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        self.alt = (ev._CFG, ev.save_cfg, ev.CFG_DIR, wq.CACHE, ev._panoptes_obj_kopplung)
        self.tmp = tempfile.TemporaryDirectory()
        ev._CFG, ev.CFG_DIR, ev.save_cfg = {}, Path(self.tmp.name), (lambda c: None)
        self.pv = FalschesPanoptes(tuya_antwort())
        ev._panoptes_obj_kopplung = lambda: self.pv
        ev._WB_VOM_AUTO.update(d=None, bis=0.0)

    def tearDown(self):
        ev._CFG, ev.save_cfg, ev.CFG_DIR, wq.CACHE, ev._panoptes_obj_kopplung = self.alt
        ev._WB_VOM_AUTO.update(d=None, bis=0.0)
        self.tmp.cleanup()

    def anfrage(self, methode, pfad, b=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        h = {"Host": "127.0.0.1:%d" % self.port, zugang.KOPF: self.key}
        if b is not None:
            h["Content-Type"] = "application/json"
        c.request(methode, pfad, body=json.dumps(b) if b is not None else None, headers=h)
        r = c.getresponse()
        t = r.read().decode("utf-8")
        c.close()
        self.assertNotIn(SCHLUESSEL, t)
        return r.status, json.loads(t)

    def test_get_und_post(self):
        st, d = self.anfrage("GET", "/wallbox/vom-auto?neu=1")
        self.assertEqual((st, d["moeglich"], d["quelle"]), (200, True, "tuya"))
        self.assertEqual(ev._CFG, {})
        st, d = self.anfrage("POST", "/wallbox/vom-auto", {"aktion": "uebernehmen"})
        self.assertEqual((st, d["ok"]), (200, True))
        self.assertEqual(json.loads(ev._CFG["wallbox_tuya_keys"])["garage"], SCHLUESSEL)

    def test_seite_hat_den_hinweis_und_fragt(self):
        s = ev.ENERGY_PANEL
        self.assertIn('id="wb-vomauto"', s)
        self.assertIn("'Im Auto unter Wallbox → Weitergeben erlauben'", s)
        self.assertIn("aktion:'uebernehmen'", s)
        self.assertIn("confirm(__T(VA_ERSETZEN))", s)
        self.assertIn("keine_cockpit_kopplung:'Die Wallbox-Übernahme braucht die Cockpit-Kopplung.", s)
        self.assertNotIn("localKey", s[s.index("async function vomAuto"):s.index("laden();vomAuto(false)")])
        self.assertEqual(ev._I18N["Im Auto unter Wallbox → Weitergeben erlauben"], "In the car under Wallbox → allow sharing")


if __name__ == "__main__":
    unittest.main()
