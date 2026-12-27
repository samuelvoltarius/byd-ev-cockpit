"""Die englische Ansicht darf keine deutschen Texte zeigen.

Gesammelt wird aus (a) dem festen HTML aller Seiten samt title/aria-label/placeholder/alt, (b) allen Texten in den
Seitenskripten und (c) allen Meldungen in den Python-Modulen. Jeder Text muss durch die echte Sprachschicht (__T) eine
englische Fassung bekommen. Neuer deutscher Text ohne Uebersetzung -> Test rot; Uebersetzung in uebersetzung_en.py
(oder textschluessel.py) eintragen. NICHT_SICHTBAR nur fuer Texte, die wirklich niemand in der Oberflaeche sieht.
"""
import ast
import glob
import html
import json
import os
import re
import shutil
import subprocess

import pytest

import apps_display
import clips_seite
import cockpit_texte
import evcockpit as ev
import handy_verbinden
import mein_auto_seite
import neu_look
import planer_ansicht
import textschluessel

HIER = os.path.dirname(os.path.abspath(__file__))

# Namen, Einheiten und Beispiele, die auf Englisch gleich heissen
GLEICH = set("""EV|COCKPIT|km|kWh|kW|bar|ct|ct/kWh|OpenStreetMap|E-Control|Home Assistant|Token (optional)|Name|Wallbox|Garage|local_key
adb|Server|Token|Port|optional|IP:Port|Camping|Neutral|Panoptes|Android Auto|Overdrive|Tuya|three.js|Draco|Leaflet|MapLibre GL JS|PMTiles
MapLibre GL Leaflet|fflate|Sora|Manrope|DRITTANBIETER.txt|~/.evcockpit/|evcockpit.py""".replace("\n", "|").split("|"))
GLEICH |= {
    "http://homeassistant.local:8123",
    "https://byd.serveone.at/ev/#z=…",
    "EV-Cockpit __VERSION__",
    "github.com/samuelvoltarius/byd-ev-cockpit",
    "github.com/samuelvoltarius/byd-ev-cockpit/issues",
    "{ \"id\": \"",
    "\", \"version\": \"__VERSION__\", \"model\": \"",
    ": BSD-2-Clause.",
    ": BSD-3-Clause.",
    ": ISC.",
    ": MIT.",
    ": SIL Open Font License 1.1.",
}

# Werden nie angezeigt: Protokoll, Kommandozeile, interne Schluessel, Eingaben, die erkannt (nicht gezeigt) werden
NICHT_SICHTBAR = {
    "\" alt=\"",
    "en-GB",
    "lost.dir",
    "_LADEN",
    "%s.%d.%d.neu",
    "%s.%d.neu",
    "Start-mit-Panoptes.bat",
    "Zum Schliessen Enter druecken ...",
    "falsche e-mail",
    ": Vorheizen läuft (%d Min.)",
    ", die Frontscheibe wird in %d s entfrostet.",
    "was: plan oder route",
    "EV-Cockpit/%s (privates Werkzeug)",
    "nicht gesendet: erst „Steuern einrichten“ (Panoptes ab 0.1.21).",
    "nicht gesendet: erst „Steuern einrichten“ (Panoptes ab 0.1.43.26).",
    "neu=1",
    "Dauer_min",
    "kWh_pro_100km",
    "Ladestand_Start",
    "Ladestand_Ende",
    "fahrzeugbild.bin.neu",
    "DPAPI fehlgeschlagen (%d)",
    "unbekannt/annahme",
    ": Adresse fehlt",
    ": Adresse nicht erlaubt",
    ": Name nicht gefunden",
    "'en'",
    "X-EVC-Zugang",
    # CSV-Spaltennamen (Dauer_min ...) bleiben in beiden Sprachen gleich, damit Tabellen weiter passen
}

# Python-Module, deren Texte nicht in der Oberflaeche landen
OHNE = {"cockpit_texte.py", "textschluessel.py", "uebersetzung_en.py", "conftest.py", "cockpit_quelle.py",
        "aes_rein.py", "noise_rein.py", "ws_klein.py", "qr_klein.py"}

