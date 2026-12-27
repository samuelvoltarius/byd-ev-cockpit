"""Rundgang durch die Oberflaeche (27.12.): Fahrtenbuch wird wirklich gezeichnet, keine Karte mit losem Text, Akku heizen."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from unittest import mock

import evcockpit as ev
import neu_look
import panoptes_source as ps

LEER = {"br", "img", "input", "meta", "link", "hr", "source", "use", "area", "base", "col", "embed", "wbr"}

# Gerade so viel Browser, dass das Skript der Seite laeuft; fehlt eine Funktion, wirft Node wie der Browser.
BROWSER = r"""
const vm=require('vm'),fs=require('fs');
const [,,datei,antwort,sprache]=process.argv;
const still=()=>{const ziel=function(){};const p=new Proxy(ziel,{get:(t,k)=>{if(k in t)return t[k];
  if(k===Symbol.toPrimitive)return()=>'';if(k==='then')return undefined;if(k==='length')return 0;if(k===Symbol.iterator)return function*(){};
  return t[k]=still();},set:(t,k,v)=>{t[k]=v;return true;},apply:()=>still(),construct:()=>still()});return p;};
const teile={};
const el=id=>{if(!teile[id]){const e=still();Object.assign(e,{id,innerHTML:'',textContent:'',value:'',href:'',options:[],style:{},dataset:{},open:false});
  e.appendChild=o=>{e.options.push(o);if(!e.value)e.value=o.value;};e.querySelectorAll=()=>[];teile[id]=e;}return teile[id];};
const doc=still();Object.assign(doc,{getElementById:el,querySelector:()=>still(),querySelectorAll:()=>[],createElement:()=>({}),
  addEventListener:()=>{},readyState:'complete',cookie:'',title:''});
const welt={console,document:doc,location:{hash:'',href:'',search:'',pathname:'/',reload(){}},localStorage:{getItem:()=>null,setItem(){}},
  sessionStorage:{getItem:()=>null,setItem(){}},navigator:{language:sprache},matchMedia:()=>({matches:false,addEventListener(){},addListener(){}}),
  setTimeout:()=>0,setInterval:()=>0,clearTimeout(){},clearInterval(){},requestAnimationFrame:()=>0,addEventListener(){},removeEventListener(){},
  MutationObserver:function(){this.observe=()=>{};},URLSearchParams,URL,encodeURIComponent,decodeURIComponent,
  fetch:async u=>({ok:true,status:200,json:async()=>String(u).startsWith('/fahrtenbuch?')?JSON.parse(antwort):{},text:async()=>''}),
  confirm:()=>false,alert(){},scrollTo(){},innerWidth:390};
welt.window=welt;welt.self=welt;vm.createContext(welt);
for(const code of JSON.parse(fs.readFileSync(datei,'utf8'))){try{vm.runInContext(code,welt);}catch(e){console.error('Skript:',e.message);}}
(async()=>{await vm.runInContext('fbLaden(true)',welt);
  process.stdout.write(JSON.stringify({msg:el('fbmsg').textContent,tab:el('fbtab').innerHTML,sum:el('fbsum').textContent}));process.exit(0);})();
