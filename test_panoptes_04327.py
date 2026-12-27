"""1.25: Lücken zu Panoptes 0.1.43.27 (Cloud-Block, Fahrzeugbild, Vorheizen + Entfrosten, Gast-Konto, Timer)."""
import os
import tempfile
import time
import json
import shutil
import subprocess
import unittest

os.environ.setdefault("EVCOCKPIT_CFGDIR", tempfile.mkdtemp(prefix="evc-04327-"))

import evcockpit as ev  # noqa: E402
import mein_auto_seite  # noqa: E402
import panoptes_source as ps  # noqa: E402
import sicherheit  # noqa: E402

JETZT_MS = 1_764_800_000_000
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64

BLOCK = {
    "ladeziel": {"wert": 80, "quelle": "cloud", "stand": JETZT_MS - 3600_000},
    "ladeEnde": {"zeit": "06:30", "quelle": "cloud", "stand": JETZT_MS - 60_000},
    "roh": {"sentryStatus": 1, "stand": JETZT_MS},
    "energieWoche": {"stand": JETZT_MS - 7200_000, "einheit": "kWh/100 km",
                     "selbst": [14.2, None, 16.8, 15.0, None, 13.9, 17.5],
                     "modell": [15.5, 15.1, 16.0, 15.8, 15.2, 15.0, 15.9],
                     "selbstSchnitt": 15.5, "modellSchnitt": 15.5, "tageMitFahrt": 5},
    "fahrzeugBild": "/api/vehicle/fahrzeugbild",
}


class CloudBlock(unittest.TestCase):
    def test_voller_block(self):
        st = ps.aus_byd_cloud(BLOCK, JETZT_MS / 1000)
        self.assertEqual(st["byd_ladeziel"], 80)
        self.assertEqual(st["byd_ladeende"], "06:30")
        self.assertTrue(st["fahrzeugbild"])
        w = st["byd_woche"]
        self.assertEqual(w["selbst"], [14.2, None, 16.8, 15.0, None, 13.9, 17.5])
        self.assertEqual(w["tageMitFahrt"], 5)
        self.assertEqual(w["modellSchnitt"], 15.5)
        self.assertNotIn("roh", st)                       # Rohfelder mit offener Bedeutung nie anzeigen
        self.assertNotIn("sentryStatus", str(st))

    def test_aelteres_panoptes_ohne_block(self):
        self.assertEqual(ps.aus_byd_cloud(None), {})
        self.assertEqual(ps.aus_byd_cloud("x"), {})

    def test_leere_werte_loeschen_alte_anzeige(self):
        st = ps.aus_byd_cloud({"ladeziel": None, "ladeEnde": None, "energieWoche": None, "fahrzeugBild": None})
        self.assertEqual(st, {"byd_ladeziel": None, "byd_ladeende": None, "byd_woche": None, "fahrzeugbild": False})

    def test_unsinn_wird_verworfen(self):
        st = ps.aus_byd_cloud({"ladeziel": {"wert": 255, "quelle": "cloud"}, "ladeEnde": {"zeit": "25:99", "quelle": "cloud"},
                               "energieWoche": {"selbst": [0, -1, 99], "modell": [0, 0]},
                               "fahrzeugBild": "https://byd.example/bild.png"})
        self.assertIsNone(st["byd_ladeziel"])
        self.assertIsNone(st["byd_ladeende"])
        self.assertIsNone(st["byd_woche"])
        self.assertFalse(st["fahrzeugbild"])           # nur der Pfad im Auto, nie eine fremde Adresse

    def test_modell_aus_nullen_entfaellt(self):
        st = ps.aus_byd_cloud({"energieWoche": {"selbst": [15.0], "modell": [None, None]}})
        self.assertIsNone(st["byd_woche"]["modell"])
        self.assertIsNone(st["byd_woche"]["modellSchnitt"])

    def test_lies_uebernimmt_block_aus_fahrzeugzustand(self):
        abrufe = []

        def http(url, daten=None, jwt="", **k):
            pfad = url.split("8180", 1)[1]
            abrufe.append(pfad)
            if pfad == "/api/mqtt/telemetry":
                return {"success": True, "telemetry": {"soc": 61, "lat": 47.07, "lon": 15.44}}
            if pfad == "/api/vehicle/state":
                return {"doors": {"overall": 1}, "bydCloud": BLOCK}
            return {}
        p = ps.Panoptes("http://100.1.2.3:8180", "", "J", http=http, uhr=lambda: JETZT_MS / 1000)
        st = p.lies()
        self.assertEqual(st["byd_ladeziel"], 80)
        self.assertTrue(st["fahrzeugbild"])
        self.assertNotIn("/api/trips/byd-woche", abrufe)      # stoesst in Panoptes einen Cloud-Abruf an -> nie vom Cockpit