FEST = set("""der die das den dem und oder nicht ist im am auf für mit von zum zur dein deine du wird werden kein keine noch
bitte erst aus ein eine zu nur gesendet Uhr Fertig Speichern Abbrechen Schließen Weiter Heute Gestern Morgen Laden Akku Auto
Fahrer Beifahrer Ziel Zeit Datum Dauer Kosten Ort Preis Quelle Summe Alle alle Aufnahmen Fahrten Fahrtenbuch Ladung Ladungen
Einstellungen Verbinden Verbunden verbunden Ansehen Bedienen Abspielen Stufe Sitzheizung Heizen Vorheizen Zusperren""".split())


def seiten():
    cockpit = ev.COCKPIT.replace("<!--ENERGIE-PANEL-->", ev.ENERGY_PANEL)
    s = {"COCKPIT": cockpit, "WIZARD": ev.WIZARD, "PANOPTES": ev.PANOPTES_SEITE, "ABOUT": ev.ABOUT,
         "MEIN_AUTO": mein_auto_seite.seite("https://x/s.json", "http://example.invalid", ev.COCKPIT),
         "TACHO": apps_display.TACHO_SEITE, "LAUNCHER": apps_display.LAUNCHER_SEITE, "UPDATES": apps_display.UPDATES_SEITE,
         "PLANER": planer_ansicht.SEITE, "HANDY": handy_verbinden.SEITE, "CLIPS": clips_seite.SEITE,
         "MEHR": neu_look.hub_html("1")}
    for p in neu_look.SEITEN:
        s["SEK" + p] = neu_look.sektion_html(cockpit, p)
    return {k: ev._i18n(h) for k, h in s.items()}


def norm(s):
    return re.sub(r"[\t\n\r ]+", " ", s).strip()


def js_texte(code):
    """Alle Zeichenketten eines Skripts (kleiner Zerleger: Kommentare, '..', "..", `..`, regulaere Ausdruecke)."""
    i, n, vor, aus = 0, len(code), "", []
    stapel = []                                    # offene ${ } in Vorlagen
    ESC = {"n": "\n", "t": "\t", "r": "\r"}

    def lies(i, ende):
        buf = []
        while i < n:
            c = code[i]
            if c == "\\" and i + 1 < n:
                d = code[i + 1]
                if d == "u" and i + 2 < n and code[i + 2] != "{":
                    buf.append(chr(int(code[i + 2:i + 6], 16)))
                    i += 6
                    continue
                buf.append(ESC.get(d, d))
                i += 2
                continue
            if c == ende:
                return i + 1, "".join(buf), False
            if ende == "`" and code.startswith("${", i):
                return i + 2, "".join(buf), True
            buf.append(c)
            i += 1
        return i, "".join(buf), False

    while i < n:
        c = code[i]
        if code.startswith("//", i):
            j = code.find("\n", i)
            i = n if j < 0 else j
        elif code.startswith("/*", i):
            j = code.find("*/", i + 2)
            i = n if j < 0 else j + 2
        elif c in "'\"`":
            davor = code[max(0, i - 8):i]
            i, text, offen = lies(i + 1, c)
            aus.append((text, bool(re.search(r"\b(__T|T)\($", davor))))
            if offen:
                stapel.append(0)
            vor = "x"
        elif c == "/" and (vor == "" or vor in "(,=:[!&|?{};+-*%<>~^" or re.search(r"\b(return|typeof|case)\s*$", code[max(0, i - 9):i])):
            i += 1
            klasse = False
            while i < n and code[i] != "\n":
                if code[i] == "\\":
                    i += 1
                elif code[i] == "[":
                    klasse = True
                elif code[i] == "]":
                    klasse = False
                elif code[i] == "/" and not klasse:
                    break
                i += 1
            i += 1
            vor = "x"
        else:
            if stapel and c == "{":
                stapel[-1] += 1
            elif stapel and c == "}":
                if stapel[-1] == 0:
                    stapel.pop()
                    i, text, offen = lies(i + 1, "`")
                    aus.append((text, False))
                    if offen:
                        stapel.append(0)
                    vor = "x"
                    continue
                stapel[-1] -= 1
            if not c.isspace():
                vor = c
            i += 1
    return aus


