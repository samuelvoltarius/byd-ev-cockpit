"""1.26: gemeinsame Grundlagen (panoptes-gemeinsam) im Cockpit - Kopie unveraendert, Fahrzeugliste, Format, Farben, Glossar."""
import hashlib
import json
import os
import re
import unittest

import evcockpit as ev
import gemeinsame_daten as gd
import cockpit_quelle  # noqa: E402  (Quelltext von evcockpit.py samt cockpit_texte/cockpit_seiten)

HIER = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HIER, "gemeinsam")

ALTE_NAMEN = {   # bis 1.25 im Assistenten gespeichert -> Kennung
    "BYD Dolphin Surf / Seagull (Active)": "seagull/active",
    "BYD Dolphin Surf / Seagull (Comfort/Design)": "seagull/comfort",
    "BYD Dolphin (Active/Boost)": "dolphin/active",
    "BYD Dolphin (Comfort/Design)": "dolphin/comfort",
    "BYD Atto 3": "atto3/basis",
    "BYD Seal (Design/RWD)": "seal/design-rwd",
    "BYD Seal (Excellence/AWD)": "seal/excellence-awd",
    "BYD Seal U EV (Comfort)": "seal-u/comfort",
    "BYD Seal U EV (Design)": "seal-u/design",
    "BYD Sealion 7 (Comfort)": "sealion7/comfort-rwd",
    "BYD Sealion 7 (Design AWD)": "sealion7/excellence-awd",
    "BYD Han": "han/awd",
    "BYD Tang": "tang/flagship-awd",
    "Anderes / unbekannt": "unbekannt/annahme",
}


class Kopie(unittest.TestCase):
    def test_sha256_wie_quelle(self):
        zeilen = open(os.path.join(G, "QUELLE.txt"), encoding="utf-8").read().splitlines()
        self.assertRegex(zeilen[0], r"Commit [0-9a-f]{40}$")
        eintraege = [z.split("  ", 1) for z in zeilen if re.match(r"^[0-9a-f]{64}  ", z)]
        self.assertGreaterEqual(len(eintraege), 10)
        gelistet = set()
        for sha, name in eintraege:
            with open(os.path.join(G, name), "rb") as f:
                self.assertEqual(hashlib.sha256(f.read()).hexdigest(), sha, name)
            gelistet.add(name)
        vorhanden = {os.path.relpath(os.path.join(w, d), G).replace(os.sep, "/")
                     for w, _, ds in os.walk(G) for d in ds if d.endswith(".json")}
        self.assertEqual(vorhanden, gelistet, "jede Datei in gemeinsam/ steht in QUELLE.txt")

    def test_alle_dateien_lesbar(self):
        for n in ("fahrzeuge.json", "glossar.json", "farben.json"):
            self.assertIsInstance(gd.lies(n), dict)


class Format(unittest.TestCase):
    def test_pruefdaten_aus_glossar(self):
        for p in gd.lies("glossar.json")["format"]["pruefdaten"]:
            self.assertEqual(gd.formatiere(p), p["erwartet"], p)

    def test_sommerzeit(self):
        self.assertEqual(gd.uhrzeit("2026-07-01T10:00:00Z"), "12:00")
        self.assertEqual(gd.uhrzeit("2026-03-29T00:59:00Z"), "01:59")   # vor der Umstellung
        self.assertEqual(gd.uhrzeit("2026-03-29T01:00:00Z"), "03:00")
        self.assertEqual(gd.uhrzeit("2026-10-25T00:59:00Z"), "02:59")
        self.assertEqual(gd.uhrzeit("2026-10-25T01:00:00Z"), "02:00")
        self.assertEqual(gd.datum_lang("2026-01-05T12:00:00Z"), "5. Jänner 2026")

    def test_kein_tofixed_fuer_anzeigen(self):
        for name in ("evcockpit.py", "cockpit_texte.py", "cockpit_seiten.py", "mein_auto_seite.py", "planer_ansicht.py"):
            for nr, z in enumerate(open(os.path.join(HIER, name), encoding="utf-8"), 1):
                if re.search(r"toFixed\(\w", z) and "<svg" not in z and "const P=q=>" not in z:        # Zeichen-Koordinaten im SVG sind keine Anzeige
                    self.fail("%s:%d toFixed" % (name, nr))
        self.assertIn("window.__Z=", ev.I18N_HEAD)
        self.assertIn("'de-AT'", ev.I18N_HEAD)

    def test_reifendruck_in_bar(self):
        alt = dict(ev._CFG)
        try:
            ev._CFG["tyre_target"] = 250
            u = ev._reifen_urteil({"tyre_fl": 190, "tyre_fr": 250, "tyre_rl": 250, "tyre_rr": 250})
            self.assertIn("1,9 bar statt 2,5", u["text"])
            u = ev._reifen_urteil({"tyre_fl": 247, "tyre_fr": 251, "tyre_rl": 249, "tyre_rr": 250})
            self.assertIn("2,5–2,5 bar", u["text"])
        finally:
            ev._CFG.clear()
            ev._CFG.update(alt)
        self.assertIn("<span id=tyre>–</span><small> bar</small>", ev.HTML if hasattr(ev, "HTML") else
                      next(v for v in vars(ev).values() if isinstance(v, str) and "id=tyre>" in v))