class Aktionen(unittest.TestCase):
    def test_vorheizen_entfrosten_ist_handy_aktion(self):
        self.assertIn("vorheizen_entfrosten", ps.HANDY_AKTIONEN)
        self.assertNotIn("aufsperren", ps.HANDY_AKTIONEN)
        self.assertIn("heat_defrost", sicherheit.ERLAUBTE_BEFEHLE)
        self.assertNotIn("heat_defrost", sicherheit.NIE)

    def test_vorheizen_antwort(self):
        r = ps.handy_aktion("http://h", "J", "vorheizen_entfrosten", {"tempC": 26, "minuten": 20},
                            http=lambda *a, **k: {"ok": True, "klima": "laeuft", "entfrosten": "geplant",
                                                  "entfrostenInSekunden": 25, "minuten": 20})
        self.assertTrue(r["ok"])
        self.assertEqual((r["entfrosten"], r["entfrosten_in_s"], r["minuten"]), ("geplant", 25, 20))

    def test_vorheizen_fehler_ohne_grund(self):
        r = ps.handy_aktion("http://h", "J", "vorheizen_entfrosten",
                            http=lambda *a, **k: {"ok": False, "fehler": "openair_fehlgeschlagen", "entfrosten": "nicht_gesendet",
                                                  "ergebnis": "blocked_driving"})
        self.assertEqual(r["grund"], "openair_fehlgeschlagen")
        self.assertIn("nicht entfrostet", ps.antwort_satz("Vorheizen", r))

    def test_vorheizen_fehler_gast_konto(self):
        r = ps.handy_aktion("http://h", "J", "vorheizen_entfrosten",
                            http=lambda *a, **k: {"ok": False, "fehler": "openair_fehlgeschlagen",
                                                  "grund": "gast_fernsteuerung_abgelehnt",
                                                  "text": "Vorheizen hat nicht geklappt."})
        self.assertEqual(r["grund"], "gast_fernsteuerung_abgelehnt")

    def test_gast_konto_text_von_panoptes(self):
        r = ps.handy_aktion("http://h", "J", "klima_an",
                            http=lambda *a, **k: {"ok": False, "grund": "gast_fernsteuerung_abgelehnt",
                                                  "text": "Gast-Konto: Fernsteuerung abgelehnt <b>"})
        self.assertEqual(r["grund"], "gast_fernsteuerung_abgelehnt")
        self.assertNotIn("<", r["text"])
        self.assertIn("Gast-Konto", ps.antwort_satz("Heizen", r))

    def test_gast_konto_ohne_text(self):
        r = {"ok": False, "grund": "konto_berechtigung_ungueltig"}
        self.assertIn("Berechtigung", ps.antwort_satz("Heizen", r))

    def test_timer_statt_fehler_ist_kein_erfolg(self):
        r = ps.handy_aktion("http://h", "J", "heizen_stoppen",
                            http=lambda *a, **k: {"ok": True, "gesendet": False,
                                                  "timer": {"uhrzeit": "07:40", "restMinuten": 12, "text": "Geht um 07:40 von selbst aus."},
                                                  "text": "Geht um 07:40 von selbst aus."})
        self.assertIs(r["gesendet"], False)
        self.assertEqual(r["timer"]["uhrzeit"], "07:40")
        s = ps.antwort_satz("Heizen stoppen", r)
        self.assertTrue(s.startswith("ℹ️"))
        self.assertIn("07:40", s)

    def test_recht_fehlt_text(self):
        r = ps.handy_aktion("http://h", "J", "klima_an",
                            http=lambda *a, **k: {"_status": 403, "text": "Klima-Recht fehlt – in Panoptes einschalten."})
        self.assertEqual(r["grund"], "nicht_erlaubt")
        self.assertIn("Klima-Recht", ps.antwort_satz("Heizen", r))

    def _laufen(self, aktion, antwort, temp=None):
        gesichert = dict(ev._CFG)
        ev._CFG.update(panoptes=True, panoptes_url="http://127.0.0.1:9", panoptes_jwt="x", panoptes_handy_jwt="H")
        gesehen, alt_a, alt_s = [], ps.handy_aktion, ps.klima_stufe_gemeldet
        ps.handy_aktion = lambda url, jwt, a, f=None, **k: (gesehen.append((a, f)) or antwort)
        ps.klima_stufe_gemeldet = lambda *a, **k: False
        try:
            ev._run_cmd(aktion, temp)
            for _ in range(40):
                if gesehen and not ev._MSG["text"].startswith("⏳"):
                    break
                time.sleep(0.05)
        finally:
            ps.handy_aktion, ps.klima_stufe_gemeldet = alt_a, alt_s
            ev._CFG.clear()
            ev._CFG.update(gesichert)
            ev._HOLD_UNTIL = 0
        return gesehen, ev._MSG["text"]

    def test_run_cmd_vorheizen_entfrosten(self):
        gesehen, msg = self._laufen("heat_defrost", {"ok": True, "entfrosten": "geplant", "entfrosten_in_s": 25, "minuten": 20}, 26)
        self.assertEqual(gesehen, [("vorheizen_entfrosten", {"tempC": 26, "minuten": 20})])
        self.assertIn("✅", msg)
        self.assertIn("25 s", msg)

    def test_run_cmd_heizen_stoppen_timer(self):
        gesehen, msg = self._laufen("heat_stop", {"ok": True, "gesendet": False, "timer": {"uhrzeit": "07:40"}})
        self.assertEqual(gesehen, [("heizen_stoppen", {})])
        self.assertNotIn("gestoppt", msg)
        self.assertIn("07:40", msg)

    def test_vorheizen_ohne_steuern_einrichten_nie_ueber_cloud(self):
        gesichert = dict(ev._CFG)
        ev._CFG.update(panoptes=True, panoptes_url="http://127.0.0.1:9", panoptes_jwt="x", panoptes_handy_jwt="")
        alt = ps.handy_aktion
        ps.handy_aktion = lambda *a, **k: self.fail("ohne Handy-Kopplung darf nichts gesendet werden")
        try:
            ev._run_cmd("heat_defrost", 26)
            time.sleep(0.3)
            self.assertIn("Steuern einrichten", ev._MSG["text"])
        finally:
            ps.handy_aktion = alt
            ev._CFG.clear()
            ev._CFG.update(gesichert)
            ev._HOLD_UNTIL = 0


