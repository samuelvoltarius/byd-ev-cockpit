"""1.26 (V-7): Cockpit gegen die Vertragsbeispiele aus gemeinsam/vertraege/cockpit-planer (Kopie von panoptes-gemeinsam).
Anfragen: das Cockpit sendet nur Felder, die im Beispiel stehen, mit gleichem Typ. Antworten: das Cockpit liest das Beispiel."""
import json
import os
import unittest

import planer_bridge as pb
import route_planer as rp

V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gemeinsam", "vertraege")


def beispiel(name, ordner="cockpit-planer"):
    with open(os.path.join(V, ordner, name), encoding="utf-8") as f:
        return json.load(f)


def typ(w):
    return "zahl" if isinstance(w, (int, float)) and not isinstance(w, bool) else type(w).__name__


class Aufzeichner:
    """Ersatz fuer pb._anfrage: merkt sich Anfragen, antwortet mit den Vertragsbeispielen."""

    def __init__(self, antworten):
        self.antworten, self.anfragen = antworten, []

    def __call__(self, pfad, token, daten=None, timeout=12):
        self.anfragen.append((pfad.split("?")[0], daten))
        return self.antworten.get(pfad.split("?")[0], (404, {}))


class Anfragen(unittest.TestCase):
    def pruefe(self, gesendet, datei):
        soll = beispiel(datei)
        self.assertIsInstance(gesendet, dict, datei)
        for k, w in gesendet.items():
            self.assertIn(k, soll, "%s: Feld %r steht nicht im Vertrag" % (datei, k))
            self.assertEqual(typ(w), typ(soll[k]), "%s: Feld %r" % (datei, k))

    def test_geraet_start(self):
        a = Aufzeichner({"geraet/start": (200, {"ok": True, "pollId": "a" * 32, "code": "AB12", "link": "/ev/verbinden"})})
        pb.geraet_start("EV-Cockpit", anfrage=a)
        self.pruefe(a.anfragen[0][1], "geraet-start.anfrage.json")
        self.assertEqual(set(a.anfragen[0][1]), set(beispiel("geraet-start.anfrage.json")))

    def test_mein_soc(self):
        a = Aufzeichner({"mein-soc": (200, beispiel("mein-soc.antwort.json"))})
        b = pb.Bruecke(anfrage=a, uhr=lambda: 1000.0)
        b.nach_abfrage({"planer": True, "planer_token": "g:" + "b" * 64, "planer_auto": "evc-1a2b3c4d",
                        "model": "BYD Dolphin Surf", "planer_fahrzeug": "BYD Dolphin Surf Comfort"},
                       {"online": "ON", "soc": 64.5})
        pfad, daten = a.anfragen[0]
        self.assertEqual(pfad, "mein-soc")
        self.pruefe(daten, "mein-soc.anfrage.json")
        self.assertEqual(set(daten), set(beispiel("mein-soc.anfrage.json")))

    def test_modell_verbrauch_und_faktor(self):
        a = Aufzeichner({"modell-verbrauch": (200, beispiel("modell-verbrauch.antwort.json")),
                         "mein-faktor": (200, beispiel("mein-faktor.antwort.json"))})
        b = pb.Bruecke(anfrage=a, uhr=lambda: 1000.0, speicher=(lambda: {}, lambda d: None))
        b._fahrt_auswerten("g:" + "b" * 64, "BYD Dolphin Surf Comfort",
                           {"km": 82, "dauer_min": 55, "temp_c": 10, "soc_start": 80, "soc_ende": 54}, 1000.0,
                           "evc-1a2b3c4d")
        gesendet = dict(a.anfragen)
        self.pruefe(gesendet["modell-verbrauch"], "modell-verbrauch.anfrage.json")
        self.assertEqual(set(gesendet["modell-verbrauch"]), set(beispiel("modell-verbrauch.anfrage.json")))
        self.pruefe(gesendet["mein-faktor"], "mein-faktor.anfrage.json")
        self.assertEqual(set(gesendet["mein-faktor"]), set(beispiel("mein-faktor.anfrage.json")))
        self.assertEqual(b.status["fahrten"], 1)

    def test_plan(self):
        b = rp.anfrage_body({"ziel": [48.0, 16.0], "modus": "kompromiss", "soc_ziel_min": 15,
                             "abfahrt": "2026-12-08T09:00:00+01:00",
                             "via": [{"lat": 47.5, "lon": 14.5, "name": "Zwischenhalt", "aufenthalt_min": 30}]},
                            [47.0, 13.0], 80, "BYD Dolphin Surf Comfort", "evc-1a2b3c4d")
        self.pruefe(b, "plan.anfrage.json")
        for v in b["via"]:
            self.assertTrue(set(v) <= set(beispiel("plan.anfrage.json")["via"][0]))

    def test_an_auto(self):
        a = Aufzeichner({"an-auto": (200, {"ok": True})})
        rp.an_auto_plan_id("g:" + "b" * 64, "p_" + "c" * 32, "evc-1a2b3c4d", anfrage=a)
        self.pruefe(a.anfragen[0][1], "an-auto.anfrage.json")
        self.assertEqual(set(a.anfragen[0][1]), set(beispiel("an-auto.anfrage.json")))

    def test_meine_karten_setzen(self):
        a = Aufzeichner({"meine-karten": (200, beispiel("meine-karten.antwort.json"))})
        pb.setze_karten("g:" + "b" * 64, [4, 7], anfrage=a)
        self.assertEqual(a.anfragen[0][1], beispiel("meine-karten.anfrage.json"))