def teile(s):
    """Text aus einer Zeichenkette mit HTML: je Textstueck und je sichtbarem Attribut eines."""
    for m in re.finditer(r"(?:title|aria-label|placeholder|alt)=[\"']?([^\"'>]+)", s):
        yield norm(html.unescape(m.group(1)))
    if "<" in s or ">" in s:
        s = re.sub(r"<style[\s\S]*?</style>|<[a-zA-Z/!][^<>]*>|<[a-zA-Z/][^<>]*$|^[^<>]*[\"'=][^<>]*>", "\x00", s)
    for t in s.split("\x00"):
        yield norm(html.unescape(t))


def vokabular():
    paare = list(cockpit_texte._I18N.items()) + [(e["de"], e.get("en", "")) for e in textschluessel.TEXTE.values()]
    wort = re.compile(r"[A-Za-zÄÖÜäöüß]{2,}")
    de = {w for d, e in paare for w in wort.findall(d) if d != e}
    en = {w.lower() for d, e in paare for w in wort.findall(e)}
    return {w for w in de if w.lower() not in en} | FEST


def deutsch(s, wv):
    if len(s) < 2 or not re.search(r"[A-Za-zÄÖÜäöüß]{2}", s):
        return False
    if re.match(r"^[#./?&\[]|^[a-z0-9_\-]+$|^(https?|data):", s) or re.search(r"=>|\{[a-z\-]+:|;[a-z\-]+:|^[a-z\-]+:[^ ]|\]\b|[a-z]\(\)", s):
        return False
    s = re.sub(r"__[A-Z_]+__|%[sd]|\$\{[^}]*\}", " ", s)
    return bool(re.search(r"[äöüÄÖÜß]", s)) or any(w in wv for w in re.findall(r"[A-Za-z]{2,}", s))


def sammeln():
    """-> {text: wo}"""
    wv, funde = vokabular(), {}
    skripte = []
    for name, h in seiten().items():
        rest = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<!--[\s\S]*?-->", "<x>", h)
        for t in re.split(r"<[^<>]*>", rest):
            k = norm(html.unescape(t))
            if re.search(r"[A-Za-zÄÖÜäöü]{2}", k) and not re.match(r"^__[A-Z_]+__$", k):
                funde.setdefault(k, name)                              # festes HTML: ALLES braucht eine Fassung
        for m in re.finditer(r"\s(?:title|aria-label|placeholder|alt)=(\"[^\"]*\"|'[^']*'|[^\s>\"']+)", rest):
            k = norm(html.unescape(m.group(1).strip("\"'")))
            if re.search(r"[A-Za-z]{2}", k):
                funde.setdefault(k, name)
        for m in re.finditer(r"<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)</script>", h):
            if not re.search("importmap|json", m.group(1)) and not m.group(2).startswith(("window.__TR__=", "window.__TK__=")):
                skripte.append((name, m.group(2)))
    gesehen = set()
    for name, code in skripte:
        if code in gesehen:
            continue
        gesehen.add(code)
        for text, uebersetzt in js_texte(code):
            if uebersetzt:
                if re.search(r"[A-Za-zÄÖÜäöü]{3}", text) and deutsch(norm(text), wv):
                    funde.setdefault(norm(text), name)
                continue
            for t in teile(text):
                if deutsch(t, wv):
                    funde.setdefault(t, name)
    for datei in sorted(glob.glob(os.path.join(HIER, "*.py"))):
        f = os.path.basename(datei)
        if f.startswith("test_") or f in OHNE:
            continue
        with open(datei, encoding="utf-8") as fh:
            baum = ast.parse(fh.read())
        weg = set()
        for x in ast.walk(baum):
            if isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant):
                weg.add(id(x.value))                                    # Doku
            if isinstance(x, ast.Call) and getattr(x.func, "id", getattr(x.func, "attr", "")) in (
                    "print", "add_argument", "ArgumentParser", "compile", "match", "search", "fullmatch", "sub"):
                weg.update(id(y) for y in ast.walk(x))
            if isinstance(x, ast.Assign) and any(getattr(z, "id", "") == "EN" for z in x.targets):
                weg.update(id(y) for y in ast.walk(x))                  # die Uebersetzungen selbst
        for x in ast.walk(baum):
            if isinstance(x, ast.Constant) and isinstance(x.value, str) and id(x) not in weg:
                v = x.value
                if len(v) > 600 or re.search(r"<(script|style|!DOCTYPE|div|svg)|function\b|\{color|SELECT |\n\s*\n", v):
                    continue                                            # ganze Seiten sind oben schon erfasst
                for t in teile(v):
                    if deutsch(t, wv):
                        funde.setdefault(t, f + ":" + str(x.lineno))
    with open(os.path.join(HIER, "static", "modelle", "manifest.json"), encoding="utf-8") as fh:
        for t in re.findall(r'"attribution": "([^"]+)"', fh.read()):     # wird im Bild angezeigt
            if deutsch(t, wv):
                funde.setdefault(norm(t), "manifest.json")
    return funde