class Fahrzeugbild(unittest.TestCase):
    def test_pruefen(self):
        self.assertEqual(ps.bild_pruefen(PNG, "image/png"), (PNG, "image/png"))
        self.assertIsNone(ps.bild_pruefen(PNG, "text/html"))
        self.assertIsNone(ps.bild_pruefen(b"<html>", "image/png"))
        self.assertIsNone(ps.bild_pruefen(b"\x89PNG\r\n\x1a\n" + b"0" * ps.BILD_MAX, "image/png"))
        self.assertIsNone(ps.bild_pruefen(b"RIFF0000WAVE", "image/webp"))
        self.assertTrue(ps.bild_pruefen(b"RIFF0000WEBPVP8 ", "image/webp"))

    def test_ueber_bruecke(self):
        class B:
            def anfrage(self, m, p, h, b, t):
                self.p, self.h = p, h
                return {"s": 200, "h": {"content-type": "image/png"}, "b": PNG}

        class W:
            bruecke, jwt_bruecke, pause_s, direkt_wieder = B(), None, 60, 0

            def gehoert(self, u):
                return u.startswith("http://100.1.2.3:8180")

            def _direkt_moeglich(self):
                return False

            def _pfad(self, u):
                return u[len("http://100.1.2.3:8180"):]

            def uhr(self):
                return 0
        alt = ps.WEG
        ps.WEG = W()
        try:
            self.assertEqual(ps.bild_holen("http://100.1.2.3:8180", "J"), (PNG, "image/png"))
            self.assertEqual(ps.WEG.bruecke.p, "/api/vehicle/fahrzeugbild")
            self.assertEqual(ps.WEG.bruecke.h["Authorization"], "Bearer J")
        finally:
            ps.WEG = alt