class Fahrzeuge(unittest.TestCase):
    def test_keine_plugin_hybride(self):
        ids = [v["id"] for v in gd.varianten()]
        phev = [m["id"] for m in gd.lies("fahrzeuge.json")["modelle"] if m["antrieb"] == "phev"]
        self.assertTrue(phev)
        for p in phev:
            self.assertFalse(any(i.startswith(p + "/") for i in ids), p)
        self.assertEqual(ids[-1], gd.UNBEKANNT)

    def test_alte_namen(self):
        for alt, vid in ALTE_NAMEN.items():
            self.assertEqual(gd.aus_name(alt), vid, alt)
            self.assertEqual(ev._variante_id({"model": alt}), vid)

    def test_seal_design_82_5(self):
        self.assertEqual(ev._modell_kwh({"model": "BYD Seal (Design/RWD)"}), 82.5)   # bis 1.25: 61,4
        self.assertIsNone(ev._modell_kwh({"model": "Anderes / unbekannt"}))
        self.assertEqual(gd.silhouette("tang/flagship-awd"), "gross")
        self.assertEqual(gd.silhouette("seal/design-rwd"), "limo")

    def test_save_speichert_kennung(self):
        c = ev._save_felder({"model": "seal/design-rwd"})
        self.assertEqual((c["variante"], c["model"]), ("seal/design-rwd", "BYD Seal Design RWD"))
        c = ev._save_felder({"model": "BYD Seal U EV (Design)"})
        self.assertEqual(c["variante"], "seal-u/design")
        c = ev._save_felder({"model": "BYD Shark"})            # Plug-in-Hybrid: nicht waehlbar
        self.assertNotIn("variante", c)
        self.assertNotIn("model", c)
        self.assertIn("variante", ev.SAVE_FELDER)

    def test_assistent_zeigt_kennungen(self):
        h = ev.WIZARD
        self.assertIn("__MODELS__", h)
        self.assertNotIn("MODELS", [k for k in vars(ev) if k == "MODELS"])
        self.assertEqual(gd.modell_id("seal-u/design"), "seal-u")
        import modell3d
        self.assertEqual(modell3d.modell_id("BYD Seal U EV (Design)"), "seal-u")

    def test_akku_vom_auto_mit_kennung(self):
        self.assertEqual(ev.akku_vom_auto(44.0, None, "seagull/comfort"), (43.2, 43.2))
        self.assertEqual(ev.akku_vom_auto(80.0, None, "BYD Seal (Design/RWD)"), (80.0, 82.5))


class Farben(unittest.TestCase):
    def test_hauptseite_im_panoptes_look(self):
        f = gd.farben("dunkel")
        quelle = cockpit_quelle.lesen()
        self.assertNotIn("#38bdf8", quelle.lower(), "Website-Blau entfernt")
        for rolle in ("hintergrund", "flaeche", "linie", "text", "text_leise", "hauptaktion", "auf_hauptaktion",
                      "info", "warnung", "fehler"):
            self.assertIn(f[rolle].lower(), (quelle + ev.COCKPIT).lower(), rolle)

    SEITEN = ("evcockpit.py", "cockpit_texte.py", "cockpit_seiten.py", "mein_auto_seite.py", "neu_look.py", "planer_ansicht.py",
              "anpassen.py", "apps_display.py", "zugang.py", "handy_verbinden.py", "textschluessel.py", "abfrage_js.py", "clips_seite.py")
    KEINE_ROLLE = {"#FFFFFF", "#000000",     # Schleier, Schatten, QR-Code
                   "#E8E8EC"}                # Lack des 3D-Modells, wenn keine Farbe bekannt ist

    def test_nur_farben_aus_farben_json(self):
        """1.30: Jede feste Farbe der Seiten steht in farben.json. Eine zweite Palette faellt hier auf."""
        erlaubt = {v.upper() for v in gd.farben("dunkel").values()} | self.KEINE_ROLLE
        fremd = []
        for name in self.SEITEN:
            for nr, z in enumerate(open(os.path.join(HIER, name), encoding="utf-8"), 1):
                gefunden = ["#" + (h if len(h) == 6 else "".join(c * 2 for c in h))
                            for h in re.findall(r"(?<![&\w])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])", z)]
                gefunden += ["#%02X%02X%02X" % tuple(map(int, t)) for t in re.findall(r"rgba?\((\d+), ?(\d+), ?(\d+)", z)]
                fremd += ["%s:%d %s" % (name, nr, f) for f in gefunden if f.upper() not in erlaubt]
        self.assertEqual(fremd, [])

    def test_seiten_variablen_aus_einer_stelle(self):
        import cockpit_texte
        import mein_auto_seite
        import neu_look
        wurzel = ":root{" + gd.farb_variablen() + "}"
        for name, css in (("ABOUT", ev.ABOUT), ("WIZARD", ev.WIZARD), ("COCKPIT", ev.COCKPIT), ("Rahmen", cockpit_texte.RAHMEN_CSS),
                          ("Look", cockpit_texte.LOOK_CSS), ("Mein Auto", mein_auto_seite.CSS), ("Unterseiten", neu_look.UNI_CSS)):
            self.assertIn(wurzel, css, name)
            self.assertNotIn("@@FARBEN@@", css, name)
            self.assertNotRegex(css.replace(wurzel, ""), r"--(bg|txt|mut|blue|cyan|lime|line|border|surface):#", name)