def uebersetzen(texte, ordner):
    node = shutil.which("node")
    if not node:
        pytest.skip("node fehlt")
    kopf = re.findall(r"<script>([\s\S]*?)</script>", cockpit_texte.I18N_HEAD)[0]
    js = ordner / "t.js"
    js.write_text("var window=globalThis,localStorage={getItem:function(){return 'en'}};" + kopf +
                  "\nvar a=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'));"
                  "process.stdout.write(JSON.stringify(a.map(function(s){return window.__TRX(s)})));", encoding="utf-8")
    ein = ordner / "ein.json"
    ein.write_text(json.dumps(texte), encoding="utf-8")
    r = subprocess.run([node, str(js), str(ein)], capture_output=True, text=True, encoding="utf-8", timeout=120,
                       stdin=subprocess.DEVNULL)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


# uebersetzt, aber noch mit deutschen Resten (z. B. nur der erste Teil vor " \u00b7 ")
HALB = re.compile(r"[\u201e]|\b(und|nicht|ist|ein|eine|einen|der|das|dem|f\u00fcr|mit|auf|zum|zur|dein|deine|oder|Bitte|noch|wird)\b")


def offene(ordner):
    funde = sammeln()
    texte = [t for t in funde if t not in GLEICH and t not in NICHT_SICHTBAR and t != "{Größe}"
             and not any(k == t or (t.endswith(".") and k.startswith(t)) for k in textschluessel.TEXTE)]
    proben = [re.sub(r"%(\.\d)?[sdf]", "7", t).replace("%%", "%") for t in texte]
    return [(funde[t], t) for t, e in zip(texte, uebersetzen(proben, ordner)) if e is None or HALB.search(e)]


def test_keine_deutschen_texte_in_der_englischen_ansicht(tmp_path):
    rest = offene(tmp_path)
    assert not rest, "ohne englische Fassung (%d):\n" % len(rest) + "\n".join("%s\t%r" % x for x in rest)


def test_zusammengesetzte_meldungen(tmp_path):
    de = ["⛔ 💺 Sitzheizung Fahrer Stufe 2 nicht gesendet: erst „Steuern einrichten“ (Panoptes ab 0.1.21).",
          "⏳ 🔋 Akku heizen wird gesendet …", "ℹ️ 🔒 Zusperren gesendet – das Auto hat es noch nicht zurückgemeldet. Bitte kurz prüfen.",
          "⛔ 🔥 Heizen nicht gesendet: das Auto ist eingeschaltet. Fernbefehle gehen nur, wenn das Auto ausgeschaltet ist.",
          "⚠️ Panoptes antwortet nicht.", "Panoptes antwortet nicht (timed out)",
          "Garage: Ladestrom auf 16 A stellen?"]
    for d, e in zip(de, uebersetzen(de, tmp_path)):
        assert e and not re.search(r"[äöüß]|nicht|gesendet|erst |Stufe|stellen", e), (d, e)


def test_zerleger_liest_texte():
    code = "// 'nein'\nvar r=/'x'/g, a='Über uns', b=`Stand ${x?'alt':'neu'} vom`; /* \"nein\" */ __T('Ja');"
    assert [t for t, _ in js_texte(code)] == ["Über uns", "Stand ", "alt", "neu", " vom", "Ja"]