class Seite(unittest.TestCase):
    H = mein_auto_seite.seite("", "http://100.1.2.3:8180", ev.COCKPIT)

    def test_knopf_entfrosten_mit_rueckfrage(self):
        self.assertIn("id=k_defrost", self.H)
        self.assertIn("confirm(", self.H.split("function entfrosten()")[1].split("const VZ")[0])
        self.assertIn("a==='heat_defrost'", self.H)

    def test_fahrzeugbild_und_woche(self):
        self.assertIn("/panoptes/fahrzeugbild", self.H)
        self.assertIn("id=t_woche", self.H)
        self.assertIn("laut BYD-Cloud", self.H)
        self.assertNotIn("byd-woche", self.H)


if __name__ == "__main__":
    unittest.main()


class Aufraeumen(unittest.TestCase):
    """1.25: Layout aufgeraeumt (Gruppen, nichts doppelt, Leeres weg, Standort am Handy)."""
    H = mein_auto_seite.seite("", "http://100.1.2.3:8180", ev.COCKPIT)

    def test_gruppen_und_link_statt_kachel(self):
        self.assertIn('class="gk gk-steuern">Steuern<', self.H)
        self.assertIn('class="gk gk-zustand">Zustand<', self.H)
        self.assertIn('<a class=pill id=pq href="http://100.1.2.3:8180/"', self.H)
        import anpassen
        self.assertNotIn("alle", anpassen.KACHELN)
        self.assertIn("woche", anpassen.KACHELN)
        self.assertEqual(anpassen.bereinigen({"reihe": ["alle", "pos"]})["reihe"][0], "pos")    # alte Layouts bleiben gueltig

    def test_standort_folgt_der_groesse(self):
        self.assertNotIn("#t_pos{grid-column", self.H)          # war am Handy 4 von 10 Spalten breit

    def test_keine_leer_saetze(self):
        for t in ("Fenster meldet Panoptes gerade nicht", "Restzeit meldet Panoptes gerade nicht", "<div class=ph>🚗"):
            self.assertNotIn(t, self.H)
        self.assertIn("el('t_warn').style.display=W.length?'':'none'", self.H)