class Glossar(unittest.TestCase):
    def test_produktname(self):
        for name in ("evcockpit.py", "cockpit_texte.py", "cockpit_seiten.py", "mein_auto_seite.py", "neu_look.py"):
            self.assertNotIn("Panoptes Cockpit", open(os.path.join(HIER, name), encoding="utf-8").read(), name)

    def test_fahrakku_heisst_akku(self):
        """Nur die 12-V-Batterie heisst Batterie. Die Namen der Home-Assistant-Entitaeten bleiben: sie bestimmen die Kennung neuer Entitaeten."""
        for name in ("cockpit_seiten.py", "mein_auto_seite.py", "neu_look.py", "planer_ansicht.py"):
            for nr, z in enumerate(open(os.path.join(HIER, name), encoding="utf-8"), 1):
                self.assertNotRegex(re.sub(r"12-?\s?V-Batterie", "", z), "Batterie", "%s:%d" % (name, nr))

    def test_umgestellte_begriffe(self):
        """Begriffe, die 1.26 umgestellt hat, kommen in sichtbaren Texten nicht mehr vor (Kommentare zaehlen nicht)."""
        verboten = ("Ladestand", "verriegelt", "Verriegelt", "Ladestation", "Klimaanlage")
        for name in ("evcockpit.py", "cockpit_texte.py", "cockpit_seiten.py", "mein_auto_seite.py", "planer_ansicht.py"):
            for nr, z in enumerate(open(os.path.join(HIER, name), encoding="utf-8"), 1):
                code = z.split(" # ")[0] if not z.lstrip().startswith(("#", "//", '"""')) else ""
                code = re.sub(r"//[^'\"]*$", "", code)
                for w in verboten:
                    treffer = [m.start() for m in re.finditer(re.escape(w), code)]
                    for t in treffer:
                        if w == "Ladestand" and code[max(0, t - 5):t] == "Ziel-":
                            continue                       # "Ziel-Ladestand" (evcc) bewusst offen
                        self.fail("%s:%d enthaelt %r" % (name, nr, w))


if __name__ == "__main__":
    unittest.main()


class Umstellung126(unittest.TestCase):
    def test_vorgabe_wird_ersetzt(self):
        c = {"model": "BYD Seal (Design/RWD)", "battery_kwh": 61.4}
        self.assertTrue(ev.umstellen_126(c))
        self.assertEqual((c["variante"], c["battery_kwh"]), ("seal/design-rwd", 82.5))
        self.assertFalse(ev.umstellen_126(c))                    # nur einmal

    def test_von_hand_oder_panoptes_bleibt(self):
        c = {"model": "BYD Seal (Design/RWD)", "battery_kwh": 61.4, "battery_quelle": "manuell"}
        ev.umstellen_126(c)
        self.assertEqual(c["battery_kwh"], 61.4)
        c = {"model": "BYD Seal (Design/RWD)", "battery_kwh": 79.0, "battery_quelle": ev.BATTERIE_SCHAETZUNG}
        ev.umstellen_126(c)
        self.assertEqual(c["battery_kwh"], 79.0)
        c = {"model": "BYD Seal (Design/RWD)", "battery_kwh": 70.0}   # anderer Wert = von Hand
        ev.umstellen_126(c)
        self.assertEqual(c["battery_kwh"], 70.0)
        self.assertFalse(ev.umstellen_126({"model": "Tesla Model 3"}))