class Antworten(unittest.TestCase):
    def test_geraet_abholen(self):
        d = beispiel("geraet-abholen.antwort.json")
        d["schluessel"] = "d" * 64                       # Platzhalter "<64 hex>" -> gueltiger Wert
        r = pb.geraet_abholen("e" * 32, anfrage=Aufzeichner({"geraet/abholen": (200, d)}))
        self.assertEqual(r["status"], "erlaubt")
        self.assertEqual(r["token"], "g:" + "d" * 64)

    def test_fahrzeuge(self):
        liste = pb.fahrzeuge("", anfrage=Aufzeichner({"fahrzeuge": (200, beispiel("fahrzeuge.antwort.json"))}))
        self.assertEqual(liste[0]["name"], "BYD Dolphin Surf Comfort")
        self.assertEqual(liste[0]["akku_kwh"], 43.2)
        self.assertEqual(liste[0]["modell_id"], "seagull")
        # Genau ueber die Varianten-Kennung bzw. planer_profil aus fahrzeuge.json
        self.assertEqual(pb.passendes_profil(liste, "egal", 0, "seagull/comfort"), "BYD Dolphin Surf Comfort")

    def test_meine_route(self):
        a = Aufzeichner({"meine-route": (200, beispiel("meine-route.antwort.json"))})
        r = pb.route_kurz("g:" + "b" * 64, "evc-1a2b3c4d", anfrage=a)
        self.assertEqual((r["km"], r["minuten"], r["stopps"], r["kosten"]), (302.7, 161, 1, 9.8))
        self.assertEqual(r["status"], "Navigation läuft")
        self.assertTrue(r["abgeholt"])

    def test_meine_karten(self):
        ids = pb.meine_karten("g:" + "b" * 64, anfrage=Aufzeichner({"meine-karten": (200, beispiel("meine-karten.antwort.json"))}))
        self.assertEqual(ids, [4])

    def test_plan_ergebnis(self):
        d = beispiel("plan-ergebnis-1.antwort.json", "auto-planer")
        k = rp.kurz(d)
        self.assertIsInstance(k, dict)

    def test_fehlercodes_des_planers(self):
        for code in rp.PLANER_CODES:
            self.assertIn(code, rp.CODE_TEXT, code)
        a = Aufzeichner({"plan": (400, {"code": "fahrzeug_fehlt", "fehler": "x"})})
        with self.assertRaises(ValueError) as c:
            rp.planen_roh("g:" + "b" * 64, {}, anfrage=a)
        self.assertEqual(str(c.exception), rp.CODE_TEXT["fahrzeug_fehlt"])


if __name__ == "__main__":
    unittest.main()