class Vorheizen0142_28(unittest.TestCase):
    """Kern 0.1.43.28: climate.vorheizenEntfrosten, Stopp {was:aus}, Fehler mit grund."""

    def test_zustand_lesen(self):
        v = ps.aus_vorheizen({"vorheizenEntfrosten": {"zustand": "warte_entfrosten", "aktiv": True, "entfrostenAn": False,
                                                       "bis": 1, "restMinuten": 17, "fehler": None}})["vorheiz"]
        self.assertEqual(v, {"zustand": "warte_entfrosten", "aktiv": True, "entfrostenAn": False, "restMinuten": 17})
        self.assertEqual(ps.aus_vorheizen({"ac": 1}), {})                       # Kern < 0.1.43.28: kein Feld
        self.assertEqual(ps.aus_vorheizen({"vorheizenEntfrosten": {"zustand": "<b>"}}), {"vorheiz": None})
        f = ps.aus_vorheizen({"vorheizenEntfrosten": {"zustand": "aus", "aktiv": False, "fehler": "openair_fehlgeschlagen"}})
        self.assertEqual(f["vorheiz"]["fehler"], "openair_fehlgeschlagen")

    def test_fehler_mit_grund(self):
        r = ps.handy_aktion("http://h", "J", "vorheizen_entfrosten",
                            http=lambda *a, **k: {"ok": False, "fehler": "aus_fehlgeschlagen", "grund": "aus_fehlgeschlagen"})
        self.assertIn("von selbst aus", ps.antwort_satz("Aus", r))

    def test_stopp_ohne_rueckfrage(self):
        gesehen, msg = Aktionen._laufen(self, "defrost_off", {"ok": True, "entfrosten": "aus", "klima": "success"})
        self.assertEqual(gesehen, [("vorheizen_entfrosten", {"was": "aus"})])
        self.assertIn("defrost_off", sicherheit.ERLAUBTE_BEFEHLE)
        H = mein_auto_seite.seite("", "", ev.COCKPIT)
        self.assertIn("if(v&&v.aktiv){cmd('defrost_off');return;}", H)        # Stopp ohne confirm
        self.assertIn("cmd('heat_defrost',Math.max(28,TEMP))", H)             # Stufe 12 wie die Handy-Apps