"""


def skripte(h):
    return [m for m in re.findall(r"<script(?![^>]*\bsrc=)(?![^>]*type=[\"']?(?:importmap|application/json|module))[^>]*>(.*?)</script>", h, re.S)]


class Fahrtenbuch(unittest.TestCase):
    def zeichne(self, sprache):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node nicht installiert (nur Entwicklungsrechner)")
        # wie der Server ausliefert (do_GET "/fahrten")
        seite = ev._i18n(neu_look.sektion_html(ev.COCKPIT, "/fahrten").replace("__KARTENSTIL__", "null").replace("__EINWILLIGUNG__", '{"fragen":false}')
                         .replace("<!--ENERGIE-PANEL-->", ev.ENERGY_PANEL))
        t0 = 1_798_000_000_000
        fahrt = {"id": 1, "start": t0, "ende": t0 + 2_400_000, "km": 41.0, "dauer_s": 2400, "kwh": 6.1, "verbrauch": 14.9,
                 "soc_start": 80, "soc_ende": 66, "kosten": 1.52, "waehrung": "EUR"}
        antwort = {"ok": True, "mehr": False, "fahrten": [fahrt, dict(fahrt, id=2, dauer_s=1500)]}
        with tempfile.TemporaryDirectory() as d:
            js, sk = os.path.join(d, "browser.js"), os.path.join(d, "seite.json")
            with open(js, "w", encoding="utf-8") as f:
                f.write(BROWSER)
            with open(sk, "w", encoding="utf-8") as f:
                json.dump(skripte(seite), f)
            r = subprocess.run([node, js, sk, json.dumps(antwort), sprache], capture_output=True, text=True, encoding="utf-8",
                               timeout=60, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0, r.stderr[:600])
        return json.loads(r.stdout)

    def test_tabelle_wird_gezeichnet(self):
        d = self.zeichne("de")
        self.assertEqual(d["msg"], "")                                  # ohne rDauer stand hier "Panoptes antwortet nicht"
        self.assertEqual(d["tab"].count("<tr><td"), 3)                  # zwei Fahrten und die Summe
        self.assertIn(">40 min<", d["tab"])
        self.assertIn(">25 min<", d["tab"])
        self.assertIn(">1 h 05 min<", d["tab"])                         # Summe
        self.assertIn('data-l="Dauer"', d["tab"])                       # am Handy steht der Spaltenname beim Wert
        self.assertIn("82 km", d["sum"])


class Lose(HTMLParser):
    """Text, der direkt in einer einklappbaren Karte steht: CSS kann ihn nicht verstecken, die fetten Woerter daneben schon."""

    def __init__(self):
        super().__init__()
        self.stapel, self.funde = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.stapel:
            eltern = self.stapel[-1]
            eltern["kinder"] += 1
            if eltern["kinder"] == 1 and tag in ("h2", "h3"):
                eltern["kopf"] = True
        if tag not in LEER:
            klassen = (a.get("class") or "").split()
            self.stapel.append({"tag": tag, "karte": "card" in klassen or "data-abschnitt" in a,
                                "aus": a.get("data-collapse") == "off", "kinder": 0, "kopf": False, "lose": []})

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        for i in range(len(self.stapel) - 1, -1, -1):
            if self.stapel[i]["tag"] == tag:
                e = self.stapel[i]
                del self.stapel[i:]
                if e["karte"] and e["kopf"] and not e["aus"] and e["lose"]:
                    self.funde.append(e["lose"][0][:60])
                return

    def handle_data(self, data):
        if self.stapel and data.strip() and self.stapel[-1]["karte"]:
            self.stapel[-1]["lose"].append(data.strip())


class Karten(unittest.TestCase):
    def test_kein_loser_text_in_einklappbaren_karten(self):
        import apps_display
        import clips_seite
        import handy_verbinden
        import planer_ansicht
        for name, h in {"ueber": ev.ABOUT, "panoptes": ev.PANOPTES_SEITE, "tacho": apps_display.TACHO_SEITE,
                        "launcher": apps_display.LAUNCHER_SEITE, "updates": apps_display.UPDATES_SEITE,
                        "planer": planer_ansicht.SEITE, "handy": handy_verbinden.SEITE, "clips": clips_seite.SEITE,
                        "mehr": neu_look.hub_html("1"), "cockpit": ev.COCKPIT}.items():
            p = Lose()
            p.feed(re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S))
            self.assertEqual(p.funde, [], name)

    def test_haftungsausschluss_immer_offen(self):
        karte = re.search(r'<div class="card warn"[^>]*>', ev.ABOUT).group(0)
        self.assertIn("data-collapse=off", karte)

    def test_mehr_gruppen_offen(self):
        h = neu_look.hub_html("1")
        karten = re.findall(r'<div class="card bereichkarte"[^>]*>', h)
        self.assertTrue(karten)
        self.assertTrue(all("data-collapse=off" in k for k in karten))


class AkkuHeizen(unittest.TestCase):
    def test_mit_steuer_kopplung_ueber_panoptes(self):
        rufe = []

        class Sofort:
            def __init__(self, target=None, **kw):
                self.ziel = target

            def start(self):
                self.ziel()

        def aktion(url, jwt, name, felder=None, **kw):
            rufe.append((name, felder))
            return {"ok": True, "weg": "cloud", "bestaetigt": False}

        with mock.patch.dict(ev._CFG, {"panoptes_handy_jwt": "test", "panoptes_url": "http://127.0.0.1:1"}), \
                mock.patch.object(ev, "_panoptes_gekoppelt", lambda: True), mock.patch.object(ev.threading, "Thread", Sofort), \
                mock.patch.object(ps, "handy_aktion", aktion), mock.patch.object(ev, "_battery") as cloud:
            ev._run_cmd("batt_on")
            ev._run_cmd("batt_off")
        self.assertEqual(rufe, [("akku_heizen", {"an": True}), ("akku_heizen", {"an": False})])
        cloud.assert_not_called()                       # nie zusaetzlich direkt zur BYD-Cloud
        self.assertIn("akku_heizen", ps.HANDY_AKTIONEN)

    def test_knopf_fragt_zurueck(self):
        import mein_auto_seite
        h = mein_auto_seite.seite("https://x/s.json", "http://100.1.2.3:8180", ev.COCKPIT)
        self.assertIn('id=a_batt onclick="akkuHeizen()" style="display:none"', h)      # ab Werk nicht sichtbar
        self.assertRegex(h, r"function akkuHeizen\(\)\{if\(confirm\(.*\)\)cmd\('batt_on'\);\}")
        self.assertNotIn("""onclick="cmd('batt_on')\"""", h)                               # kein Weg an der Rueckfrage vorbei

    def test_clip_art_ereignis(self):
        self.assertIn("ereignis:'Ereignis'", ev.COCKPIT)


if __name__ == "__main__":
    unittest.main()