class EigenesModellVorBydBild(unittest.TestCase):
    """Alfred 27.12.: das eigene 3D-Modell steht vor dem BYD-Bild (umgekehrt zu 1.25.1)."""

    NODE = shutil.which("node")

    def _ablauf(self, *schritte, verfuegbar=True, laedt=True, bild=True, wieder=60000):
        """Fuehrt autoBild/auto3d/fzBild der echten Seite je Schritt (= eine /data-Antwort) aus, gibt je Schritt an, was zu sehen ist."""
        if not self.NODE:
            self.skipTest("node fehlt")
        H = mein_auto_seite.seite("", "", ev.COCKPIT)
        code = "async function auto3d(s){" + H.split("async function auto3d(s){")[1].split("// Pflichtangabe OpenStreetMap")[0]
        js = """
const els={};const el=n=>els[n]=els[n]||{innerHTML:'SILH',set textContent(t){this.innerHTML=t;},dataset:{},appendChild(i){this.innerHTML='BYDBILD';}};
const window={WebGLRenderingContext:1},SILH='SILH',__T=x=>x,esc=x=>x,modell=n=>({nm:n});let S=null,AUTO3D={ok:null},beendet=0;const uhren=[],spaeter=globalThis.setTimeout;
globalThis.setTimeout=(f,ms)=>{const t=spaeter(f,ms===60000?WIEDER:ms);uhren.push(t);return t;};let versuche=0;const WIEDER=%s;
const fetch=async()=>({json:async()=>({verfuegbar:%s,license:'eigenes Modell'})});
async function evcAuto3d(){if(!%s&&(WIEDER>99||versuche++<1))throw Error('x');return {ende(){beendet++;}};}
class Image{set src(v){setTimeout(()=>%s?this.onload():this.onerror(),0);}}
%s
(async()=>{const aus=[];for(const s of %s){S=s;autoBild(s);await new Promise(r=>setTimeout(r,15));autoBild(s);await new Promise(r=>setTimeout(r,15));
 const c=el('car').innerHTML;aus.push([c.includes('canvas')?'3D':c,el('cname').innerHTML.includes('Bild: BYD'),beendet]);}
 console.log(JSON.stringify(aus));process.exitCode=0;for(const t of uhren)clearTimeout(t);})();""" % (json.dumps(wieder), json.dumps(verfuegbar), json.dumps(laedt), json.dumps(bild), code, json.dumps(schritte))
        p = subprocess.run([self.NODE, "-"], input=js.encode("utf-8"), capture_output=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr.decode("utf-8", "replace")[-600:])
        return [tuple(x) for x in json.loads(p.stdout)]

    MIT = {"model": "BYD Seal", "fahrzeugbild": True}
    WAHL = dict(MIT, byd_bild=True)

    def test_eigenes_modell_ist_standard(self):
        self.assertEqual(self._ablauf(self.MIT), [("3D", False, 0)])

    def test_kein_passendes_modell_zeigt_byd_bild(self):
        self.assertEqual(self._ablauf(self.MIT, verfuegbar=False), [("BYDBILD", True, 0)])

    def test_modell_laedt_nicht_zeigt_byd_bild(self):
        self.assertEqual(self._ablauf(self.MIT, laedt=False), [("BYDBILD", True, 0)])

    def test_ladefehler_zweiter_versuch(self):
        self.assertEqual(self._ablauf(self.MIT, self.MIT, self.MIT, laedt=False, wieder=40)[-1], ("3D", False, 0))
        self.assertEqual(self._ablauf(self.WAHL, self.WAHL, self.WAHL, wieder=40)[-1], ("BYDBILD", True, 0))

    def test_weder_modell_noch_bild_zeigt_silhouette(self):
        self.assertEqual(self._ablauf({"model": "BYD Seal"}, verfuegbar=False), [("SILH", False, 0)])

    def test_byd_bild_gewaehlt(self):
        self.assertEqual(self._ablauf(self.WAHL), [("BYDBILD", True, 0)])

    def test_byd_bild_gewaehlt_aber_nicht_da(self):
        self.assertEqual(self._ablauf({"model": "BYD Seal", "byd_bild": True}), [("3D", False, 0)])
        self.assertEqual(self._ablauf(self.WAHL, bild=False), [("3D", False, 0)])

    def test_umschalten_hin_und_zurueck(self):
        self.assertEqual(self._ablauf(self.MIT, self.WAHL, self.MIT),
                         [("3D", False, 0), ("BYDBILD", True, 1), ("3D", False, 1)])

    def test_auto_erst_spaeter_bekannt(self):
        self.assertEqual(self._ablauf({"fahrzeugbild": False}, self.MIT)[-1][0], "3D")

    def test_alte_einstellung_zaehlt_nicht(self):
        gesichert = dict(ev._CFG)
        try:
            for alt in ({"bild_3d": False}, {"bild_3d": True}, {}):
                ev._CFG.clear()
                ev._CFG.update(modell3d=True, **alt)
                self.assertIs(ev._CFG.get("byd_bild") is True, False)
        finally:
            ev._CFG.clear()
            ev._CFG.update(gesichert)
        with open(ev.__file__, encoding="utf-8") as f:
            q = f.read()
        self.assertIn('d["byd_bild"] = _CFG.get("byd_bild") is True', q)
        self.assertNotIn('_CFG.get("bild_3d")', q)

    def test_schalter_und_texte(self):
        self.assertIn("id=bydbild>", ev.WIZARD)                     # ab Werk ohne Haken
        self.assertIn("BYD-Bild statt 3D", ev.WIZARD)
        self.assertNotIn("3D statt Bild", ev.WIZARD)
        self.assertIn("b.byd_bild=document.getElementById('bydbild').checked", ev.WIZARD)
        import cockpit_texte
        self.assertEqual(cockpit_texte._I18N["BYD-Bild statt 3D"], "BYD picture instead of 3D")
        for t in ("Die Startseite zeigt dein Auto als 3D-Modell. Mit Haken zeigt sie stattdessen das Bild von BYD, falls es eines gibt.",):
            self.assertIn(t, ev.WIZARD)
            self.assertIn(t, cockpit_texte._I18N)
        self.assertEqual(ev.VERSION, "1.32.0")                 # Pin: bei jedem Release mitziehen

    def test_gemeinsame_3d_ansicht(self):
        import auto3d_js
        for h in (mein_auto_seite.seite("", "", ev.COCKPIT), ev.COCKPIT):
            self.assertEqual(h.count("async function evcAuto3d("), 1)
            self.assertNotIn("@@AUTO3D_JS@@", h)
        self.assertIn("sc.environment=", auto3d_js.AUTO3D_JS)       # ohne Umgebung wird Metalliclack schwarz
        self.assertIn("addEventListener('resize',passe)", auto3d_js.AUTO3D_JS)
