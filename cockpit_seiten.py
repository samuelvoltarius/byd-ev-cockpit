"""EV-Cockpit: die grossen HTML-Seiten (Impressum, Panoptes-Einstellungen, Assistent, Cockpit, Energie-Baustein).

Aus evcockpit.py herausgeloest (Q-5, Panoptes 0.1.43.41) - Inhalt byte-gleich verschoben, nichts geaendert.
Reine Text-Konstanten; Platzhalter wie __LANG__ ersetzt weiterhin evcockpit.py (_i18n, Klasse H).
evcockpit.py importiert alle Namen von hier (ev.COCKPIT, ev.WIZARD ... bleiben gueltig).
"""
import econtrol
import gemeinsame_daten as gd
from abfrage_js import ABFRAGE_JS


# ---------------------------------------------------------------- Impressum / Haftung
ABOUT = r"""<!doctype html><html lang=de><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>EV-Cockpit — Über &amp; Rechtliches</title>
<meta name=evc-neu content=1>
<style>
:root{@@FARBEN@@}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(1100px 700px at 50% -8%,#133248,#071A2B 55%,#071A2B);
 color:var(--txt);font:15px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;padding:26px}
.w{max-width:700px;margin:0 auto}
h1{font-weight:300;font-size:28px;margin:0 0 18px}
h2{font-size:15px;letter-spacing:1px;color:var(--mut);margin:22px 0 8px;text-transform:uppercase}
.card{background:linear-gradient(180deg,rgba(255,255,255,.06),rgba(255,255,255,.02));border:1px solid var(--line);
 border-radius:16px;padding:18px 20px;margin-bottom:14px}
.warn{background:rgba(255,194,102,.09);border:1px solid rgba(255,194,102,.4)}
a{color:var(--blue)}
.back{display:inline-block;margin-bottom:18px;color:var(--mut);text-decoration:none}
small{color:var(--mut)}
</style></head><body><div class=w>
<a class=back href="/">← zurück zum Cockpit</a>
<h1>EV-Cockpit __VERSION__</h1>

<div class=card>
 <h2 style="margin-top:0">Was das ist</h2>
 Ein <b>freies Werkzeug für die BYD-Community</b>. Es zeigt dir die Daten deines eigenen Autos
 auf deinem eigenen Rechner — ohne Umweg über fremde Server. Gebaut aus Freude an der Sache
 und im Sinne des Rechts auf Reparatur. Kostenlos, für niemanden ein Geschäft.
</div>

<div class=card>
 <h2 style="margin-top:0">Projekt &amp; Kontakt</h2>
 Freies, nicht-kommerzielles Community-Projekt, quelloffen auf GitHub:<br>
 <a href="https://github.com/samuelvoltarius/byd-ev-cockpit" target="_blank" rel="noopener">github.com/samuelvoltarius/byd-ev-cockpit</a><br>
 <small>Fragen oder Fehler? Bitte als Issue melden:</small><br>
 <a href="https://github.com/samuelvoltarius/byd-ev-cockpit/issues" target="_blank" rel="noopener">github.com/samuelvoltarius/byd-ev-cockpit/issues</a>
</div>

<div class="card warn">
 <h2 style="margin-top:0">⚠️ Haftungsausschluss — bitte lesen</h2>
 <b>Keine Verbindung zu BYD.</b> Dies ist <b>kein offizielles Produkt</b> der BYD Auto Co. Ltd.
 und steht in keinerlei Verbindung zu BYD. „BYD" ist eine Marke ihrer jeweiligen Inhaber und wird
 hier nur genannt, um die Kompatibilität zu beschreiben.<br><br>

 <b>Nutzung auf eigene Gefahr.</b> Diese Software wird kostenlos und <b>ohne jede Gewähr</b>
 bereitgestellt — ohne Zusicherung von Funktion, Richtigkeit oder Verfügbarkeit. Sie <b>steuert
 ein echtes Fahrzeug</b> (z.B. das Klima). Für Schäden jeder Art, Datenverlust oder Folgen
 aus der Nutzung wird <b>keine Haftung</b> übernommen, soweit gesetzlich zulässig.<br><br>

 <b>BYDs Nutzungsbedingungen.</b> Der Zugriff auf die BYD-Cloud über eine fremde Anwendung kann
 den Nutzungsbedingungen von BYD widersprechen. Im ungünstigsten Fall kann BYD einen Account
 einschränken oder sperren. <b>Das entscheidest du selbst und trägst es selbst.</b><br><br>

 <b>Zweiter Account.</b> Die BYD-Cloud erlaubt pro Account nur eine aktive Sitzung. Nutze einen
 zweiten Account als Zusatznutzer — sonst stört dieses Werkzeug deine eigene BYD-App.
</div>

<div class=card>
 <h2 style="margin-top:0">🔒 Datenschutz</h2>
 <b>Deine Daten bleiben auf diesem Rechner.</b> Zugangsdaten und Fahrzeugdaten werden
 ausschließlich lokal gespeichert (<code>~/.evcockpit/</code>). Das Cockpit spricht mit der Quelle,
 die du wählst: Panoptes im Auto, dein Home Assistant oder die BYD-Cloud. Hast du Panoptes auch für unterwegs gekoppelt, läuft
 diese Verbindung verschlüsselt über unseren Server; mitlesen kann er nicht.<br><br>
 <b>Alles andere ist ab Werk aus</b> und hat ein eigenes Häkchen, zum Beispiel Karte, 3D-Modell, Ladesäulen in der Nähe, Routenplaner, „Echten Verbrauch lernen“ und Update-Prüfung. Was dabei gesendet wird, steht jeweils daneben. Zwei davon im Einzelnen:<br>1. <b>Strompreis</b> — dein Rechner fragt aWATTar bzw. energy-charts.info nach den Börsenpreisen deines Landes. Übertragen wird dabei nur die Anfrage selbst (die Gegenstelle sieht deine IP, wie bei jedem Webseitenbesuch) — <b>keine Fahrzeugdaten</b>.<br>2. <b>Nutzungszählung</b> —
 Nur wenn du sie im Assistenten aktiv anhakst, sendet das Programm einmal am Tag genau das hier:
 <div style="background:rgba(0,0,0,.3);border-radius:9px;padding:11px;margin-top:9px;font-family:ui-monospace,monospace;font-size:12.5px">
 { "id": "<span>zufällige Installations-ID</span>", "version": "__VERSION__", "model": "<span>dein Automodell</span>" }
 </div>
 <small style="display:block;margin-top:8px">Kein Name, keine E-Mail, keine VIN, kein Standort, keine Fahrdaten.
 Die ID ist eine Zufallszahl ohne Personenbezug. Häkchen jederzeit im Assistenten abschaltbar.</small>
</div>

<div class=card>
 <h2 style="margin-top:0">Quelloffen</h2>
 Du sollst uns nicht glauben müssen — <b>schau nach</b>. Der gesamte Quelltext liegt offen;
 die Datei, die du gestartet hast, ist lesbarer Python-Code.
</div>
<div class=card id=lizenzen>
 <h2 style="margin-top:0">Lizenzen</h2>
 <p><b>3D-Automodelle:</b> <span>eigene Modelle von Panoptes, an Fotos von Wikimedia Commons vermessen. Die Fotos sind nicht enthalten. Marken gehören ihren Inhabern.</span></p>
 <p><b>Offizielles Fahrzeugbild</b> <span>(falls angezeigt): Bild von BYD, aus deinem Auto oder deinem BYD-Konto geladen, nicht im Paket.</span></p>
 <p><b>three.js</b> <span>(3D-Darstellung): MIT-Lizenz, © three.js authors.</span> <b>Draco</b> <span>(Entpacker für 3D-Modelle): Apache-Lizenz 2.0, © The Draco Authors.</span></p>
 <p><b>Leaflet</b>: BSD-2-Clause. <b>MapLibre GL JS</b>, <b>PMTiles</b>: BSD-3-Clause. <b>MapLibre GL Leaflet</b>: ISC. <b>fflate</b>: MIT.</p>
 <p><span>Schriften</span> <b>Sora</b>, <b>Manrope</b>: SIL Open Font License 1.1.</p>
 <p><b>Karten:</b> <span>© OpenStreetMap-Mitwirkende (ODbL)</span>. <span>Community-Karte: dazu Protomaps, Höhen von Mapterhorn.</span></p>
 <p><b>Ladesäulen:</b> <span>OpenStreetMap oder die Quelle, die direkt bei der Karte steht. Österreich:</span> <a href="https://www.e-control.at" target=_blank rel=noopener lang=de>Datenquelle: E-Control</a>.</p>
 <p><b>Strompreise:</b> <span>aWATTar oder energy-charts.info. Die Lizenz der Preisdaten steht beim Preis.</span></p>
 <p>Alle mitgelieferten Teile mit Lizenztext stehen in der Datei <code>DRITTANBIETER.txt</code> im Programmordner.</p>
</div>
</div></body></html>""".replace("@@FARBEN@@", gd.farb_variablen())


# ---------------------------------------------------------------- Panoptes-Einstellungen (HTML)
# Generisch aus GET /api/einstellungen/schema (Vertrag EINSTELLUNGEN_SCHEMA.md) - keine eigene Feldliste.
PANOPTES_SEITE = r"""<!doctype html><html lang=de><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>EV-Cockpit — Panoptes-Einstellungen</title>
<meta name=evc-neu content=1>
<style>x</style>
<style>
.f{padding:16px 0;border-top:1px solid var(--line)}.f:first-of-type{border-top:0}.t{font:700 17px 'Manrope',system-ui,sans-serif}.h{font-size:14px;margin-top:3px}
.f input[type=checkbox]{margin-top:10px}.f input:not([type=checkbox]){margin-top:8px;max-width:420px}.lock{font-size:13px}.ok{background:none;border:0;padding:0;color:var(--lime)}
.leiste{position:sticky;bottom:0;background:linear-gradient(0deg,#071A2B 70%,transparent);padding:14px 0 6px;display:flex;gap:12px;align-items:center;z-index:5}
.best{background:rgba(255,194,102,.08);border:1px solid rgba(255,194,102,.4);border-radius:14px;padding:12px 14px;margin-top:10px;font-size:14px}
</style></head><body><div class=w>
<a href="/">← Cockpit</a>
<h1>📡 Panoptes-Einstellungen</h1>
<div class=h>Direkt aus Panoptes in deinem Auto. Hier ändern sich nur gespeicherte Einstellungen — am Auto wird dadurch nichts ausgelöst.
Fernzugang, Login, Ports und adb siehst du hier nur; ändern lassen sie sich aus Sicherheitsgründen nur im Auto.</div>
<div id=inhalt><div class=card>⏳ Frage Panoptes …</div></div>
<div class=leiste><button id=speichern onclick="speichern()" disabled>Speichern</button><span id=msg class=h></span></div>
</div>
<script>
const SPR=(window.__LANG__==='en')?'en':'de';let STAND=null,AEND={},BEST=new Set();
const esc=t=>String(t==null?'':t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const wert=k=>((STAND.werte||{}).werte||{})[k]||{};
function sichtbar(f){const n=f.nurWenn;if('sichtbar' in f&&!(n&&n.key))return !!f.sichtbar;if(!n)return true;
 if(n.key)return (k=>k in AEND?AEND[k]:wert(k).wert)(n.key)===n.gleich;return false;}
// Pflichttext wortgleich wie im Web: Titel, Einleitung, je Option Name + Erklaerung, Schluss
function pflichttext(t){if(!t)return '';if(typeof t==='string')return '<div>'+esc(t)+'</div>';
 const buch=[...new Set(Object.keys(t).map(k=>k.split('.')[0]).filter(x=>/^[a-z]$/.test(x)))].sort();
 return (t.title?'<div class=t>'+esc(t.title)+'</div>':'')+(t.intro?'<div>'+esc(t.intro)+'</div>':'')+
  buch.map(b=>'<div style="margin-top:6px"><b>'+esc(t[b+'.label']||'')+'</b>'+(t[b+'.desc']?' — '+esc(t[b+'.desc']):'')+
   (t[b+'.note']?'<div style="font-size:.92em;margin-top:2px">'+esc(t[b+'.note'])+'</div>':'')+'</div>').join('')+
  (t.footer?'<div style="margin:6px 0">'+esc(t.footer)+'</div>':'');}
function feldHtml(f){const w=wert(f.key),v=(f.key in AEND)?AEND[f.key]:w.wert,lock=!!f.nurLesendExtern,
 id='f_'+f.key.replace(/[^a-zA-Z0-9]/g,'_'),dis=lock?' disabled':'';let e='';
 if(f.typ==='bool')e='<input type=checkbox id='+id+(v?' checked':'')+dis+' onchange="setze(\''+f.key+'\',this.checked)">';
 else if(f.typ==='int'||f.typ==='zahl')e='<input type=number id='+id+' value="'+esc(v??f.standard??'')+'"'+(f.min!=null?' min='+f.min:'')+(f.max!=null?' max='+f.max:'')+
  (f.schritt?' step='+f.schritt:(f.typ==='int'?' step=1':' step=any'))+dis+' onchange="setze(\''+f.key+'\',this.value===\'\'?null:Number(this.value))"> '+esc(f.einheit||'');
 else if(f.typ==='auswahl')e='<select id='+id+dis+' onchange="setze(\''+f.key+'\',this.value)">'+(v==null?'<option value="">— bitte wählen —</option>':'')+
  (f.optionen||[]).map(o=>'<option value="'+esc(o.wert)+'"'+(o.wert===v?' selected':'')+(o.gesperrt?' disabled':'')+'>'+esc(o.titel||o.wert)+(o.gesperrt&&o.gesperrtGrund?' ('+esc(o.gesperrtGrund)+')':'')+'</option>').join('')+'</select>';
 else if(f.typ==='zeit')e='<input type=time id='+id+' value="'+esc(v||'')+'"'+dis+' onchange="setze(\''+f.key+'\',this.value)">';
 else if(f.typ==='farbe')e='<input type=color id='+id+' value="'+esc(v||'#000000')+'"'+dis+' onchange="setze(\''+f.key+'\',this.value)">';
 else if(f.typ==='text')e='<input id='+id+' value="'+esc(v??'')+'"'+dis+' onchange="setze(\''+f.key+'\',this.value)">';
 else if(f.typ==='geheim')e='<input type=password id='+id+' placeholder="'+(w.gesetzt?'••••••• (gesetzt — leer lassen zum Behalten)':'nicht gesetzt')+'"'+dis+' onchange="if(this.value)setze(\''+f.key+'\',this.value)">';
 else e='<div class=h>'+(Array.isArray(v)?v.length+' Einträge':'')+' — bearbeiten im Auto oder im Panoptes-Web.</div>';
 const best=f.bestaetigung&&(f.key in AEND)?'<div class=best>'+pflichttext(f.bestaetigungText)+'<label><input type=checkbox onchange="this.checked?BEST.add(\''+f.key+'\'):BEST.delete(\''+f.key+'\')"> '+
  esc(__T('Ich habe den Hinweis gelesen und verstanden.'))+'</label></div>':'';
 const wirk=(w.gesetzt===false&&w.wirksam!=null&&w.wirksam!==v)?'<div class=lock>derzeit wirksam: '+esc(((f.optionen||[]).find(o=>o.wert===w.wirksam)||{}).titel||w.wirksam)+'</div>':'';
 return '<div class=f><div class=t>'+esc(f.titel||f.key)+(f.gefahr?' ⚠️':'')+'</div>'+(f.hilfe?'<div class=h>'+esc(f.hilfe)+'</div>':'')+e+wirk+
  (lock?'<div class=lock>🔒 nur im Auto änderbar</div>':'')+(f.neustartNoetig?'<div class=lock>↻ wirkt nach einem Neustart von Panoptes</div>':'')+best+
  '<div class=err id=e_'+id+'></div></div>';}
const OFFEN=new Set();   // aufgeklappte "Erweitert"-Bereiche bleiben beim Neuzeichnen offen
function zeichne(){const g=(STAND.schema||{}).gruppen||[],ord=(a,b)=>(a.reihenfolge||0)-(b.reihenfolge||0);
 document.getElementById('inhalt').innerHTML=g.slice().sort(ord).map(x=>{
  const ff=(x.felder||[]).filter(sichtbar).sort(ord);if(!ff.length)return '';
  const abs=[];ff.forEach(f=>{const a=f.abschnitt||{id:'',titel:'',reihenfolge:-1};let z=abs.find(y=>y.id===a.id);
   if(!z){z={id:a.id,titel:a.titel,reihenfolge:a.reihenfolge||0,f:[]};abs.push(z);}z.f.push(f);});
  return '<div class=card><h2>'+esc(x.titel||x.id)+'</h2>'+abs.sort(ord).map(a=>{const normal=a.f.filter(f=>!f.erweitert),erw=a.f.filter(f=>f.erweitert);
   return (a.titel?'<div class=t style="margin-top:10px;color:#5FD6E6">'+esc(a.titel)+'</div>':'')+normal.map(feldHtml).join('')+
    (erw.length?'<details id="d_'+esc(x.id+'_'+a.id)+'"'+(OFFEN.has('d_'+x.id+'_'+a.id)?' open':'')+' ontoggle="this.open?OFFEN.add(this.id):OFFEN.delete(this.id)"><summary class=h style="cursor:pointer">Erweitert ('+erw.length+')</summary>'+erw.map(feldHtml).join('')+'</details>':'');}).join('')+'</div>';
 }).join('')||'<div class=card>Keine Einstellungen.</div>';
 document.getElementById('speichern').disabled=!Object.keys(AEND).length;}
function setze(k,v){const f=((STAND.schema.gruppen||[]).flatMap(g=>g.felder||[])).find(x=>x.key===k);
 if(f&&f.gefahr&&!confirm('Diese Einstellung verändert sichtbares Verhalten am Auto. Wirklich ändern?')){zeichne();return;}
 AEND[k]=v;zeichne();}
async function laden(){try{const d=await (await fetch('/panoptes/einstellungen?sprache='+SPR,{cache:'no-store'})).json();
 if(!d.gekoppelt){document.getElementById('inhalt').innerHTML='<div class=card>Panoptes ist nicht gekoppelt. Koppeln: Einstellungen → Datenquelle → Panoptes im Auto.</div>';return;}
 if(d.fehler){document.getElementById('inhalt').innerHTML='<div class=card>⚠️ '+esc(d.fehler)+'</div>';return;}
 STAND=d;AEND={};BEST=new Set();zeichne();}catch(e){document.getElementById('inhalt').innerHTML='<div class=card>⚠️ '+esc(e)+'</div>';}}
async function speichern(){const m=document.getElementById('msg');m.textContent='⏳ Speichere …';
 try{const r=await (await fetch('/panoptes/einstellungen',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({sprache:SPR,etag:(STAND.werte||{}).etag,werte:AEND,bestaetigt:[...BEST]})})).json();
  if(r.grund==='veraltet'){m.textContent='⚠️ Inzwischen wurde im Auto etwas geändert — neu geladen, bitte nochmal.';await laden();return;}
  const fe=r.fehler||{};if(r.neu){STAND=Object.assign({},r.neu,{gekoppelt:true});}
  AEND=Object.fromEntries(Object.entries(AEND).filter(([k])=>k in fe));zeichne();
  Object.entries(fe).forEach(([k,g])=>{const el=document.getElementById('e_f_'+k.replace(/[^a-zA-Z0-9]/g,'_'));if(el)el.textContent='⚠️ '+g;});
  const n=Object.keys(r.gespeichert||{}).length;
  m.innerHTML=(n?'<span class=ok>✅ '+n+' gespeichert und im Auto nachgelesen.</span> ':'')+(Object.keys(fe).length?'⚠️ '+Object.keys(fe).length+' nicht übernommen.':'');
 }catch(e){m.textContent='⚠️ '+e;}}
laden();
</script></body></html>"""


# ---------------------------------------------------------------- Assistent (HTML)
WIZARD = r"""<!doctype html><html lang=de><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>EV-Cockpit — Einrichtung</title>
<meta name=evc-neu content=1>
<style>
:root{@@FARBEN@@}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(1100px 700px at 50% -8%,#133248,#071A2B 55%,#071A2B);
 color:var(--txt);font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;padding:26px 20px 60px}
.w{max-width:680px;margin:0 auto}
h1{font-weight:300;font-size:29px;margin:0 0 4px}.sub{color:var(--mut);margin-bottom:20px;font-size:15px}
/* Fortschritt */
.dots{display:flex;align-items:center;gap:0;margin:0 0 22px}
.dot2{flex:1;display:flex;flex-direction:column;align-items:center;gap:6px;position:relative}
.dot2 i{width:26px;height:26px;border-radius:50%;background:rgba(255,255,255,.07);border:1px solid var(--line);
 display:flex;align-items:center;justify-content:center;font-size:12px;font-style:normal;color:var(--mut);z-index:2}
.dot2 b{font-size:12px;color:var(--mut);font-weight:400;text-align:center;letter-spacing:.3px}
.dot2:not(:last-child):after{content:"";position:absolute;top:13px;left:50%;width:100%;height:1px;background:var(--line);z-index:1}
.dot2.on i{background:linear-gradient(135deg,#5FD6E6,#5FD6E6);color:#002A33;border-color:transparent;font-weight:700}
.dot2.on b{color:var(--txt)}
.dot2.done i{background:rgba(181,242,61,.25);border-color:rgba(181,242,61,.5);color:#B5F23D}
.card{background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.02));border:1px solid var(--line);
 border-radius:18px;padding:20px;margin-bottom:14px}
.warn{background:rgba(255,194,102,.10);border:1px solid rgba(255,194,102,.45);border-radius:16px;padding:16px 18px;margin-bottom:14px}
.warn b{color:#FFC266}
.ok{background:rgba(181,242,61,.08);border:1px solid rgba(181,242,61,.35);border-radius:16px;padding:14px 16px;margin-bottom:14px;font-size:14px}
label{display:block;color:var(--mut);font-size:12px;letter-spacing:1px;margin:12px 0 5px}
input,select{width:100%;padding:12px 13px;border-radius:11px;border:1px solid var(--line);
 background:rgba(255,255,255,.05);color:var(--txt);font-size:15px}
select{background-color:#0A2238;color:#EAF6F8}
select option{background-color:#0A2238;color:#EAF6F8}
input::placeholder{color:#A9C7CE}
input[type=file]{padding:9px;background:rgba(255,255,255,.05)}
input[type=file]::file-selector-button{background:rgba(95,214,230,.18);color:#EAF6F8;border:1px solid var(--line);
 border-radius:8px;padding:7px 12px;margin-right:10px;cursor:pointer}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media(max-width:560px){.row{grid-template-columns:1fr}.dot2 b{display:none}}
button{padding:13px 22px;border:0;border-radius:26px;background:linear-gradient(90deg,#5FD6E6,#5FD6E6);
 color:#002A33;font-weight:700;font-size:15px;cursor:pointer}
button:disabled{opacity:.45;cursor:not-allowed}
button.sec{background:rgba(255,255,255,.08);color:var(--txt);border:1px solid var(--line)}
.extraskip{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding:12px 14px;border:1px solid var(--line,#1F4256);border-radius:12px;margin-bottom:6px}.extraskip small{flex:1 1 260px}.nav{display:flex;justify-content:space-between;gap:10px;margin-top:18px}
.msg{margin-top:10px;font-size:14px;min-height:20px}
small{color:var(--mut)}
.chk{display:flex;align-items:flex-start;gap:11px;margin-top:12px;padding:13px;border:1px solid var(--line);
 border-radius:12px;background:rgba(255,255,255,.03)}
.chk input{width:20px;height:20px;margin-top:2px;flex:0 0 auto;cursor:pointer}
.chk{cursor:pointer}.chk:has(input:checked){border-color:rgba(95,214,230,.65);background:rgba(95,214,230,.06)}
.chk div{font-size:14px}.chk .h{font-weight:600;margin-bottom:2px}
.chk small{display:block;color:var(--mut);margin-top:3px;line-height:1.45}
.pan{display:none}.pan.on{display:block;animation:fade .25s ease}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
code{background:rgba(0,0,0,.3);padding:1px 5px;border-radius:5px;font-size:12.5px}
</style></head><body><div class=w>
<h1 id=wtitle data-t=einrichtung.titel></h1>
<div class=sub id=wsub data-t=einrichtung.unter></div>

<div class=dots id=dots>
 <div class=dot2 data-d=1><i>1</i><b data-t=einrichtung.schritt.1></b></div>
 <div class=dot2 data-d=2><i>2</i><b data-t=einrichtung.schritt.2></b></div>
 <div class=dot2 data-d=3><i>3</i><b data-t=einrichtung.schritt.3></b></div>
 <div class=dot2 data-d=4><i>4</i><b data-t=einrichtung.schritt.4></b></div>
 <div class=dot2 data-d=5><i>5</i><b data-t=einrichtung.schritt.5></b></div>
</div>

<!-- ============ 1: WICHTIG ============ -->
<div class="pan on" data-p=1>
 <div class=ok>
  🔒 <b data-t=einrichtung.daten_lokal></b> Zugangsdaten und Fahrzeugdaten werden nur lokal
  gespeichert. Das Cockpit spricht mit der Quelle, die du
  wählst. Alles Weitere ist ab Werk aus und hat ein eigenes Häkchen. Nachlesbar: die Datei <code>evcockpit.py</code> ist normaler, lesbarer Text.
 </div>
 <div class=warn style="border-color:#1F4256;background:rgba(95,214,230,.06)">
  <b data-t=einrichtung.kurz_vorab></b><br>
  <span>Das EV-Cockpit ist ein privates Freizeitprojekt, kostenlos und ohne Gewähr. Du nutzt es auf eigenes Risiko, nur privat. Es verwendet dein BYD-Konto, Home Assistant oder deine Wallbox so, wie du es einstellst. Für Fernbefehle (z. B. Klima, Zusperren) und Ladebefehle an die Wallbox bist du selbst verantwortlich. Werte wie Akku, Reichweite und Preise können abweichen. Das EV-Cockpit ist nicht mit BYD verbunden.</span>
  <details style="margin-top:8px"><summary style="cursor:pointer" data-t=einrichtung.alle_hinweise></summary>
   <ol style="margin:8px 0 0 18px;padding:0">
    <li><b>Freizeitprojekt.</b> <span>Panoptes, das EV-Cockpit und der Routenplaner sind ein privates Freizeitprojekt von Alfred Aigner. Sie werden kostenlos und ohne Gewähr angeboten.</span></li>
    <li><b>Ohne Gewähr.</b> <span>Es gibt keine Garantie, dass alles fehlerfrei, vollständig oder jederzeit verfügbar ist. Das gilt auch für Ladestände, Reichweiten, Preise, Belegung von Ladesäulen, Routen, Blitzer- und Gefahrenhinweise. Prüfe Wichtiges selbst; im Straßenverkehr gilt immer, was du siehst und was die Schilder sagen.</span></li>
    <li><b>Eigenes Risiko.</b> <span>Du nutzt alles auf eigenes Risiko. Soweit gesetzlich zulässig, übernimmt Alfred Aigner keine Haftung für Schäden, die aus der Nutzung entstehen, auch nicht für Schäden am Fahrzeug, an Daten oder durch Fernbefehle.</span></li>
    <li><b>Du bist verantwortlich.</b> <span>Du allein entscheidest, wie du die Funktionen einsetzt, und bist dafür verantwortlich, dass das erlaubt ist. Das betrifft vor allem Datenschutz, Kamera-Aufnahmen, Fernbefehle über das BYD-Konto und die Regeln im Straßenverkehr.</span></li>
    <li><b>Nur privat.</b> <span>Gedacht ist alles nur für die private Nutzung mit deinem eigenen Fahrzeug. Ein gewerblicher Einsatz (z. B. Flotten, Vermietung, Taxi, Firmenwagen-Überwachung) ist nicht vorgesehen.</span></li>
    <li><b>Wächter nur auf eigenem Grund.</b> <span>Kamera-Aufnahmen des Wächters sind für deinen eigenen Privatgrund gedacht (z. B. Garage, Einfahrt). Richte die Kameras so aus, dass weder öffentlicher Raum (Straße, Gehweg, öffentlicher Parkplatz) noch das Grundstück der Nachbarn erfasst wird. Aufnahmen nicht veröffentlichen.</span></li>
    <li><b>Nicht von BYD.</b> <span>Dieses Projekt ist nicht mit BYD verbunden und wird von BYD weder unterstützt noch geprüft. „BYD“, „DiLink“ und alle anderen genannten Namen und Marken gehören ihren jeweiligen Inhabern.</span></li>
    <li><b>Gesetzliche Rechte bleiben.</b> <span>Die Haftung für Vorsatz und grobe Fahrlässigkeit, für Personenschäden sowie zwingende Rechte von Verbraucherinnen und Verbrauchern werden durch diese Hinweise nicht eingeschränkt.</span></li>
   </ol></details>
 </div>
 <div class=chk>
  <input type=checkbox id=disc onchange="schritt1()">
  <div><div class=h data-t=einrichtung.einverstanden></div></div>
 </div>
 <div class=msg id=discmsg></div>
 <div class=nav><span></span><button id=n1 disabled onclick="go(2)" data-t=einrichtung.weiter></button></div>
</div>

<!-- ============ 2: DATENQUELLE ============ -->
<div class=pan data-p=2>
 <div class=card>
  <div class=h style="font-weight:700;margin-bottom:4px">Woher soll das Cockpit die Daten deines Autos holen?</div>
  <div class=chk><input type=radio name=quelle id=q_byd value=byd checked onchange="quelleUm()">
   <div><div class=h>🌐 Über ein BYD-Konto</div>
    <small>Für die meisten am einfachsten. Das Cockpit fragt die BYD-Cloud, mit einem eigenen zweiten Konto.</small></div></div>
  <div class=chk><input type=radio name=quelle id=q_ha value=ha onchange="quelleUm()">
   <div><div class=h>🏠 Aus Home Assistant</div>
    <small>Dein Auto ist schon in Home Assistant (BYD-Integration, Panoptes oder anderes). Das Cockpit liest nur.</small></div></div>
  <div class=chk><input type=radio name=quelle id=q_pan value=panoptes onchange="quelleUm()">
   <div><div class=h>📡 Von Panoptes im Auto</div>
    <small>Die Panoptes-App läuft auf deinem Infotainment. Am schnellsten, ganz ohne Cloud.</small></div></div>
 </div>

 <div class=card id=srcha style="display:none">
  <label>Adresse deines Home Assistant</label>
  <input id=hasrcurl placeholder="z.B. http://192.168.0.10:8123">
  <label>Zugriffs-Token <small style="text-transform:none;letter-spacing:0">(in Home Assistant: unten links auf deinen Namen → Sicherheit → ganz unten „Langlebiges Zugriffstoken“ → erstellen)</small></label>
  <input id=hasrctoken type=password placeholder="den langen Text hier einfügen">
  <div style="margin-top:12px"><button class=sec type=button onclick="haSuchen()">🔍 Mein Auto in Home Assistant suchen</button></div>
  <div class=msg id=hasrcmsg></div>
  <div id=hasrcpick style="display:none"></div>
 </div>

 <div class=card id=srcpan style="display:none">
  <input type=checkbox id=panoptes style="display:none">
  <div id=panoptesrow>
   <label>Adresse des Autos (Heimnetz oder Tailscale)</label>
   <input id=panoptesurl placeholder="z. B. 192.168.1.50 oder 100.x.x.x" onchange="panUrl()">
   <div style="margin:10px 0"><button type=button onclick="panoptesAnfrage()">🔗 Mit Panoptes verbinden</button></div>
   <div id=panoptesbest style="display:none;border:1px solid #1F4256;border-radius:14px;padding:12px 14px;margin:8px 0">
    <div class=h>Bestätige in Telegram oder hier:</div>
    <div style="margin:6px 0">„<span id=pangeraet></span>“ <span>will sich verbinden. Prüfzahl:</span>
     <b id=panpz style="font-size:26px;letter-spacing:.12em;margin-left:6px"></b></div>
    <a id=panweb class=sec target=_blank rel=noopener style="display:inline-block;padding:8px 14px;border-radius:10px;border:1px solid #1F4256;text-decoration:none;color:#5FD6E6;font-weight:600">Panoptes öffnen („Gekoppelte Geräte“)</a>
    <small style="display:block;margin-top:8px">Vergleiche die Prüfzahl und tippe auf „Erlauben“. Die Anfrage gilt 2 Minuten.</small>
   </div>
   <div class=msg id=panoptesmsg></div>
   <div id=handyaus style="display:none;margin:10px 0"><button class=sec type=button onclick="handyAus()">Steuern über Panoptes entfernen</button>
    <div class=msg id=handyausmsg></div></div>
   <details style="margin-top:10px"><summary style="cursor:pointer">Erweitert: mit Kopplungs-Code oder Link</summary>
    <label>Kopplungs-Code oder Link aus Panoptes („Neues Gerät koppeln“, 10 min gültig, einmal verwendbar)</label>
    <input id=panoptescode type=password placeholder="482913 oder den Kopplungslink aus Panoptes einfügen">
    <div style="margin:10px 0"><button class=sec type=button onclick="panoptesTest()">🔌 Verbindung prüfen</button></div>
   </details>
  </div>
 </div>

 <details id=srcbydwrap open><summary id=srcbydsum style="cursor:pointer;margin:6px 0 10px;font-weight:600">BYD-Konto</summary>
 <div class=card id=srcbyd>
  <div class=warn id=byd2box style="margin-top:0">
   <b>⚠️ Bitte lies das hier — es ist der wichtigste Punkt</b><br><br>
   Die BYD-Cloud erlaubt pro Konto nur <b>eine</b> aktive Verbindung. Wenn du hier <b>dasselbe Konto</b>
   einträgst wie in deiner BYD-App am Handy, <b>stören sich beide gegenseitig</b> — mal spinnt das
   Cockpit, mal die App (Fehler 6024).<br><br>
   <b>So machst du es richtig:</b>
   <ol style="margin:8px 0 0 18px;padding:0">
    <li>In der BYD-App ein <b>zweites Konto</b> anlegen (andere E-Mail-Adresse)</li>
    <li>Dieses zweite Konto im Auto als <b>„Zusatznutzer"</b> freigeben</li>
    <li>Hier gleich das <b>zweite</b> Konto eintragen — nicht dein Haupt-Konto</li>
   </ol>
   <br>Dann laufen App und Cockpit friedlich nebeneinander.
   <br><br>Fragt schon ein anderes Programm mit diesem Konto bei BYD nach (z. B. Home Assistant), braucht das
   Cockpit ebenfalls ein eigenes Konto. Hast du Panoptes im Auto, kannst du es stattdessen damit koppeln.
  </div>
  <div class=chk id=ackzeile style="margin-bottom:16px">
  <input type=checkbox id=ack onchange="n2pruefen()">
  <div><div class=h>Verstanden — ich verwende ein zweites BYD-Konto</div>
   <small>Oder: mir ist bewusst, dass es sonst mit meiner BYD-App kollidieren kann.</small></div>
 </div>
  <div class=ok style="margin:0 0 16px"><b>Hier gehört nur das separate Cockpit-Konto hinein.</b><br>
   Dein Hauptkonto bleibt ausschließlich in der BYD-App und wird hier bewusst nicht gespeichert.</div>
  <label>E-Mail des separaten Cockpit-Kontos</label>
  <input id=username placeholder="name@beispiel.at" autocomplete=off>
  <label>Passwort</label>
  <input id=password type=password placeholder="Passwort" autocomplete=off>
  <label>Steuer-PIN (6-stellig — dieselbe wie in der BYD-App)</label>
  <input id=pin placeholder="z.B. 123456" maxlength=6 autocomplete=off>
  <div class=row>
   <div><label>Land</label><select id=country>__COUNTRIES__</select></div>
   <div><label>Zeitzone</label><select id=tz>__TZ__</select></div>
  </div>
  <div style="margin-top:16px"><button class=sec id=detectbtn onclick="detect()">🔍 Verbindung einmal prüfen</button></div>
  <div class=msg id=dmsg></div>
  <div class=msg id=ackmsg></div>
 </div>
 <small>Der Knopf führt genau einen Anmeldeversuch aus. Bei falschem Passwort werden weitere Versuche
 automatisch gestoppt, damit BYD das Konto nicht sperrt.</small>
 </details>
 <div class=nav><button class=sec onclick="go(1)" data-t=einrichtung.zurueck></button>
  <button id=n2 disabled onclick="go(3)" data-t=einrichtung.weiter></button></div>
</div>

<!-- ============ 3: DEIN AUTO ============ -->
<div class=pan data-p=3>
 <div class=card>
  <div id=vinwrap><label>Dein Fahrzeug</label>
  <select id=vin><option value="">— erst Fahrzeuge abrufen —</option></select></div>
  <label>Modell</label>
  <select id=model onchange="setkwh()">__MODELS__</select>
  <div class=row>
   <div><div id=kwhfeld><label id=kwhlbl>Akku nutzbar in kWh — <b>bitte prüfen</b></label><input id=kwh value="43.2" oninput="KWH_HAND=true"></div>
    <small id=kwhauto style="display:none;margin-top:4px">🔋 Die Akkugröße meldet dein Auto über Panoptes – hier musst du nichts eintragen.
     <a href="#" onclick="KWH_HAND=true;akkuFeld();return false">Selbst eintragen</a></small>
    <small id=kwhhinweis style="display:none;margin-top:4px"></small></div>
   <div><label>Reifendruck-Sollwert (bar, optional)</label><input id=tyretarget inputmode=decimal placeholder="z.B. 2,5"></div>
  </div>
  <div id=capswrap>
  <div style="margin-top:18px"><button class=sec id=capsbtn onclick="capsLaden()">🔎 Fahrzeugfunktionen laden</button></div>
  <div class=msg id=capsmsg></div>
  <div id=capsbox style="display:none;margin-top:6px">
   <small style="display:block;margin-bottom:8px">Dein Auto hat uns gesagt, was es kann.
   <b>Hak an, was du im Cockpit haben willst</b> — den Rest siehst du gar nicht erst.</small>
   <div id=capslist></div>
   <small style="display:block;margin-top:8px">Ausgegraute Zeilen kann dein Auto nicht — die
   liegen nicht an uns.<br>
   <b>Aufsperren bieten wir bewusst nicht an</b>, auch wenn dein Auto es könnte: Ein Knopf im
   Browser, der dein Auto öffnet, wäre ein Einbruchswerkzeug für jeden, der an deinen Rechner
   kommt. Zusperren ist dagegen harmlos.</small>
  </div>
  </div>

  <small style="display:block;margin-top:6px">Der <b>Reifendruck-Sollwert</b> steht bei dir im
  <b>Türrahmen der Fahrertür</b> (in bar, z. B. 2,5). Trägst du ihn ein, warnt dich das
  Cockpit bei zu wenig Druck. Lässt du das Feld leer, zeigt es den Druck nur an — <b>ich rate den Wert
  bewusst nicht</b>, er hängt an deiner Reifengröße und Beladung.</small>
  <small style="display:block;margin-top:6px">Diese Zahl braucht nur die <b>ehrliche
  Reichweiten-Rechnung</b>. Steht in deinen Fahrzeugpapieren oder im Prospekt. Stimmt sie nicht
  genau, ist das halb so wild — die Reichweite wird dann nur etwas ungenauer.</small>
 </div>
 <div class=nav><button class=sec onclick="go(2)" data-t=einrichtung.zurueck></button><button onclick="go(4)" data-t=einrichtung.weiter></button></div>
</div>

<!-- ============ 4: AUSSEHEN ============ -->
<div class=pan data-p=4>
 <div class=card>
  <div class=chk>
   <input type=checkbox id=modell3d>
   <div><div class=h>🚗 Dein Auto in 3D</div>
    <small>Lädt einmal das 3D-Modell deines Autos vom Server der BYD-Community (byd.serveone.at). Der Server sieht dabei deine IP-Adresse und welches Modell du fährst. Ohne Haken: neutrale Silhouette oder dein Foto.</small></div>
  </div>
  <div class=chk>
   <input type=checkbox id=bild3d>
   <div><div class=h>3D statt Bild</div>
    <small>Gibt es das offizielle Bild deines Autos (aus Panoptes oder von BYD), zeigt die Startseite das Bild. Mit Haken zeigt sie stattdessen das 3D-Modell (braucht den Haken oben).</small></div>
  </div>
  <label>Foto deines Autos (optional)</label>
  <input type=file id=photofile accept="image/*" onchange="pickphoto(this)">
  <small style="display:block;margin-top:7px">Am schönsten ist ein Foto von <b>deinem eigenen</b>
  Auto — freigestellt vor hellem Hintergrund wirkt es am besten. Bleibt natürlich auch nur auf
  diesem Rechner. Kannst du auch später noch nachreichen.</small>
  <div id=pprev style="margin-top:10px"></div>

  <label style="margin-top:18px">Wie oft soll beim Auto nachgefragt werden?</label>
  <select id=poll>
   <option value="2">alle 2 Minuten — sehr frisch, viele Abfragen</option>
   <option value="5" selected>alle 5 Minuten — empfohlen</option>
   <option value="10">alle 10 Minuten — sparsam</option>
   <option value="15">alle 15 Minuten</option>
   <option value="30">alle 30 Minuten — sehr sparsam</option>
  </select>
  <div class=chk style="margin-top:16px">
   <input type=checkbox checked disabled>
   <div><div class=h>🔔 Bescheid geben, wenn das Laden fertig ist</div>
    <small>Im Cockpit gibt es oben rechts eine <b>Glocke</b> — einmal draufklicken, dann meldet
    dir dein Browser, wenn das Auto fertig geladen hat (und wenn es plötzlich offen ist).<br>
    <b>Nichts zu konfigurieren:</b> Die Meldung entsteht <b>in deinem Browser</b> — kein Telegram,
    kein Konto, es verlässt nichts deinen Rechner.<br>
    <b>Ehrliche Grenze:</b> Es meldet nur, solange die Cockpit-Seite offen ist (ein Hintergrund-Tab
    reicht). Browser zu = keine Meldung.</small></div>
  </div>

  <small style="display:block;margin-top:6px">Gilt, solange das Auto <b>aktiv</b> ist. Steht es länger,
  fragt das Cockpit nur alle 15 Minuten — das schont die 12V-Batterie. Während der Fahrt fragt es
  automatisch öfter.<br>
  <b>Für Klima an und aus spielt das keine Rolle</b> — das geht jederzeit, auch beim geparkten Auto.</small>
 </div>
 <div class=nav><button class=sec onclick="go(3)" data-t=einrichtung.zurueck></button><button onclick="go(5)" data-t=einrichtung.weiter></button></div>
</div>

<!-- ============ 5: EXTRAS ============ -->
<div class=pan data-p=5>
 <div class=card>
  <div class=extraskip><b>Alles hier ist freiwillig.</b> <small>Lass ruhig alles aus — das Cockpit funktioniert komplett
  ohne. Alles davon findest du später in den Einstellungen.</small>
   <button type=button onclick="save()">Jetzt überspringen — Cockpit starten</button></div>

  <div id=lnkbox style="display:none;margin:12px 0 4px"><button type=button class=sec onclick="verknuepfung()">Verknüpfung mit Logo auf den Desktop</button>
   <small id=lnkmsg style="margin-left:8px"></small></div>
  <div style="font-weight:700;font-size:12px;letter-spacing:.06em;color:var(--mut);margin:16px 0 2px">LADEN &amp; KOSTEN</div>
  <div class=chk>
   <input type=checkbox id=price>
   <div><div class=h>💶 Ich habe einen dynamischen Stromtarif — Börsenpreis anzeigen</div>
    <small>Nur sinnvoll, wenn dein Tarif dem Börsenpreis folgt (z. B. aWATTar). Zeigt den Börsenpreis und die günstigste Stunde. Netzgebühren und Steuern sind nicht
    enthalten. Quelle: aWATTar bzw. energy-charts.info; es werden keine Fahrzeugdaten gesendet.
    Aus = es wird nichts abgerufen. Auch in der Kachel „Laden &amp; Kosten“ jederzeit ein- und ausschaltbar.</small></div>
  </div>

  <div class=chk>
   <input type=checkbox id=chargers>
   <div><div class=h>🔌 Ladesäulen in der Nähe anzeigen</div>
    <small>Zeigt öffentliche Ladesäulen am Standort deines Autos mit Entfernung und Steckertyp. Dafür geht die Position deines Autos an OpenStreetMap (Overpass-Dienst) oder an deinen eigenen OpenGlance-Server, wenn du ihn unten einträgst. Mit der Community-Karte kommt die Live-Belegung dazu: dafür geht nur die Kartenmitte, auf etwa 5 km gerundet, an den Server der BYD-Community.</small></div>
  </div>
  <details style="margin:0 0 14px 46px">
   <summary style="cursor:pointer;color:var(--mut);font-size:13px">Eigener OpenGlance-Server</summary>
   <label>Serveradresse</label>
   <input id=chargerurl placeholder="https://dein-server.ts.net:8464">
   <label>Token <small style="text-transform:none;letter-spacing:0">(meist leer; Tailscale meldet dich automatisch an)</small></label>
   <input id=chargertoken type=password placeholder="optional">
  </details>

  <div class=chk>
   <input type=checkbox id=planer onchange="document.getElementById('planerrow').style.display=this.checked?'block':'none'">
   <div><div class=h>🗺️ Mit dem Routenplaner der BYD-Community verbinden</div>
    <small>Dein persönlicher Planer auf byd.serveone.at/ev kennt dann den Akkuwert deines Autos und plant
    die Ladestopps damit. Gesendet wird nur der letzte Akkuwert, kein Ort. Den persönlichen Link bekommen
    Mitglieder der BYD-Karte (byd.serveone.at) per E-Mail.</small></div>
  </div>
  <div id=planerrow style="display:none;margin:0 0 14px 46px">
   <div style="margin:4px 0 10px"><button type=button onclick="planerVerbinden()">🔗 Mit Routenplaner verbinden</button></div>
   <div id=planerbest style="display:none;border:1px solid #1F4256;border-radius:14px;padding:12px 14px;margin:8px 0">
    <div class=h>Im Browser bestätigen:</div>
    <div style="margin:6px 0"><span>Code</span> <b id=planercode style="font-size:22px;letter-spacing:.08em;margin-left:6px"></b></div>
    <a id=planerweb target=_blank rel=noopener style="display:inline-block;padding:8px 14px;border-radius:10px;border:1px solid #1F4256;text-decoration:none;color:#5FD6E6;font-weight:600">Routenplaner öffnen und erlauben</a>
    <small style="display:block;margin-top:8px">Melde dich dort als Mitglied an und tippe auf „Erlauben“. Der Code gilt 10 Minuten.</small>
   </div>
   <details style="margin:6px 0 10px"><summary style="cursor:pointer">Erweitert: mit persönlichem Planer-Link</summary>
    <label>Dein persönlicher Planer-Link</label>
    <input id=planerlink type=password placeholder="https://byd.serveone.at/ev/#z=…">
   </details>
   <div style="margin:10px 0"><button class=sec type=button onclick="planerFz()">🚗 Fahrzeuge aus dem Planer laden</button></div>
   <label>Fahrzeug im Planer</label>
   <select id=planerfz><option value="">– erst Fahrzeuge laden –</option></select>
   <div class=chk style="margin-top:10px">
    <input type=checkbox id=planerfahrten>
    <div><div class=h>Echten Verbrauch lernen</div>
     <small>Deine Fahrten bleiben auf diesem Rechner. Nach jeder Fahrt ohne Laden vergleicht das Cockpit
     deinen Verbrauch mit dem Planer-Modell und schickt nur eine einzige Zahl (deinen Korrekturfaktor).
     Keine Fahrten, keine Orte, keine Uhrzeit. Hast du Panoptes im Auto gekoppelt, macht das Panoptes.</small></div>
   </div>
   <div class=msg id=planermsg></div>
   <small style="display:block;margin-top:6px">💳 Deine Ladekarten wählst du danach im Cockpit unter
   „Routenplaner → Meine Ladekarten“. Gespeichert wird beim Planer nur, welche Karten du hast.</small>
  </div>

  <div class=h style="margin:10px 0 4px">🗺️ Karte</div>
  <small style="display:block;margin-bottom:6px">Wer die Kartenbilder liefert, sieht deine IP-Adresse und die Gegend, die du anschaust. Du entscheidest:</small>
  <div class=chk><input type=radio name=kartenquelle id=kq_keine value=keine checked>
   <div><div class=h>Keine Karte</div><small>Es werden keine Kartenbilder geladen.</small></div></div>
  <div class=chk><input type=radio name=kartenquelle id=kq_osm value=osm>
   <div><div class=h>OpenStreetMap</div><small>Kartenbilder von OpenStreetMap (fremder Dienst).</small></div></div>
  <div class=chk><input type=radio name=kartenquelle id=kq_community value=community>
   <div><div class=h>Community-Karte</div><small>Dieselbe Karte wie im Planer und in der Panoptes-App, vom Server der BYD-Community (byd.serveone.at). Nur damit gibt es die Live-Belegung der Ladesäulen.</small></div></div>

  <div class=chk>
   <input type=checkbox id=lan>
   <div><div class=h>📱 Auch auf Tablet/Handy im Heimnetz öffnen</div>
    <small>Erlaubt den Zugriff von Geräten in deinem eigenen WLAN. Nur in einem vertrauenswürdigen
    Heimnetz einschalten, weil das Cockpit Fahrzeugfunktionen steuern kann.</small></div>
  </div>

  <details id=extramehr style="margin:14px 0 6px"><summary style="cursor:pointer;font-weight:600">Für Fortgeschrittene: Home Assistant, Solarleistung, Wächter per adb</summary>
  <div class=chk>
   <input type=checkbox id=ha onchange="document.getElementById('harow').style.display=this.checked?'block':'none';if(this.checked&&!document.getElementById('hahost').value)mqttAuto()">
   <div><div class=h>📡 Fahrzeugdaten an Home Assistant senden (MQTT-Server)</div>
    <small>Dein Auto erscheint dann in Home Assistant. Dafür braucht es den MQTT-Server, an dem dein Home Assistant
    hängt (z. B. Mosquitto) – das ist etwas anderes als die Home-Assistant-Anmeldung unten.</small></div>
  </div>
  <div id=harow style="display:none;margin-top:8px">
   <div style="margin-bottom:10px"><button class=sec type=button onclick="mqttAuto()">⌕ MQTT-Server automatisch finden</button></div>
   <div class=row>
    <div><label>MQTT-Server (Adresse)</label><input id=hahost placeholder="z.B. 192.168.0.10"></div>
    <div><label>Port</label><input id=haport value="1883"></div>
   </div>
   <div class=row>
    <div><label>Benutzer (falls nötig)</label><input id=hauser placeholder="leer lassen wenn keiner"></div>
    <div><label>Passwort</label><input id=hapass type=password placeholder="leer lassen wenn keins"></div>
   </div>
   <div style="margin-top:10px"><button class=sec onclick="haTest()">🔌 Verbindung testen</button></div>
   <div class=msg id=hamsg></div>
  </div>

  <div class=chk>
   <input type=checkbox id=pv onchange="document.getElementById('pvrow').style.display=this.checked?'block':'none'">
   <div><div class=h>☀️ PV-Leistung aus Home Assistant holen</div>
    <small>Zeigt die aktuelle Solarleistung aus einem Home-Assistant-Sensor – unabhängig vom
    Hersteller deiner PV-Anlage. Der Sensor wird nur gelesen.</small></div>
  </div>
  <div id=pvrow style="display:none;margin-top:8px">
   <div style="margin:4px 0 6px"><button class=sec type=button onclick="haFinden()">🔎 Home Assistant im Netz suchen</button></div>
   <div class=msg id=hasuche></div>
   <div id=haliste></div>
   <label>Adresse deines Home Assistant</label>
   <input id=pvurl placeholder="z.B. http://192.168.0.10:8123 oder deine Nabu-Casa-Adresse">
   <div style="margin-top:10px"><button class=sec type=button onclick="haAnmelden()">🔐 Mit Home Assistant anmelden</button>
    <span id=haok style="margin-left:8px;font-size:13px"></span></div>
   <small style="display:block;margin-top:6px">Es öffnet sich die Anmeldeseite deines Home Assistant. Kein Token abtippen; das Cockpit bekommt nur Lesezugriff über deine Anmeldung und speichert sie verschlüsselt auf diesem Rechner.</small>
   <details style="margin-top:8px"><summary style="cursor:pointer">Erweitert: Zugriffs-Token von Hand</summary>
   <label>Zugriffs-Token <small style="text-transform:none;letter-spacing:0">(in HA: unten links auf deinen Namen → Sicherheit → ganz unten „Long-Lived Access Token" → Token erstellen)</small></label>
   <input id=pvtoken type=password placeholder="den langen Text hier einfügen"></details>
   <div style="margin-top:10px"><button class=sec onclick="pvLaden()">🔍 Meine Sensoren laden</button></div>
   <div class=msg id=pvmsg></div>
   <div id=pvpick style="display:none">
    <label>Welcher Sensor ist deine PV-Leistung?</label>
    <select id=pventity></select>
    <small style="display:block;margin-top:6px">Meist heißt er „PV Leistung", „Solar Power" o.ä.
    Nimm den, der die <b>aktuelle Erzeugung in Watt</b> zeigt.</small>
   </div>
  </div>


  <div id=sentrypan class=chk style="display:none"><span style="font-size:20px">🎥</span>
   <div><div class=h>Wächter-Aufnahmen</div><small>Wächter-Aufnahmen kommen direkt von Panoptes (ab Panoptes 0.1.9).</small></div></div>
  <details id=sentrywrap style="margin:6px 0 10px"><summary style="cursor:pointer">Erweitert: Wächter-Kamera ohne Panoptes (Overdrive-Altweg, für Fortgeschrittene)</summary>
  <div class=chk>
   <input type=checkbox id=sentry onchange="document.getElementById('adbrow').style.display=this.checked?'block':'none'">
   <div><div class=h>🎥 Wächter-Kamera per adb (optional)</div>
    <small>Das Cockpit prüft selbst, ob <b>adb</b> und ein verbundenes Auto gefunden werden.
    Panoptes- (früher SurfMate) oder Overdrive-App, USB-Stick und kabelloses ADB müssen im Auto bereits eingerichtet sein.</small>
    <div class=msg id=adbstatus>Prüfe Voraussetzungen …</div></div>
  </div>
  <div id=adbrow style="display:none;margin-top:8px">
   <label>adb-Adresse des Autos (z.B. 192.168.0.50:5555)</label>
   <input id=caradb placeholder="IP:Port">
  </div>
  </details>
  </details>

  <div class=chk>
   <input type=checkbox id=upd>
   <div><div class=h>🔔 Auf neue Versionen hinweisen</div>
    <small>Prüft einmal täglich die aktuelle Versionsnummer. Es werden dabei keine Fahrzeugdaten
    oder Kennungen gesendet.</small></div>
  </div>

  <div class=chk>
   <input type=checkbox id=count>
   <div><div class=h>📊 Anonym mitzählen, dass ich das Tool nutze</div>
    <small>Sendet einmal täglich eine zufällige Installations-ID, Version und Modell. Niemals Name,
    E-Mail, VIN, Standort oder Fahrdaten. Ohne Haken wird nichts gesendet.</small></div>
  </div>
 </div>

 <div class=nav><button class=sec onclick="go(4)" data-t=einrichtung.zurueck></button>
  <button onclick="save()" data-t=einrichtung.fertig></button></div>
 <div class=msg id=smsg></div>

 <div class=card id=logoutbox style="display:none;margin-top:18px">
  <div style="color:var(--mut);font-size:12px;letter-spacing:1px;margin-bottom:8px">ABMELDEN</div>
  <small>Löscht alle Zugangsdaten, Kopplungen, Fahrzeugdaten und Bilder, die das Cockpit <b>auf diesem Rechner</b> gespeichert hat.
  Dein BYD-Konto selbst bleibt unangetastet.</small>
  <div style="margin-top:12px"><button class=sec style="border-color:rgba(255,138,107,.5);color:#FF8A6B"
   onclick="logout()">🚪 Abmelden & Daten löschen</button></div>
  <div class=msg id=lmsg></div>
 </div>
</div>

<div style="text-align:center;margin-top:20px">
 <a href="/about" style="color:var(--mut);font-size:13px">Impressum · Haftungsausschluss · Datenschutz</a>
</div>
</div>
<script>
const KWH=__KWHMAP__, VOR=__VOR__;
let SCHRITT=1;
// 1.28: Titel je Schritt ueber Textschluessel (textschluessel.py: einrichtung.titel.N / einrichtung.unter.N)
const TITEL={};[1,2,3,4,5].forEach(n=>{TITEL[n]=[__K('einrichtung.titel.'+n),__K('einrichtung.unter.'+n)];});
function panUrl(){const i=document.getElementById('panoptesurl');let v=i.value.trim();
 if(v&&!/^https?:\/\//i.test(v))v='http://'+v;
 if(/^http:\/\/[^\/:]+\/?$/i.test(v))v=v.replace(/\/$/,'')+':8180';
 i.value=v;return v;}
function quelle(){const x=document.querySelector('input[name=quelle]:checked');return x?x.value:'byd';}
// Quellenwahl: passende Felder zeigen; BYD-Konto ist bei HA/Panoptes nur optional (fuer Fernbefehle)
function quelleUm(){const q=quelle();
 document.getElementById('srcha').style.display=q==='ha'?'block':'none';
 document.getElementById('srcpan').style.display=q==='panoptes'?'block':'none';
 document.getElementById('panoptes').checked=q==='panoptes';
 const w=document.getElementById('srcbydwrap');
 if(q==='byd'){w.open=true;document.getElementById('srcbydsum').textContent=__T('BYD-Konto');}
 else{document.getElementById('srcbydsum').textContent=__T('Optional: BYD-Konto für Fernbefehle (Klima, Zusperren)');
  if(!document.getElementById('username').value)w.open=false;}
 n2pruefen();}
let HA_OK=false, PAN_OK=false;
function n2pruefen(){const q=quelle(), v=!!document.getElementById('vin').value, ack=document.getElementById('ack').checked;
 document.getElementById('n2').disabled=!(q==='byd'?(v&&ack):(q==='ha'?HA_OK:PAN_OK));
 const am=document.getElementById('ackmsg');if(am)am.textContent=(q==='byd'&&v&&!ack)?__T('Bitte oben bestätigen, dass du ein zweites BYD-Konto verwendest.'):'';}
async function verknuepfung(){const m=document.getElementById('lnkmsg');m.textContent='…';
 try{const d=await (await fetch('/verknuepfung',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})).json();
  m.textContent=d.ok?'✓ '+__T('Auf dem Desktop: „EV-Cockpit“'):'⚠️ '+(d.error||'');}catch(e){m.textContent='⚠️ '+e.message;}}
function go(n){
 if(n===3&&quelle()==='byd'&&!document.getElementById('vin').value){
  document.getElementById('dmsg').textContent='⚠️ Bitte zuerst „Meine Fahrzeuge abrufen" drücken.';return;}
 if(n===3){akkuFeld();}
 if(n===3){const ohne=!document.getElementById('vin').value;
  document.getElementById('vinwrap').style.display=ohne?'none':'block';
  document.getElementById('capswrap').style.display=document.getElementById('username').value?'block':'none';}
 SCHRITT=n;
 document.querySelectorAll('.pan').forEach(p=>p.classList.toggle('on',+p.dataset.p===n));
 document.querySelectorAll('.dot2').forEach(d=>{const k=+d.dataset.d;
  d.classList.toggle('on',k===n); d.classList.toggle('done',k<n);
  d.querySelector('i').textContent = k<n ? '✓' : k;});
 document.getElementById('wtitle').textContent=TITEL[n][0];
 document.getElementById('wsub').textContent=TITEL[n][1];
 // sofort statt weich: eine weiche Bewegung bricht ab, wenn sich die Seitenhoehe beim Schrittwechsel aendert
 window.scrollTo(0,0);document.documentElement.scrollTop=0;document.body.scrollTop=0;
 const h=document.getElementById('wtitle');if(h){h.setAttribute('tabindex','-1');h.focus({preventScroll:true});}
}
let KWH_HAND=false;
// U-11: die ganze Auswahlkarte reagiert, nicht nur der kleine Punkt
document.addEventListener('click',e=>{const c=e.target.closest('.chk');if(!c)return;
 const x=e.target.closest('input,label,a,button,select,textarea,summary,details,code');if(x&&c.contains(x))return;
 const i=c.querySelector('input[type=radio],input[type=checkbox]');if(i&&!i.disabled)i.click();});
// U-14: Mit Panoptes kommt die Akkugroesse vom Auto - nicht noch einmal abfragen
function akkuFeld(){const pan=quelle()==='panoptes'&&String(VOR.battery_quelle||'')!=='manuell'&&!KWH_HAND;
 document.getElementById('kwhfeld').style.display=pan?'none':'';
 document.getElementById('kwhauto').style.display=pan?'block':'none';}
function barZuKpa(t){const v=parseFloat(String(t||'').replace(',','.'));if(!(v>0))return null;return v<10?Math.round(v*100):Math.round(v);}
function setkwh(){KWH_HAND=false;document.getElementById('kwh').value=KWH[document.getElementById('model').value]||60;}
function body(){return {username:username.value.trim(),password:password.value,control_pin:pin.value.trim(),
 country_code:country.value,time_zone:tz.value,language:'de'};}
// Bestehende Einstellungen zurueckschreiben, damit man z.B. nur ein Foto nachreichen kann.
function vorfuellen(){
 if(!VOR||!VOR.vin) return;
 // Schon eingerichtet -> der Nutzer will nur etwas aendern.
 // Nicht wieder bei Schritt 1 aufhalten und Weiter nicht sperren.
 document.getElementById('ack').checked=true;
 document.getElementById('n1').disabled=false;
 document.getElementById('n2').disabled=false;
 document.getElementById('logoutbox').style.display='block';
 if(VOR.username) username.value=VOR.username;
 if(VOR.country_code) country.value=VOR.country_code;
 if(VOR.time_zone) tz.value=VOR.time_zone;
 if(VOR.model){const m=document.getElementById('model');
  if([...m.options].some(o=>o.value===VOR.model)) m.value=VOR.model;}
 if(VOR.battery_kwh) document.getElementById('kwh').value=VOR.battery_kwh;
 if(String(VOR.battery_quelle||'').indexOf('Panoptes')===0){
  document.getElementById('kwhlbl').innerHTML=__T('Akku nutzbar in kWh')+' — <b>'+__T('geschätzt von Panoptes')+'</b> ('+__T('Nennkapazität × Akku-Gesundheit')+')';
  if(VOR.battery_schaetzung&&VOR.battery_nenn&&VOR.battery_schaetzung>VOR.battery_nenn){const h=document.getElementById('kwhhinweis');h.style.display='block';
   h.textContent=(window.__LANG__==='en'?'Panoptes estimates '+VOR.battery_schaetzung+' kWh, more than the nominal capacity of your model ('+VOR.battery_nenn+' kWh). The cockpit uses '+VOR.battery_nenn+' kWh.':
    'Panoptes schätzt '+String(VOR.battery_schaetzung).replace('.',',')+' kWh, mehr als die Nennkapazität deines Modells ('+String(VOR.battery_nenn).replace('.',',')+' kWh). Das Cockpit rechnet mit '+String(VOR.battery_nenn).replace('.',',')+' kWh.');}}
 else if(VOR.battery_quelle==='manuell'){
  document.getElementById('kwhlbl').innerHTML=__T('Akku nutzbar in kWh')+' — <b>'+__T('von dir eingetragen')+'</b>';}
 if(VOR.tyre_target) document.getElementById('tyretarget').value=String(Math.round(VOR.tyre_target)/100).replace('.',window.__LANG__==='en'?'.':',');
 if(VOR.features){document.getElementById('capsmsg').textContent=
   'ℹ️ Deine Auswahl ist gespeichert. Erneut abfragen, um sie zu ändern.';}
 if(VOR.poll_min) document.getElementById('poll').value=String(VOR.poll_min);
 document.getElementById('lan').checked=!!VOR.lan;
 if(VOR.ha||VOR.pv||VOR.sentry)document.getElementById('extramehr').open=true;
 document.getElementById('count').checked=!!VOR.count_optin;
 document.getElementById('upd').checked=!!VOR.update_check;
 document.getElementById('price').checked=!!VOR.show_price;
 if(VOR.verknuepfung_moeglich)document.getElementById('lnkbox').style.display='';
 document.getElementById('chargers').checked=!!VOR.show_chargers;
 document.getElementById('chargerurl').value=VOR.charger_url||'';
 const q0=VOR.datenquelle||(VOR.panoptes?'panoptes':'byd');
 document.getElementById(q0==='ha'?'q_ha':(q0==='panoptes'?'q_pan':'q_byd')).checked=true;
 document.getElementById('hasrcurl').value=VOR.ha_src_url||'';
 if(VOR.has_ha_src_token) document.getElementById('hasrctoken').placeholder='••••••• (gespeichert — leer lassen zum Behalten)';
 HA_OK=!!(VOR.ha_src_map&&VOR.ha_src_map.soc); PAN_OK=!!VOR.panoptes;
 if(q0==='ha'&&HA_OK) haSuchen();
 document.getElementById('panoptesurl').value=VOR.panoptes_url||'';
 if(VOR.has_panoptes_code) document.getElementById('panoptescode').placeholder='••••••• (gespeichert — leer lassen zum Behalten)';
 if(VOR.handy_loesbar) document.getElementById('handyaus').style.display='';
 if(VOR.has_panoptes_jwt&&VOR.panoptes) document.getElementById('panoptesmsg').textContent='✅ '+__T('Schon gekoppelt. Nur neu verbinden, wenn die Kopplung in Panoptes entfernt wurde.');
 if(VOR.planer_geraet) document.getElementById('planermsg').textContent='✅ '+__T('Mit dem Routenplaner verbunden');
 if(VOR.disclaimer_ok){document.getElementById('disc').checked=true;}
 document.getElementById('planer').checked=!!VOR.planer;
 document.getElementById('planerrow').style.display=VOR.planer?'block':'none';
 document.getElementById('planerfahrten').checked=!!VOR.planer_fahrten;
 {const q=['community','osm'].includes(VOR.kartenquelle)?VOR.kartenquelle:'keine';document.getElementById('kq_'+q).checked=true;}
 document.getElementById('modell3d').checked=VOR.modell3d===true;
 document.getElementById('bild3d').checked=VOR.bild_3d===true;
 if(VOR.has_planer_token) document.getElementById('planerlink').placeholder='••••••• (gespeichert — leer lassen zum Behalten)';
 if(VOR.planer_fahrzeug){const o=document.createElement('option');o.value=o.textContent=VOR.planer_fahrzeug;o.selected=true;
  document.getElementById('planerfz').appendChild(o);}
 if(VOR.has_charger_token) document.getElementById('chargertoken').placeholder='••••••• (gespeichert — leer lassen zum Behalten)';
 if(VOR.pv){document.getElementById('pv').checked=true;
  document.getElementById('pvrow').style.display='block';
  document.getElementById('pvurl').value=VOR.pv_url||VOR.ha_oauth_url||'';
 if(VOR.ha_angemeldet)document.getElementById('haok').textContent='✅ '+__T('angemeldet');
  if(VOR.pv_entity){const s2=document.getElementById('pventity');
   s2.innerHTML='<option value="'+VOR.pv_entity+'">'+VOR.pv_entity+' (gespeichert)</option>';
   document.getElementById('pvpick').style.display='block';}
  document.getElementById('pvtoken').placeholder='••••••• (gespeichert — leer lassen zum Behalten)';}
 if(VOR.ha){document.getElementById('ha').checked=true;
  document.getElementById('harow').style.display='block';
  document.getElementById('hahost').value=VOR.ha_host||'';
  document.getElementById('haport').value=VOR.ha_port||1883;
  document.getElementById('hauser').value=VOR.ha_user||'';}
 if(VOR.panoptes||VOR.datenquelle==='panoptes'){document.getElementById('sentrypan').style.display='flex';}
 if(VOR.sentry&&!(VOR.panoptes||VOR.datenquelle==='panoptes')){document.getElementById('sentrywrap').open=true;}
 if(VOR.sentry){document.getElementById('sentry').checked=true;
  document.getElementById('adbrow').style.display='block';
  document.getElementById('caradb').value=VOR.car_adb||'';}
 // VIN als bekannte Auswahl anbieten, ohne dass man neu abrufen muss
 const s=document.getElementById('vin');
 s.innerHTML='<option value="'+VOR.vin+'">'+VOR.vin+' (gespeichert)</option>';
 if(VOR.has_pw) password.placeholder='••••••• (gespeichert — leer lassen zum Behalten)';
 if(VOR.has_photo) document.getElementById('pprev').innerHTML=
   '<img src="/photo?t='+Date.now()+'" style="max-height:130px;border-radius:12px;border:1px solid rgba(169,199,206,.18)"><br><small>Aktuelles Foto — neues wählen zum Ersetzen</small>';
 document.getElementById('smsg').textContent='ℹ️ Deine Einstellungen sind vorausgefüllt. Ändere, was du willst, und speichere.';
}
async function logout(){
 if(!confirm(__T('Wirklich abmelden? Zugangsdaten, Kopplungen, Fahrzeugdaten und Bilder werden von diesem Rechner gelöscht.'))) return;
 const m=document.getElementById('lmsg'); m.textContent='⏳ '+__T('Lösche …');
 try{const r=await (await fetch('/logout',{method:'POST'})).json();
  if(r.error){m.textContent='⚠️ '+r.error;return;}
  // Browser-Reste dieses Cockpits (Sprache und Darstellung bleiben)
  try{Object.keys(localStorage).forEach(k=>{if(k.indexOf('evc_')===0&&k!=='evc_lang'&&k!=='evc_thema')localStorage.removeItem(k);});}catch(e){}
  const zeile=t=>{const d=document.createElement('div');d.textContent=t;m.appendChild(d);};
  m.textContent='';zeile(r.ok?'✅ '+__T('Abgemeldet. Die Daten auf diesem Rechner sind gelöscht.'):'⚠️ '+__T('Abgemeldet, aber nicht alles ließ sich löschen:'));
  (r.fehler||[]).forEach(x=>zeile('• '+x));
  if((r.bleibt||[]).length){zeile(__T('Das kann nur dort entfernt werden:'));r.bleibt.forEach(x=>zeile('• '+__T(x)));}
  if(r.ok&&!(r.bleibt||[]).length){setTimeout(()=>location.reload(),1400);return;}
  const b=document.createElement('button');b.className='sec';b.style.marginTop='10px';b.textContent=__T('Weiter');b.onclick=()=>location.reload();m.appendChild(b);
 }catch(e){m.textContent='⚠️ '+e}}
let CAPS = null;
async function capsLaden(){
 const m=document.getElementById('capsmsg');
 const vin=document.getElementById('vin').value;
 if(!vin){m.textContent='⚠️ Bitte zuerst in Schritt 2 die Fahrzeuge abrufen.';return;}
 m.textContent='⏳ Frage dein Auto …';
 try{
  const b=body(); b.vin=vin;
  const r=await (await fetch('/caps',{method:'POST',body:JSON.stringify(b)})).json();
  if(!r.ok){m.textContent='⚠️ '+r.error;if(r.auth_blocked)document.getElementById('capsbtn').disabled=true;return;}
  CAPS=r.features;
  const box=document.getElementById('capslist');
  box.innerHTML=r.features.map(f=>
    '<div class=chk style="'+(f.kann?'':'opacity:.4')+'">'+
    '<input type=checkbox class=capchk data-k="'+f.key+'"'+(f.an?' checked':'')+(f.kann?'':' disabled')+'>'+
    '<div><div class=h style="font-weight:400">'+f.text+'</div>'+
    (f.kann?'':'<small>Dein Auto kann das nicht.</small>')+'</div></div>').join('');
  document.getElementById('capsbox').style.display='block';
  const n=r.features.filter(f=>f.kann).length;
  m.textContent=__T('✅ Dein Auto kann ')+n+__T(' von ')+r.features.length+__T(' Dingen.');
 }catch(e){m.textContent='⚠️ '+e}}
async function haFinden(){const m=document.getElementById('hasuche'),l=document.getElementById('haliste');
 m.textContent='⏳ '+__T('Suche Home Assistant in deinem Netz …');l.innerHTML='';
 try{const d=await (await fetch('/ha/suchen',{method:'POST',body:'{}'})).json();
  if(!d.ok)throw Error(d.error||'');
  if(!d.gefunden.length){m.textContent='ℹ️ '+__T('Kein Home Assistant gefunden. Läuft er gerade, und ist dieser Rechner im selben Netz? Sonst die Adresse unten eintragen (auch Nabu Casa).');return;}
  m.textContent=d.gefunden.length===1?__T('Gefunden:'):__T('Gefunden – bitte wählen:');
  const jetzt=document.getElementById('pvurl').value.trim().replace(/\/$/,''),wahl=Math.max(0,d.gefunden.findIndex(g=>g.url===jetzt));
  l.innerHTML=d.gefunden.map((g,i)=>'<div class=hakarte data-i="'+i+'" style="cursor:pointer;border:1px solid #1F4256;border-radius:12px;padding:9px 12px;margin:6px 0">'+'<b>'+esc(g.name)+'</b><div style="font-size:12.5px;color:#A9C7CE;margin-top:2px">'+esc(g.url)+(g.version?' · Home Assistant '+esc(g.version):'')+'</div></div>').join('');
  const nimm=i=>{document.getElementById('pvurl').value=d.gefunden[i].url;l.querySelectorAll('.hakarte').forEach(k=>{const an=+k.dataset.i===i;k.style.borderColor=an?'#5FD6E6':'#1F4256';k.style.background=an?'rgba(95,214,230,.10)':'transparent';});};nimm(wahl);
  l.querySelectorAll('.hakarte').forEach(k=>k.onclick=()=>nimm(+k.dataset.i));
 }catch(e){m.textContent='⚠️ '+__T('Suche nicht möglich')+(e.message?' ('+e.message+')':'');}}
function haAnmelden(){const u=document.getElementById('pvurl').value.trim();
 if(!u){document.getElementById('pvmsg').textContent='⚠️ '+__T('Bitte zuerst Home Assistant suchen oder die Adresse eintragen.');return;}
 window.open('/ha/anmelden?url='+encodeURIComponent(u),'ha_login','width=520,height=760');
 document.getElementById('haok').textContent='⏳ '+__T('warte auf die Anmeldung …');
 let n=0;const t=setInterval(async()=>{n++;try{const s=await (await fetch('/ha/status',{cache:'no-store'})).json();
  if(s.angemeldet&&s.url){clearInterval(t);haAngemeldet();}}catch(e){} if(n>90){clearInterval(t);document.getElementById('haok').textContent='';}},2000);}
function haAngemeldet(){document.getElementById('haok').textContent='✅ '+__T('angemeldet');pvLaden();}
window.addEventListener('message',e=>{if(e.origin===location.origin&&e.data&&e.data.ha===true)haAngemeldet();});
async function pvLaden(){const m=document.getElementById('pvmsg');
 const u=document.getElementById('pvurl').value.trim(), t=document.getElementById('pvtoken').value.trim();
 if(!u){m.textContent='⚠️ '+__T('Bitte zuerst Home Assistant suchen oder die Adresse eintragen.');return;}
 m.textContent='⏳ Frage dein Home Assistant …';
 try{const r=await (await fetch('/pv_entities',{method:'POST',body:JSON.stringify({pv_url:u,pv_token:t})})).json();
  if(!r.ok){m.textContent='⚠️ '+r.error;return;}
  const s=document.getElementById('pventity'); s.innerHTML='';
  r.entities.forEach(e=>{const o=document.createElement('option');o.value=e.id;
   o.textContent=e.name+' — '+e.state+' '+e.unit+'  ('+e.id+')';s.appendChild(o);});
  // Vorschlag: nach Erzeugung suchen — aber Verbrauch/Netz/Wallbox/Ueberschuss AUSSCHLIESSEN.
  // (Sonst schlaegt er z.B. "Strom & PV Haushalt" vor, nur weil "PV" im Namen steht —
  //  das waere der Hausverbrauch, als Solar-Erzeugung gezeigt. Falsche Zahl > keine Zahl.)
  const erzeugung=/pv|solar|erzeug|produc/i;
  const nicht=/last|load|haushalt|verbrauch|consum|bezug|grid|netz|wallbox|charger|lade|ueberschuss|überschuss|surplus|batt|speicher|export|import/i;
  const tipp=r.entities.find(e=>erzeugung.test(e.name+' '+e.id) && !nicht.test(e.name+' '+e.id));
  if(tipp) s.value=tipp.id;
  document.getElementById('pvpick').style.display='block';
  m.textContent='✅ '+r.entities.length+__T(' Leistungs-Sensoren gefunden — wähl deinen PV-Sensor aus.');
 }catch(e){m.textContent='⚠️ '+e}}
async function mqttAuto(){const m=document.getElementById('hamsg');m.textContent='⌛ '+__T('Frage Home Assistant nach dem MQTT-Server …');
 try{const d=await (await fetch('/mqtt/vorschlag',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})).json();
  if(d.host){document.getElementById('hahost').value=d.host;document.getElementById('haport').value=d.port||1883;
   m.textContent='✓ '+__T('MQTT-Server gefunden:')+' '+d.host+':'+(d.port||1883)+' ('+__T('aus Home Assistant')+'). '+__T('Benutzer und Passwort nur, falls dein Server eins verlangt.');return;}
  m.textContent=d.grund==='ha_nicht_angemeldet'?__T('Erst unten bei „Home Assistant“ einmal „Mit Home Assistant anmelden“ – dann findet das Cockpit den MQTT-Server selbst. Oder die Adresse hier eintragen.')
   :__T('Home Assistant nennt keinen erreichbaren MQTT-Server. Bitte die Adresse eintragen.');
 }catch(e){m.textContent='⚠️ '+e.message;}}
async function localCapabilities(){const status=document.getElementById('adbstatus'),check=document.getElementById('sentry');
 try{const d=await (await fetch('/local/capabilities')).json();
  if(!d.adb_installed){check.checked=false;check.disabled=true;document.getElementById('adbrow').style.display='none';status.textContent='Nicht verfügbar: adb ist auf diesem PC nicht installiert.';return;}
  if(d.adb_devices&&d.adb_devices.length===1){if(!document.getElementById('caradb').value)document.getElementById('caradb').value=d.adb_devices[0];status.textContent='✓ adb und ein verbundenes Auto wurden gefunden.';}
  else{status.textContent='adb ist installiert. Das Auto wurde noch nicht eindeutig gefunden; die Adresse kann unten eingetragen werden.';}
 }catch(e){status.textContent='Die Voraussetzungen konnten nicht automatisch geprüft werden.';}}
async function haTest(){const m=document.getElementById('hamsg');
 const h=document.getElementById('hahost').value.trim();
 if(!h){m.textContent='⚠️ '+__T('Die Adresse des MQTT-Servers fehlt. „Automatisch finden“ drücken oder eintragen.');return;}
 m.textContent='⏳ Verbinde …';
 try{const r=await (await fetch('/ha_test',{method:'POST',body:JSON.stringify({
   ha_host:h, ha_port:parseInt(document.getElementById('haport').value,10)||1883,
   ha_user:document.getElementById('hauser').value.trim(),
   ha_pass:document.getElementById('hapass').value})})).json();
  m.textContent=r.ok?'✅ '+__T('MQTT-Server erreicht – dein Auto erscheint gleich in Home Assistant.'):'⚠️ '+r.error;
 }catch(e){m.textContent='⚠️ '+e}}
async function detect(){const m=document.getElementById('dmsg');m.textContent='⏳ Melde mich bei BYD an …';
 const button=document.getElementById('detectbtn');button.disabled=true;
 try{const r=await (await fetch('/detect',{method:'POST',body:JSON.stringify(body())})).json();
  if(!r.ok){m.textContent='⚠️ '+r.error;if(!r.auth_blocked)button.disabled=false;return;}
  const s=document.getElementById('vin');s.innerHTML='';
  r.vehicles.forEach(v=>{const o=document.createElement('option');o.value=v.vin;o.textContent=(v.name?v.name+' — ':'')+v.vin;s.appendChild(o);});
  m.textContent='✅ '+r.vehicles.length+__T(' Fahrzeug(e) gefunden — weiter unten mit Weiter');
  n2pruefen();button.disabled=false;
 }catch(e){m.textContent='⚠️ Fehler: '+e;button.disabled=false;}}
let PHOTO='';
function pickphoto(inp){const f=inp.files[0];if(!f)return;
 const r=new FileReader();
 r.onload=e=>{const img=new Image();
  img.onload=()=>{ // auf max 1100px runterrechnen -> aus 4MB-Handyfoto werden ~200KB
   const mx=1100,sc=Math.min(1,mx/Math.max(img.width,img.height));
   const c=document.createElement('canvas');c.width=Math.round(img.width*sc);c.height=Math.round(img.height*sc);
   c.getContext('2d').drawImage(img,0,0,c.width,c.height);
   PHOTO=c.toDataURL('image/jpeg',0.86);
   document.getElementById('pprev').innerHTML='<img src="'+PHOTO+'" style="max-height:130px;border-radius:12px;border:1px solid rgba(169,199,206,.18)">';
  };img.src=e.target.result;};
 r.readAsDataURL(f);}
const HA_FELDER=[['soc','Akku (Pflicht)'],['range_km','Reichweite'],['odometer','Kilometerstand'],
 ['charging','Lädt gerade'],['location','Standort']];
async function haSuchen(){const m=document.getElementById('hasrcmsg'), box=document.getElementById('hasrcpick');
 m.textContent=__T('⏳ Frage Home Assistant …');
 try{const r=await (await fetch('/haquelle/vorschlag',{method:'POST',body:JSON.stringify({
    url:document.getElementById('hasrcurl').value.trim(), token:document.getElementById('hasrctoken').value.trim()})})).json();
  if(!r.ok){m.textContent='⚠️ '+r.error;HA_OK=false;n2pruefen();return;}
  box.innerHTML=HA_FELDER.map(([f,t])=>{const x=r.felder[f]||{kandidaten:[]};
   return '<label>'+esc(__T(t))+'</label><select class=hasel data-f="'+f+'" onchange="haPruefen()"><option value="">'+
    esc(__T('— nicht verwenden —'))+'</option>'+x.kandidaten.map(k=>'<option value="'+esc(k.id)+'"'+(k.id===x.wahl?' selected':'')+'>'+
    esc(k.name)+' ('+esc(String(k.wert))+')</option>').join('')+'</select>';}).join('')+
   '<small style="display:block;margin-top:8px">'+esc(__T('Vorausgewählt ist, was nach deinem Auto aussieht. Bitte kurz prüfen — die Zahl in Klammern ist der aktuelle Wert.'))+'</small>';
  box.style.display='block';
  const n=HA_FELDER.filter(([f])=>(r.felder[f]||{}).wahl).length;
  m.textContent=n?('✅ '+n+__T(' Werte deines Autos gefunden.')):('⚠️ '+__T('Nichts gefunden, das sicher nach deinem Auto aussieht — bitte unten selbst auswählen.'));
  haPruefen();
 }catch(e){m.textContent='⚠️ '+e;HA_OK=false;n2pruefen();}}
function haPruefen(){const s=document.querySelector('.hasel[data-f=soc]');HA_OK=!!(s&&s.value);n2pruefen();}
function haMap(){const z={};document.querySelectorAll('.hasel').forEach(s=>{if(s.value)z[s.dataset.f]=s.value;});return z;}
function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function schritt1(){const ok=document.getElementById('disc').checked;
 document.getElementById('n1').disabled=!ok;
 document.getElementById('discmsg').textContent=document.getElementById('disc').checked?'':__T('Bitte bestätige die Hinweise, um fortzufahren.');}
let PAN_POLL=null, PLANER_POLL=null;
async function handyAus(){const m=document.getElementById('handyausmsg');
 if(!confirm(__T('Steuern über Panoptes entfernen? Zusperren, Klima und die Verbindung von unterwegs gehen dann in diesem Cockpit nicht mehr. Anzeigen im Heimnetz bleibt.')))return;
 try{const r=await (await fetch('/panoptes/handy/aus',{method:'POST',body:'{}'})).json();
  m.textContent=r.ok?'✅ '+__T('Hier entfernt. Bitte auch in Panoptes unter „Gekoppelte Geräte“ entfernen.'):'⚠️ '+__T(r.error);
  if(r.ok)document.querySelector('#handyaus button').style.display='none';
 }catch(e){m.textContent='⚠️ '+e.message;}}
async function panoptesAnfrage(){const m=document.getElementById('panoptesmsg'),b=document.getElementById('panoptesbest');
 clearTimeout(PAN_POLL); b.style.display='none'; m.textContent=__T('⏳ Frage das Auto …');
 try{const r=await (await fetch('/panoptes/anfrage',{method:'POST',body:JSON.stringify({
    url:panUrl()})})).json();
  if(!r.ok){m.textContent='⚠️ '+r.error;return;}
  m.textContent='⏳ '+__T('Warte auf „Erlauben“ …');
  document.getElementById('panpz').textContent=r.pruefzahl;
  document.getElementById('pangeraet').textContent=r.geraet;
  document.getElementById('panweb').href=r.webseite; b.style.display='block';
  PAN_POLL=setTimeout(panoptesWarte,2000);
 }catch(e){m.textContent='⚠️ '+e}}
async function panoptesWarte(){const m=document.getElementById('panoptesmsg'),b=document.getElementById('panoptesbest');
 try{const r=await (await fetch('/panoptes/anfrage/status',{method:'POST',body:'{}'})).json();
  if(r.ok&&r.status==='wartet'){PAN_POLL=setTimeout(panoptesWarte,2000);return;}
  b.style.display='none';
  if(r.ok&&r.status==='erlaubt'){m.textContent='✅ '+__T('Verbunden')+(r.soc!=null?' — '+__T('Akku ')+r.soc+' %':'');
   if(r.url)document.getElementById('panoptesurl').value=r.url;
   PAN_OK=true; n2pruefen(); return;}
  m.textContent='⚠️ '+(r.error||r.status);
 }catch(e){PAN_POLL=setTimeout(panoptesWarte,3000);}}
async function planerVerbinden(){const m=document.getElementById('planermsg'),b=document.getElementById('planerbest');
 clearTimeout(PLANER_POLL); b.style.display='none'; m.textContent=__T('⏳ Frage den Planer …');
 try{const r=await (await fetch('/planer/verbinden',{method:'POST',body:'{}'})).json();
  if(!r.ok){m.textContent='⚠️ '+r.error;return;}
  m.textContent='⏳ '+__T('Warte auf „Erlauben“ …');
  document.getElementById('planercode').textContent=r.code;
  document.getElementById('planerweb').href=r.link; b.style.display='block';
  PLANER_POLL=setTimeout(planerWarte,3000);
 }catch(e){m.textContent='⚠️ '+e}}
async function planerWarte(){const m=document.getElementById('planermsg'),b=document.getElementById('planerbest');
 try{const r=await (await fetch('/planer/verbinden/status',{method:'POST',body:'{}'})).json();
  if(r.ok&&r.status==='wartet'){PLANER_POLL=setTimeout(planerWarte,3000);return;}
  b.style.display='none';
  if(r.ok&&r.status==='erlaubt'){m.textContent='✅ '+__T('Mit dem Routenplaner verbunden');planerFz();return;}
  m.textContent='⚠️ '+(r.error||r.status);
 }catch(e){PLANER_POLL=setTimeout(planerWarte,4000);}}
async function panoptesTest(){const m=document.getElementById('panoptesmsg');
 m.textContent=__K('einrichtung.panoptes.frage');
 try{const r=await (await fetch('/panoptes/test',{method:'POST',body:JSON.stringify({
    url:(document.getElementById('panoptesurl').value.trim()?panUrl():''), code:document.getElementById('panoptescode').value.trim()})})).json();
  m.textContent=r.ok?('✅ '+(r.bruecke?__K('einrichtung.panoptes.verbunden_internet'):__K('einrichtung.panoptes.verbunden',{soc:r.soc}))):('⚠️ '+r.error);
  if(r.ok&&r.url)document.getElementById('panoptesurl').value=r.url;
  PAN_OK=!!r.ok; n2pruefen();
 }catch(e){m.textContent='⚠️ '+e}}
async function planerFz(){const m=document.getElementById('planermsg'), sel=document.getElementById('planerfz');
 m.textContent=__T('⏳ Frage den Planer …');
 try{const r=await (await fetch('/planer/fahrzeuge',{method:'POST',body:JSON.stringify({
    link:document.getElementById('planerlink').value.trim(), model:document.getElementById('model').value,
    battery_kwh:parseFloat(document.getElementById('kwh').value)||0})})).json();
  if(!r.ok){m.textContent='⚠️ '+r.error;return;}
  const alt=sel.value; sel.innerHTML='';
  r.fahrzeuge.forEach(f=>{const o=document.createElement('option');o.value=o.textContent=f.name;sel.appendChild(o);});
  sel.value=alt&&r.fahrzeuge.some(f=>f.name===alt)?alt:(r.vorschlag||(r.fahrzeuge[0]||{}).name||'');
  m.textContent='✅ '+r.fahrzeuge.length+__T(' Fahrzeuge gefunden — passendes ist vorausgewählt.');
 }catch(e){m.textContent='⚠️ '+e}}
async function save(){const m=document.getElementById('smsg');
 const b=body(); b.vin=document.getElementById('vin').value; b.battery_kwh=parseFloat(document.getElementById('kwh').value);
 b.battery_kwh_hand=KWH_HAND;
 b.model=document.getElementById('model').value; b.photo_data=PHOTO;
 b.tyre_target=barZuKpa(document.getElementById('tyretarget').value);
 b.features={}; document.querySelectorAll('.capchk').forEach(c=>{
  b.features[c.dataset.k]= c.checked && !c.disabled; });
 b.lan=document.getElementById('lan').checked;
 b.update_check=document.getElementById('upd').checked;
 b.count_optin=document.getElementById('count').checked;
 b.show_price=document.getElementById('price').checked;
 b.poll_min=parseInt(document.getElementById('poll').value,10);
 b.show_chargers=document.getElementById('chargers').checked;
 b.charger_url=document.getElementById('chargerurl').value.trim();
 b.charger_token=document.getElementById('chargertoken').value.trim();
 b.planer=document.getElementById('planer').checked;
 b.planer_link=document.getElementById('planerlink').value.trim();
 b.disclaimer_ok=document.getElementById('disc').checked;
 b.planer_fahrzeug=document.getElementById('planerfz').value;
 b.planer_fahrten=document.getElementById('planerfahrten').checked;
 b.kartenquelle=(document.querySelector('input[name=kartenquelle]:checked')||{}).value||'keine';
 b.karte=b.kartenquelle==='community'?'community':'osm';
 b.modell3d=document.getElementById('modell3d').checked;
 b.bild_3d=document.getElementById('bild3d').checked;
 b.panoptes=document.getElementById('panoptes').checked;
 b.panoptes_url=(document.getElementById('panoptesurl').value.trim()===(VOR.panoptes_url||''))?(VOR.panoptes_url||''):panUrl();
 b.panoptes_code=document.getElementById('panoptescode').value.trim();
 b.pv=document.getElementById('pv').checked;
 b.pv_url=document.getElementById('pvurl').value.trim();
 b.pv_token=document.getElementById('pvtoken').value.trim();
 b.pv_entity=document.getElementById('pventity').value;
 b.ha=document.getElementById('ha').checked;
 b.ha_host=document.getElementById('hahost').value.trim();
 b.ha_port=parseInt(document.getElementById('haport').value,10)||1883;
 b.ha_user=document.getElementById('hauser').value.trim();
 b.ha_pass=document.getElementById('hapass').value;
 b.datenquelle=quelle();
 b.ha_src_url=document.getElementById('hasrcurl').value.trim();
 b.ha_src_token=document.getElementById('hasrctoken').value.trim();
 b.ha_src_map=haMap();
 b.sentry=document.getElementById('sentry').checked;
 b.car_adb=document.getElementById('caradb').value.trim();
 if(!b.vin&&b.datenquelle==='byd'){m.textContent='⚠️ Bitte erst Fahrzeuge abrufen und eins auswählen';return;}
 m.textContent='⏳ Speichere …';
 try{const r=await (await fetch('/save',{method:'POST',body:JSON.stringify(b)})).json();
  if(r.ok){m.innerHTML=b.lan?'✅ Gespeichert — Cockpit startet …<br><small>Für den Tablet-Zugriff das Programm einmal neu starten.</small>'
                            :'✅ Gespeichert — Cockpit startet …';
   setTimeout(()=>location.href='/',b.lan?3200:1600);}
  else m.textContent='⚠️ '+r.error;}catch(e){m.textContent='⚠️ '+e}}
setkwh(); vorfuellen(); quelleUm(); localCapabilities();
</script></body></html>""".replace("@@FARBEN@@", gd.farb_variablen())


# ---------------------------------------------------------------- Cockpit (HTML)
COCKPIT = r"""<!doctype html><html lang=de><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>EV-Cockpit</title>
<script type=importmap>{"imports":{"three":"/static/three/three.module.min.js"}}</script>
<link rel=stylesheet href="/static/leaflet.css">
<style>
:root{@@FARBEN@@}
*{box-sizing:border-box}html,body{margin:0;height:100%}
body{background:radial-gradient(1100px 720px at 50% -8%,#133248 0%,#071A2B 55%,#071A2B 100%) fixed;
 color:var(--txt);font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;padding:22px}
.wrap{max-width:1040px;margin:0 auto}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}
.brand{color:var(--mut);letter-spacing:4px;font-weight:700;font-size:13px}
.on{color:var(--mut);font-size:12px;display:flex;align-items:center;gap:7px}
.dot{width:9px;height:9px;border-radius:50%;background:#B5F23D;box-shadow:0 0 10px #B5F23D}.dot.off{background:#6E8E97;box-shadow:none}
.hero{display:grid;grid-template-columns:280px 1fr;gap:12px;align-items:center;margin:6px 0 16px}
.ring{position:relative;width:250px;height:250px;margin:0 auto}
svg.ring{transform:rotate(-90deg)}
.ring .val{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.ring .pct{font-size:64px;font-weight:300;line-height:1}.ring .pct small{font-size:22px;color:var(--mut)}
.ring .lbl{color:var(--mut);font-size:12px;letter-spacing:2px;margin-top:4px}
.range{text-align:center;margin-top:8px}.range b{font-size:28px;font-weight:300}.range b small{font-size:16px;color:var(--mut)}
.range .lbl{color:var(--mut);font-size:12px;letter-spacing:2px}
.car{display:flex;align-items:center;justify-content:center;min-height:250px}
.lackwahl{display:flex;gap:8px;justify-content:center;margin:8px 0 2px}.lackwahl button{width:22px;height:22px;border-radius:50%;
 border:2px solid rgba(234,246,248,.55);cursor:pointer;padding:0}
.car img{max-width:100%;max-height:250px;filter:drop-shadow(0 24px 40px rgba(95,214,230,.35))}
.car svg{max-width:100%;max-height:210px;filter:drop-shadow(0 22px 38px rgba(95,214,230,.4))}
.car .hint{margin-top:12px;text-align:center}
.car .hint a,.car .hint button{color:var(--mut);font-size:12px;text-decoration:none;border:1px solid var(--line);background:transparent;cursor:pointer;
 border-radius:20px;padding:7px 14px;display:inline-block;transition:.15s}
.car .hint a:hover,.car .hint button:hover{color:var(--txt);border-color:rgba(169,199,206,.4);background:rgba(255,255,255,.04)}
.car .wrap{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%}
.car .ph{color:var(--mut);font-size:13px;text-align:center;opacity:.6}
.sect{color:var(--mut);letter-spacing:2px;font-size:12px;font-weight:700;margin:18px 4px 8px}
.grid{display:grid;gap:12px}
.tile{background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.02));border:1px solid var(--line);
 border-radius:18px;padding:15px 17px;backdrop-filter:blur(14px)}
.tile .k{color:var(--mut);font-size:12px;letter-spacing:2px}
.tile .v{font-size:25px;font-weight:300;margin-top:5px}.tile .v small{font-size:13px;color:var(--mut)}
.klima{display:flex;gap:12px;margin-top:8px;flex-wrap:wrap}
.pill{flex:1;min-width:110px;border:1px solid var(--line);border-radius:26px;padding:14px;text-align:center;font-weight:600;
 font-size:15px;cursor:pointer;background:linear-gradient(180deg,rgba(255,255,255,.06),rgba(255,255,255,.02));color:var(--mut);user-select:none;transition:.15s}
.pill:active{transform:scale(.97)}
.pill.heat.on{background:rgba(255,138,107,.16);border-color:rgba(255,138,107,.55);color:#FF8A6B;box-shadow:0 0 22px rgba(255,138,107,.25)}
.pill.batt.on{background:rgba(255,138,107,.16);border-color:rgba(255,138,107,.55);color:#FF8A6B;box-shadow:0 0 22px rgba(255,138,107,.25)}
.pill.cool.on{background:rgba(95,214,230,.16);border-color:rgba(95,214,230,.55);color:#5FD6E6;box-shadow:0 0 22px rgba(95,214,230,.28)}
.msg{color:var(--mut);font-size:12.5px;min-height:18px;margin:8px 2px;text-align:center}
.chips{display:flex;gap:10px;flex-wrap:wrap}
.chip{border:1px solid var(--line);border-radius:16px;padding:8px 14px;font-size:13px;background:rgba(255,255,255,.03)}
.chip .cm{color:var(--mut)}.okc{color:#B5F23D}.no{color:#A9C7CE}.warnc{color:#FFC266}
.bars{display:flex;align-items:flex-end;gap:3px;height:110px;margin-top:12px;padding:12px 10px 0;
 background:linear-gradient(180deg,rgba(255,255,255,.05),rgba(255,255,255,.02));border:1px solid var(--line);border-radius:16px}
.bar{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;position:relative}
.bar i{display:block;width:100%;border-radius:4px 4px 0 0;background:rgba(169,199,206,.35);transition:.2s}
.bar.now i{background:linear-gradient(180deg,#5FD6E6,#5FD6E6);box-shadow:0 0 12px rgba(95,214,230,.6)}
.bar.cheap i{background:linear-gradient(180deg,#B5F23D,#B5F23D);box-shadow:0 0 12px rgba(181,242,61,.5)}
.bar b{font-size:12px;color:var(--mut);margin-top:4px;font-weight:400}
.bar.now b,.bar.cheap b{color:var(--txt);font-weight:700}
.bar span.t{position:absolute;top:-13px;font-size:12px;color:var(--mut);white-space:nowrap}
.chg{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 13px;
 border-bottom:1px solid rgba(169,199,206,.10)}
.chg:last-child{border-bottom:0}
.chg .nm{font-size:14px}.chg .sub{color:var(--mut);font-size:12px;margin-top:2px}
.chg .km{color:var(--cyan);font-size:15px;white-space:nowrap;font-weight:300}
.chg a{color:inherit;text-decoration:none}
.map{border:1px solid var(--line);border-radius:18px;overflow:hidden;height:340px;position:relative;z-index:0}
#lmap{width:100%;height:100%;background:#071A2B}
.leaflet-tile{filter:grayscale(.55) brightness(.72) contrast(1.06)}
.leaflet-container{background:#071A2B;font:inherit}
.leaflet-popup-content-wrapper,.leaflet-popup-tip{background:#0A2238;color:#EAF6F8}
.leaflet-popup-content{margin:11px 14px;font-size:13px;line-height:1.5}
.leaflet-popup-content b{color:#5FD6E6}
.leaflet-control-attribution{background:rgba(10,34,56,.8)!important;color:#A9C7CE!important;font-size:12px!important}
.leaflet-control-attribution a{color:#A9C7CE!important}
.leaflet-bar a{background:#0A2238!important;color:#EAF6F8!important;border-color:rgba(169,199,206,.2)!important}
.mk-car{width:22px;height:22px;border-radius:50%;background:linear-gradient(180deg,#5FD6E6,#5FD6E6);
 border:2px solid #EAF6F8;box-shadow:0 0 0 6px rgba(95,214,230,.28),0 0 16px rgba(95,214,230,.7)}
.mk-chg{width:18px;height:18px;border-radius:50%;background:#B5F23D;border:2px solid #071A2B;
 box-shadow:0 0 10px rgba(181,242,61,.6);display:flex;align-items:center;justify-content:center;
 font-size:12px;color:#1D2A00;font-weight:700}

.err{background:rgba(255,138,107,.10);border:1px solid rgba(255,138,107,.4);border-radius:14px;padding:10px 14px;
 font-size:13px;color:#FF8A6B;margin-bottom:12px;display:none}
a.cfg{color:var(--mut);font-size:12px;text-decoration:none}
.glocke{cursor:pointer;font-size:14px;user-select:none;opacity:.55;transition:.15s}
.glocke:hover{opacity:1}.glocke.an{opacity:1}
@media(max-width:640px){.hero{grid-template-columns:1fr}.car{min-height:170px}.car img{max-height:180px}}
/* Industrial ops refresh: shared local design tokens, flat surfaces, fast controls. */
:root{color-scheme:dark;--fast:160ms;--ease:cubic-bezier(.22,1,.36,1)}
html{scroll-behavior:smooth}body{background:radial-gradient(900px 500px at 50% -220px,rgba(95,214,230,.22),transparent 70%),var(--bg);background-attachment:fixed;
 font:15px/1.5 Inter,"Segoe UI Variable",Segoe UI,sans-serif;padding:24px}
button,input{font:inherit}button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid rgba(95,214,230,.45);outline-offset:3px}
.wrap{max-width:1160px}.top{gap:18px;margin-bottom:14px;padding:4px 2px}.brand{color:var(--txt);letter-spacing:2.5px;font-size:15px}
.brand b{color:var(--cyan)}.brand-sub{color:var(--mut);font-size:12px;letter-spacing:.04em;margin-top:2px;padding-left:40px}
.top .brand{display:flex;align-items:center;gap:10px}.brand-logo{width:30px;height:30px;flex:none;display:block}
.on{gap:9px;flex-wrap:wrap;justify-content:flex-end}.dot{background:var(--ok);box-shadow:0 0 0 5px rgba(181,242,61,.12)}
.dot.off{background:#6E8E97}.fresh{font-variant-numeric:tabular-nums}
.taktbox{position:absolute;right:16px;z-index:900;max-width:330px;margin-top:-6px;padding:14px 16px;border-radius:16px;
 border:1px solid var(--border);background:var(--surface);box-shadow:0 12px 40px rgba(0,0,0,.35);font-size:13px;line-height:1.45}
.taktbox label{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:10px}
.taktbox select{padding:6px 8px;border-radius:10px;border:1px solid var(--border);background:var(--soft);color:var(--txt);font:inherit}
.taktbox p{margin:10px 0 0;color:var(--mut)}.wrap{position:relative}
.rrow{display:grid;grid-template-columns:70px 1fr;gap:10px;align-items:start;margin:0 0 10px}.rrow label{padding-top:10px;color:var(--mut);font-size:13px}
.rfeld{position:relative}.rfeld input,.rrow3 input,.rrow3 select{width:100%;box-sizing:border-box;padding:10px 12px;border-radius:12px;border:1px solid var(--border);background:var(--soft);color:var(--txt);font:inherit}
.rvor{position:absolute;left:0;right:0;top:100%;z-index:60;background:var(--surface);border:1px solid var(--border);border-radius:12px;margin-top:4px;display:none;overflow:hidden}
.rvor div{padding:9px 12px;cursor:pointer;font-size:13.5px}.rvor div:hover{background:var(--soft)}
.rrow3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:4px 0 12px}.rrow3 label{display:flex;flex-direction:column;gap:5px;color:var(--mut);font-size:12.5px}
.rin{display:flex;align-items:center;gap:6px;color:var(--txt)}.rmut{color:var(--blue);font-size:12px;white-space:nowrap}
.rgo{background:#B5F23D;color:#1D2A00;font-weight:700;border:0;cursor:pointer;padding:11px 18px;border-radius:12px;font:inherit;font-weight:700}
.rsec{margin-top:12px;background:var(--soft);color:var(--txt);border:1px solid var(--border);cursor:pointer;padding:10px 16px;border-radius:12px;font:inherit;font-weight:600}
.rhint{color:var(--mut);font-size:12px;line-height:1.45;margin-top:8px}
.aufnfilter{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0 4px}.aufnfilter select{padding:8px 10px;border-radius:12px;border:1px solid var(--border);background:var(--soft);color:var(--txt);font:inherit}
.aufngrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin-top:10px}
.aufn{border:1px solid var(--line);border-radius:12px;overflow:hidden;cursor:pointer;background:var(--soft);font-size:12px}
.aufn img,.aufn .leer{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;background:#071A2B}.aufn .leer{display:flex;align-items:center;justify-content:center;color:var(--mut)}
.aufn .t{padding:6px 8px;line-height:1.35}.aufn .t b{display:block;font-size:12.5px}.aufn.weg{opacity:.5;cursor:default}
.fbtab{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px;min-width:560px}
.fbtab th,.fbtab td{padding:7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
.fbtab th:first-child,.fbtab td:first-child{text-align:left}.fbtab th{color:var(--mut);font-weight:600;font-size:12px}
.fbtab tfoot td{font-weight:700;border-top:2px solid var(--line)}
.rmsg{font-size:13px;margin-top:8px}
.rsum{display:flex;flex-wrap:wrap;gap:8px 18px;margin-top:14px;font-size:14px}.rsum b{font-size:20px;color:var(--txt)}
.rstopp{border-top:1px solid var(--line);padding:10px 2px;font-size:13.5px}.rstopp .sub{color:var(--mut);font-size:12.5px;margin-top:3px}
@media(max-width:460px){.rrow3{grid-template-columns:1fr 1fr}.rrow{grid-template-columns:1fr}.rrow label{padding-top:0}}

.iconbtn{min-width:40px;height:40px;border:1px solid var(--border);border-radius:12px;background:var(--surface);color:var(--txt);cursor:pointer;
 transition:background var(--fast),border-color var(--fast),transform var(--fast)}
.iconbtn:hover{background:var(--soft);border-color:#0B5C66}.iconbtn:active{transform:scale(.96)}
.quicknav{position:sticky;top:10px;z-index:800;display:flex;gap:5px;overflow-x:auto;padding:6px;margin:0 0 18px;
 background:rgba(10,34,56,.96);border:1px solid var(--border);border-radius:16px;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.quicknav a{color:var(--mut);text-decoration:none;padding:9px 13px;border-radius:10px;font-size:12px;font-weight:700;white-space:nowrap;
 transition:color var(--fast),background var(--fast)}.quicknav a:hover{color:var(--txt);background:var(--soft)}
.hero{grid-template-columns:300px minmax(0,1fr);gap:28px;margin:4px 0 22px;padding:24px;background:var(--surface);border:1px solid var(--border);border-radius:20px}
.ring .pct{font-weight:700;letter-spacing:-.05em}.ring .pct small,.range b small{font-weight:500}.range b{font-weight:700}
.car img,.car svg{filter:drop-shadow(0 22px 34px rgba(0,0,0,.55))}
.vehicle-caption{display:flex;align-items:center;justify-content:center;gap:9px;flex-wrap:wrap;margin-top:8px;text-align:center}
.vehicle-caption strong{font-size:15px;letter-spacing:.01em}.vehicle-caption span{color:var(--mut);font-size:12px}
.overview-kpis{grid-template-columns:repeat(4,minmax(0,1fr))!important;margin-top:-8px}
.overview-kpis .tile:first-child{border-color:rgba(95,214,230,.55);box-shadow:inset 0 3px #5FD6E6}
.overview-kpis .tile:nth-child(2){box-shadow:inset 0 3px #5FD6E6}.overview-kpis .tile .k:before{margin-right:7px;opacity:.9}
.overview-kpis .tile:nth-child(1) .k:before{content:'↗'}.overview-kpis .tile:nth-child(2) .k:before{content:'◉'}
.overview-kpis .tile:nth-child(3) .k:before{content:'∿'}.overview-kpis .tile:nth-child(4) .k:before{content:'●'}
.sect{letter-spacing:1.8px;font-weight:800;margin:26px 4px 9px;scroll-margin-top:84px}
.tile{background:var(--surface);border-color:var(--border);border-radius:14px;padding:17px 18px;backdrop-filter:none;transition:border-color var(--fast),transform var(--fast)}
.tile:hover{border-color:#0B5C66}.tile .k{font-size:12px;letter-spacing:1.6px;font-weight:800}.tile .v{font-size:26px;font-weight:700;letter-spacing:-.025em}
.tile .v small{font-weight:500}.pill{min-width:120px;border-color:var(--border);border-radius:14px;padding:15px;font-size:14px;font-weight:700;background:var(--surface);
 transition:background var(--fast),border-color var(--fast),color var(--fast),transform var(--fast)}
.pill:hover{background:var(--soft);border-color:#0B5C66;color:var(--txt)}.pill.busy{opacity:.55;pointer-events:none}
.chip{border-color:var(--border);border-radius:999px;padding:8px 13px;font-size:12px;font-weight:650;background:var(--surface)}
.bars{height:118px;background:var(--surface);border-color:var(--border);border-radius:14px}.map{border-color:var(--border);border-radius:20px;height:380px}
/* 1.12: Status-Zeile, 4 Kacheln, Rest einklappbar */
.statuszeile{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 16px}
.spill{display:inline-flex;align-items:center;gap:7px;padding:9px 13px;border-radius:999px;background:var(--surface);border:1px solid var(--border);font-size:14px;white-space:nowrap}
.spill b{font-size:16px}.spill .m{color:var(--mut);font-size:12px}.spill.ok{border-color:rgba(181,242,61,.35)}.spill.warn{border-color:rgba(255,194,102,.55)}
.kgrid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:14px;align-items:start}
.ktile{background:var(--surface);border:1px solid var(--border);border-radius:20px;padding:16px;min-width:0}
.khead{display:flex;justify-content:space-between;align-items:baseline;gap:8px;color:var(--mut);letter-spacing:1.8px;font-size:12px;font-weight:800;margin:0 2px 10px;scroll-margin-top:20px}
.khead a{letter-spacing:0;font-weight:600;font-size:12.5px;color:var(--blue);text-decoration:none}
.ktile .hero{grid-template-columns:200px minmax(0,1fr);gap:14px;padding:0;margin:0 0 10px;background:none;border:0}
.ktile .ring{width:190px;height:190px}.ktile svg.ring{width:190px;height:190px}
.ktile .overview-kpis{grid-template-columns:repeat(2,minmax(0,1fr))!important;margin-top:4px}
.ktile .tile{padding:12px 14px}.ktile .tile .v{font-size:21px}.ktile .chips{margin-top:10px}
.ktile .sect{margin:12px 2px 8px}.ktile>div>.tile,.ktile #routetile{background:none;border:0;padding:4px 2px}
.ksub{color:var(--mut);letter-spacing:1.4px;font-size:12px;font-weight:800;text-transform:uppercase;margin:12px 2px 6px}
.lkz{display:flex;justify-content:space-between;gap:10px;border-top:1px solid var(--line);padding:9px 2px;font-size:14px}.lkz:first-child{border-top:0}
.cpprobe{border:1px solid rgba(255,194,102,.5);background:rgba(255,194,102,.07);border-radius:12px;padding:10px 14px;margin:6px 0 12px;font-size:13.5px}
.cpstatus{font-size:20px;font-weight:700;margin:8px 0 2px}.cpstatus small{display:block;font-size:13px;font-weight:400;color:var(--mut);margin-top:2px}
.cpfakten{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin:10px 0}
.cpfakten div{border:1px solid var(--line);border-radius:12px;padding:9px 12px;background:rgba(255,255,255,.03)}
.cpfakten b{display:block;font-size:19px;margin-top:2px}.cpfakten span{font-size:12px;letter-spacing:1px;color:var(--mut);font-weight:700}.cpfakten small{display:block;color:var(--mut);font-size:12px}
.cpknoepfe{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.cpknoepfe button{border:0;border-radius:11px;padding:10px 16px;font:inherit;font-weight:700;cursor:pointer;background:#B5F23D;color:#1D2A00}
.cpknoepfe button.zweit{background:rgba(255,255,255,.08);color:var(--txt);border:1px solid var(--line);font-weight:600}.cpknoepfe button:disabled{opacity:.5;cursor:default}
.label2{font-size:12px;letter-spacing:1.4px;color:var(--mut);font-weight:700;margin:16px 0 6px}
.cpset{display:grid;gap:9px;max-width:560px}.cpset label{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:14px}
.cpset label>span{flex:1 1 200px}.cpset input,.cpset select{background:rgba(255,255,255,.06);color:var(--txt);border:1px solid var(--line);border-radius:9px;padding:7px 10px;font:inherit;min-width:0}
.cpset input[type=number]{width:90px}.cpset small{flex:1 1 100%;color:var(--mut);font-size:12px}
.cpplan{max-width:560px;font-size:13.5px}.cpplan.aus{opacity:.55}.cpplan label{display:flex;gap:8px;align-items:center;margin:6px 0;flex-wrap:wrap}
.cpplan input{background:rgba(255,255,255,.06);color:var(--txt);border:1px solid var(--line);border-radius:9px;padding:7px 10px;font:inherit}
.cpsave{border:0;border-radius:11px;padding:10px 16px;font:inherit;font-weight:700;cursor:pointer;background:#B5F23D;color:#1D2A00}
.cpproto{margin-top:12px;font-size:12.5px;color:var(--mut)}.cpproto summary{cursor:pointer}.cpproto div div{margin:3px 0}
.rmsg-laut{color:#FFC266!important;font-weight:700;font-size:14px!important;border:1px solid rgba(255,194,102,.45);border-radius:10px;padding:8px 12px;margin-top:8px}
.lkz .m{color:var(--mut);font-size:12.5px;text-align:right}
.akk{display:grid;gap:10px;margin-top:16px}
.akkd{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:0 16px}
.akkd>summary{list-style:none;cursor:pointer;padding:15px 0;display:flex;justify-content:space-between;align-items:center;gap:12px;font-weight:700}
.akkd>summary span{color:var(--mut);font-weight:400;font-size:13px;text-align:right}.akkd>summary::after{content:"▾";color:var(--mut)}
.akkd[open]>summary::after{content:"▴"}.akkd[open]{padding-bottom:14px}
.akk>div>.sect{display:none}
.kspalte{display:grid;gap:14px;align-content:start;min-width:0}
.altband{margin:-6px 2px 12px;padding:10px 14px;border:1px solid rgba(255,194,102,.55);border-radius:12px;background:rgba(255,194,102,.08);font-size:14px;font-weight:600;color:#FFC266}
body.datenalt .hero,body.datenalt .kpis,body.datenalt #statuszeile{opacity:.5}
.wbhinweis{margin:-6px 2px 12px;padding:9px 14px;border:1px solid var(--line);border-radius:12px;font-size:13.5px;color:var(--mut)}
.wbhinweis b{color:var(--txt)}.wbhinweis a{color:var(--cyan);font-weight:600}
.pschalter{font-size:12px;margin:6px 2px 0;text-align:right}.pschalter a{color:var(--mut)}
#lk_kosten{padding:2px 2px 10px}
.lkk{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.lkk b{font-size:34px;font-weight:800;letter-spacing:-.02em;line-height:1.1}.lkk b small{font-size:15px;font-weight:600;color:var(--mut)}
.lkk .lkkl{color:var(--mut);font-size:13px}.lkk select{background:rgba(255,255,255,.06);color:var(--txt);border:1px solid var(--line);border-radius:9px;padding:6px 8px;font:inherit;font-size:13px}
.lkk2{color:var(--mut);font-size:12.5px;margin-top:3px;line-height:1.5}.lkunv{color:#FFC266}.lkk2 a{color:#FFC266;font-weight:700}
.fbtab tr.ladmon td{text-align:left;font-weight:700;padding-top:14px;white-space:normal}
#lk_nachfrage{color:#FFC266}#lk_nachfrage a{color:#FFC266;font-weight:700}
.nfe{border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:4px 0 8px;font-size:13.5px}
.nfz{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:8px}
.nfe select,.nfe input.nfp,.nfe input.nfn{background:rgba(255,255,255,.06);color:var(--txt);border:1px solid var(--line);border-radius:9px;padding:7px 9px;font:inherit}
.nfe select{flex:1 1 180px;min-width:0}.nfe input.nfp{width:90px}.nfe input.nfn{flex:1 1 160px;min-width:0}
.nfe button{border:0;border-radius:10px;padding:7px 13px;font-weight:700;cursor:pointer;background:#B5F23D;color:#1D2A00}
.nfe button.nfs{background:rgba(255,255,255,.08);color:var(--txt);border:1px solid var(--line);font-weight:500}
.nfe .nfmsg{color:var(--mut);font-size:12px}
.akk #aufndet,.akk #fbdet{padding:0 16px!important}.akk #aufndet>summary span,.akk #fbdet>summary span{color:var(--mut);font-weight:400;font-size:13px}
.ktile .rrow{margin:0 0 7px}.ktile .rrow label{padding-top:8px}.ktile .rfeld input,.ktile .rrow3 input,.ktile .rrow3 select{padding:8px 11px}.ktile .rrow3{margin:2px 0 8px}
.ktile .ring .pct{font-size:46px}.ktile .ring .pct small{font-size:16px}.ktile .ring .lbl{font-size:12px;text-align:center;line-height:1.35}
.akk #aufndet,.akk #fbdet{border-radius:16px;padding:0 16px;margin:0}.akk #aufndet>summary,.akk #fbdet>summary{list-style:none;padding:15px 0;display:flex;justify-content:space-between;gap:12px;font-weight:700}
.akk #aufndet>summary::after,.akk #fbdet>summary::after{content:"▾";color:var(--mut)}.akk #aufndet[open]>summary::after,.akk #fbdet[open]>summary::after{content:"▴"}
.akk #aufndet[open],.akk #fbdet[open]{padding-bottom:14px}
#rabfart,#rtagwahl{padding:10px 12px;border-radius:12px;border:1px solid var(--border);background:var(--soft);color:var(--txt);font:inherit}
@media(max-width:900px){.kgrid{grid-template-columns:1fr}}
@media(max-width:520px){.ktile .hero{grid-template-columns:1fr}.ktile .ring,.ktile svg.ring{width:170px;height:170px}.spill{padding:7px 10px;font-size:13px}.spill b{font-size:14px}
 .akkd>summary span{display:none}}

.err{background:rgba(255,138,107,.10);border-color:rgba(255,138,107,.45);border-radius:14px;color:#FF8A6B}
@media(max-width:760px){body{padding:14px}.hero{grid-template-columns:1fr;padding:18px}.grid[style]{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 .overview-kpis{margin-top:0}
 .top{align-items:flex-start}.brand-sub{display:none}}
@media(max-width:460px){.grid[style]{grid-template-columns:1fr!important}.on #onl{display:none}.fresh{font-size:12px}.hero{padding:14px}.quicknav{top:6px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*:before,*:after{transition:none!important}}
/* Panoptes-Look aus gemeinsam/farben.json (dunkel), 1.26: ersetzt die fruehere blaue Website-Palette */
html{background:#071A2B}body{background:#071A2B!important}
.ktile{border-radius:16px;background:linear-gradient(180deg,#0A2238,#133248)}
.schnell{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}
.sbtn{min-height:48px;padding:0 18px;border-radius:999px;border:1px solid #1F4256;background:transparent;color:var(--txt);font:inherit;font-weight:700;cursor:pointer}
.sbtn:hover{border-color:var(--blue)}.sbtn.busy{opacity:.5;pointer-events:none}
.schnellmsg{margin:-6px 2px 12px;font-size:13.5px;color:var(--mut)}
.wbzeile{margin:0 0 14px}.wbzeile .wbk{display:flex;flex-wrap:wrap;gap:6px 26px;align-items:center}
.wbzeile .wbk div{min-width:88px}.wbzeile small{display:block;color:var(--mut);font-size:12px}.wbzeile b{font-size:20px}
.wbzeile .gesp{color:var(--amber);font-size:14px;font-weight:600}
@media(max-width:520px){.schnell .sbtn{flex:1 1 30%;padding:0 6px}}
</style></head><body><div class=wrap>
 <div id=updbar style="display:none;background:linear-gradient(90deg,rgba(95,214,230,.16),rgba(95,214,230,.10));
  border:1px solid rgba(95,214,230,.45);border-radius:14px;padding:11px 15px;margin-bottom:14px;font-size:13.5px">
  🔔 <b>Version <span id=updver></span> ist da.</b> <span id=updwas style="color:var(--mut)"></span>
  <a id=updlink href="#" target="_blank" rel="noopener" style="color:var(--blue);margin-left:6px">Ansehen →</a>
 </div>
 <div class=top><div><div class=brand><img class=brand-logo src="/static/logo-glyph.png" alt="" width=30 height=30>EV <b>•</b> COCKPIT</div><div class=brand-sub>TEIL VON PANOPTES</div></div>
  <div class=on><span id=dot class=dot></span><span id=onl>—</span><span id=fresh class=fresh>noch nicht aktualisiert</span>
   <button class=iconbtn id=refreshbtn onclick="manualRefresh()" title="Jetzt aktualisieren" aria-label="Jetzt aktualisieren">↻</button>
   <button class=iconbtn id=taktbtn onclick="taktUm(event)" title="Wie oft beim Auto nachfragen?" aria-label="Wie oft beim Auto nachfragen?" style="display:none">⏱</button>
   &nbsp;<span id=glocke class=glocke onclick="glockeUm()" title="Benachrichtigen, wenn das Laden fertig ist">🔕</span>
   &nbsp;<a class=cfg href="/setup" aria-label="Einstellungen" title="Einstellungen">⚙︎</a></div></div>
 <div id=taktbox class=taktbox style="display:none" onclick="event.stopPropagation()">
  <b>Wie oft beim Auto nachfragen?</b>
  <label>Geparkt<select id=taktpark onchange="taktSpeichern()"></select></label>
  <label>Bei Fahrt bzw. Laden<select id=taktfahrt onchange="taktSpeichern()"></select></label>
  <p><span>Jede Abfrage weckt die App im Auto. Ist dieser Tab verborgen, wird pausiert.</span>
  <span>Nach jedem Antippen kurz alle 5 s (höchstens 60 s), dann wieder der gewählte Takt.</span></p>
  <p id=taktheute></p>
 </div>
 <div class=err id=err></div>
 <div id=statuszeile class=statuszeile aria-label="Status"></div>
 <div id=altband class=altband style="display:none" role="alert"></div>
 <div id=schnell class=schnell style="display:none">
  <button type=button class=sbtn id=sq_lock onclick="zusperren()" style="display:none">🔒 Zusperren</button>
  <button type=button class=sbtn id=sq_heat onclick="cmd('heat')" style="display:none">🌡️ Klima an</button>
  <button type=button class=sbtn id=sq_setup onclick="handyKoppeln()" style="display:none" title="Einmal koppeln, damit das Cockpit über Panoptes zusperren und vorheizen darf. Braucht Panoptes ab 0.1.19.1.">🔗 Steuern einrichten</button>
 </div>
 <div id=schnellmsg class=schnellmsg style="display:none" role="status"></div>
 <div id=wbhinweis class=wbhinweis style="display:none" role="status"></div>
 <div class=kgrid>
  <div class=kspalte>
  <section class="ktile kt-auto" id=overview><div class=khead><span>MEIN AUTO</span><a id=panoptes-link href="/panoptes" style="display:none;font-weight:600;color:var(--blue)">📡 Panoptes-Einstellungen</a></div>
 <div class=hero>
  <div>
   <div class=ring><svg class=ring width=250 height=250 viewBox="0 0 250 250">
    <circle cx=125 cy=125 r=112 fill=none stroke="#133248" stroke-width="14"/>
    <circle id=arc cx=125 cy=125 r=112 fill=none stroke="#5FD6E6" stroke-width=14 stroke-linecap=round stroke-dasharray=703 stroke-dashoffset="703"/>
    <defs><linearGradient id=g x1=0 y1=0 x2=1 y2=1><stop offset=0% stop-color="#5FD6E6"/><stop offset=100% stop-color="#5FD6E6"/></linearGradient></defs>
   </svg><div class=val><div class=pct><span id=ekwh>–</span><small> %</small></div><div class=lbl id=ekap>LADESTAND</div><span id=soc hidden></span></div></div>
   <div class=range hidden><b><span id=range>–</span><small> km</small></b><div class=lbl title="Nutzbare Akkukapazität × Akku (%) ÷ Verbrauch Ø – eine Rechnung, kein Messwert">REICHWEITE (GESCHÄTZT)</div>
    <div class=lbl style="margin-top:3px">BYD sagt: <span id=bydrange>–</span> km</div>
    <div id=rangehint class=lbl style="margin-top:3px;display:none;text-transform:none;letter-spacing:0">lernt aus deinen Fahrten</div></div>
  </div>
  <div class=car id=car><div class=ph>Kein Foto hinterlegt<br><small>⚙︎ → Foto-URL</small></div></div>
 </div>
 <input id=car-photo-input type=file accept="image/*" hidden onchange="uploadCarPhoto(this)">
 <div class="grid overview-kpis" aria-label="Fahrzeugübersicht" style="grid-template-columns:repeat(4,1fr)">
  <div class=tile><div class=k>KILOMETERSTAND</div><div class=v><span id=odo>–</span><small> km</small></div></div>
  <div class=tile><div class=k>AUSSEN</div><div class=v><span id=tout>–</span><small> °C</small></div></div>
  <div class=tile><div class=k>VERBRAUCH Ø</div><div class=v><span id=cons>–</span><small> kWh</small></div>
   <div id=conshint style="font-size:12px;margin-top:4px;line-height:1.35;color:var(--mut);display:none">lernt aus deinen Fahrten</div></div>
  <div class=tile id=tyrebox><div class=k>REIFEN</div><div class=v><span id=tyre>–</span><small> bar</small></div>
   <div id=tyremsg style="font-size:12px;margin-top:4px;line-height:1.35;display:none"></div></div>
 </div>
 <div class=chips>
  <span class=chip>Türen <span id=s_door class=cm>–</span></span>
  <span class=chip>Fenster <span id=s_win class=cm>–</span></span>
  <span class=chip>Gang <span id=s_gear class=cm>–</span></span>
 </div>
 <div id=fehlthint style="display:none;color:var(--mut);font-size:12px;margin:6px 2px 0"></div>
  </section>
  <section class="ktile kt-waechter" id=kt_waechter><div class=khead><span>LETZTES WÄCHTER-EREIGNIS</span><a href="#aufnahmen" onclick="return akkAuf('aufndet')">alle Aufnahmen ›</a></div>
 <div id=wletztbox style="display:none">
  <div class=tile id=wletzt style="padding:12px;display:flex;gap:14px;align-items:center;cursor:pointer" onclick="wletztOeffnen()">
   <div id=wletztbild style="flex:0 0 160px;aspect-ratio:16/9;border-radius:10px;overflow:hidden;background:#071A2B;display:flex;align-items:center;justify-content:center;color:var(--mut);font-size:12px"></div>
   <div><div id=wletzttxt style="font-weight:700">Noch kein Ereignis</div><div id=wletztsub class=rhint style="margin-top:4px"></div></div>
  </div>
 </div>
 <div id=sentrybox style="display:none">
  <div class=sect>WÄCHTER-KAMERA</div>
  <div class=tile style="padding:14px">
   <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px">
    <div class=k>LETZTE AUFNAHME</div>
    <div style="color:var(--blue);font-size:13px" id=s_time>–</div>
   </div>
   <div id=s_err style="display:none;color:#FFC266;font-size:12.5px;margin-top:8px"></div>
   <img id=s_img alt="Wächter-Aufnahme" style="display:none;width:100%;max-height:440px;object-fit:contain;
    background:#071A2B;border:1px solid var(--line);border-radius:14px;margin-top:10px">
  </div>
 </div>
  </section>
  </div><div class=kspalte>
  <section class="ktile kt-route" id=kt_route><div class=khead id=route><span>ROUTE</span><span><a href="#kt_laden" onclick="return akkAuf('kartenbox')">Ladekarten ›</a> &nbsp;<a href="https://byd.serveone.at/ev/" target=_blank rel=noopener>Planer ↗</a></span></div>
 <div id=routesect style="display:none">
  <div class=tile style="padding:14px 16px" id=routetile>
   <a class=rgo id=rplanen href="/routenplaner" style="display:block;text-align:center;text-decoration:none">🗺️ Route planen</a>
   <div class=rhint>Ziel eingeben, planen lassen, ins Auto schicken. Ist dein Auto gekoppelt, plant das Auto selbst – mit seiner Position, seinem Akku und deinen Lade-Vorlieben.</div>
  </div>
 </div>
 <div id=planerbox style="display:none">
  <div class=tile style="padding:14px 16px">
   <div id=routebox style="display:none;margin:0 0 12px"></div>
   <div id=planerstat style="display:none"></div>
  </div>
 </div>
  </section>
  <section class="ktile kt-laden" id=kt_laden><div class=khead><span>LADEN &amp; KOSTEN</span><a href="#d_energie" onclick="return akkAuf('d_energie')">Wallbox &amp; Solar ›</a></div>
 <div id=lk_kosten style="display:none"></div>
 <div id=lk_nachfrage class=lkz style="display:none"></div>
 <div id=nachfragebox style="display:none"></div>
 <div id=lk_karten class=lkz></div>
   <details id=kartenbox style="margin:2px 0 6px" ontoggle="if(this.open)kartenLaden()">
    <summary style="cursor:pointer;font-weight:600">💳 Meine Ladekarten <span id=kartensum style="color:var(--mut);font-weight:400"></span></summary>
    <div id=kartenliste style="margin-top:8px;font-size:13.5px"></div>
    <div id=kartenmsg style="font-size:12.5px;margin-top:6px;color:var(--mut)"></div>
   </details>

 <div id=lk_route class=lkz style="display:none"></div>
 <div id=ladebox style="display:none">
  <div class=ksub id=charging>Ladevorgang</div>
  <div class=grid style="grid-template-columns:repeat(3,1fr)">
   <div class=tile><div class=k>LEISTUNG</div><div class=v><span id=l_kw>–</span><small> kW</small></div>
    <div style="color:var(--mut);font-size:12px;margin-top:2px" id=l_art>–</div></div>
   <div class=tile><div class=k>FERTIG IN</div><div class=v style="font-size:22px"><span id=l_rest>–</span></div>
    <div style="color:var(--mut);font-size:12px;margin-top:2px">laut Auto</div></div>
   <div class=tile id=l_preisbox style="display:none"><div class=k>STROM GERADE</div>
    <div class=v><span id=l_preis>–</span><small> ct/kWh</small></div>
    <div style="color:var(--mut);font-size:12px;margin-top:2px">Börse, ohne Netz &amp; Steuern</div></div>
  </div>
 </div>
 <div id=pricebox style="display:none">
  <div class=ksub id=prices>Strompreis (Börse)</div>
  <div class=grid style="grid-template-columns:repeat(3,1fr)">
   <div class=tile><div class=k>JETZT</div><div class=v><span id=p_now>–</span><small> ct/kWh</small></div></div>
   <div class=tile><div class=k>GÜNSTIGSTE STUNDE</div><div class=v><span id=p_cheap>–</span><small> ct</small></div>
    <div style="color:var(--mut);font-size:12px;margin-top:2px">um <span id=p_cheapt>–</span> Uhr</div></div>
   <div class=tile><div class=k>TEUERSTE</div><div class=v><span id=p_max>–</span><small> ct</small></div></div>
  </div>
  <div class=bars id=bars></div>
  <div style="color:var(--mut);font-size:12px;margin:8px 2px 0;line-height:1.5">
   <span>Börsenpreis ohne Netz &amp; Steuern — dein Rechnungspreis nur bei einem Börsentarif.</span>
   <span>Zone:</span> <span id=p_zone>–</span> · <span>Quelle:</span> <span id=p_src>–</span><span id=p_lic></span>
  </div>
 </div>
 <div id=preisschalter class=pschalter style="display:none"></div>
 <div id=pvbox style="display:none">
  <div class=sect>DEINE PV-ANLAGE</div>
  <div class=grid style="grid-template-columns:1fr">
   <div class=tile><div class=k>ERZEUGT GERADE</div>
    <div class=v><span id=pvw>–</span><small> W</small></div>
    <div style="color:var(--mut);font-size:12px;margin-top:4px">
     <span>Quelle: dein Home Assistant</span> · <span id=pvsrc>–</span></div>
    <div id=pverr style="display:none;color:#FFC266;font-size:12px;margin-top:6px"></div>
   </div>
  </div>
 </div>
  </section>
  </div>
 </div>
 <section class="ktile wbzeile" id=kt_wb style="display:none"><div class=khead><span>🔌 WALLBOX</span><a href="#d_energie" onclick="return akkAuf('d_energie')">Steuern ›</a></div>
  <div class=wbk id=wbk></div></section>
 <div class=akk>
  <details class=akkd id=d_klima><summary>🌡️ Klima &amp; Komfort <span>Heizen · Kühlen · Akku vorheizen · Zusperren</span></summary>
 <div class=klima>
  <div class="pill heat" onclick="cmd('heat')">🔥&nbsp; Heizen</div>
  <div class="pill cool" onclick="cmd('cool')">❄&nbsp; Kühlen</div>
  <div class="pill" onclick="cmd('off')">◼&nbsp; Aus</div>
  <div class="pill batt" id=p_batt onclick="battUm()">🔋&nbsp; Akku vorheizen</div>
 </div>
 <div style="color:var(--mut);font-size:12px;margin-top:8px">🛡️ Aus Sicherheitsgründen nur bei ausgeschaltetem Auto.</div>
 <div class=klima id=extras style="margin-top:10px">
  <div class="pill" id=p_lock onclick="zusperren()">🔒&nbsp; Zusperren</div>
 </div>
 <div id=seatbox style="display:none;margin-top:10px">
  <div style="color:var(--mut);font-size:12px;letter-spacing:2px;margin:0 4px 6px">SITZE (FAHRER + BEIFAHRER)</div>
  <div class=klima>
   <div class="pill" onclick="cmd('seat_off')">💺&nbsp; Aus</div>
   <div class="pill" onclick="cmd('seat_lo')">💺&nbsp; Stufe 1</div>
   <div class="pill" onclick="cmd('seat_hi')">💺&nbsp; Stufe 2</div>
  </div>
 </div>
 <div id=ventbox style="display:none;margin-top:10px">
  <div class=klima>
   <div class="pill" onclick="cmd('vent_off')">💨&nbsp; Belüftung aus</div>
   <div class="pill" onclick="cmd('vent_lo')">💨&nbsp; Stufe 1</div>
   <div class="pill" onclick="cmd('vent_hi')">💨&nbsp; Stufe 2</div>
  </div>
 </div>
 <div class=msg id=msg></div>
 <div style="color:var(--mut);font-size:12px;text-align:center;margin-top:2px">
  Heizen zielt auf 26 °C, Kühlen auf 19 °C. <b>Akku vorheizen</b> hilft im Winter vor dem Schnellladen — ein warmer Akku lädt deutlich schneller. Das geht auch bei geparktem Auto.
 </div>
  </details>
  <details class=akkd id=d_karte ontoggle="if(this.open)karteAuf()"><summary>🗺️ Karte &amp; Ladesäulen in der Nähe <span id=d_karte_sub></span></summary>
 <div class=map><div id=lmap></div></div>
 <div style="color:var(--mut);font-size:12px;margin:8px 2px 0">
  🔵 dein Auto · 🟢 Ladesäulen (anklickbar) — Karte © OpenStreetMap-Mitwirkende
 </div>
 @@EC_KARTE@@
 <div id=chgbox style="display:none">
  <div class=sect>LADESÄULEN IN DER NÄHE</div>
  <div class=tile style="padding:6px 4px"><div id=chglist></div></div>
  <div style="color:var(--mut);font-size:12px;margin:8px 2px 0">
   Quelle: <b id=chgsrc>OpenStreetMap</b> · Angaben ohne Gewähr
  </div>
  @@EC_LISTE@@
 </div>
 <div id=lanhint style="display:none;margin:16px 2px 0;color:var(--mut);font-size:13px;text-align:center">
  📱 Auf Tablet/Handy im selben WLAN öffnen: QR-Code scannen oder den Link abtippen.<br>Der Link enthält deinen Zugangsschlüssel – nicht weitergeben.<br>
  <img id=lanqr alt="QR-Code: Cockpit auf Tablet/Handy öffnen" width=180 height=180 style="background:#fff;margin:8px auto;display:block"><b id=lanurl style="color:var(--blue);word-break:break-all"></b>
 </div>
  </details>
  <details class=akkd id=d_camping style="display:none" ontoggle="if(this.open)campingLaden(true);else campingStopp()"><summary>⛺ Camping <span id=cp_sub>im Auto schlafen · Wärme, Akku, Weckzeit</span></summary>
   <div id=cp_probe class=cpprobe style="display:none"></div>
   <div id=cp_status class=cpstatus></div>
   <div id=cp_fakten class=cpfakten></div>
   <div id=cp_knoepfe class=cpknoepfe></div>
   <div id=cp_msg class=rmsg></div>
   <div class=label2>EINSTELLUNGEN</div>
   <div id=cp_set class=cpset></div>
   <div class=label2>START UND ENDE PLANEN</div>
   <div id=cp_plan class=cpplan></div>
   <details class=cpproto><summary>Was Panoptes zuletzt geschaltet hat</summary><div id=cp_proto></div></details>
  </details>
  <details class=akkd id=d_energie><summary>⚡ Energie &amp; Ladepunkte <span>evcc · Solar</span></summary>
 <!--ENERGIE-PANEL-->
  </details>
 <div id=aufnbox style="display:none">
  <div class=sect id=aufnahmen>WÄCHTER-AUFNAHMEN</div>
  <details class=tile id=aufndet style="padding:14px 16px" ontoggle="if(this.open)aufnLaden(1)">
   <summary style="cursor:pointer;font-weight:600">🎥 Aufnahmen aus Panoptes ansehen <span id=aufnsum style="color:var(--mut);font-weight:400"></span></summary>
   <div class=rhint>Die Liste und die Vorschaubilder lädt das Cockpit nur, wenn du diesen Bereich öffnest, einen Clip nur, wenn du ihn antippst. Kein Live-Bild. Die Aufnahmen bleiben im Auto; das Cockpit speichert nichts.</div>
   <div class=aufnfilter>
    <select id=aufntag onchange="aufnLaden(1)"><option value="">Alle Tage</option></select>
    <select id=aufnart onchange="aufnLaden(1)"><option value="">Alle Arten</option><option value=sentry>Wächter</option>
     <option value=proximity>Annäherung</option><option value=normal>Fahrtaufnahme</option><option value=replay>Rückblick</option></select>
    <button type=button class=rsec style="margin:0" onclick="aufnLaden(1)" aria-label="Neu laden" title="Neu laden">↻</button>
   </div>
   <div id=aufnmsg class=rmsg></div>
   <div id=aufnplayer style="display:none;margin:10px 0">
    <video id=aufnvideo controls playsinline preload=none style="width:100%;max-height:460px;background:#000;border-radius:14px"></video>
    <div id=aufnclip class=rhint></div>
   </div>
   <div id=aufnliste class=aufngrid></div>
   <button type=button id=aufnmehr class=rsec style="display:none" onclick="aufnLaden(AUFN.seite+1)">Weitere laden</button>
  </details>
 </div>
 <div id=fbbox style="display:none">
  <div class=sect id=fahrtenbuch>FAHRTENBUCH</div>
  <details class=tile id=fbdet style="padding:14px 16px" ontoggle="if(this.open&&!FB.geladen)fbLaden(true)">
   <summary style="cursor:pointer;font-weight:600">🧾 Fahrten aus Panoptes <span id=fbsum style="color:var(--mut);font-weight:400"></span></summary>
   <div class=rhint>Die Fahrten kommen direkt von Panoptes im Auto, nur wenn du diesen Bereich öffnest. Nichts geht an einen fremden Server, das Cockpit speichert nichts. Orte zeigt das Cockpit nicht.</div>
   <div class=aufnfilter style="display:flex;gap:8px;flex-wrap:wrap;margin:12px 0 4px">
    <select id=fbmonat onchange="fbLaden(true)" style="padding:8px 10px;border-radius:12px;border:1px solid var(--border);background:var(--soft);color:var(--txt);font:inherit"></select>
    <a id=fbcsv class=rsec style="margin:0;text-decoration:none;display:inline-block" href="#" download>⬇️ CSV</a>
   </div>
   <div id=fbmsg class=rmsg></div>
   <div style="overflow-x:auto"><table id=fbtab class=fbtab></table></div>
   <button type=button id=fbmehr class=rsec style="display:none" onclick="fbLaden(false)">Weitere laden</button>
  </details>
 </div>
  <details class=akkd id=d_ladungen style="display:none" ontoggle="if(this.open&&!LAD.geladen)ladLaden(true)"><summary>🔌 Ladungen <span id=ladsum>Datum · kWh · Preis · Ort, aus dem Auto</span></summary>
   <div class=rhint>Die Ladungen kommen direkt von Panoptes im Auto, nur wenn du diesen Bereich öffnest. Das Cockpit speichert nichts und zeigt keine Koordinaten.</div>
   <div id=ladmsg class=rmsg></div>
   <div style="overflow-x:auto"><table id=ladtab class=fbtab></table></div>
   <button type=button id=ladmehr class=rsec style="display:none" onclick="ladLaden(false)">Weitere laden</button>
  </details>
 </div>
 <div style="text-align:center;margin:18px 0 4px">
  <a href="/about" style="color:var(--mut);font-size:12px;text-decoration:none">Impressum · Haftungsausschluss · Datenschutz</a>
 </div>
</div>
<script src="/static/leaflet.js"></script>
<script src="/static/panoptes-karte-1.1.1.js" integrity="sha384-i7tp5p6jes/kbADjH9gwYmNPknft/RmizAR/xMc7JmRcO9jbn0ESYGQRAB9FshfQ"></script>
<script>
const SIL={
klein:'<svg viewBox="0 0 320 130" xmlns="http://www.w3.org/2000/svg"><g transform="translate(16,14)"><path d="M 8,96 L 10,70 C 12,57 22,49 40,46 L 66,43 L 96,15 C 102,8 112,5 126,5 L 200,5 C 214,5 224,9 230,17 L 250,45 L 272,51 C 284,55 288,65 288,76 L 288,96 Z" fill="#5FD6E6"/><circle cx="60" cy="96" r="19" fill="#071A2B"/><circle cx="60" cy="96" r="12" fill="#5FD6E6"/><circle cx="240" cy="96" r="19" fill="#071A2B"/><circle cx="240" cy="96" r="12" fill="#5FD6E6"/></g></svg>',
suv:'<svg viewBox="0 0 320 135" xmlns="http://www.w3.org/2000/svg"><g transform="translate(14,12)"><path d="M 6,100 L 8,62 C 10,48 20,40 38,37 L 60,34 L 88,10 C 94,4 104,1 118,1 L 214,1 C 228,1 238,5 242,13 L 252,36 L 278,42 C 290,46 294,56 294,68 L 294,100 Z" fill="#5FD6E6"/><circle cx="58" cy="100" r="22" fill="#071A2B"/><circle cx="58" cy="100" r="14" fill="#5FD6E6"/><circle cx="244" cy="100" r="22" fill="#071A2B"/><circle cx="244" cy="100" r="14" fill="#5FD6E6"/></g></svg>',
limo:'<svg viewBox="0 0 330 130" xmlns="http://www.w3.org/2000/svg"><g transform="translate(14,14)"><path d="M 6,96 L 8,72 C 10,60 20,52 38,49 L 74,45 L 108,17 C 114,10 124,7 138,7 L 196,7 C 210,7 220,11 226,18 L 258,46 L 282,50 C 294,54 298,64 298,74 L 298,96 Z" fill="#5FD6E6"/><circle cx="62" cy="96" r="19" fill="#071A2B"/><circle cx="62" cy="96" r="12" fill="#5FD6E6"/><circle cx="248" cy="96" r="19" fill="#071A2B"/><circle cx="248" cy="96" r="12" fill="#5FD6E6"/></g></svg>',
gross:'<svg viewBox="0 0 335 145" xmlns="http://www.w3.org/2000/svg"><g transform="translate(14,12)"><path d="M 4,112 L 6,66 C 8,52 18,44 36,41 L 56,38 L 82,14 C 88,8 98,5 112,5 L 228,5 C 242,5 252,9 256,17 L 264,40 L 288,46 C 300,50 304,60 304,72 L 304,112 Z" fill="#5FD6E6"/><circle cx="58" cy="112" r="23" fill="#071A2B"/><circle cx="58" cy="112" r="15" fill="#5FD6E6"/><circle cx="252" cy="112" r="23" fill="#071A2B"/><circle cx="252" cy="112" r="15" fill="#5FD6E6"/></g></svg>',
kombi:'<svg viewBox="0 0 330 135" xmlns="http://www.w3.org/2000/svg"><g transform="translate(14,13)"><path d="M6 100 8 67c2-12 12-20 30-23l42-5 24-25c6-7 16-10 30-10h102c13 0 22 5 27 15l10 23 20 5c12 4 16 14 16 25v28Z" fill="#5FD6E6"/><circle cx="61" cy="100" r="20" fill="#071A2B"/><circle cx="61" cy="100" r="12" fill="#5FD6E6"/><circle cx="250" cy="100" r="20" fill="#071A2B"/><circle cx="250" cy="100" r="12" fill="#5FD6E6"/></g></svg>',
van:'<svg viewBox="0 0 330 145" xmlns="http://www.w3.org/2000/svg"><g transform="translate(14,11)"><path d="M5 111 7 43c1-16 12-28 28-31h165c17 0 29 7 37 22l20 39 32 8c11 4 15 13 15 30Z" fill="#5FD6E6"/><circle cx="62" cy="111" r="22" fill="#071A2B"/><circle cx="62" cy="111" r="13" fill="#5FD6E6"/><circle cx="251" cy="111" r="22" fill="#071A2B"/><circle cx="251" cy="111" r="13" fill="#5FD6E6"/></g></svg>'};
const C=703;
function esc(v){return String(v==null?'':v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function nv(x){return (x==null||x==='')?'–':x}
function chooseCarPhoto(){document.getElementById('car-photo-input').click();}
function uploadCarPhoto(input){
 const file=input.files&&input.files[0];if(!file)return;
 const msg=document.getElementById('msg');msg.dataset.hold=1;msg.textContent=__T('Foto wird vorbereitet …');
 const image=new Image(), reader=new FileReader();
 reader.onload=()=>{image.onload=async()=>{
  const max=1600,scale=Math.min(1,max/Math.max(image.naturalWidth,image.naturalHeight));
  const canvas=document.createElement('canvas');canvas.width=Math.max(1,Math.round(image.naturalWidth*scale));canvas.height=Math.max(1,Math.round(image.naturalHeight*scale));
  canvas.getContext('2d').drawImage(image,0,0,canvas.width,canvas.height);
  try{const response=await fetch('/photo/upload',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({photo:canvas.toDataURL('image/jpeg',.86)})});
   const data=await response.json();if(!response.ok||!data.ok)throw Error(data.error||'Foto konnte nicht gespeichert werden');
   msg.textContent='✓ '+__T('Foto gespeichert');const car=document.getElementById('car');car.dataset.p='';manualRefresh();
  }catch(ex){msg.textContent='⚠️ '+ex.message;}finally{input.value='';setTimeout(()=>{msg.dataset.hold='';},3000);}
 };image.onerror=()=>{msg.textContent='⚠️ Bilddatei konnte nicht gelesen werden';};image.src=reader.result;};reader.readAsDataURL(file);
}
function yn(id,cond,ja,nein,warn){var e=document.getElementById(id);if(!e)return;
 e.textContent=cond?ja:nein;e.className=warn?(cond?'warnc':'okc'):(cond?'okc':'no');}

// --- Basiskarte: Community-Look (MapLibre-Stil wie Planer/Panoptes) sobald der Server ihn
// komplett liefert; sonst - und bei jedem Fehler - OpenStreetMap. Bibliotheken liegen im Paket.
const KARTEN_STIL='__KARTENSTIL__', EINW=__EINWILLIGUNG__;
async function einwilligung(werte){
 try{const r=await (await fetch('/einwilligung',{method:'POST',body:JSON.stringify(werte)})).json();
  if(r.ok)location.reload();}catch(e){}}
function karteWahl(el){            // ohne ausdrueckliche Wahl: keine Kacheln, sondern die Frage
 el.innerHTML='<div style="padding:18px;text-align:center;color:var(--mut)"><div style="font-weight:700;color:var(--txt);margin-bottom:6px">'+
  __T('Karte anzeigen?')+'</div><div style="font-size:13px;margin-bottom:12px">'+
  __T('Wer die Kartenbilder liefert, sieht deine IP-Adresse und die Gegend, die du anschaust.')+'</div>'+
  '<button type=button onclick="einwilligung({kartenquelle:\'osm\'})">'+__T('OpenStreetMap')+'</button> '+
  '<button type=button onclick="einwilligung({kartenquelle:\'community\'})">'+__T('Community-Karte')+'</button></div>';}
function einwHinweis(){            // einmal nach dem Update: Karte und 3D sind freiwillig
 if(!EINW.fragen)return;
 const d=document.createElement('div');d.id='einwhinweis';d.className='card';
 d.style.cssText='margin:12px 0;padding:14px 16px;border:1px solid var(--line);border-radius:14px';
 const q=EINW.kartenquelle;
 d.innerHTML='<div style="font-weight:700;margin-bottom:4px">'+__T('Neu: Karte und 3D-Modell sind freiwillig')+'</div>'+
  '<div style="font-size:13px;color:var(--mut);margin-bottom:8px">'+__T('Beides lädt Daten von fremden Servern; die sehen dabei deine IP-Adresse (und bei der Karte die Gegend, beim 3D-Modell dein Automodell). Ohne deine Wahl bleibt beides aus.')+'</div>'+
  '<div style="margin:4px 0"><b>'+__T('Karte')+':</b> '+
  ['keine','osm','community'].map(v=>'<label style="margin-right:12px"><input type=radio name=ewk value='+v+(q===v?' checked':'')+'> '+
   __T({keine:'Keine Karte',osm:'OpenStreetMap',community:'Community-Karte'}[v])+'</label>').join('')+'</div>'+
  '<div style="margin:4px 0"><label><input type=checkbox id=ew3d'+(EINW.modell3d?' checked':'')+'> '+__T('Dein Auto in 3D (vom Community-Server)')+'</label></div>'+
  '<button type=button style="margin-top:8px" onclick="einwilligung({kartenquelle:(document.querySelector(\'input[name=ewk]:checked\')||{}).value||\'keine\',modell3d:document.getElementById(\'ew3d\').checked})">'+__T('Speichern')+'</button>';
 const ziel=document.getElementById('overview')||document.body.firstElementChild;
 ziel.parentNode.insertBefore(d,ziel);}
document.addEventListener('DOMContentLoaded',einwHinweis);
function basiskarte(m){
 const osm=()=>L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap'}).addTo(m);
 if(!KARTEN_STIL){osm();return;}
 const lade=src=>new Promise((ok,f)=>{const x=document.createElement('script');x.src=src;x.onload=ok;x.onerror=f;document.head.appendChild(x);});
 fetch(KARTEN_STIL,{cache:'no-cache'}).then(r=>{if(!r.ok)throw new Error('Stil '+r.status);return r.json();}).then(stil=>{
  // Blitzer/Kontrollen nie zeigen (CH Art. 98a SVG, Einschraenkungen DE/FR)
  stil.layers=(stil.layers||[]).filter(l=>!(/camera|blitz|enforcement|speed_?trap/i.test(l.id||'')||
   (l['source-layer']==='signals'&&/camera/.test(JSON.stringify(l.filter||'')))));
  const q=Object.values(stil.sources||{}).find(x=>x.type==='vector'&&/^pmtiles:\/\//.test(x.url||''));
  if(!q) return stil;
  return fetch(q.url.replace(/^pmtiles:\/\//,''),{headers:{Range:'bytes=0-15'}})
   .then(r=>{if(r.status!==206)throw new Error('Kacheln fehlen');return stil;});
 }).then(stil=>{
  const c=document.createElement('link');c.rel='stylesheet';c.href='/static/maplibre-gl.css';document.head.appendChild(c);
  return lade('/static/maplibre-gl.js').then(()=>lade('/static/pmtiles.js')).then(()=>lade('/static/leaflet-maplibre-gl.js'))
   .then(()=>{const pr=new pmtiles.Protocol();maplibregl.addProtocol('pmtiles',pr.tile);
    // Quellenangaben einmal und ohne Doppelungen (der Stil nennt OSM je Quelle)
    Object.values(stil.sources||{}).forEach(q=>{delete q.attribution;});
    m.attributionControl.setPrefix(false);
    window.GL_KARTE=L.maplibreGL({style:stil}).addTo(m);
    m.attributionControl.addAttribution(__T('© OpenStreetMap-Mitwirkende · Protomaps · Höhen: Mapterhorn'));
    // Ladesaeulen zeigt dann die Karte selbst (Ebene 'chargers', wie Planer und Panoptes);
    // die eigenen Infos (Preis, Entfernung) haengen per Klick daran.
    window.OSM_SAEULEN=(stil.layers||[]).some(l=>l.id==='chargers');
    if(window.OSM_SAEULEN){MK_CHG.forEach(x=>m.removeLayer(x));m.on('click',klickSaeule);liveSaeulen(m);}});
 }).catch(e=>{                     // Regel 2: gewaehlt ist die Community-Karte -> NICHT still OpenStreetMap laden
  const el=m.getContainer(),d=document.createElement('div');
  d.style.cssText='position:absolute;inset:0;z-index:500;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;background:#071A2B;color:var(--mut);text-align:center;padding:16px;font-size:13px';
  d.innerHTML='<b style="color:var(--txt)">'+__T('Community-Karte gerade nicht erreichbar')+'</b><span>'+__T('Es werden keine Kartenbilder von anderswo geladen.')+'</span>'+
   '<button type=button class=rsec style="margin:0">'+__T('Stattdessen OpenStreetMap verwenden')+'</button>';
  d.querySelector('button').onclick=()=>{if(typeof einwilligung==='function')einwilligung({kartenquelle:'osm'});};
  el.appendChild(d);});
}

// Live-Belegung: gemeinsames Kartenmodul panoptes-karte 1.1.1 (gleich wie /ev/ und Panoptes; Vertrag
// https://byd.serveone.at/tiles/lib/README.md). Die Anfrage laeuft ueber den lokalen Server (/live/umkreis),
// der die eigenen Ladekarten anhaengt; die Pflicht-Quellenangabe (z. B. EnBW CC BY 4.0) steht in der Kartenfusszeile.
// Das "?" fuer OSM-Saeulen nur ab Zoom 11 (v2.1) erledigt das Modul selbst.
// @@EC_JS@@
let LIVE_ROH={};
function liveSaeulen(m){
 const PK=window.PanoptesKarte,g=GL_KARTE.getMaplibreMap();if(!PK)return;
 PK.liveEbene(g,{umkreisUrl:'/live/umkreis',sprache:window.__LANG__==='en'?'en':'de',
  beiDaten:stand=>{LIVE_ROH={};(stand.liste||[]).forEach(x=>{if(x.id!=null)LIVE_ROH[x.id]=x;});},
  quellen:t=>{t=ecText(t);ecKasten('ec_karte',ecHat(t));if(t!==(window.LIVE_QUELLEN||'')){if(window.LIVE_QUELLEN)m.attributionControl.removeAttribution(esc(window.LIVE_QUELLEN));
   if(t)m.attributionControl.addAttribution(esc(t));window.LIVE_QUELLEN=t;}}});
}

// Routenplaner: eingebettet (gleiche Seite wie byd.serveone.at/ev/ mit Login) + Route/Rueckmeldung aus dem Auto
let ROUTE_T=0;

// --- Route (1.27.0): EINE Routen-Oberflaeche (/routenplaner, plant ueber das Auto bzw. als Rueckfall ueber den Planer)

// --- Waechter-Aufnahmen (1.11): nur beim Oeffnen bzw. auf Klick; kein Live, kein Dauerabruf
const AUFN={seite:1,tage:false};
const AUFN_ART={sentry:'Wächter',proximity:'Annäherung',normal:'Fahrtaufnahme',replay:'Rückblick',oemDashcam:'Dashcam'};
async function aufnLaden(seite){const m=document.getElementById('aufnmsg'),l=document.getElementById('aufnliste');
 m.textContent=__T('⏳ Frage Panoptes …');
 const q='seite='+seite+'&datum='+encodeURIComponent(document.getElementById('aufntag').value)+'&art='+encodeURIComponent(document.getElementById('aufnart').value)+(AUFN.tage?'':'&tage=1');
 try{const d=await (await fetch('/waechter/liste?'+q,{cache:'no-store'})).json();
  if(!d.ok){l.innerHTML='';document.getElementById('aufnmehr').style.display='none';
   m.textContent=d.grund==='kamera_recht'?'🔒 '+__T(d.text||'Kamera-Recht fehlt.')+' '+__T('Am Auto oder im Panoptes-Web bei diesem Cockpit „Aufnahmen“ einschalten, dann hier noch einmal öffnen.'):d.grund==='zu_alt'?__T('Aufnahmen gibt es im Cockpit ab Panoptes 0.1.9. Dein Panoptes ist älter – nach dem Update hier erneut öffnen.'):'⚠️ '+__T(d.error||'Panoptes antwortet nicht');return;}
  if(d.tage&&!AUFN.tage){AUFN.tage=true;const s=document.getElementById('aufntag');
   d.tage.forEach(t=>{const o=document.createElement('option');o.value=t.date;o.textContent=t.date.split('-').reverse().join('.')+(t.anzahl!=null?' ('+t.anzahl+')':'');s.appendChild(o);});}
  if(d.warming){m.textContent=__T('Panoptes baut die Liste gerade auf')+(d.progress!=null?' ('+d.progress+' %)':'')+' – '+__T('bitte gleich noch einmal ↻.');return;}
  AUFN.seite=d.seite;m.textContent=d.aufnahmen.length?'':__T('Keine Aufnahmen gefunden.');
  document.getElementById('aufnsum').textContent=d.gesamt!=null?'· '+d.gesamt:'';
  const html=d.aufnahmen.map(a=>{const art=__T(AUFN_ART[a.type]||a.type||'');
   const wer=[a.personCount?a.personCount+' 🚶':'',a.vehicleCount?a.vehicleCount+' 🚗':'',a.bikeCount?a.bikeCount+' 🚲':'',a.animalCount?a.animalCount+' 🐾':''].filter(Boolean).join(' ');
   return '<div class="aufn'+(a.available?'':' weg')+'" data-id="'+esc(a.id)+'" data-ok="'+(a.available?1:0)+'" data-t="'+esc(aufnZeit(a))+'">'+
    (a.available?'<img loading=lazy alt="" src="/waechter/bild/'+esc(a.id)+'" onerror="aufnBildFehler(this)">':'<div class=leer>'+esc(__T('Datenträger fehlt'))+'</div>')+
    '<div class=t><b>'+esc(aufnZeit(a))+'</b>'+esc(art)+(wer?' · '+esc(wer):'')+(a.sizeFormatted?' · '+esc(a.sizeFormatted):'')+'</div></div>';}).join('');
  l.innerHTML=(seite>1?l.innerHTML:'')+html;
  l.querySelectorAll('.aufn').forEach(e=>e.onclick=()=>aufnSpielen(e));
  document.getElementById('aufnmehr').style.display=d.seite<d.seiten?'inline-block':'none';
 }catch(e){m.textContent='⚠️ '+__T('Panoptes antwortet nicht');}}
function aufnBildFehler(im){if(!im.dataset.n){im.dataset.n=1;const s=im.src;setTimeout(()=>{im.src=s.split('?')[0]+'?n=1';},3000);return;}
 const d=document.createElement('div');d.className='leer';d.textContent=__T('Vorschau folgt');im.replaceWith(d);}
function aufnZeit(a){   // aus dem Zeitstempel, in der Sprache des Cockpits (Panoptes liefert englische Texte)
 if(a&&a.timestamp){const d=new Date(a.timestamp),en=window.__LANG__==='en';
  return d.toLocaleDateString(en?'en-GB':'de-AT',{day:'2-digit',month:'2-digit',year:'numeric'})+' '+d.toLocaleTimeString(en?'en-GB':'de-AT',{hour:'2-digit',minute:'2-digit'});}
 return ((a&&(a.dateFormatted||a.date))||'')+' '+((a&&(a.timeFormatted||a.time))||'');}
function wletzt(s){const box=document.getElementById('wletztbox');box.style.display=s.panoptes_an?'block':'none';if(!s.panoptes_an)return;
 const w=s.waechter_letzt||{},t=document.getElementById('wletzttxt'),u=document.getElementById('wletztsub'),b=document.getElementById('wletztbild');
 if(w.kamera_recht){t.textContent=__T('Aufnahmen gesperrt');u.textContent=__T(w.text||'Kamera-Recht fehlt.');b.textContent='🔒';return;}
 if(w.zu_alt){t.textContent=__T('Noch kein Ereignis');u.textContent=__T('Aufnahmen gibt es im Cockpit ab Panoptes 0.1.9.');b.textContent='';return;}
 if(!w.id){t.textContent=__T('Noch kein Ereignis');u.textContent='';b.textContent='🎥';return;}
 const min=Math.max(0,Math.round((Date.now()-(w.timestamp||0))/60000)),en=window.__LANG__==='en';
 const alt=min<1?__T('gerade eben'):min<120?(en?min+' min ago':'vor '+min+' min'):min<2880?(en?Math.round(min/60)+' h ago':'vor '+Math.round(min/60)+' h'):aufnZeit(w);
 t.textContent=alt;u.textContent=[__T(AUFN_ART[w.type]||w.type||''),aufnZeit(w),(typeof w.place==='string'?w.place:(w.place&&(w.place.short||w.place.medium))||'')].filter(Boolean).join(' · ');
 if(b.dataset.id!==w.id){b.dataset.id=w.id;b.innerHTML=w.available?'<img alt="" style="width:100%;height:100%;object-fit:cover" src="/waechter/bild/'+esc(w.id)+'" onerror="aufnBildFehler(this)">':esc(__T('Datenträger fehlt'));}}
function wletztOeffnen(){const w=(LAST_STATE||{}).waechter_letzt||{};const d=document.getElementById('aufndet');if(!d)return;
 if(!d.open)d.open=true;document.getElementById('aufnbox').scrollIntoView({behavior:'smooth',block:'start'});
 if(w.id&&w.available){const f={dataset:{ok:'1',id:w.id,t:aufnZeit(w)}};setTimeout(()=>aufnSpielen(f),400);}}
function aufnSpielen(e){if(e.dataset.ok!=='1')return;const v=document.getElementById('aufnvideo');
 document.getElementById('aufnplayer').style.display='block';document.getElementById('aufnclip').textContent=e.dataset.t;
 v.src='/waechter/clip/'+e.dataset.id;v.play().catch(()=>{});document.getElementById('aufnplayer').scrollIntoView({behavior:'smooth',block:'nearest'});}
// --- Fahrtenbuch (1.10.5): nur beim Oeffnen, nur lesend, keine Orte
const FB={geladen:false,offset:0,fahrten:[]};
function fbMonate(){const s=document.getElementById('fbmonat');if(s.options.length)return;const d=new Date();
 for(let i=0;i<12;i++){const x=new Date(d.getFullYear(),d.getMonth()-i,1),v=x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0');
  const o=document.createElement('option');o.value=v;o.textContent=x.toLocaleDateString(window.__LANG__==='en'?'en-GB':'de-AT',{month:'long',year:'numeric'});s.appendChild(o);}}
function fbZ(v,n){return v==null?'–':__Z(v,n);}
async function fbLaden(neu){fbMonate();const m=document.getElementById('fbmsg'),mo=document.getElementById('fbmonat').value;
 if(neu){FB.offset=0;FB.fahrten=[];}
 document.getElementById('fbcsv').href='/fahrtenbuch.csv?monat='+mo+(window.__LANG__==='en'?'&en=1':'');
 m.textContent=__T('⏳ Frage Panoptes …');
 try{const d=await (await fetch('/fahrtenbuch?monat='+mo+'&offset='+FB.offset,{cache:'no-store'})).json();
  if(!d.ok){document.getElementById('fbtab').innerHTML='';document.getElementById('fbmehr').style.display='none';
   m.textContent=d.grund==='zu_alt'?__T('Das Fahrtenbuch gibt es im Cockpit ab Panoptes 0.1.9. Dein Panoptes erlaubt es noch nicht.'):'⚠️ '+__T(d.error||'Panoptes antwortet nicht');return;}
  FB.geladen=true;FB.fahrten=FB.fahrten.concat(d.fahrten);FB.offset+=d.fahrten.length;
  m.textContent=FB.fahrten.length?'':__T('Keine Fahrten in diesem Monat.');
  const en=window.__LANG__==='en',k=FB.fahrten,sum=(f)=>k.reduce((a,t)=>a+(t[f]||0),0);
  const km=sum('km'),kwh=sum('kwh'),dauer=sum('dauer_s');
  document.getElementById('fbsum').textContent=k.length?'· '+k.length+' · '+fbZ(km,0)+' km':'';
  const zeit=ms=>new Date(ms).toLocaleTimeString(en?'en-GB':'de-AT',{hour:'2-digit',minute:'2-digit'});
  document.getElementById('fbtab').innerHTML=k.length?'<thead><tr><th>'+__T('Datum')+'</th><th>'+__T('Zeit')+'</th><th>km</th><th>'+__T('Dauer')+'</th><th>kWh</th><th>kWh/100 km</th><th>'+__T('Akku')+'</th><th>'+__T('Kosten')+'</th></tr></thead><tbody>'+
   k.map(t=>'<tr><td>'+new Date(t.start).toLocaleDateString(en?'en-GB':'de-AT',{weekday:'short',day:'2-digit',month:'2-digit'})+'</td><td>'+zeit(t.start)+(t.ende?'–'+zeit(t.ende):'')+
    '</td><td>'+fbZ(t.km,1)+'</td><td>'+(t.dauer_s?Math.round(t.dauer_s/60)+' min':'–')+'</td><td>'+fbZ(t.kwh,1)+'</td><td>'+fbZ(t.verbrauch,1)+
    '</td><td>'+(t.soc_start!=null&&t.soc_ende!=null?t.soc_start+' → '+t.soc_ende+' %':'–')+'</td><td>'+(t.kosten!=null?fbZ(t.kosten,2)+' '+esc(t.waehrung):'–')+'</td></tr>').join('')+
   '</tbody><tfoot><tr><td>'+__T('Summe')+'</td><td></td><td>'+fbZ(km,1)+'</td><td>'+rDauer(dauer/60)+'</td><td>'+fbZ(kwh,1)+'</td><td>'+(km>0.5?fbZ(kwh/km*100,1):'–')+'</td><td></td><td></td></tr></tfoot>':'';
  document.getElementById('fbmehr').style.display=d.mehr?'inline-block':'none';
 }catch(e){m.textContent='⚠️ '+__T('Panoptes antwortet nicht');}}

// --- 1.12: Status-Zeile und Kacheln (Begriffe wie im Glossar; unbekannt = "–")
const WZ={scharf:['scharf','ok'],startet:['startet',''],unterdrueckt:['pausiert (sicherer Ort)',''],aus:['aus','warn'],nicht_gewaehlt:['Bitte wählen','warn']};
function akkAuf(id){const d=document.getElementById(id);if(!d)return true;if(d.tagName==='DETAILS'&&!d.open)d.open=true;
 const b=id==='aufndet'?document.getElementById('aufnbox'):d;setTimeout(()=>b.scrollIntoView({behavior:'smooth',block:'start'}),60);return false;}
function karteAuf(){setTimeout(()=>{try{if(MAP)MAP.invalidateSize();}catch(e){}},80);}
function zeilen(s){const en=window.__LANG__==='en',P=[],n=v=>v==null||v===''?'–':v;
 P.push('<span class=spill title="'+esc(__T('Nutzbare Akkukapazität × Akku (%) ÷ Verbrauch Ø – eine Rechnung, kein Messwert'))+'">📏 '+__T('Reichweite (geschätzt)')+' <b>'+(s.real_range_km!=null?Math.round(s.real_range_km)+' km':'–')+'</b>'+
  (s.range_km!=null?' <span class=m>'+__T('Auto')+': '+Math.round(s.range_km)+' km</span>':'')+'</span>');
 P.push(s.locked==null?'<span class=spill>🔒 <b>–</b></span>':'<span class="spill '+(s.locked==='ON'?'ok':'warn')+'">'+(s.locked==='ON'?'🔒 <b>'+__T('zugesperrt')+'</b>':'🔓 <b>'+__T('aufgesperrt')+'</b>')+'</span>');
 if(s.panoptes_an){const z=WZ[s.waechter_zustand]||null;P.push('<span class="spill '+(z?z[1]:'')+'">👁️ '+__T('Wächter')+' <b>'+(z?__T(z[0]):'–')+'</b></span>');}
 const lt=s.charging==='ON'?__T('lädt')+(s.charge_power!=null?' '+(Math.round(Math.abs(s.charge_power)*10)/10).toString().replace('.',en?'.':',')+' kW':''):s.plugged==='ON'?__T('angesteckt'):(s.charging==='OFF'?__T('lädt nicht'):'–');
 P.push('<span class=spill>🔌 <b>'+lt+'</b></span>');
 if(s.reifen&&s.reifen.stufe)P.push('<span class="spill '+(s.reifen.stufe==='gruen'?'ok':'warn')+'">🛞 '+__T('Reifen')+' <b>'+(s.reifen.stufe==='gruen'?'ok':__T('prüfen'))+'</b></span>');
 document.getElementById('statuszeile').innerHTML=P.join('');}
function energieRing(s){const kwh=s.battery_kwh,e=document.getElementById('ekwh'),k=document.getElementById('ekap'),en=window.__LANG__==='en',z=v=>String(v).replace('.',en?'.':',');
 e.textContent=s.soc!=null?Math.round(s.soc):'–';
 if(s.soc!=null&&kwh){k.innerHTML=z(Math.round(kwh*s.soc/10)/10)+' '+(en?'of':'von')+' '+z(kwh)+' kWh'+(String(s.battery_quelle||'').indexOf('Panoptes')===0?', '+esc(__T('geschätzt')):'');}
 else k.textContent=__T('LADESTAND');}
let LK_T=0;
async function ladenKachel(s){const pl=s.planer&&s.planer.an,kz=document.getElementById('lk_karten');
 const L=s.laden;   // ab Panoptes 0.1.10: das Auto ist die Quelle (GET /api/laden)
 if(L&&L.quelle==='auto'){kz.innerHTML='<span>'+__T('Deine Ladekarten')+' <small class=rmut>'+__T('aus dem Auto')+'</small></span><span class=m>'+(L.karten.length?esc(L.karten.join(', ')):__T('keine gewählt'))+
   (L.netze.length?'<br>'+esc((L.modus==='nur'?__T('nur'):__T('bevorzugt'))+' '+L.netze.join(', ')):'')+' · <a href="/panoptes">'+__T('in Panoptes ändern')+'</a></span>';
  document.getElementById('kartenbox').style.display='none';return;}
 document.getElementById('kartenbox').style.display='';
 if(!pl){kz.innerHTML='<span>'+__T('Ladekarten')+'</span><span class=m>'+__T('mit dem Routenplaner verbinden (Einstellungen)')+'</span>';return;}
 if(Date.now()-LK_T<600000)return;LK_T=Date.now();
 try{const d=await (await fetch('/karten',{cache:'no-store'})).json();const t={};(d.tarife||[]).forEach(x=>t[x.id]=x);
  const m=(d.meine||[]).map(i=>t[i]?(t[i].msp+' '+t[i].name):('#'+i));
  kz.innerHTML='<span>'+__T('Deine Ladekarten')+'</span><span class=m>'+(m.length?esc(m.join(', ')):__T('keine gewählt'))+' · <a href="#" onclick="return akkAuf(\'kartenbox\')">'+__T('ändern')+'</a></span>';
 }catch(e){kz.innerHTML='<span>'+__T('Ladekarten')+'</span><span class=m>–</span>';}}
function routeKosten(r){const z=document.getElementById('lk_route');if(!r||r.kosten==null){z.style.display='none';return;}
 z.style.display='';z.innerHTML='<span>'+__T('Bereitliegende Route')+'</span><span class=m>≈ '+__G(r.kosten)+' · '+esc(r.titel||'')+'</span>';}
let LKZ=(()=>{try{return localStorage.getItem('evc_kzr')||'monat';}catch(e){return 'monat';}})(),LKZ_T=0,LKZ_D=null;
async function kostenKachel(s,neu){const z=document.getElementById('lk_kosten');
 if(!s.panoptes_an){z.style.display='none';document.getElementById('d_ladungen').style.display='none';return;}
 if(!neu&&Date.now()-LKZ_T<120000){kostenZeigen(LKZ_D);return;}
 LKZ_T=Date.now();
 try{LKZ_D=await (await fetch('/laden/kosten?zeitraum='+encodeURIComponent(LKZ),{cache:'no-store'})).json();}catch(e){}
 kostenZeigen(LKZ_D);if(NF_S)nachfrageKachel(NF_S);}
function kzWahl(v){LKZ=v;try{localStorage.setItem('evc_kzr',v);}catch(e){}kostenKachel({panoptes_an:true},true);}
function zrText(d){if(!d.von||!d.bis)return '';const l=window.__LANG__==='en'?'en-GB':'de-AT',o={day:'numeric',month:'numeric'};
 if(d.zeitraum==='jahr'||d.zeitraum==='gesamt')o.year='2-digit';
 return new Date(d.von).toLocaleDateString(l,o)+'–'+new Date(d.bis).toLocaleDateString(l,o);}
function kostenZeigen(d){const z=document.getElementById('lk_kosten'),lb=document.getElementById('d_ladungen'),en=window.__LANG__==='en';
 if(!d||!d.ok){z.style.display='none';if(!d||d.fehlt)lb.style.display='none';return;}
 lb.style.display='';z.style.display='';
 const f=fbZ,w=d.waehrung||'EUR',
  zr=[['monat',__T('Monat')],['30t',__T('30 Tage')],['jahr',__T('Jahr')]],nf=NF_S&&NF_S.nachfrage&&NF_S.nachfrage.anzahl>0,
  t=[];
 if(d.kwh_je_100km!=null)t.push(f(d.kwh_je_100km,1)+' kWh/100 km');
 if(d.km!=null)t.push(__Z(d.km)+' km');
 t.push(d.ladungen+' '+(d.ladungen===1?__T('Ladung'):__T('Ladungen'))+(d.gratis_ladungen?' ('+d.gratis_ladungen+' '+__T('gratis')+')':''));
 if(d.kosten_summe!=null)t.push(__G(d.kosten_summe,w));
 if(zrText(d))t.push(zrText(d));
 z.innerHTML='<div class=lkk><span><b>'+(d.kosten_je_100km==null?'–':esc(__G(d.kosten_je_100km,w)))+'</b> <span class=lkkl>'+__T('Ø je 100 km')+
   (d.vollstaendig?'':' <span class=lkunv title="'+esc(__T('Nur aus den Ladungen mit Preis gerechnet'))+'">('+__T('unvollständig')+')</span>')+'</span></span>'+
  '<select aria-label="'+esc(__T('Zeitraum'))+'" onchange="kzWahl(this.value)">'+zr.map(o=>'<option value="'+o[0]+'"'+(o[0]===d.zeitraum?' selected':'')+'>'+o[1]+'</option>').join('')+'</select></div>'+
  '<div class=lkk2>'+esc(t.join(' · '))+'</div>'+
  (d.vollstaendig?'':'<div class=lkk2><span class=lkunv>⚠️ '+d.ladungen_ohne_preis+' '+(d.ladungen_ohne_preis===1?__T('Ladung ohne Preis'):__T('Ladungen ohne Preis'))+'</span>'+
   (nf?' – <a href="#" onclick="return nfJetzt()">'+__T('jetzt eintragen')+'</a>':' – <a href="/panoptes">'+__T('in Panoptes eintragen')+'</a>')+'</div>');}
function nfJetzt(){NF_AUF=true;if(NF_S)nachfrageKachel(NF_S);const b=document.getElementById('nachfragebox');setTimeout(()=>b.scrollIntoView({behavior:'smooth',block:'start'}),60);return false;}
const LAD={geladen:false,seite:0,li:[],mo:[]};
async function ladLaden(neu){const m=document.getElementById('ladmsg');if(neu){LAD.seite=0;LAD.li=[];}else LAD.seite++;
 m.textContent=__T('Lädt …');
 try{const d=await (await fetch('/laden/ladungen?seite='+LAD.seite,{cache:'no-store'})).json();
  if(!d.ok){m.textContent=d.fehlt?__T('Braucht Panoptes 0.1.10.1 oder neuer.'):'⚠️ '+__T(d.error||'');return;}
  LAD.geladen=true;LAD.li=LAD.li.concat(d.ladungen);if(d.monate&&d.monate.length)LAD.mo=d.monate;
  document.getElementById('ladmehr').style.display=d.mehr?'':'none';
  m.textContent=LAD.li.length?'':__T('Keine Ladungen in den letzten 12 Monaten.');ladZeigen();
 }catch(e){m.textContent='⚠️ '+e.message;}}
const LQ={tarif:'Tarif',nutzer:'eingetragen',standard:'Standard',ersatz:'Ersatzwert',fehlt:'fehlt',overdrive:'Overdrive'};
function ladZeigen(){const en=window.__LANG__==='en',l=en?'en-GB':'de-AT',f=fbZ,mo={};
 LAD.mo.forEach(x=>mo[x.monat]=x);let akt='',h='';
 LAD.li.forEach(e=>{const d=new Date(e.start||0),k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0'),s=mo[k];
  if(k!==akt){akt=k;h+='<tr class=ladmon><td colspan=7>'+esc(d.toLocaleDateString(l,{month:'long',year:'numeric'}))+(s?' · '+s.ladungen+' '+(s.ladungen===1?__T('Ladung'):__T('Ladungen'))+' · '+f(s.kwh,1)+' kWh · '+
   (s.kosten!=null?__G(s.kosten):'–')+(s.vollstaendig?'':' <span class=lkunv>('+s.ohne_preis+' '+__T('ohne Preis')+')</span>'):'')+'</td></tr>';}
  const fehlt=e.quelle==='fehlt'||e.kosten==null;
  h+='<tr><td>'+esc(d.toLocaleDateString(l,{weekday:'short',day:'numeric',month:'numeric'})+' '+d.toLocaleTimeString(l,{hour:'2-digit',minute:'2-digit'}))+'</td><td>'+(e.dc===true?'DC':e.dc===false?'AC':'–')+'</td><td>'+f(e.kwh,1)+'</td><td>'+
   (fehlt?'<span class=lkunv>'+__T('fehlt')+'</span>':e.kosten===0?__T('gratis'):esc(__G(e.kosten,e.waehrung)))+'</td><td>'+(e.rate!=null&&e.rate>0?f(e.rate*100,1):'–')+'</td><td title="'+esc(e.tarif)+'">'+esc(__T(LQ[e.quelle]||'–'))+'</td><td>'+esc(e.ort||'–')+'</td></tr>';});
 document.getElementById('ladtab').innerHTML=LAD.li.length?'<thead><tr><th>'+__T('Datum')+'</th><th>AC/DC</th><th>kWh</th><th>'+__T('Preis')+'</th><th>ct/kWh</th><th>'+__T('Quelle')+'</th><th>'+__T('Ort')+'</th></tr></thead><tbody>'+h+'</tbody>':'';
 document.getElementById('ladsum').textContent=LAD.li.length?LAD.li.length+(document.getElementById('ladmehr').style.display===''?'+':'')+' '+__T('Ladungen'):'';}
let NF_AUF=false,NF_KEY='',NF_S=null;
function nachfrageKachel(s){NF_S=s;const n=s.nachfrage,z=document.getElementById('lk_nachfrage'),b=document.getElementById('nachfragebox');
 if(!n||!n.anzahl||!n.offen.length){z.style.display='none';b.style.display='none';NF_KEY='';return;}
 z.style.display=(LKZ_D&&LKZ_D.ok&&!LKZ_D.vollstaendig&&!NF_AUF)?'none':'';z.innerHTML='<span>⚠️ '+n.anzahl+' '+(n.anzahl===1?__T('Ladung ohne Preis'):__T('Ladungen ohne Preis'))+'</span><span class=m><a href="#" onclick="return nfAuf()">'+(NF_AUF?__T('zuklappen'):__T('jetzt eintragen'))+'</a></span>';
 b.style.display=NF_AUF?'':'none';
 const key=JSON.stringify(n.offen.map(e=>[e.id,e.spaeter]));   // nicht neu zeichnen, solange jemand tippt
 if(key!==NF_KEY){NF_KEY=key;b.innerHTML=n.offen.map(nfEintrag).join('');}}
function nfAuf(){NF_AUF=!NF_AUF;if(NF_S)nachfrageKachel(NF_S);return false;}
function nfZeit(ms){if(!ms)return '–';const d=new Date(ms),l=window.__LANG__==='en'?'en-GB':'de-AT';
 return d.toLocaleDateString(l,{weekday:'short',day:'numeric',month:'numeric'})+' '+d.toLocaleTimeString(l,{hour:'2-digit',minute:'2-digit'});}
function nfEintrag(e){const en=window.__LANG__==='en',z=v=>String(v).replace('.',en?'.':','),o=[];
 e.vorschlaege.filter(v=>v.art==='ortskreis').forEach(v=>o.push(['ortskreis|'+v.tarifId+'|'+v.name,'📍 '+v.name,v.gratis?0:v.preisKwh]));
 e.auswahl.forEach(a=>{if(a.art==='karte')o.push(['karte|'+a.id,'💳 '+a.anzeige,a.preisKwh]);
  else if(a.art==='adhoc')o.push(['adhoc',__T('Ad hoc (Bankkarte/App)'),a.preisKwh]);
  else if(a.art==='zuhause')o.push(['zuhause','🏠 '+__T('Zuhause'),a.preisKwh]);
  else if(a.art==='zuhause_gratis')o.push(['zuhause_gratis','🏠 '+__T('Zuhause, gratis'),0]);});
 const st=e.vorschlaege.find(v=>v.art==='planer_stopp'),ort=e.ort||(st?st.name:'');
 return '<div class=nfe data-id="'+e.id+'"><div><b>'+esc(nfZeit(e.start))+'</b> · '+(e.kwh!=null?z(e.kwh)+' kWh':'–')+' · '+(e.dc===true?'DC':e.dc===false?'AC':'AC/DC ?')+(ort?' · '+esc(ort):'')+(st&&st.eControl&&ort===st.name?' <span class=rmut>'+EC_QUELLE+'</span>':'')+
  (e.spaeter?' <span class=rmut>'+__T('später')+'</span>':'')+'</div>'+
  '<div class=nfz><select onchange="nfWahl(this)"><option value="">'+__T('Wie bezahlt?')+'</option>'+o.map(x=>'<option value="'+esc(x[0])+'" data-p="'+(x[2]==null?'':x[2])+'">'+esc(x[1])+'</option>').join('')+'</select>'+
  '<input class=nfp type=number step=0.01 min=0 max=5 placeholder="0,00"> <span class=rmut>€/kWh</span></div>'+
  '<div class=nfz><label><input type=checkbox class=nfm onchange="nfOrt(this)"> '+__T('Ort merken (künftig automatisch)')+'</label>'+
  '<input class=nfn maxlength=60 style="display:none" placeholder="'+esc(__T('Name, z. B. Supermarkt Graz'))+'" value="'+esc(ort)+'"></div>'+
  '<div class=nfz><button onclick="nfSenden(this,\'antwort\')">'+__T('Speichern')+'</button><button class=nfs onclick="nfSenden(this,\'spaeter\')">'+__T('Später')+'</button>'+
  '<button class=nfs onclick="nfSenden(this,\'kein-preis\')">'+__T('Kein Preis')+'</button><span class=nfmsg></span></div></div>';}
function nfWahl(sel){const r=sel.closest('.nfe'),p=r.querySelector('.nfp'),o=sel.options[sel.selectedIndex];
 if(o&&o.dataset.p!=='')p.value=o.dataset.p;p.disabled=sel.value==='zuhause_gratis';if(p.disabled)p.value='0';}
function nfOrt(c){c.closest('.nfz').querySelector('.nfn').style.display=c.checked?'':'none';}
async function nfSenden(btn,was){const r=btn.closest('.nfe'),m=r.querySelector('.nfmsg'),b={id:+r.dataset.id};
 if(was==='antwort'){const w=r.querySelector('select').value;if(!w){m.textContent=__T('Bitte wählen, wie bezahlt wurde.');return;}
  const t=w.split('|');b.art=t[0];if(t[0]==='karte')b.karteId=+t[1];if(t[0]==='ortskreis'){b.tarifId=t[1];b.name=t.slice(2).join('|');}
  const p=String(r.querySelector('.nfp').value).replace(',','.');
  if(b.art!=='zuhause_gratis'){if(p===''||isNaN(+p)){m.textContent=__T('Bitte den Preis je kWh eintragen (0 = gratis).');return;}b.preisKwh=+p;}
  if(r.querySelector('.nfm').checked)b.ort_merken=r.querySelector('.nfn').value.trim();}
 r.querySelectorAll('button').forEach(x=>x.disabled=true);m.textContent='…';
 try{const d=await (await fetch('/laden/'+was,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).json();
  if(!d.ok){m.textContent='⚠️ '+__T(d.error||'');r.querySelectorAll('button').forEach(x=>x.disabled=false);return;}
  m.textContent='✓ '+(d.hinweis?__T(d.hinweis):__T('gespeichert'));LKZ_T=0;LAD.geladen=false;setTimeout(()=>{NF_KEY='';load();},d.hinweis?3500:1200);
 }catch(e){m.textContent='⚠️ '+e.message;r.querySelectorAll('button').forEach(x=>x.disabled=false);}}
function wbHinweis(s){const e=document.getElementById('wbhinweis'),h=s.wallbox_hinweis;
 if(!h){e.style.display='none';return;}
 e.style.display='';e.innerHTML='⚡ '+esc(__T('Wallbox gefunden:'))+' <b>'+esc(h.name)+'</b> – '+esc(__T('einrichten?'))+
  ' <a href="#" onclick="return wbEinrichten()">'+esc(__T('Einrichten'))+'</a> · <a href="#" onclick="return wbHinweisWeg()">'+esc(__T('Nein danke'))+'</a>';}
function wbHinweisWeg(){document.getElementById('wbhinweis').style.display='none';
 fetch('/wallbox/hinweis-weg',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}).catch(()=>{});return false;}
function wbEinrichten(){akkAuf('d_energie');setTimeout(()=>{if(window.wbAutoStart)window.wbAutoStart();},400);return wbHinweisWeg();}
let CP_T=null,CP_AUF=false,CPS=null;
function campingStopp(){CP_AUF=false;clearTimeout(CP_T);}
const CP_PHASE={vorheizen:'Vorheizen',pause:'Pause',heizen:'Heizt',morgen:'Morgens heizen',gesperrt:'Heizen pausiert',ende:'Beendet'};
const CP_SPERR={waerme_aus:'Wärme steht auf „aus“',soc_grenze:'Akku-Grenze erreicht – heizt nicht mehr',v12:'Bordnetz-Spannung niedrig – heizt nicht',
 hoechstdauer:'Höchstdauer erreicht – heizt nicht mehr',abweichung_bestaetigen:'Das Auto hat zwischendurch abgeschaltet – mit „Weiter heizen“ geht es weiter',
 fahrzustand_unbekannt:'Das Auto meldet nicht, ob es steht'};
function cpUhr(ms){if(!ms)return '–';const d=new Date(ms);return d.toLocaleTimeString(window.__LANG__==='en'?'en-GB':'de-AT',{hour:'2-digit',minute:'2-digit'});}
function cpZ(v,n){return v==null?'–':Number(v).toLocaleString(window.__LANG__==='en'?'en-GB':'de-DE',{maximumFractionDigits:n||0});}
function campingZeigen(s){const d=document.getElementById('d_camping');
 const da=!!(s.camping&&s.camping.da);d.style.display=da?'':'none';
 const sub=document.getElementById('cp_sub');if(da&&sub)sub.textContent=s.camping.aktiv?__T('läuft gerade'):__T('im Auto schlafen · Wärme, Akku, Weckzeit');}
async function campingLaden(neu){if(neu)CP_AUF=true;if(!CP_AUF)return;clearTimeout(CP_T);
 try{const d=await (await fetch('/camping',{cache:'no-store'})).json();
  if(!d.ok||!d.vorhanden){document.getElementById('cp_status').textContent=d.ok?__T('Dein Panoptes kennt den Camping-Modus noch nicht (ab Version 0.1.16.1).'):'⚠️ '+__T(d.fehler||'');return;}
  campingZeichnen(d.status,d.einstellungen||[]);
 }catch(e){document.getElementById('cp_status').textContent='⚠️ '+e.message;}
 CP_T=setTimeout(()=>campingLaden(false),30000);}
function campingZeichnen(s,set){CPS=s;const an=s.aktiv,probe=s.trockenlauf;const sub=document.getElementById('cp_sub');if(sub)sub.textContent=an?__T('läuft gerade'):__T('im Auto schlafen · Wärme, Akku, Weckzeit');
 const pr=document.getElementById('cp_probe');pr.style.display=probe?'':'none';
 if(probe)pr.innerHTML='🧪 <b>'+esc(__T('Probelauf – es wird noch nicht geheizt.'))+'</b> '+esc(__T('Panoptes rechnet nur durch, was es schalten würde. Wann das Auto wirklich heizt, stellst du in Panoptes ein, nicht hier.'))+' <a href="/panoptes" style="color:var(--cyan)">'+esc(__T('Panoptes-Einstellungen'))+'</a>';
 let t=an?__T('Camping läuft')+(s.seit?' · '+__T('seit')+' '+cpUhr(s.seit):''):__T('Camping ist aus');
 let sm=[];if(an){if(s.phase)sm.push(__T(CP_PHASE[s.phase]||s.phase)+(probe&&s.phase==='heizen'?' ('+__T('Probelauf')+')':''));
  if(s.sperrGrund)sm.push(__T(CP_SPERR[s.sperrGrund]||'Heizen pausiert'));else if(s.naechsterZyklusMs)sm.push(__T('nächster Zyklus')+' '+cpUhr(s.naechsterZyklusMs));
  if(s.sitzheizung)sm.push(__T('nur Sitzheizung'));}
 else if(s.fahrt!=='steht')sm.push(__T('Einschalten nur im Stand (Gang P).'));
 document.getElementById('cp_status').innerHTML=esc(t)+(sm.length?'<small>'+esc(sm.join(' · '))+'</small>':'');
 const b=s.budget,v=s.verbrauch||{},f=[];
 const k=(l,w,kl)=>f.push('<div><span>'+esc(l)+'</span><b>'+esc(w)+'</b>'+(kl?'<small>'+esc(kl)+'</small>':'')+'</div>');
 k(__T('Akku'),s.soc==null?'–':cpZ(s.soc)+' %',s.socGrenze!=null?__T('Grenze')+' '+s.socGrenze+' %':'');
 k(__T('Außen'),s.aussenC==null?'–':cpZ(s.aussenC)+' °C',__T('keine Innentemperatur – das Auto hat dort keinen Fühler'));
 const weck=b&&b.reichtBisWeck===true?__T('reicht bis zur Weckzeit'):b&&b.reichtBisWeck===false?__T('reicht nicht bis zur Weckzeit'):'';
 k(__T('Heizung reicht bis'),an&&b&&b.reichtBisMs?cpUhr(b.reichtBisMs):'–',an&&!b?__T('wird gemessen'):(weck+(b&&b.gestreckt?(weck?' · ':'')+__T('Pausen verlängert'):'')));
 const z=an?(b||s.tabelle):null;
 k(__T('Heizen'),z&&z.intervallMin?__T('alle')+' '+z.intervallMin+' min · '+z.dauerMin+' min':'–',s.tabelle&&s.tabelle.stufe?__T('Stufe')+' '+s.tabelle.stufe:'');
 k(__T('Verbrauch'),v.gemessen?'−'+cpZ(v.prozentProStunde,1)+' %/h':'–',v.gemessen?(v.heizProzentProStunde!=null?__T('davon Heizen')+' '+cpZ(v.heizProzentProStunde,1)+' %/h':__T('gemessen')):__T('wird gemessen'));
 k(__T('Bordnetz'),s.v12==null?'–':cpZ(s.v12,1)+' V','');
 document.getElementById('cp_fakten').innerHTML=f.join('');
 let kn='';
 if(!an)kn+='<button type=button onclick="cpAn(true)">'+esc(probe?__T('Jetzt starten (Probelauf)'):__T('Jetzt starten'))+'</button>';
 else{kn+='<button type=button class=zweit onclick="cpAn(false)">'+esc(__T('Beenden'))+'</button>'+
  ['zu_kalt','passt','zu_warm'].map(a=>'<button type=button class=zweit onclick="cpFeed(\''+a+'\')">'+esc(__T({zu_kalt:'Zu kalt',passt:'Passt',zu_warm:'Zu warm'}[a]))+'</button>').join('');
  if(s.sperrGrund==='abweichung_bestaetigen')kn+='<button type=button onclick="cpWeiter()">'+esc(__T('Weiter heizen'))+'</button>';}
 document.getElementById('cp_knoepfe').innerHTML=kn;
 cpSet(set);cpPlan(s);
 document.getElementById('cp_proto').innerHTML=(s.protokoll||[]).slice().reverse().map(e=>'<div>'+esc(cpUhr(e.zeit))+' · '+esc(e.aktion==='ein'?(e.trockenlauf?__T('würde einschalten'):__T('eingeschaltet'))+': '+__T('Stufe')+' '+(e.stufe??'–')+', '+__T('Gebläse')+' '+(e.geblaese??'–'):(e.trockenlauf?__T('würde ausschalten'):__T('ausgeschaltet')))+(e.ergebnis&&!e.trockenlauf?' – '+esc(e.ergebnis):'')+'</div>').join('')||'<div>'+esc(__T('noch nichts'))+'</div>';}
const CP_NAME={'camping.waerme':'Wärme','camping.socGrenze':'Akku-Untergrenze','camping.weckzeit':'Weckzeit','camping.vorheizenMinuten':'Vorheizen vor dem Schlafen','camping.morgensHeizen':'Zur Weckzeit vorheizen','camping.hoechstdauerStunden':'Höchstens so lange heizen'};
const CP_HILFE={'camping.waerme':'Wie warm es im Auto werden soll. „sparen“ nutzt vor allem die Sitzheizung.','camping.socGrenze':'Darunter heizt Panoptes nicht mehr – damit am Morgen noch Akku zum Fahren da ist.',
 'camping.weckzeit':'Dafür rechnet Panoptes, ob der Akku reicht. Zurücksetzen geht in den Panoptes-Einstellungen.','camping.vorheizenMinuten':'Minuten Heizen direkt beim Einschalten, bevor du dich hinlegst.'};
const CP_WAERME={aus:'aus (nicht heizen)',sparen:'sparen (Sitzheizung)',mild:'mild',warm:'warm',sehr_warm:'sehr warm'};
function cpSet(set){const e=document.getElementById('cp_set');if(e.contains(document.activeElement)&&e.querySelector('[data-dirty]'))return;
 e.innerHTML=set.filter(f=>f.bearbeitbar).map(f=>{const id='cps_'+f.key.split('.')[1],n=__T(CP_NAME[f.key]||f.key),w=f.wert;let inp='';
  if(f.typ==='auswahl')inp='<select id="'+id+'" data-k="'+f.key+'">'+f.optionen.filter(o=>!o.gesperrt).map(o=>'<option value="'+esc(o.wert)+'"'+(o.wert===w?' selected':'')+'>'+esc(__T(CP_WAERME[o.wert]||o.titel))+'</option>').join('')+'</select>';
  else if(f.typ==='bool')inp='<input type=checkbox id="'+id+'" data-k="'+f.key+'"'+(w?' checked':'')+'>';
  else if(f.typ==='zeit')inp='<input type=time id="'+id+'" data-k="'+f.key+'" value="'+esc(w||'')+'">';
  else inp='<input type=number id="'+id+'" data-k="'+f.key+'" value="'+(w??'')+'"'+(f.min!=null?' min='+f.min:'')+(f.max!=null?' max='+f.max:'')+(f.schritt?' step='+f.schritt:'')+'> '+esc(f.einheit||'');
  return '<label><span>'+esc(n)+'</span>'+inp+(CP_HILFE[f.key]?'<small>'+esc(__T(CP_HILFE[f.key]))+'</small>':'')+'</label>';}).join('')+
  '<div><button type=button onclick="cpSpeichern()" class=cpsave>'+esc(__T('Speichern'))+'</button></div>';
 e.querySelectorAll('input,select').forEach(x=>x.addEventListener('input',()=>{x.dataset.dirty=1;}));}
function cpPlan(s){const e=document.getElementById('cp_plan'),ok=s.plan_moeglich;e.className='cpplan'+(ok?'':' aus');
 const g=s.geplant;
 e.innerHTML=(ok?'':'<div style="margin-bottom:8px">🔒 '+esc(__T('Geplanter Start und Ende brauchen Panoptes 0.1.17. Bis dahin: „Jetzt starten“ und „Beenden“. Das Ende kommt nach der eingestellten Höchstdauer (ab 0.1.17: zur Weckzeit plus Nachlauf).'))+'</div>')+
  (g?'<div style="margin-bottom:8px">📅 '+esc(__T('Geplant:'))+' '+(g.start?new Date(g.start).toLocaleString():'–')+(g.ende?' → '+new Date(g.ende).toLocaleString():'')+(g.grund?' · '+esc(g.grund):'')+'</div>':'')+
  '<label>'+esc(__T('Start'))+' <input type=datetime-local id=cp_pstart'+(ok?'':' disabled')+'></label>'+
  '<label>'+esc(__T('Ende'))+' <input type=datetime-local id=cp_pende'+(ok?'':' disabled')+'></label>'+
  '<div class=cpknoepfe><button type=button onclick="cpPlanSenden()"'+(ok?'':' disabled')+'>'+esc(__T('Planen'))+'</button>'+
  (g?'<button type=button class=zweit onclick="cpPlanWeg()">'+esc(__T('Plan löschen'))+'</button>':'')+'</div>';}
async function cpPost(pfad,b){const m=document.getElementById('cp_msg');m.classList.remove('rmsg-laut');m.textContent='⏳ …';
 try{const r=await (await fetch(pfad,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).json();
  if(!r.ok){m.classList.add('rmsg-laut');m.textContent='⚠️ '+__T(r.text||r.grund||'Fehler')+(r.fehler&&typeof r.fehler==='object'?' ('+Object.keys(r.fehler).join(', ')+')':'');return r;}
  m.textContent='✓ '+__T('Erledigt');setTimeout(()=>{if(m.textContent.startsWith('✓'))m.textContent='';},2500);return r;
 }catch(e){m.classList.add('rmsg-laut');m.textContent='⚠️ '+e.message;return null;}}
async function cpAn(an){if(an&&CPS&&!CPS.trockenlauf&&!confirm(__T('Camping starten? Panoptes heizt dann wirklich (Heizweg: ')+CPS.heizweg+').'))return;
 if(!an&&!confirm(__T('Camping beenden?')))return;await cpPost('/camping/an',{an});campingLaden(false);}
async function cpFeed(a){await cpPost('/camping/rueckmeldung',{art:a});campingLaden(false);}
async function cpWeiter(){await cpPost('/camping/weiter',{});campingLaden(false);}
async function cpSpeichern(){const w={};document.querySelectorAll('#cp_set [data-k]').forEach(x=>{const k=x.dataset.k;
  w[k]=x.type==='checkbox'?x.checked:x.type==='number'?(x.value===''?null:Number(x.value)):x.value===''&&x.type==='time'?null:x.value;});
 Object.keys(w).forEach(k=>{if(w[k]===null)delete w[k];});
 const r=await cpPost('/camping/einstellungen',{werte:w});if(r&&r.ok)document.querySelectorAll('#cp_set [data-dirty]').forEach(x=>delete x.dataset.dirty);campingLaden(false);}
function cpIso(v){return v?new Date(v).toISOString():null;}
async function cpPlanSenden(){const s=document.getElementById('cp_pstart').value,e=document.getElementById('cp_pende').value;
 if(!s){document.getElementById('cp_msg').textContent='⚠️ '+__T('Bitte einen Start wählen.');return;}await cpPost('/camping/plan',{start:cpIso(s),ende:cpIso(e)});campingLaden(false);}
async function cpPlanWeg(){await cpPost('/camping/plan',{loeschen:true});campingLaden(false);}
function kacheln(s){campingZeigen(s);wbHinweis(s);zeilen(s);energieRing(s);ladenKachel(s);nachfrageKachel(s);kostenKachel(s);
 const w=document.getElementById('kt_waechter');w.style.display=(document.getElementById('wletztbox').style.display!=='none'||document.getElementById('sentrybox').style.display!=='none')?'':'none';
 const r=document.getElementById('kt_route');r.style.display=(s.planer&&s.planer.an)?'':'none';
 const ks=document.getElementById('d_karte_sub');if(ks)ks.textContent=EINW.kartenquelle==='keine'?__T('keine Kartenquelle gewählt'):EINW.kartenquelle==='community'?__T('Community-Karte'):'OpenStreetMap';}

async function routeLaden(){if(Date.now()-ROUTE_T<30000)return;ROUTE_T=Date.now();
 try{const d=await (await fetch('/planer/route',{cache:'no-store'})).json(), b=document.getElementById('routebox');
  if(!d.an){b.style.display='none';return;}
  if(!d.route){b.style.display='block';b.innerHTML='<small style="color:var(--mut)">'+esc(__T('Noch keine Route im Auto.'))+'</small>';return;}
  routeKosten(d.route);const r=d.route,h=r.minuten?Math.floor(r.minuten/60)+' h '+String(r.minuten%60).padStart(2,'0')+' min':'';
  const st=r.status?(__T(r.status)+(r.status==='Navigation läuft'&&r.stopp!=null?' · '+__T('nächster Ladestopp')+' '+(r.stopp+1):'')):
   (r.abgeholt?__T('vom Auto abgeholt'):__T('liegt bereit – wird in Panoptes ab 0.1.9 angezeigt'));
  b.style.display='block';
  b.innerHTML='<div style="font-weight:700">'+esc(r.titel||__T('Route'))+'</div>'+
   '<div style="color:var(--mut);font-size:13px;margin-top:2px">'+[r.km?Math.round(r.km)+' km':'',h,
    r.stopps+' '+__T(r.stopps===1?'Ladestopp':'Ladestopps'),r.soc_ankunft!=null?__T('Ankunft')+' '+r.soc_ankunft+' %':''].filter(Boolean).map(esc).join(' · ')+'</div>'+
   '<div style="font-size:13px;margin-top:4px">🚗 '+esc(st)+'</div>'+(d.fehler?'<small style="color:#FFC266">⚠️ '+esc(d.fehler)+'</small>':'');
 }catch(e){}}

// Meine Ladekarten: dieselbe Liste wie auf /ev/ mit Login (beim Planer gespeichert, nur WELCHE Karten)
let KARTEN=null;
async function kartenLaden(){const l=document.getElementById('kartenliste'),m=document.getElementById('kartenmsg');
 m.textContent=__T('⏳ Frage den Planer …');
 try{const d=await (await fetch('/karten',{cache:'no-store'})).json();KARTEN=d;
  if(!d.tarife){m.textContent='⚠️ '+(d.fehler||'');return;}
  if(d.meine===null&&d.an){m.textContent=__T('Kommt bald: Der Planer kann Ladekarten noch nicht speichern.');}
  else if(d.fehler){m.textContent='⚠️ '+__T(d.fehler);}
  else if(!d.an){m.textContent=__T('Zum Speichern erst mit dem Routenplaner verbinden (Einstellungen → Extras).');}
  else m.textContent=__T('Ladesäulen auf der Karte zeigen dann den Preis deiner Karte, der Planer bevorzugt passende Ladestopps.');
  const meine=new Set(d.meine||[]),aus=!(d.an&&d.meine!==null);
  l.innerHTML=d.tarife.map(t=>'<label style="display:flex;gap:8px;align-items:center;margin:3px 0"><input type=checkbox class=karte value="'+t.id+'"'+
   (meine.has(t.id)?' checked':'')+(aus?' disabled':'')+'> '+esc(t.msp)+' · '+esc(t.name)+'</label>').join('')+
   (aus?'':'<button type=button onclick="kartenSpeichern()" style="margin-top:8px;background:#B5F23D;color:#1D2A00;font-weight:700;border:0;border-radius:10px;padding:8px 14px;cursor:pointer">'+esc(__T('Speichern'))+'</button>');
  kartenSumme();
 }catch(e){m.textContent='⚠️ '+e;}}
function kartenSumme(){const n=(KARTEN&&KARTEN.meine||[]).length;
 document.getElementById('kartensum').textContent=n?'· '+n+' '+__T(n===1?'Karte':'Karten'):'';}
async function kartenSpeichern(){const m=document.getElementById('kartenmsg');
 const ids=[...document.querySelectorAll('.karte:checked')].map(x=>+x.value);
 m.textContent=__T('⏳ Speichere …');
 try{const r=await (await fetch('/karten',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({karten:ids})})).json();
  if(!r.ok){m.textContent='⚠️ '+r.error;return;}
  KARTEN.meine=r.meine;kartenSumme();m.textContent='✅ '+__T('Gespeichert — gilt auch auf /ev/ und im Planer.');
 }catch(e){m.textContent='⚠️ '+e;}}

// 3D-Auto wie in Panoptes (gemeinsame eigene Modelle). Faellt still auf Foto/Silhouette zurueck.
const AUTO3D={ok:null,farbe:null,lack:[],r:null,grund:'',still:false,wieder:0};
function auto3dNochmal(){AUTO3D.ok=null;AUTO3D.lack=[];AUTO3D.grund='';document.getElementById('car').dataset.p='';load();}
async function auto3d(car,s){AUTO3D.ok='laedt';
 car.dataset.p='laedt';car.innerHTML='<div class=wrap><div class=ph>⏳ '+__T('3D-Modell wird geladen …')+'</div></div>';
 try{const i=await (await fetch('/modell3d/info',{cache:'no-store'})).json();
  if(!i.verfuegbar)throw {grund:i.grund||'',still:!!i.still};
  if(!window.WebGLRenderingContext)throw {grund:__T('Dieser Browser kann kein WebGL'),still:false};
  const THREE=await import('three');
  const {GLTFLoader}=await import('/static/three/examples/jsm/loaders/GLTFLoader.js');
  const {DRACOLoader}=await import('/static/three/examples/jsm/loaders/DRACOLoader.js');
  car.dataset.p='3d';
  car.innerHTML='<div class=wrap><canvas id=auto3d style="width:100%;max-width:560px;height:250px;display:block"></canvas>'+
   '<div class=hint id=laedt3d>⏳ '+__T('3D-Modell wird geladen …')+'</div>'+
   '<div class=vehicle-caption><strong>'+esc(s.model||i.name)+'</strong><span>3D: '+esc(__T(i.license||''))+
   ' · <a href="/about#lizenzen" style="color:inherit" title="'+esc(i.attribution||'')+'">'+esc(__T('Lizenz'))+'</a></span></div>'+
   '<div class=lackwahl>'+(i.farben||[]).map(f=>'<button type=button title="'+esc(f.name)+'" data-farbe="'+esc(f.hex)+
    '" style="background:'+esc(f.hex)+'"></button>').join('')+'</div>'+
   '<div class=hint><button type=button onclick="chooseCarPhoto()">📷 '+__T('Eigenes Autofoto hinzufügen')+'</button></div></div>';
  const cv=document.getElementById('auto3d'),r=new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:true});
  r.setPixelRatio(Math.min(2,window.devicePixelRatio||1));
  const sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(30,1,0.1,100);
  sc.add(new THREE.HemisphereLight(0xeaf6f8,0x0a2238,2.2));const dl=new THREE.DirectionalLight(0xffffff,2.4);dl.position.set(4,6,5);sc.add(dl);
  const dr=new DRACOLoader();dr.setDecoderPath('/static/three/examples/jsm/libs/draco/gltf/');
  const lo=new GLTFLoader();lo.setDRACOLoader(dr);
  const g=await lo.loadAsync('/modell3d/datei');const auto=g.scene;
  auto.traverse(o=>{if(o.isMesh){const n=((o.name||'')+' '+((o.material&&o.material.name)||'')).toLowerCase();
   if(n.includes(i.paint)){o.material=o.material.clone();AUTO3D.lack.push(o.material);}}});
  const box=new THREE.Box3().setFromObject(auto),gr=box.getSize(new THREE.Vector3()),mi=box.getCenter(new THREE.Vector3());
  auto.position.sub(mi);const pivot=new THREE.Group();pivot.add(auto);pivot.rotation.y=Math.PI;sc.add(pivot);   // Front der Modelle zeigt nach -Z: von vorn beginnen
  const lang=Math.max(gr.x,gr.z);cam.position.set(lang*1.15,lang*0.42,lang*1.15);cam.lookAt(0,-gr.y*0.05,0);
  const farbe=hex=>{AUTO3D.lack.forEach(m=>m.color&&m.color.set(hex));};
  farbe(i.farbe||((i.farben||[])[0]||{}).hex||'#E8E8EC');
  car.querySelectorAll('[data-farbe]').forEach(b=>b.onclick=async()=>{farbe(b.dataset.farbe);
   try{await fetch('/modell3d/farbe',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({farbe:b.dataset.farbe})});}catch(e){}});
  const groesse=()=>{const w=cv.clientWidth||520,h=cv.clientHeight||250;r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();};
  groesse();window.addEventListener('resize',groesse);
  r.setAnimationLoop(()=>{if(document.hidden)return;pivot.rotation.y+=0.004;r.render(sc,cam);});
  const l3=document.getElementById('laedt3d');if(l3)l3.remove();
  AUTO3D.ok=true;
 }catch(e){AUTO3D.ok=false;AUTO3D.still=!!(e&&e.still);
  AUTO3D.grund=(e&&e.grund!==undefined)?e.grund:(__T('Laden fehlgeschlagen')+(e&&e.message?' ('+e.message+')':''));
  if(!AUTO3D.still){console.warn('3D-Modell nicht geladen:',e);
   if(!AUTO3D.wieder){AUTO3D.wieder=1;setTimeout(auto3dNochmal,60000);}}   // ein zweiter Versuch von selbst
  document.getElementById('car').dataset.p='';load();}}

// Klick auf ein Saeulensymbol der Karte: eigene Infos der naechsten Saeule (<120 m), sonst OSM-Angaben
function klickSaeule(e){
 if(!window.OSM_SAEULEN||!window.GL_KARTE) return;
 const g=GL_KARTE.getMaplibreMap(), p=g.project([e.latlng.lng,e.latlng.lat]);
 const live=g.getLayer('chargers-live')?g.queryRenderedFeatures([[p.x-9,p.y-9],[p.x+9,p.y+9]],{layers:['chargers-live']})[0]:null;
 if(live){const q=live.properties||{},r=LIVE_ROH[q.id]||{},pm=r.preis_meine;
  const preis=pm&&pm.preis_kwh!=null?(pm.karte||__T('Deine Karte'))+': '+__G(pm.preis_kwh)+'/kWh':'';
  L.popup().setLatLng([e.latlng.lat,e.latlng.lng])
  .setContent('<b>'+esc(r.name||'Ladesäule')+'</b><br>'+esc(q.lbl||'')+(preis?'<br>💳 '+esc(preis):'')+
   (r.karte_hinweis?'<br><small>'+esc(r.karte_hinweis)+'</small>':'')+
   (q.zustand!=='unbekannt'&&r.live_quelle?'<br><small>Live · '+esc(ecText(r.live_quelle))+'</small>':'')).openOn(MAP);return;}
 let f=g.queryRenderedFeatures([[p.x-9,p.y-9],[p.x+9,p.y+9]],{layers:['chargers']})[0];
 if(!f){let d0=24*24;g.queryRenderedFeatures({layers:['chargers']}).forEach(x=>{const q=g.project(x.geometry.coordinates),
   d=(q.x-p.x)**2+(q.y-p.y)**2;if(d<d0){d0=d;f=x;}});}
 if(!f) return;
 const c=f.geometry.coordinates,pos=[c[1],c[0]],pr=f.properties||{};
 let best=null,ab=1e9;MK_CHG.forEach(mk=>{const d=MAP.distance(pos,mk.getLatLng());if(d<ab){ab=d;best=mk;}});
 const html=(best&&ab<120)?best.getPopup().getContent():'<b>'+esc(pr.op||'Ladesäule')+'</b>'+(pr.lbl?'<br>'+esc(pr.lbl):'');
 L.popup().setLatLng(pos).setContent(html).openOn(MAP);
}

// --- Leaflet-Karte: dein Auto + die Ladesaeulen auf EINER Karte ---
let MAP=null, MK_CAR=null, MK_CHG=[];
function zeichneKarte(s){
 if(!s.latitude||!s.longitude||typeof L==='undefined') return;
 const pos=[s.latitude,s.longitude];
 if(!MAP){
  if(EINW.kartenquelle==='keine'){const el=document.getElementById('lmap');if(!el.dataset.wahl){el.dataset.wahl=1;karteWahl(el);}return;}
  MAP=L.map('lmap',{zoomControl:true,attributionControl:true,scrollWheelZoom:false}).setView(pos,13);
  basiskarte(MAP);
 }
 const ic=L.divIcon({className:'',html:'<div class=mk-car></div>',iconSize:[22,22],iconAnchor:[11,11]});
 if(!MK_CAR){MK_CAR=L.marker(pos,{icon:ic,zIndexOffset:1000}).addTo(MAP).bindPopup('<b>Dein Auto</b>');}
 else{MK_CAR.setLatLng(pos);}
 const key=JSON.stringify((s.chargers||[]).map(c=>c.lat+','+c.lon));
 if(MAP._k!==key){
  MAP._k=key; MK_CHG.forEach(m=>{if(MAP.hasLayer(m))MAP.removeLayer(m);}); MK_CHG=[];
  const ic2=L.divIcon({className:'',html:'<div class=mk-chg>⚡</div>',iconSize:[18,18],iconAnchor:[9,9]});
  (s.chargers||[]).forEach(c=>{
   const d=[c.operator,c.sockets,(c.kw?c.kw+' kW':''),(c.eur_kwh?__G(c.eur_kwh)+'/kWh':'')].filter(Boolean).join(' · ');
   const mk=L.marker([c.lat,c.lon],{icon:ic2})
    .bindPopup('<b>'+esc(c.name)+'</b>'+(d?'<br>'+esc(d):'')+'<br>'+c.km+__T(' km entfernt'));
   if(!window.OSM_SAEULEN) mk.addTo(MAP);       // sonst zeigt die Karte die Saeulen selbst
   MK_CHG.push(mk);
  });
  if(MK_CHG.length){MAP.fitBounds(L.featureGroup(MK_CHG.concat([MK_CAR])).getBounds().pad(0.15));}
 }
}

// --- Benachrichtigungen: entstehen im Browser, verlassen den Rechner NICHT ---
let LETZTER = {};                       // vorheriger Zustand, um Wechsel zu erkennen
// @@ABFRAGE_JS@@
let LAST_STATE=null, LAST_OK=0, LAST_LATENCY=0, DATA_TS=0;
const TAKT_WAHL=[1,2,5,10,15,30,0];
function taktText(m){return m?(window.__LANG__==='en'?'every '+m+' min':'alle '+m+' min'):__T('nur manuell');}
function taktFuellen(a){
 ['taktpark','taktfahrt'].forEach(function(id,i){const el=document.getElementById(id);
  if(!el.options.length)el.innerHTML=TAKT_WAHL.map(m=>'<option value="'+m+'">'+taktText(m)+'</option>').join('');
  if(document.activeElement!==el)el.value=String(i?a.fahrt:a.geparkt);});
 document.getElementById('taktheute').textContent=(window.__LANG__==='en'?'Queries to the car today: ':'Heute ans Auto gefragt: ')+a.heute+'×';}
function taktUm(e){e.stopPropagation();const b=document.getElementById('taktbox');b.style.display=b.style.display==='none'?'block':'none';}
document.addEventListener('click',function(){const b=document.getElementById('taktbox');if(b)b.style.display='none';});
async function taktSpeichern(){
 try{const r=await fetch('/abfrage',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(
  {geparkt:parseInt(document.getElementById('taktpark').value,10),fahrt:parseInt(document.getElementById('taktfahrt').value,10)})});
  const d=await r.json();if(d.abfrage)taktFuellen(d.abfrage);}catch(e){}
 ABF.plane();}
function altBand(age,uhr){const b=document.getElementById('altband');if(!b)return;
 // Veraltet = aelter als 15 min UND aelter als das Doppelte des eingestellten Takts (bei „nur manuell“ ist Alter normal: nur „Stand“ im Kopf)
 const a=LAST_STATE&&LAST_STATE.abfrage,takt=a&&a.takt_s?a.takt_s:null,manuell=!!(a&&a.takt_s==null&&LAST_STATE.panoptes_an&&!a.pausiert);
 const alt=!manuell&&age>Math.max(900,2*(takt||0));
 document.body.classList.toggle('datenalt',alt);
 if(!alt){b.style.display='none';return;}
 const h=age>=7200?Math.round(age/3600)+' h':Math.round(age/60)+' min',en=window.__LANG__==='en';
 b.style.display='';b.textContent='⚠️ '+__T('Die Werte sind veraltet')+' – '+__T('Stand')+' '+uhr+' ('+(en?h+' ago':__T('vor')+' '+h)+'). '+__T('Das Auto meldet sich gerade nicht oder ist nicht erreichbar.');}
function freshness(){
 const e=document.getElementById('fresh');if(!e)return;
 if(!LAST_OK){e.textContent=__T('noch nicht aktualisiert');return;}
 if(!DATA_TS){e.textContent=__T('noch keine Daten vom Auto')+(window.__QUELLE__?' · '+window.__QUELLE__:'');return;}
 const age=Math.max(0,Math.round((Date.now()-(DATA_TS||LAST_OK))/1000)), en=window.__LANG__==='en';
 const uhr=new Date(DATA_TS).toLocaleTimeString(en?'en-GB':'de-AT',{hour:'2-digit',minute:'2-digit'}),
  alt=age<2?__T('gerade eben'):(age<120?(en?age+' s ago':'vor '+age+' s'):(en?Math.round(age/60)+' min ago':'vor '+Math.round(age/60)+' min'))+(age>=900?' ('+__T('Stand')+' '+uhr+')':'');
 altBand(age,uhr);
 const a=LAST_STATE&&LAST_STATE.panoptes_an&&LAST_STATE.abfrage;
 e.textContent=alt+(a&&a.takt_s==null&&!a.pausiert?' · '+__T('nur manuell'):'')+' · '+LAST_LATENCY+' ms'+
  (window.__QUELLE__?' · '+window.__QUELLE__:'');
}
function melden(titel, text){
 try{ if(window.Notification && Notification.permission==='granted'){
   new Notification(titel, {body:text, icon:'/photo', tag:'evcockpit'});
 }}catch(e){}
}
function glockeAn(){ return localStorage.getItem('evc_melden')==='1'
                     && window.Notification && Notification.permission==='granted'; }
function glockeMalen(){
 const g=document.getElementById('glocke'); if(!g) return;
 const an=glockeAn(); g.textContent=an?'🔔':'🔕'; g.classList.toggle('an',an);
 g.title = an ? 'Meldet, wenn das Laden fertig ist (nur solange diese Seite offen ist)'
              : 'Benachrichtigen, wenn das Laden fertig ist';
}
async function glockeUm(){
 if(!window.Notification){ alert('Dein Browser kann keine Benachrichtigungen.'); return; }
 if(localStorage.getItem('evc_melden')==='1'){        // ausschalten
   localStorage.setItem('evc_melden','0'); glockeMalen(); return;
 }
 let p = Notification.permission;
 if(p!=='granted') p = await Notification.requestPermission();
 if(p==='granted'){ localStorage.setItem('evc_melden','1'); glockeMalen();
   melden('Benachrichtigungen an', 'Du bekommst Bescheid, wenn das Laden fertig ist.');
 } else {
   alert('Dein Browser hat Benachrichtigungen für diese Seite blockiert. '
       + 'Du kannst das im Schloss-Symbol neben der Adresse wieder erlauben.');
 }
}
function meldeWenn(s){
 const alt = LETZTER; LETZTER = {charging:s.charging, locked:s.locked, plugged:s.plugged, soc:s.soc};
 if(!glockeAn() || !alt.charging) return;              // erster Durchlauf: nur merken
 // fertig geladen: hat geladen, laedt nicht mehr, haengt noch am Kabel
 if(alt.charging==='ON' && s.charging==='OFF' && s.plugged==='ON'){
   melden(__T('🔌 Laden beendet'), __T('Dein Auto ist bei ') + Math.round(s.soc||0) + __T(' % — Kabel kann raus.'));
 }
 // Auto war verriegelt und ist es ploetzlich nicht mehr
 if(alt.locked==='ON' && s.locked==='OFF'){
   melden('🔓 Auto ist aufgesperrt', 'Es war eben noch zugesperrt.');
 }
}
const ABF=evcAbfrage({abstand:()=>5000,      // nur der lokale Zwischenspeicher; wie oft das Auto gefragt wird, steht unter ⏱
 start(){const b=document.getElementById('refreshbtn');if(b){b.disabled=true;b.textContent='…';}},
 ende(){const b=document.getElementById('refreshbtn');if(b){b.disabled=false;b.textContent='↻';}},
 fehler(ex){const e=document.getElementById('err');e.style.display='block';e.textContent='⚠️ '+__T('Aktualisierung fehlgeschlagen')+': '+ex.message;},
 daten:zeigeDaten});
function load(){return ABF.hole();}
function zeigeDaten(s,latenz){
 LAST_STATE=s;window.__QUELLE__=s.quelle||'';LAST_OK=Date.now();DATA_TS=s.daten_alter_s!=null?Date.now()-s.daten_alter_s*1000:0;LAST_LATENCY=latenz;
 document.getElementById('taktbtn').style.display=s.panoptes_an?'':'none';if(s.panoptes_an&&s.abfrage)taktFuellen(s.abfrage);freshness();
 document.getElementById('dot').className='dot'+(s.online==='ON'?'':' off');
 document.getElementById('onl').textContent=s.online==='ON'?'ONLINE':'SCHLÄFT';
 const e=document.getElementById('err');
 if(s._err){e.style.display='block';e.textContent='⚠️ '+s._err;}else{e.style.display='none';}
 let soc=parseFloat(s.soc); if(isNaN(soc))soc=0;
 document.getElementById('soc').textContent=s.soc!=null?Math.round(s.soc):'–';
 document.getElementById('arc').style.strokeDashoffset=C-(C*soc/100);
 document.getElementById('range').textContent=nv(s.real_range_km);
 document.getElementById('bydrange').textContent=s.range_km!=null?Math.round(s.range_km):'–';
 document.getElementById('odo').textContent=s.odometer!=null?Math.round(s.odometer).toLocaleString('de'):'–';
 document.getElementById('tout').textContent=nv(s.temp_out);
 document.getElementById('cons').textContent=s.consumption_avg!=null?(Math.round(s.consumption_avg*10)/10):'–';
 document.getElementById('tyre').textContent=s.tyre_fl!=null?__Z(s.tyre_fl/100,1):'–';
 // ehrlich statt blossem Strich: was fehlt, und warum
 document.getElementById('conshint').style.display=s.consumption_avg==null?'block':'none';
 document.getElementById('rangehint').style.display=(s.real_range_km==null&&s.soc!=null)?'block':'none';
 // Reifen-Ampel — nur wenn der Nutzer einen Sollwert eingetragen hat
 const tm=document.getElementById('tyremsg');
 if(!s.reifen&&s.tyre_fl==null&&s.soc!=null){tm.style.display='block';tm.style.color='var(--mut)';tm.textContent=__T('liefert diese Datenquelle nicht');}
 else if(s.reifen){tm.style.color='';tm.style.display='block';tm.textContent=s.reifen.text;
  tm.style.color = s.reifen.stufe==='rot' ? '#FF8A6B' : (s.reifen.stufe==='gelb' ? '#FFC266' : '#B5F23D');
  document.getElementById('tyrebox').style.borderColor =
    s.reifen.stufe==='rot' ? 'rgba(255,138,107,.55)' : (s.reifen.stufe==='gelb' ? 'rgba(255,194,102,.45)' : 'var(--line)');
 } else {tm.style.display='none';}
 // Laeuft die Klima? Das Auto meldet nur AN/AUS (kein "heizt gerade") -> beide Pills markieren
 const an=(s.klima_on==='ON');
 document.querySelector('.pill.heat').classList.toggle('on',an);
 document.querySelector('.pill.cool').classList.toggle('on',an);
 document.querySelector('.pill.batt').classList.toggle('on',s.battery_heat==='ON');
 if(s._msg&&!document.getElementById('msg').dataset.hold)document.getElementById('msg').textContent=s._msg;
 if(s._msg&&!document.getElementById('msg').dataset.hold){const m2=document.getElementById('schnellmsg');if(m2){m2.textContent=s._msg;m2.style.display='';}}
 if(s.geheim_warnung&&!document.getElementById('geheimwarn')){const w=document.createElement('div');w.id='geheimwarn';
  w.style.cssText='margin:10px 0;padding:10px 14px;border:1px solid rgba(255,194,102,.4);border-radius:12px;font-size:13px;color:#FFC266';
  w.textContent='🔐 '+__T(s.geheim_warnung);const z=document.getElementById('overview');if(z)z.parentNode.insertBefore(w,z);}
 // Fehlt ein Wert, ist er UNBEKANNT - nie "Nein" daraus machen (Alfred, 21.10.: "Verriegelt: Nein" bei verriegeltem Auto)
 const ynq=(id,v,an,ja,nein,warn)=>{if(v==null||v===''){const e=document.getElementById(id);if(e){e.textContent='–';e.className='no';
   e.title=__T('gerade unbekannt');}return;}yn(id,an,ja,nein,warn);const e=document.getElementById(id);if(e)e.title='';};
 ynq('s_door',s.doors_open,s.doors_open!=='ON','zu','OFFEN',true);
 ynq('s_win',s.windows_open,s.windows_open!=='ON','zu','OFFEN',true);
 const FEHLT=s.fehlt||[],FID={doors_open:'s_door',windows_open:'s_win',plugged:'s_plug'};
 FEHLT.forEach(k=>{const e=document.getElementById(FID[k]);if(e){e.textContent='–';e.className='no';e.title=__T('liefert Panoptes nicht');}});
 const fh=document.getElementById('fehlthint');fh.style.display=FEHLT.length?'block':'none';
 if(FEHLT.length){const N={doors_open:'Türen',windows_open:'Fenster',plugged:'Angesteckt',klima_on:'Klima',charge_remaining:'Restzeit',battery_heat:'Akkuheizung'};
  fh.textContent=__T('Liefert Panoptes gerade nicht')+': '+FEHLT.filter(k=>N[k]).map(k=>__T(N[k])).join(', ');}
 document.getElementById('s_gear').textContent=nv(s.gear);document.getElementById('s_gear').className='cm';
 // Eigenes Foto? Sonst gezeichnete Silhouette + Hinweis, dass man sein Auto einsetzen kann.
 const car=document.getElementById('car'), pk=s.photo||('sil:'+(s.silhouette||'klein'));
 const mit3d=!s.photo&&AUTO3D.ok!==false;
 if(mit3d&&AUTO3D.ok===null)auto3d(car,s);
 if(!mit3d&&car.dataset.p!==pk){car.dataset.p=pk;
  const model=esc(s.model||'Elektrofahrzeug');
  const caption='<div class=vehicle-caption><strong>'+model+'</strong><span>'+__T('Rechtlich neutrale Silhouette')+'</span></div>';
  if(s.photo){car.innerHTML='<div class=wrap><img src="'+esc(s.photo)+'" alt="'+model+'">'+caption+'</div>';}
  else{car.innerHTML='<div class=wrap>'+(SIL[s.silhouette]||SIL.klein)+caption+
   (AUTO3D.ok===false&&!AUTO3D.still?'<div class=hint style="opacity:.85">⚠️ '+__T('3D-Modell nicht geladen')+
    (AUTO3D.grund?': '+esc(AUTO3D.grund):'')+' <button type=button onclick="auto3dNochmal()">↻ '+__T('Erneut versuchen')+'</button></div>':'')+
   '<div class=hint><button type=button onclick="chooseCarPhoto()">📷 '+__T('Eigenes Autofoto hinzufügen')+'</button></div></div>';}}
 if(s.lan_url){document.getElementById('lanhint').style.display='block';
  document.getElementById('lanurl').textContent=s.lan_url;
  const q=document.getElementById('lanqr'); if(q&&!q.getAttribute('src')) q.src='/zugang/qr';}
 // Lade-Ansicht: nur wenn das Kabel dran ist
 const angesteckt = (s.plugged==='ON' || s.charging==='ON');
 document.getElementById('ladebox').style.display = angesteckt ? 'block' : 'none';
 if(angesteckt){
  const kw = (s.charge_power!=null) ? Math.abs(s.charge_power) : null;
  document.getElementById('l_kw').textContent = kw!=null ? (Math.round(kw*10)/10).toString().replace('.',',') : '–';
  // grob einordnen, was da passiert — hilft mehr als die nackte Zahl
  let art = __T('angesteckt, lädt nicht');
  if(s.charging==='ON'){
   art = kw==null ? __T('lädt') : (kw>=50 ? __T('Schnellladen') : (kw>=7 ? __T('Wallbox-Tempo') : __T('langsam (Steckdose?)')));
  }
  document.getElementById('l_art').textContent = art;
  document.getElementById('l_rest').textContent =
    (s.charging==='ON' && s.charge_remaining) ? s.charge_remaining : '–';
  if(s.price_now!=null){
   document.getElementById('l_preisbox').style.display='';
   document.getElementById('l_preis').textContent=__Z(s.price_now,2);
  }
 }
 // Nur die Knöpfe zeigen, die der Nutzer angehakt hat (und die das Auto kann)
 const F=s.features||{};
 const zeig=(id,an)=>{const e=document.getElementById(id); if(e) e.style.display=an?'':'none';};
 if(Object.keys(F).length){
  document.querySelectorAll('.pill.heat,.pill.cool').forEach(e=>e.style.display=F.klima?'':'none');
  zeig('p_batt',F.batt); zeig('p_lock',F.lock);
  zeig('seatbox',F.seat); zeig('ventbox',F.seatvent);
  const hy=!!s.handy_an;
  zeig('sq_lock',F.lock||hy); zeig('sq_heat',F.klima||hy);
  zeig('sq_setup',!!s.panoptes_an&&!hy);
  zeig('schnell',!!(F.lock||F.klima||s.panoptes_an));
  if(s.panoptes_an&&!hy&&HANDY_OK===undefined){HANDY_OK=null;fetch('/panoptes/handy/pruefen',{method:'POST',body:'{}'}).then(r=>r.json()).then(r=>{HANDY_OK=r.vorhanden;handyKnopf();}).catch(()=>{HANDY_OK=undefined;});}
  handyKnopf();
  const ex=document.getElementById('extras');
  if(ex) ex.style.display=F.lock?'':'none';
 }
 // Update-Hinweis (nur wenn angehakt UND es wirklich was Neues gibt)
 if(s.update){document.getElementById('updbar').style.display='block';
  document.getElementById('updver').textContent=s.update.version;
  document.getElementById('updwas').textContent=s.update.was_neu||'';
  document.getElementById('updlink').href=s.update.url;}
 // PV aus Home Assistant
 if(s.pv_watt!=null||s.pv_err){
  document.getElementById('pvbox').style.display='block';
  if(s.pv_watt!=null){document.getElementById('pvw').textContent=s.pv_watt.toLocaleString('de');
   document.getElementById('pvsrc').textContent=s.pv_name||'';}
  const pe=document.getElementById('pverr');
  if(s.pv_err){pe.style.display='block';pe.textContent='⚠️ '+s.pv_err;}else{pe.style.display='none';}
 }
 // Ladesaeulen
 if(s.chargers&&s.chargers.length){
  document.getElementById('chgbox').style.display='block';
  document.getElementById('chgsrc').textContent=ecText(s.charger_source||'OpenStreetMap');
  ecKasten('ec_liste',s.chargers.some(c=>ecHat(c.source)));
  const k=JSON.stringify(s.chargers), box=document.getElementById('chglist');
  if(box.dataset.k!==k){box.dataset.k=k;
   box.innerHTML=s.chargers.map(c=>{
    const d=[c.operator,c.sockets,(c.kw?c.kw+' kW':''),(c.n?c.n+'x':''),(c.eur_kwh?__G(c.eur_kwh)+'/kWh':''),(ecHat(c.source)?EC_QUELLE:'')].filter(Boolean).join(' · ');
    return '<div class=chg><div><div class=nm>'+
      '<a href="https://www.openstreetmap.org/?mlat='+c.lat+'&mlon='+c.lon+'#map=17/'+c.lat+'/'+c.lon+'" target="_blank" rel="noopener">'+
      esc(c.name)+'</a></div>'+(d?'<div class=sub>'+esc(d)+'</div>':'')+'</div><div class=km>'+c.km+' km</div></div>';
   }).join('');}
 }
 const pl=document.getElementById('panoptes-link');if(pl)pl.style.display=s.panoptes_an?'inline-block':'none';
 // Routenplaner
 document.getElementById('routesect').style.display='block';
 if(s.planer&&s.planer.an){
  document.getElementById('planerbox').style.display='block';
  routeLaden();
  const p=s.planer, t=[], vor=ts=>Math.max(0,Math.round((Date.now()/1000-ts)/60));
  if(p.soc!=null) t.push(__T('Akku an den Planer gemeldet: ')+p.soc+' % ('+__T('vor ')+vor(p.soc_t)+' min)');
  if(p.panoptes) t.push(__T('Panoptes im Auto meldet Akku und Verbrauch selbst.'));
  if(p.fahrten) t.push(__T('Verbrauch aus ')+p.fahrten+__T(' Fahrt(en) gelernt, Faktor ')+(p.fahrt_letzte?p.fahrt_letzte.faktor:'–'));
  if(p.fehler) t.push('⚠️ '+p.fehler);
  document.getElementById('planerstat').textContent=t.length?t.join(' · '):__T('Verbunden. Der Akkuwert wird gemeldet, sobald das Auto wach ist.');
 }
 // Waechter
 document.getElementById('aufnbox').style.display=s.panoptes_an?'block':'none';
 wletzt(s);
 kacheln(s);
 document.getElementById('fbbox').style.display=s.panoptes_an?'block':'none';
 if(s.sentry_on&&!s.panoptes_an){
  document.getElementById('sentrybox').style.display='block';
  const e=document.getElementById('s_err');
  if(s.sentry_err){e.style.display='block';e.textContent='⚠️ '+s.sentry_err;}else{e.style.display='none';}
  if(s.sentry_img){const im=document.getElementById('s_img');im.style.display='block';
   if(im.dataset.f!==s.sentry_file){im.dataset.f=s.sentry_file;im.src='/sentry.jpg?t='+Date.now();}
   document.getElementById('s_time').textContent=s.sentry_time||'';}
 }
 // Strompreis (nur wenn eingeschaltet; aus = es wird auch nichts abgerufen)
 preisSchalter(s);
 if(!s.show_price){document.getElementById('pricebox').style.display='none';document.getElementById('l_preisbox').style.display='none';}
 else if(s.price_bars&&s.price_bars.length){
  document.getElementById('pricebox').style.display='block';
  document.getElementById('p_now').textContent=s.price_now!=null?__Z(s.price_now,2):'–';
  document.getElementById('p_cheap').textContent=__Z(s.price_cheap_ct,2);
  document.getElementById('p_cheapt').textContent=s.price_cheap_time;
  document.getElementById('p_max').textContent=__Z(s.price_max_ct,2);
  document.getElementById('p_zone').textContent=s.price_zone||'–';
  document.getElementById('p_src').textContent=s.price_src||'–';
  // CC-BY-Lizenz der Datenquelle sichtbar machen (Namensnennung ist Pflicht)
  document.getElementById('p_lic').textContent=s.price_lic?(' · '+s.price_lic):'';
  const key=JSON.stringify(s.price_bars), box=document.getElementById('bars');
  if(box.dataset.k!==key){box.dataset.k=key;
   const mx=Math.max(...s.price_bars.map(b=>Math.abs(b.ct)),0.1);
   box.innerHTML=s.price_bars.map(b=>{
    const h=Math.max(3,Math.round(Math.abs(b.ct)/mx*72));
    const cls='bar'+(b.now?' now':'')+(b.cheap&&!b.now?' cheap':'');
    const tag=(b.now||b.cheap)?'<span class=t>'+__Z(b.ct)+'</span>':'';
    return '<div class="'+cls+'" title="'+b.h+__T(' Uhr: ')+__Z(b.ct,2)+' ct/kWh">'+tag+
           '<i style="height:'+h+'px"></i><b>'+b.h+'</b></div>';}).join('');}
 }
 zeichneKarte(s);
 meldeWenn(s);
}
function preisSchalter(s){const e=document.getElementById('preisschalter');e.style.display='';
 e.innerHTML=s.show_price?('<a href="#" onclick="return preisUm(false)">'+__T('Börsenpreis ausblenden')+'</a>'+((s.price_bars&&s.price_bars.length)?'':' <span class=rmut>· '+__T('wird geladen …')+'</span>'))
  :'<a href="#" onclick="return preisUm(true)">💶 '+__T('Ich habe einen dynamischen Stromtarif – Börsenpreis anzeigen')+'</a>';}
async function preisUm(an){try{await fetch('/preis',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({an:an})});}catch(e){}
 load();if(an)setTimeout(load,4000);return false;}
function manualRefresh(){ABF.jetzt();}
let HANDY_OK;
function handyKnopf(){const b=document.getElementById('sq_setup');if(!b)return;
 const alt=HANDY_OK===false;b.disabled=alt;b.style.opacity=alt?'.5':'';
 b.title=alt?__T('Braucht Panoptes ab 0.1.19.1'):__T('Einmal koppeln, damit das Cockpit über Panoptes zusperren und vorheizen darf.');}
async function handyKoppeln(){
 const m=document.getElementById('schnellmsg');m.style.display='';m.textContent='⏳ …';
 try{const r=await (await fetch('/panoptes/handy/anfrage',{method:'POST',body:'{}'})).json();
  if(!r.ok){m.textContent='⚠️ '+r.error;return;}
  m.textContent='🔗 '+__T('In Panoptes (Telegram, Web oder Auto-Display) erlauben. Prüfzahl:')+' '+r.pruefzahl;
  for(let i=0;i<65;i++){await new Promise(z=>setTimeout(z,2000));
   const s=await (await fetch('/panoptes/handy/status',{method:'POST',body:'{}'})).json();
   if(s.status==='erlaubt'){m.textContent='✅ '+__T('Gekoppelt. Zusperren und Vorheizen gehen jetzt über Panoptes.');manualRefresh();return;}
   if(s.status!=='wartet'){m.textContent='⚠️ '+(s.error||'');return;}}
 }catch(e){m.textContent='⚠️ '+e;}}
function zusperren(){
 if(confirm('Auto wirklich zusperren?')) cmd('lock');}
function battUm(){ // an/aus je nach aktuellem Zustand des Autos
 const an=document.querySelector('.pill.batt').classList.contains('on');
 cmd(an?'batt_off':'batt_on');}
async function cmd(a){
 const m=document.getElementById('msg'),m2=document.getElementById('schnellmsg');m.dataset.hold=1;
 const say=t=>{m.textContent=t;if(m2){m2.textContent=t;m2.style.display=t?'':'none';}};say('⏳ Sende …');
 const controls=[...document.querySelectorAll('.pill,.sbtn')];controls.forEach(e=>e.classList.add('busy'));
 try{
  const response=await fetch('/cmd?a='+encodeURIComponent(a),{method:'POST'});
  const data=await response.json();if(!response.ok||!data.ok)throw Error(data.error||'Befehl abgelehnt');
  say('✓ Befehl angenommen · Fahrzeugstatus wird aktualisiert');
 }catch(ex){say('⚠️ '+ex.message);}
 finally{controls.forEach(e=>e.classList.remove('busy'));}
 setTimeout(()=>{m.dataset.hold='';manualRefresh();},2200);}
async function wbZeile(){
 const k=document.getElementById('kt_wb');if(!k||document.hidden)return;
 try{const d=await (await fetch('/wallbox/status',{cache:'no-store'})).json();
  const lp=d&&d.ok&&d.quelle&&d.ladepunkte&&d.ladepunkte[0];if(!lp){k.style.display='none';return;}
  const f=lp.faehigkeiten||{},en=window.__LANG__==='en',z=v=>String(v).replace('.',en?'.':',');
  const st=lp.erreichbar===false?__T('nicht erreichbar'):lp.laedt===true?__T('lädt'):lp.laedt===false?__T('bereit'):'–';
  const kw=lp.leistungW!=null?z(Math.round(lp.leistungW/100)/10)+' kW':'–',a=lp.stromA!=null?lp.stromA+' A':'–';
  document.getElementById('wbk').innerHTML='<div><small>'+__T('Status')+'</small><b>'+esc(st)+'</b></div><div><small>'+__T('Leistung')+'</small><b>'+esc(kw)+'</b></div><div><small>'+__T('Ladestrom')+'</small><b>'+esc(a)+'</b></div>'+
   (f.gesperrt?'<div class=gesp>🔒 '+esc(__T('Steuerung an der Wallbox-Brücke gesperrt – dort „Steuern erlaubt“ einschalten.'))+'</div>':'');
  k.style.display='';
 }catch(e){k.style.display='none';}}
setInterval(wbZeile,20000);setTimeout(wbZeile,1500);
setInterval(freshness,5000);glockeMalen();load();
</script></body></html>""".replace("// @@ABFRAGE_JS@@\n", ABFRAGE_JS).replace("// @@EC_JS@@\n", econtrol.JS)\
    .replace("@@EC_KARTE@@", econtrol.kasten("ec_karte")).replace("@@EC_LISTE@@", econtrol.kasten("ec_liste")).replace("@@FARBEN@@", gd.farb_variablen())


ENERGY_PANEL = r'''<style>
.energy-shell{margin:0;padding:0;background:none;border:0;color:var(--txt);scroll-margin-top:84px}
.energy-head{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;flex-wrap:wrap}.energy-head h2{margin:0;font:700 22px 'Sora',sans-serif;text-transform:none;letter-spacing:-.01em;color:var(--txt)}
.energy-head p{margin:6px 0 0;color:var(--ink-2);font-size:15px}
.energy-form{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0 10px}.energy-form input{min-width:200px;flex:1 1 200px;width:auto}.energy-form input[type=number]{min-width:100px;flex:0 0 120px}
.energy-form button.primary,.energy-auto button{background:var(--lime);color:var(--lime-ink)}
.energy-auto{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:16px 0 8px}.energy-auto button{min-height:60px;padding:0 24px;font-size:17px}.energy-auto span{color:var(--ink-2);font-size:14px}
.energy-advanced{margin:10px 0;color:var(--ink-2)}
.energy-placeholder{grid-column:1/-1;padding:18px;border:1px dashed var(--line);border-radius:16px;color:var(--ink-2);background:rgba(7,26,43,.35);font-size:15px}
.energy-message{margin:10px 0 14px;color:var(--ink-2);font-size:14px}
.lp-ctl{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:8px;margin:2px 0 8px}
.lp-ctl button,.lp-ctl select{min-height:50px;border:1px solid var(--line);background:rgba(255,255,255,.085);color:var(--txt);border-radius:14px;padding:0 18px;font:700 15px 'Manrope',sans-serif;cursor:pointer;width:auto}
.lp-ctl .lp-on{background:var(--lime);color:var(--lime-ink);border-color:transparent}.lp-ctl .lp-off{color:var(--ink-2);font-weight:600}
.energy-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.energy-card{background:rgba(255,255,255,.045);border:1px solid var(--line);border-radius:18px;padding:14px 16px;margin:0;min-width:0}
.energy-card .ek{color:var(--ink-3);font:700 12px 'Sora',sans-serif;letter-spacing:.08em;text-transform:uppercase}.energy-card .ev{font:700 26px 'Sora',sans-serif;margin-top:5px;overflow-wrap:anywhere}
.energy-card .es{color:var(--ink-2);font-size:14px;margin-top:5px}
.vehicle-select{width:100%;display:grid;grid-template-columns:96px minmax(0,1fr) auto;grid-column:span 2;align-items:center;gap:12px;text-align:left;background:rgba(255,255,255,.045);border:1px solid var(--line);color:var(--txt);border-radius:18px;padding:12px;cursor:pointer;min-height:76px;font-weight:500}
.vehicle-select:hover{border-color:var(--aqua)}.vehicle-select.active{border-color:var(--lime)}
.vehicle-art{height:52px;display:flex;align-items:center;justify-content:center;border-radius:12px;background:rgba(7,26,43,.45)}.vehicle-art svg{width:88px;height:44px}
.vehicle-copy{min-width:0;text-align:left}.vehicle-copy strong{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:16px}.vehicle-copy small{display:block;color:var(--ink-2);margin-top:3px}
.vehicle-soc{font:700 22px 'Sora',sans-serif;color:var(--txt);white-space:nowrap}.vehicle-legal{color:var(--ink-3);font-size:12.5px;margin:10px 2px 0}
.energy-sub{margin:26px 0 10px;font:700 13px 'Sora',sans-serif;letter-spacing:.08em;color:var(--ink-2)}
.wb-form{display:grid;gap:12px;margin:12px 0 4px;max-width:680px}.wb-form label{display:flex;flex-wrap:wrap;align-items:center;gap:10px;color:var(--ink-2);font-size:14px;margin:0}
.wb-form input,.wb-form select{flex:1 1 220px;width:auto;min-width:0}.wb-form input[type=number]{flex:0 0 100px}
.wb-form button{justify-self:start}.wb-form button.primary,.wb-auto button{background:var(--lime);color:var(--lime-ink)}
.wb-hinweis{color:var(--ink-2);font-size:13.5px}.wb-rollen{display:grid;gap:10px}
.wb-eigen{border:1px dashed var(--line);border-radius:14px;padding:4px 14px}
.wb-auto{display:grid;gap:10px;margin:12px 0 6px;max-width:680px}.wb-auto button{justify-self:start}
.wb-auto button.wb-zweit,.wb-auto #wb-ha-liste button,.wb-auto #wb-tuya-erg button{background:rgba(255,255,255,.085);color:var(--txt);border:1px solid var(--line)}
.wb-auto select{max-width:100%}
.wb-roh{grid-column:1/-1;color:var(--ink-2);font-size:13px;overflow-wrap:anywhere}.energy-discovery{margin-top:12px;color:var(--ink-2);font-size:14px}
@media(max-width:600px){.vehicle-select{grid-template-columns:76px minmax(0,1fr) auto;grid-column:auto}.vehicle-art svg{width:70px}}
</style><section id="energy-panel" class="energy-shell">
<div class="energy-head"><div><h2>⚡ Energie &amp; Ladepunkte</h2>
<p>Überblick für Wallboxen, PV, Speicher und Fahrzeuge via evcc. Steuern (Lademodus, Ziel-Ladestand) nur für Ladepunkte, die du einzeln freigibst, jedes Mal mit Rückfrage.</p></div><span id="evcc-health" class="chip">NICHT VERBUNDEN</span></div>
<div class="energy-auto"><button id="evcc-discover">⌕ &nbsp;Geräte automatisch finden</button><span>Kein IP-Wissen nötig</span></div>
<details class="energy-advanced"><summary>Manuell verbinden (Experten)</summary><div class="energy-form"><input id="evcc-host" inputmode="decimal" placeholder="evcc-IP · 192.168.1.20" aria-label="evcc IP-Adresse">
<input id="evcc-port" type="number" value="7070" min="1" max="65535" aria-label="evcc Port">
<button id="evcc-connect" class="primary">Verbinden</button></div></details>
<div id="evcc-message" class="energy-message">Optional – noch nicht verbunden</div>
<div id="evcc-values" class="energy-grid"><div class="energy-placeholder">☀️ Solar wird automatisch angezeigt, sobald evcc oder Home Assistant Werte liefert.</div></div>
<h3 class="energy-sub">FAHRZEUGE &amp; LADEPUNKTE</h3><div id="evcc-points" class="energy-grid"></div>
<details id="evcc-protdet" style="margin-top:10px;display:none"><summary style="cursor:pointer;color:var(--mut);font-size:13px">Steuer-Protokoll</summary><div id="evcc-prot" style="font-size:12.5px;color:var(--mut);margin-top:6px"></div></details>
<div class="vehicle-legal">Fahrzeugformen sind neutrale Illustrationen, keine Herstellerlogos oder exakten Modellabbildungen.</div>
<div id="evcc-discovery" class="energy-discovery"></div>
<h3 class="energy-sub">WALLBOX ÜBER HOME ASSISTANT ODER TUYA</h3>
<div id="wb-msg" class="energy-message">Optional – eine Wallbox ohne evcc lässt sich über Home Assistant oder direkt (Tuya, im Heimnetz) einbinden.</div>
<div id="wb-vomauto" class="wb-auto" style="display:none"></div>
<div id="wb-points" class="energy-grid"></div>
<details id="wb-setup" class="energy-advanced"><summary>Wallbox einrichten (Home Assistant oder Tuya)</summary>
<div class="wb-auto">
 <button type="button" id="wb-auto-los">🔎 Wallbox automatisch suchen</button>
 <div id="wb-auto-erg" class="wb-hinweis"></div>
 <button type="button" id="wb-tuya-los" class="wb-zweit">Tuya-Geräte im Heimnetz suchen</button>
 <div id="wb-tuya-erg" class="wb-hinweis"></div>
</div>
<div class="wb-form">
 <label>Quelle <select id="wb-quelle"><option value="">keine</option><option value="ha">Home Assistant</option><option value="tuya">Tuya (direkt im Heimnetz)</option></select></label>
 <div id="wb-ha" style="display:none">
  <div id="wb-ha-verb" class="wb-hinweis" style="display:none"></div>
  <div id="wb-ha-felder">
  <label>Home-Assistant-Adresse <input id="wb-ha-url" placeholder="http://homeassistant.local:8123"></label>
  <label>Token (optional) <input id="wb-ha-token" type="password" autocomplete="off" placeholder="leer = Anmeldung aus den Einstellungen nutzen"></label>
  </div>
  <label>Name <input id="wb-ha-titel" placeholder="Wallbox" maxlength="40"></label>
  <button type="button" id="wb-ha-suchen">⌕ Wallbox in Home Assistant suchen</button>
  <div id="wb-ha-rollen" class="wb-rollen"></div>
 </div>
 <div id="wb-tuya" style="display:none">
  <label>Name <input id="wb-t-titel" placeholder="Garage" maxlength="40"></label>
  <label>Geräte-ID <input id="wb-t-id" autocomplete="off"></label>
  <label>IP im Heimnetz <input id="wb-t-ip" inputmode="decimal" placeholder="192.168.1.50"></label>
  <label>Protokoll <select id="wb-t-version"><option>3.3</option><option>3.4</option><option>3.5</option></select></label>
  <label>local_key <input id="wb-t-key" type="password" autocomplete="off" maxlength="16"></label>
  <label>Modell <select id="wb-t-modell"><option value="">automatisch erkennen</option></select></label>
  <details class="wb-eigen"><summary>Eigene Zuordnung (nur wenn das Modell nicht erkannt wird)</summary>
   <label>DP Laden ein/aus <input id="wb-t-dp-schalter" inputmode="numeric" maxlength="3"></label>
   <label>DP Ladestrom (A) <input id="wb-t-dp-strom" inputmode="numeric" maxlength="3"></label>
   <label>Strom von–bis (A) <input id="wb-t-smin" type="number" min="1" max="80" value="6"> <input id="wb-t-smax" type="number" min="1" max="80" value="16"></label>
   <label>DP Status <input id="wb-t-dp-status" inputmode="numeric" maxlength="3"> Wert für „lädt“ <input id="wb-t-laedt" maxlength="40"></label>
   <label>DP Leistung (W) <input id="wb-t-dp-leistung" inputmode="numeric" maxlength="3"></label>
  </details>
  <div class="wb-hinweis">Der local_key bleibt verschlüsselt auf diesem PC und wird nie gesendet. Die Tuya-Cloud wird nicht benutzt.</div>
 </div>
 <button type="button" id="wb-speichern" class="primary">Speichern</button> <span id="wb-setup-msg" class="wb-hinweis"></span>
</div>
</details>
</section>
<script>
(function(){
 const el=id=>document.getElementById(id), h=el('evcc-host'),p=el('evcc-port');
 h.value=localStorage.getItem('evc_evcc_host')||'';
 p.value=localStorage.getItem('evc_evcc_port')||'7070';
 const card=(name,value,sub='')=>'<div class="energy-card"><div class="ek">'+escapeHtml(__T(name))+'</div><div class="ev">'+value+'</div>'+(sub?'<div class="es">'+sub+'</div>':'')+'</div>';
 const kw=v=>typeof v==='number'&&Number.isFinite(v)?(v/1000).toLocaleString('de-DE',{maximumFractionDigits:2})+' kW':'–';
 const escapeHtml=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const vehicleKind=v=>{const s=[v.icon,v.brand,v.model,v.title].filter(Boolean).join(' ').toLowerCase();
  if(/\bvan\b|bus|buzz|transporter|multivan/.test(s))return'van';
  if(/kombi|wagon|estate|avant|variant|tourer|shooting/.test(s))return'kombi';
  if(/suv|crossover|atto|tang|seal u|q[4-8]|id[. -]?[45]|enyaq|ariya|ix/.test(s))return'suv';
  if(/limo|sedan|saloon|seal|han|a[468]|id[. -]?7|model [3s]/.test(s))return'limo';return'klein';};
 const vehicleGlyph=v=>{const kind=vehicleKind(v), paths={
  klein:'M8 34 11 24c2-5 7-8 15-9l15-2 10-10h26c7 0 11 3 15 10l15 3c7 2 9 7 9 18Z',
  limo:'M7 34 10 25c2-5 7-8 15-9l18-2L56 4h26c7 0 12 3 17 10l17 3c7 2 9 7 9 17Z',
  kombi:'M7 34 10 24c2-5 7-8 15-9l16-2L50 4h43c7 0 11 4 15 11l9 2c7 2 9 7 9 17Z',
  suv:'M7 35 9 20c1-6 7-10 15-11l16-2 11-7h45c7 0 12 5 15 15l10 3c7 2 9 7 9 17Z',
  van:'M7 35 9 12C10 5 15 1 23 1h67c8 0 13 4 17 13l11 5c6 2 8 7 8 16Z'};
  return'<svg viewBox="0 0 134 46" role="img" aria-label="'+escapeHtml(kind)+'"><path d="'+paths[kind]+'" fill="#5FD6E6"/><circle cx="31" cy="35" r="9" fill="#071A2B"/><circle cx="31" cy="35" r="5" fill="#A9C7CE"/><circle cx="104" cy="35" r="9" fill="#071A2B"/><circle cx="104" cy="35" r="5" fill="#A9C7CE"/></svg>';};
 const brandLabel=v=>escapeHtml(v.brand||([v.title,v.model].join(' ').match(/\b(BYD|Audi|VW|Volkswagen|Tesla|BMW|Mercedes|Skoda|Renault|Kia|Hyundai|Volvo|Cupra|Porsche)\b/i)||[])[0]||'EV');
 const kindLabel=k=>__T({klein:'Kompakt',limo:'Limousine',kombi:'Kombi',suv:'SUV',van:'Van'}[k]||'Kompakt');
 let busy=false,timer=null,last=null;
 const schedule=()=>{clearTimeout(timer);timer=setTimeout(refresh,document.hidden?45000:(last&&last.loadpoints&&last.loadpoints.some(x=>x.charging)?7000:15000));};
 async function refresh(){
  if(!h.value||busy)return;busy=true;el('evcc-connect').disabled=true;
  try{
   const started=performance.now();
   const response=await fetch('/energy/state?host='+encodeURIComponent(h.value)+'&port='+encodeURIComponent(p.value),{cache:'no-store'});
   const d=await response.json();if(!response.ok)throw Error(d.error||'API error');last=d;
   const site=d.site||{};
   const gridSub=typeof site.grid_w==='number'?(site.grid_w>30?'Netzbezug':site.grid_w < -30?'Einspeisung':'nahezu ausgeglichen'):'kein Messwert';
   const batterySub=typeof site.battery_w==='number'?(site.battery_w>30?'entlädt':site.battery_w < -30?'lädt':'bereit'):'kein Messwert';
   el('evcc-values').innerHTML=card('PV-Erzeugung',kw(site.pv_w),'aktuelle Leistung')+
    card('Netz',kw(site.grid_w),gridSub)+card('Speicher',kw(site.battery_w),batterySub+(typeof site.battery_soc==='number'?' · '+__Z(site.battery_soc)+' %':''))+
    card('Hausverbrauch',kw(site.home_w),'ohne Ladepunkte')+
    (typeof site.tariff_grid==='number'?card('Netzpreis',__Z(site.tariff_grid*100,2)+' ct/kWh',
     typeof site.tariff_feed_in==='number'?'Einspeisung '+__Z(site.tariff_feed_in*100,2)+' ct/kWh':'aktueller Tarif'):'')+
    (typeof site.green_share_home==='number'?card('Grünstromanteil',__Z(site.green_share_home*100)+' %','aktueller Hausverbrauch'):'');
   const vehicles=d.profiles||d.vehicles||[];
   const selected=localStorage.getItem('evc_selected_vehicle')||'';
   const vehicleCards=vehicles.map(v=>{const kind=vehicleKind(v);return'<button type="button" class="vehicle-select '+(selected===v.id?'active':'')+'" data-vehicle="'+escapeHtml(v.id)+'"><span class="vehicle-art">'+vehicleGlyph(v)+'</span><span class="vehicle-copy"><strong>'+escapeHtml(v.title)+'</strong><small>'+brandLabel(v)+' · '+escapeHtml(kindLabel(kind))+'</small></span><span class="vehicle-soc">'+(typeof v.soc==='number'?escapeHtml(Math.round(v.soc))+' %':'–')+'</span></button>';}).join('');
   const chosen=vehicles.find(v=>v.id===selected)||vehicles[0];
   const details=chosen?card('Fahrzeug · '+escapeHtml(chosen.title),
    typeof chosen.soc==='number'?escapeHtml(chosen.soc)+' %':'–',
    (typeof chosen.range_km==='number'?escapeHtml(chosen.range_km)+' km · ':'')+
    escapeHtml(chosen.loadpoint||'kein Ladepunkt')+' · '+kw(chosen.charge_power_w)+' · '+
    (chosen.charging?'lädt':chosen.connected?'angeschlossen':'nicht angeschlossen')):'';

   STEUERN_MOEGLICH=!!d.steuern_moeglich;
   const points=(d.loadpoints||[]).map((x,i)=>card('Ladepunkt · '+escapeHtml(x.title||x.name||i+1),kw(x.chargePower),
    (x.charging?'lädt':x.connected?'Fahrzeug verbunden':'frei')+(x.mode?' · Modus '+escapeHtml(x.mode):'')+
    (typeof x.phasesActive==='number'?' · '+x.phasesActive+' Phase(n)':'')+
    (typeof x.sessionSolarPercentage==='number'?' · '+__Z(x.sessionSolarPercentage)+' % Solar':'')+
    (typeof x.chargedEnergy==='number'?' · '+__Z(x.chargedEnergy/1000,1)+' kWh':'')+
    (typeof x.effectiveLimitSoc==='number'&&x.art==='wallbox'?' · Ziel '+x.effectiveLimitSoc+' %':''))+steuerung(x,i,d.steuern_erlaubt||[])).join('');
   el('evcc-protdet').style.display=STEUERN_MOEGLICH?'':'none';
   el('evcc-points').innerHTML=vehicleCards+details+points||'Noch keine Fahrzeuge oder Ladepunkte in evcc konfiguriert';
   el('evcc-points').querySelectorAll('[data-lp]').forEach(b=>b.addEventListener('click',()=>lpAktion(b.dataset)));
   el('evcc-points').querySelectorAll('select[data-lpziel]').forEach(s=>s.addEventListener('change',()=>
    lpAktion({lp:s.dataset.lpziel,titel:s.dataset.titel,ziel:s.value})));
   el('evcc-points').querySelectorAll('[data-vehicle]').forEach(button=>button.addEventListener('click',()=>{
    localStorage.setItem('evc_selected_vehicle',button.getAttribute('data-vehicle'));refresh();
   }));
   el('evcc-message').textContent='Aktuell · '+new Date().toLocaleTimeString()+' · '+Math.round(performance.now()-started)+' ms · '+
    ((d.steuern_erlaubt||[]).length?__T('Steuern für freigeschaltete Ladepunkte'):__T('nur lesend'));
   el('evcc-health').textContent='VERBUNDEN';el('evcc-health').style.color='#B5F23D';
  }catch(e){el('evcc-message').textContent='evcc: '+e.message;el('evcc-health').textContent='FEHLER';el('evcc-health').style.color='#FF8A6B';}
  finally{busy=false;el('evcc-connect').disabled=false;schedule();}
 }
 // Steuern: nur Modus und Ziel-Ladestand, nur ueber evcc, je Ladepunkt freizuschalten (Standard aus)
 const MODI=[['off','Aus'],['now','Sofort'],['minpv','Min+PV'],['pv','PV']];
 let STEUERN_MOEGLICH=false;
 function steuerung(x,i,frei){if(!STEUERN_MOEGLICH)return '<div class="lp-ctl"><span class="lp-off" style="border:0;padding:4px 0">⚙ '+
   escapeHtml(__T('Wallbox steuern kommt nach dem Praxistest'))+'</span></div>';
  if(x.art&&x.art!=='wallbox')return '<div class="lp-ctl"><span class="lp-off" style="border:0;padding:4px 0">'+escapeHtml(__T('Heizung/Gerät – nur Anzeige, wird nie gesteuert'))+'</span></div>';
  const t=String(x.title||x.name||''),key=(i+1)+':'+t.slice(0,60),an=frei.includes(key),
   a='data-titel="'+escapeHtml(t)+'"';
  if(!an) return '<div class="lp-ctl"><button type="button" class="lp-off" data-lp="'+(i+1)+'" '+a+' data-tun="erlauben">⚙ '+
   escapeHtml(__T('Steuern erlauben'))+'</button></div>';
  const ziele=[50,60,70,80,90,100];
  return '<div class="lp-ctl">'+MODI.map(([m,n])=>'<button type="button" class="'+(x.modus===m?'lp-on':'')+'" data-lp="'+(i+1)+'" '+a+
   ' data-modus="'+m+'">'+escapeHtml(__T(n))+'</button>').join('')+
   '<select data-lpziel="'+(i+1)+'" '+a+' aria-label="'+escapeHtml(__T('Ziel-Ladestand'))+'">'+
   ziele.map(z=>'<option value="'+z+'"'+(x.limitSoc===z?' selected':'')+'>'+escapeHtml(__T('Ziel'))+' '+z+' %</option>').join('')+
   (typeof x.limitSoc==='number'&&!ziele.includes(x.limitSoc)?'<option selected value="'+x.limitSoc+'">'+x.limitSoc+' %</option>':'')+
   '</select><button type="button" class="lp-off" data-lp="'+(i+1)+'" '+a+' data-tun="sperren">'+escapeHtml(__T('Steuern aus'))+'</button></div>';}
 async function lpAktion(ds){const m=el('evcc-message');
  try{
   const b={host:h.value,port:+p.value||7070,lp:+ds.lp,titel:ds.titel};
   if(ds.tun){b.an=ds.tun==='erlauben';const r=await lpPost('/energy/steuern-erlauben',b);
    if(r&&!r.ok)m.textContent='⚠️ '+(r.error||'');return refresh();}
   if(ds.ziel)b.limit_soc=+ds.ziel;else b.mode=ds.modus;
   m.textContent='⏳ '+__T('Sende an evcc …');
   const r=await lpPost('/energy/steuern',b);if(!r){m.textContent=__T('Abgebrochen');return refresh();}
   m.textContent=r.ok?('✅ '+__T('evcc hat übernommen')+(r.mode?' · '+__T('Modus')+' '+r.mode:'')+(typeof r.limit_soc==='number'?' · '+__T('Ziel')+' '+r.limit_soc+' %':''))
    :('⚠️ '+(r.error||__T('evcc hat die Änderung nicht übernommen')+' ('+(r.mode||'?')+', '+(r.limit_soc??'?')+' %)'));
   setTimeout(refresh,1500);
  }catch(e){m.textContent='⚠️ '+e;}}
 // Rueckfrage kommt vom Server (409 + Einmal-Kennung, 30 s); erst nach Ja wird gesendet
 async function lpPost(url,b){const o=x=>({method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(x)});
  let r=await fetch(url,o(b)),d=await r.json();
  if(r.status===409&&d.grund==='bestaetigung_noetig'){if(!confirm(__T(d.frage&&d.frage.text||'Wirklich?')))return null;
   r=await fetch(url,o(Object.assign({},b,{bestaetigung:d.bestaetigung})));d=await r.json();}
  return d;}
 async function lpProtokoll(){try{const d=await (await fetch('/energy/protokoll',{cache:'no-store'})).json();
  el('evcc-prot').innerHTML=(d.eintraege||[]).slice(0,20).map(z=>escapeHtml(new Date(z.zeit).toLocaleString()+' · '+z.ladepunkt+' · '+z.aktion+' '+String(z.wert)+' · '+z.ergebnis)).join('<br>')||escapeHtml(__T('Noch nichts gesteuert.'));}catch(e){}}
 el('evcc-protdet').addEventListener('toggle',()=>{if(el('evcc-protdet').open)lpProtokoll();});
 el('evcc-connect').onclick=()=>{localStorage.setItem('evc_evcc_host',h.value);localStorage.setItem('evc_evcc_port',p.value);refresh();};
 el('evcc-discover').onclick=async()=>{
  const button=el('evcc-discover');button.disabled=true;button.textContent='⌛ '+__T('Suche im Heimnetz …');el('evcc-discovery').textContent='Das dauert normalerweise nur wenige Sekunden.';
  try{
   const r=await fetch('/energy/discover',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
   const d=await r.json();if(!r.ok)throw Error(d.error||'Fehler');
   const devices=d.found||[],evcc=devices.find(x=>String(x.vendor).toLowerCase()==='evcc');
   if(evcc){h.value=evcc.ip;p.value=evcc.port||7070;localStorage.setItem('evc_evcc_host',h.value);localStorage.setItem('evc_evcc_port',p.value);el('evcc-discovery').textContent='✓ Energiezentrale gefunden und verbunden';refresh();}
   else{el('evcc-discovery').textContent=devices.length?('✓ Gefunden: '+devices.map(x=>x.vendor).join(', ')+' · Für die gemeinsame Energieanzeige bitte evcc verwenden.'):'Keine unterstützte Energiezentrale gefunden. Solar kann alternativ in den Einstellungen über Home Assistant verbunden werden.';}
  }catch(e){el('evcc-discovery').textContent='Automatische Suche nicht möglich: '+e.message;}
  finally{button.disabled=false;button.textContent='⌕  '+__T('Geräte automatisch finden');}
 };
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh();else schedule();});if(h.value)refresh();
})();
</script>
<script>
(function(){
 // Wallbox ueber Home Assistant oder Tuya (WALLBOX_VERTRAG v1.1): Freigabe je Ladepunkt, Rueckfrage kommt vom Server
 const el=id=>document.getElementById(id),esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const ROLLEN=[['modus','Laden ein/aus bzw. Lademodus'],['strom','Ladestrom (A)'],['ziel','Ziel-Ladestand (%)'],['leistung','Ladeleistung'],['laedt','Status „lädt“'],['startzeit','Startzeit']];
 const MN={aus:'Aus',sofort:'Sofort',minpv:'Min+PV',pv:'PV'};
 const FEHLER={nicht_eingerichtet:'Noch nicht eingerichtet',adresse_gesperrt:'Adresse nicht erlaubt (nur Heimnetz/eigener VPN)',nicht_erreichbar:'Wallbox bzw. Home Assistant nicht erreichbar',
  anmeldung:'Home Assistant: bitte anmelden (Einstellungen) oder Token eintragen',antwort_ungueltig:'Unerwartete Antwort',tuya_keine_antwort:'Tuya antwortet nicht – local_key oder Protokoll-Version prüfen',
  tuya_schluessel:'Tuya: local_key passt nicht',tuya_schluessel_fehlt:'Tuya: local_key fehlt',tuya_variante:'Tuya: diese Geräte-Variante wird noch nicht unterstützt',
  tuya_zuordnung_fehlt:'Modell nicht erkannt – erst unter „Wallbox einrichten“ zuordnen',einstellung_ungueltig:'Eingabe ungültig',tuya_schluessel_format:'local_key muss 16 Zeichen haben',
  nicht_unterstuetzt:'Das kann diese Wallbox nicht',wert_ungueltig:'Wert außerhalb des erlaubten Bereichs',nicht_freigegeben:'Steuern ist für diesen Ladepunkt nicht freigegeben',ha_nicht_erreichbar:'Home Assistant erreicht die Wallbox gerade nicht',bruecke_gesperrt:'Steuerung an der Wallbox-Brücke gesperrt – bitte dort „Steuern erlaubt“ einschalten',keine_wallbox:'Kein Ladepunkt einer Wallbox'};
 const fe=c=>__T(FEHLER[c]||c||'Fehler');
 let E=null,KAND=null,MSG_T=0;
 async function post(url,b){const o=x=>({method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(x)});
  let r=await fetch(url,o(b)),d=await r.json();
  if(r.status===409&&d.grund==='bestaetigung_noetig'){if(!confirm(__T(d.frage&&d.frage.text||'Wirklich?')))return null;
   r=await fetch(url,o(Object.assign({},b,{bestaetigung:d.bestaetigung})));d=await r.json();}
  return d;}
 function karte(lp){const kw=typeof lp.leistungW==='number'?(lp.leistungW/1000).toLocaleString('de-DE',{maximumFractionDigits:2})+' kW':'–';
  const t=[lp.laedt===true?__T('lädt'):lp.laedt===false?__T('lädt nicht'):null,lp.modus?__T('Modus')+' '+__T(MN[lp.modus]||lp.modus):null,
   typeof lp.stromA==='number'?lp.stromA+' A':null,typeof lp.zielSoc==='number'?__T('Ziel')+' '+lp.zielSoc+' %':null,
   lp.zuordnung==='erkannt'?__T('Modell erkannt'):null].filter(Boolean).join(' · ');
  let h='<div class="energy-card"><div class="ek">'+esc(__T('Wallbox'))+' · '+esc(lp.titel)+'</div><div class="ev">'+kw+'</div><div class="es">'+esc(t||'–')+'</div></div>';
  if(lp.erreichbar===false)return h+'<div class="wb-roh">⚠️ '+esc(__T('Home Assistant erreicht die Wallbox gerade nicht („unavailable“). Steuern geht erst wieder, wenn Home Assistant sie sieht – meist hilft, die Wallbox bzw. ihre Integration in Home Assistant neu zu laden.'))+'</div>';
  if(lp.entfernt&&lp.entfernt.length)h+='<div class="wb-roh">🛡️ '+esc(__T('Aus Sicherheitsgründen nicht mehr benutzt:')+' '+lp.entfernt.join(', ')+'. '+__T('Bitte oben „Wallbox automatisch suchen“ – dann passt die Zuordnung.'))+'</div>';
  if(lp.zuordnung==='unbekannt'){h+='<div class="wb-roh">'+esc(__T('Modell nicht erkannt – nur Anzeige. Rohe Datenpunkte zum Zuordnen:'))+' '+esc(JSON.stringify(lp.rohDps||{}))+'</div>';return h;}
  const f=lp.faehigkeiten||{},a='data-lp="'+esc(lp.id)+'"';
  if(!(f.modus||[]).length&&!f.strom&&!f.ziel)return h;
  if(!lp.steuernFrei)return h+'<div class="lp-ctl"><button type="button" class="lp-off" '+a+' data-tun="frei">⚙ '+esc(__T('Steuern erlauben'))+'</button></div>';
  if(f.gesperrt)return h+'<div class="lp-ctl"><span class="lp-gesperrt">🔒 '+esc(__T('Steuerung an der Wallbox-Brücke gesperrt – dort „Steuern erlaubt“ einschalten.'))+'</span></div>';
  h+='<div class="lp-ctl">'+(f.modus||[]).map(m=>'<button type="button" class="'+(lp.modus===m?'lp-on':'')+'" '+a+' data-aktion="modus" data-wert="'+m+'">'+esc(__T(MN[m]))+'</button>').join('');
  if(f.strom){h+='<select '+a+' data-aktion="strom" aria-label="'+esc(__T('Ladestrom'))+'">';(f.strom.stufen||Array.from({length:f.strom.max-f.strom.min+1},(_,k)=>f.strom.min+k)).forEach(i=>{h+='<option value="'+i+'"'+(lp.stromA===i?' selected':'')+'>'+i+' A</option>';});h+='</select>';}
  if(f.ziel){h+='<select '+a+' data-aktion="ziel" aria-label="'+esc(__T('Ziel-Ladestand'))+'">';for(let i=Math.max(20,lp.zielMin||20);i<=(lp.zielMax||100);i+=10)h+='<option value="'+i+'"'+(lp.zielSoc===i?' selected':'')+'>'+esc(__T('Ziel'))+' '+i+' %</option>';h+='</select>';}
  return h+'<button type="button" class="lp-off" '+a+' data-tun="sperren">'+esc(__T('Steuern aus'))+'</button></div>';}
 async function status(){
  try{const d=await (await fetch('/wallbox/status',{cache:'no-store'})).json();
   if(!d.quelle){el('wb-points').innerHTML='';return;}
   el('evcc-protdet').style.display='';
   if(!d.ok){el('wb-points').innerHTML='';el('wb-msg').textContent='⚠️ '+fe(d.fehler);return;}
   if(Date.now()-MSG_T>8000)el('wb-msg').textContent=(d.quelle==='ha'?'Home Assistant':'Tuya')+' · '+new Date().toLocaleTimeString()+' · '+
    (d.ladepunkte.some(x=>x.steuernFrei)?__T('Steuern für freigegebene Ladepunkte, jedes Mal mit Rückfrage'):__T('nur lesend'));
   el('wb-points').innerHTML=d.ladepunkte.map(karte).join('');
   el('wb-points').querySelectorAll('button[data-lp]').forEach(b=>b.addEventListener('click',()=>aktion(b.dataset)));
   el('wb-points').querySelectorAll('select[data-lp]').forEach(s=>s.addEventListener('change',()=>aktion({lp:s.dataset.lp,aktion:s.dataset.aktion,wert:+s.value})));
  }catch(e){el('wb-msg').textContent='⚠️ '+e.message;}}
 async function aktion(ds){const m=el('wb-msg');
  try{let r;
   if(ds.tun)r=await post('/wallbox/freigabe',{ladepunkt:ds.lp,an:ds.tun==='frei'});
   else{m.textContent='⏳ '+__T('Sende an die Wallbox …');r=await post('/wallbox/steuern',{ladepunkt:ds.lp,aktion:ds.aktion,wert:ds.wert});}
   if(!r){m.textContent=__T('Abgebrochen');return status();}
   if(!r.ok){MSG_T=Date.now();m.textContent='⚠️ '+fe(r.grund);return status();}
   MSG_T=Date.now();if('uebernommen' in r)m.textContent=r.uebernommen===true?'✅ '+__T('Die Wallbox hat übernommen'):r.uebernommen===null?'ℹ️ '+__T('Befehl gesendet – ob die Wallbox ihn umgesetzt hat, meldet sie nicht zurück.'):'⚠️ '+__T('Die Wallbox hat den Wert auch nach 25 Sekunden nicht übernommen. Ist das Auto angesteckt? Bitte kurz warten und noch einmal versuchen.');
   setTimeout(status,800);
  }catch(e){m.textContent='⚠️ '+e.message;}}
 function zeig(){const q=el('wb-quelle').value;el('wb-ha').style.display=q==='ha'?'':'none';el('wb-tuya').style.display=q==='tuya'?'':'none';}
 function rollen(z){const k=KAND||{};el('wb-ha-rollen').innerHTML=ROLLEN.map(([r,n])=>{const opt=(k[r]||[]).map(x=>x.entity_id);if(z&&z[r]&&!opt.includes(z[r]))opt.unshift(z[r]);
   return '<label>'+esc(__T(n))+' <select data-rolle="'+r+'"><option value="">—</option>'+opt.map(o=>'<option'+(z&&z[r]===o?' selected':'')+'>'+esc(o)+'</option>').join('')+'</select></label>';}).join('')+
   '<div id="wb-ha-opt"></div>';
  el('wb-ha-rollen').querySelector('[data-rolle=modus]').addEventListener('change',()=>optionen(z));optionen(z);}
 function optionen(z){const s=el('wb-ha-rollen').querySelector('[data-rolle=modus]'),id=s?s.value:'',box=el('wb-ha-opt');
  if(!id||!/^(select|input_select)\./.test(id)){box.innerHTML='';return;}
  const k=((KAND||{}).modus||[]).find(x=>x.entity_id===id),opts=(k&&k.optionen)||[],mo=(z&&z.modusOptionen)||{};
  box.innerHTML='<div class="wb-hinweis">'+esc(__T('Welche Option von Home Assistant bedeutet welchen Lademodus?'))+'</div>'+Object.keys(MN).map(m=>'<label>'+esc(__T(MN[m]))+
   ' <select data-modus="'+m+'"><option value="">—</option>'+opts.map(o=>'<option'+(mo[m]===o?' selected':'')+'>'+esc(o)+'</option>').join('')+'</select></label>').join('');}
 async function laden(){
  try{E=await (await fetch('/wallbox/einstellungen',{cache:'no-store'})).json();}catch(e){return;}
  el('wb-quelle').value=E.quelle||'';const z=(E.ha.ladepunkte||[])[0]||null,g=(E.tuya.geraete||[])[0]||null;
  el('wb-ha-url').value=E.ha.url||E.ha_verbindung||E.ha_vorschlag_url||'';el('wb-ha-titel').value=z?z.titel:'';
  const verb=E.ha_verbindung&&!E.ha.tokenGesetzt;el('wb-ha-felder').style.display=verb?'none':'';el('wb-ha-verb').style.display=verb?'':'none';
  if(verb){el('wb-ha-url').value=E.ha_verbindung;el('wb-ha-verb').textContent='✓ '+__T('nutzt Home Assistant (verbunden:')+' '+E.ha_verbindung+')';}
  el('wb-ha-token').placeholder=E.ha.tokenGesetzt?'••••••• '+__T('(gespeichert – leer lassen zum Behalten)'):(E.ha_angemeldet?__T('leer = Anmeldung aus den Einstellungen nutzen'):__T('Langzeit-Token aus Home Assistant'));
  el('wb-t-modell').innerHTML='<option value="">'+esc(__T('automatisch erkennen'))+'</option>'+(E.modelle||[]).map(m=>'<option value="'+esc(m.id)+'">'+esc(m.name)+'</option>').join('');
  if(g){el('wb-t-titel').value=g.titel||'';el('wb-t-id').value=g.geraeteId||'';el('wb-t-ip').value=g.ip||'';el('wb-t-version').value=g.version||'3.3';el('wb-t-modell').value=g.modell||'';
   el('wb-t-key').placeholder=g.localKeyGesetzt?'••••••• '+__T('(gespeichert)'):'';const zu=g.zuordnung||{};
   el('wb-t-dp-schalter').value=(zu.schalter||{}).dp||'';el('wb-t-dp-strom').value=(zu.strom||{}).dp||'';el('wb-t-smin').value=(zu.strom||{}).min||6;el('wb-t-smax').value=(zu.strom||{}).max||16;
   el('wb-t-dp-status').value=(zu.status||{}).dp||'';el('wb-t-laedt').value=((zu.status||{}).laedt||[])[0]||'';el('wb-t-dp-leistung').value=(zu.leistung||{}).dp||'';}
  rollen(z);zeig();status();}
 el('wb-quelle').addEventListener('change',zeig);
 // ---- automatisch einrichten
 const kw=w=>typeof w==='number'?(w/1000).toLocaleString('de-DE',{maximumFractionDigits:1})+' kW':'–';
 function geraetText(g){return esc(g.name)+' · '+__T('Leistung')+' '+kw(g.leistungW)+' · '+(g.laedt===true?__T('lädt'):g.laedt===false?__T('lädt nicht'):__T('Status unbekannt'))+
  (typeof g.stromA==='number'?' · '+g.stromA+' A':'');}
 let AUTO=null;
 async function autoSuchen(){const z=el('wb-auto-erg');z.textContent='⌛ '+__T('Suche …');
  try{const d=await (await fetch('/wallbox/auto?neu=1',{cache:'no-store'})).json();
   if(d.eingerichtet){z.textContent='✓ '+__T('Eine Wallbox ist schon eingerichtet.');return;}
   const h=d.ha||{};AUTO=h;
   if(!h.verbunden){z.innerHTML=esc(__T('Home Assistant ist noch nicht verbunden.'))+' <button type="button" id="wb-ha-finden">'+esc(__T('Home Assistant finden'))+'</button><div id="wb-ha-liste"></div>';
    el('wb-ha-finden').addEventListener('click',haFindenWb);return;}
   if(h.fehler){z.textContent='⚠️ '+fe(h.fehler);return;}
   const g=h.geraete||[];
   if(!g.length){z.textContent=__T('In Home Assistant ist keine Wallbox zu erkennen.')+(h.tuya_in_ha&&h.tuya_in_ha.length?' '+__T('Tuya ist in Home Assistant eingebunden – die Wallbox bitte unten von Hand zuordnen.'):'');return;}
   if(g.length===1){z.innerHTML='✓ '+__T('Gefunden:')+' <b>'+geraetText(g[0])+'</b> <button type="button" class="primary" id="wb-auto-ok">'+esc(__T('Übernehmen'))+'</button>';}
   else{z.innerHTML=esc(__T('Mehrere mögliche Wallboxen gefunden:'))+' <select id="wb-auto-wahl">'+g.map((x,i)=>'<option value="'+i+'">'+geraetText(x)+'</option>').join('')+'</select> <button type="button" class="primary" id="wb-auto-ok">'+esc(__T('Übernehmen'))+'</button>';}
   el('wb-auto-ok').addEventListener('click',autoUebernehmen);
  }catch(e){z.textContent='⚠️ '+e.message;}}
 async function autoUebernehmen(){const z=el('wb-auto-erg'),i=el('wb-auto-wahl')?+el('wb-auto-wahl').value:0,g=AUTO.geraete[i];
  const r=await (await fetch('/wallbox/einstellungen',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({quelle:'ha',ha:{url:AUTO.url,ladepunkte:[g.zuordnung]}})})).json();
  if(!r.ok){z.textContent='⚠️ '+fe(r.grund);return;}
  fetch('/wallbox/hinweis-weg',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}).catch(()=>{});
  z.textContent='✓ '+__T('Eingerichtet. Steuern ist noch aus – dafür „Steuern erlauben“ an der Wallbox-Karte.');laden();}
 async function haFindenWb(){const l=el('wb-ha-liste');l.textContent='⌛ '+__T('Suche im Heimnetz …');
  try{const d=await (await fetch('/ha/suchen',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})).json();
   const g=d.gefunden||[];if(!g.length){l.textContent=__T('Kein Home Assistant gefunden. Adresse unten von Hand eintragen.');return;}
   l.innerHTML=g.map(x=>'<div>'+esc(x.name||x.url)+' <small>'+esc(x.url)+'</small> <button type="button" data-url="'+esc(x.url)+'">'+esc(__T('Anmelden'))+'</button></div>').join('');
   l.querySelectorAll('button[data-url]').forEach(b=>b.addEventListener('click',()=>window.open('/ha/anmelden?url='+encodeURIComponent(b.dataset.url),'ha_login','width=520,height=760')));
  }catch(e){l.textContent='⚠️ '+e.message;}}
 window.addEventListener('message',e=>{if(e.origin===location.origin&&e.data&&e.data.ha===true&&el('wb-setup').open)setTimeout(autoSuchen,800);});
 async function tuyaSuchen(){const z=el('wb-tuya-erg');z.textContent='⌛ '+__T('Höre 6 Sekunden ins Heimnetz … (Windows fragt beim ersten Mal evtl. nach der Firewall: nur „Private Netzwerke“ erlauben)');
  try{const d=await (await fetch('/wallbox/tuya/suchen',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})).json();
   let h='';
   if(d.tuya_in_ha&&d.tuya_in_ha.length)h+='<div>💡 '+esc(__T('Deine Tuya-Geräte sind schon in Home Assistant eingebunden')+' ('+d.tuya_in_ha.join(', ')+'). '+__T('Empfohlen: den Weg über Home Assistant nehmen (oben „automatisch suchen“) – dann brauchst du keinen local_key.'))+'</div>';
   const g=d.geraete||[];
   if(!g.length)h+='<div>'+esc(d.hinweis==='ports_belegt'?__T('Die Tuya-Ports sind auf diesem PC schon belegt (läuft hier ein anderes Tuya-Programm?).'):__T('Kein Tuya-Gerät hat sich gemeldet. Ist die Wallbox im selben Netz und eingeschaltet?'))+'</div>';
   else h+='<div>'+esc(__T('Tuya-Geräte im Netz (welches die Wallbox ist, zeigt die Smart-Life-App unter Geräteinformationen → virtuelle ID):'))+'</div>'+
    g.map((x,i)=>'<div>'+esc(x.geraeteId)+' · '+esc(x.ip)+' · '+esc(__T('Protokoll'))+' '+esc(x.versionRoh||x.version)+' <button type="button" data-i="'+i+'">'+esc(__T('Übernehmen'))+'</button></div>').join('')+
    '<div class="wb-hinweis">'+esc(__T('Zum Steuern braucht das Cockpit zusätzlich den local_key. Den sendet die Wallbox nie mit. Du bekommst ihn über ein kostenloses Tuya-IoT-Entwicklerkonto (iot.tuya.com), verknüpft mit deiner Smart-Life-App – z. B. mit dem Werkzeug „tinytuya wizard“. Läuft die Wallbox schon in Home Assistant über localtuya oder tuya-local, steht der Schlüssel dort in der Geräte-Einrichtung. Nach einem erneuten Koppeln in der App ändert er sich.'))+'</div>';
   el('wb-tuya-erg').innerHTML=h;
   el('wb-tuya-erg').querySelectorAll('button[data-i]').forEach(b=>b.addEventListener('click',()=>{const x=g[+b.dataset.i];
    el('wb-quelle').value='tuya';zeig();el('wb-t-id').value=x.geraeteId;el('wb-t-ip').value=x.ip;el('wb-t-version').value=['3.3','3.4','3.5'].includes(x.version)?x.version:'3.3';
    el('wb-t-key').focus();}));
  }catch(e){z.textContent='⚠️ '+e.message;}}
 el('wb-auto-los').addEventListener('click',autoSuchen);
 el('wb-tuya-los').addEventListener('click',tuyaSuchen);
 window.wbAutoStart=()=>{el('wb-setup').open=true;autoSuchen();setTimeout(()=>el('wb-setup').scrollIntoView({behavior:'smooth',block:'start'}),100);};
 el('wb-ha-suchen').addEventListener('click',async()=>{const m=el('wb-setup-msg');m.textContent='⌛ '+__T('Suche …');
  try{const b={url:el('wb-ha-url').value.trim()};if(el('wb-ha-token').value.trim())b.token=el('wb-ha-token').value.trim();
   const r=await fetch('/wallbox/ha/vorschlag',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}),d=await r.json();
   if(!d.ok){m.textContent='⚠️ '+fe(d.grund);return;}KAND=d.kandidaten;rollen(d.vorschlag);
   m.textContent=Object.values(d.kandidaten).some(x=>x.length)?'✓ '+__T('Vorschlag eingetragen – bitte prüfen und speichern'):__T('Nichts gefunden, das nach Wallbox aussieht');
  }catch(e){m.textContent='⚠️ '+e.message;}});
 el('wb-speichern').addEventListener('click',async()=>{const m=el('wb-setup-msg'),q=el('wb-quelle').value||null,b={quelle:q};
  if(q==='ha'){const z={schluessel:'wallbox',titel:el('wb-ha-titel').value.trim()||'Wallbox',modusOptionen:{}};
   el('wb-ha-rollen').querySelectorAll('[data-rolle]').forEach(s=>z[s.dataset.rolle]=s.value||null);
   el('wb-ha-rollen').querySelectorAll('[data-modus]').forEach(s=>z.modusOptionen[s.dataset.modus]=s.value||null);
   b.ha={url:el('wb-ha-url').value.trim(),ladepunkte:[z]};if(el('wb-ha-token').value.trim())b.ha.token=el('wb-ha-token').value.trim();}
  if(q==='tuya'){const dp=id=>el(id).value.trim(),g={schluessel:'wallbox',titel:el('wb-t-titel').value.trim()||'Wallbox',geraeteId:dp('wb-t-id'),ip:dp('wb-t-ip'),
    version:el('wb-t-version').value,modell:el('wb-t-modell').value||null,zuordnung:null};
   const zu={};if(dp('wb-t-dp-schalter'))zu.schalter={dp:dp('wb-t-dp-schalter')};
   if(dp('wb-t-dp-strom'))zu.strom={dp:dp('wb-t-dp-strom'),min:+el('wb-t-smin').value,max:+el('wb-t-smax').value,faktor:1};
   if(dp('wb-t-dp-status'))zu.status={dp:dp('wb-t-dp-status'),laedt:dp('wb-t-laedt')?[dp('wb-t-laedt')]:[]};
   if(dp('wb-t-dp-leistung'))zu.leistung={dp:dp('wb-t-dp-leistung'),faktorW:1};
   if(Object.keys(zu).length)g.zuordnung=zu;if(el('wb-t-key').value)g.localKey=el('wb-t-key').value;b.tuya={geraete:[g]};}
  try{const r=await fetch('/wallbox/einstellungen',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}),d=await r.json();
   if(!d.ok){m.textContent='⚠️ '+fe(d.grund);return;}m.textContent='✓ '+__T('Gespeichert');el('wb-ha-token').value='';el('wb-t-key').value='';laden();
  }catch(e){m.textContent='⚠️ '+e.message;}});
 // 1.29: Einrichtung aus dem Auto (Panoptes ab 0.1.43.41) uebernehmen - nur auf Klick; der Schluessel kommt nie in den Browser
 const VA_FEHLER={zu_alt:'Braucht Panoptes ab 0.1.43.41',nur_cockpit:'Diese Kopplung darf die Wallbox-Einrichtung nicht lesen. Bitte das Cockpit neu mit dem Auto koppeln.',
  zugriff:'Panoptes erlaubt das gerade nicht',nicht_erreichbar:'Das Auto ist gerade nicht erreichbar',vertrag:'Unerwartete Antwort vom Auto',
  tuya_cloud:'Im Auto läuft die Wallbox über die Tuya-Cloud. Das Cockpit spricht Tuya nur im Heimnetz an.',
  tuya_protokoll:'Die Wallbox im Auto nutzt ein Tuya-Protokoll, das das Cockpit nicht kann (nur 3.3, 3.4 und 3.5).',
  quelle_nicht_uebernehmbar:'Diese Einrichtung (z. B. evcc) übernimmt das Cockpit nicht als Wallbox-Quelle.',
  ueberschreiben_bestaetigen:'Bitte das Ersetzen bestätigen',nicht_gekoppelt:'Nicht mit dem Auto gekoppelt',
  keine_cockpit_kopplung:'Die Wallbox-Übernahme braucht die Cockpit-Kopplung. Dieses Cockpit ist nur über die Handy-Kopplung mit dem Auto verbunden.'};
 const vaFe=c=>__T(VA_FEHLER[c]||FEHLER[c]||c||'Fehler');
 const VA_ERSETZEN='Die bisherige Wallbox-Einrichtung im Cockpit wird ersetzt. Freigaben zum Steuern werden zurückgesetzt. Fortfahren?';
 async function vomAuto(neu){const z=el('wb-vomauto');let d;
  try{d=await (await fetch('/wallbox/vom-auto'+(neu?'?neu=1':''),{cache:'no-store'})).json();}catch(e){z.style.display='none';return;}
  if(!d||!d.gekoppelt||d.grund==='im_auto_nicht_eingerichtet'||d.grund==='zu_alt'||(d.moeglich&&(d.spaeter||(d.gleich&&!d.hinweis)))){z.style.display='none';return;}
  z.style.display='';
  if(d.grund==='keine_cockpit_kopplung'){z.innerHTML='<div>ℹ️ '+esc(vaFe(d.grund))+'</div>';return;}
  if(!d.moeglich){z.innerHTML='<div>⚠️ '+esc(vaFe(d.grund))+'</div>';return;}
  // Panoptes gibt den Tuya-Schluessel (noch) nicht weiter: Hinweis - die Box selbst ist schon uebernommen bzw. uebernehmbar
  const hw=d.hinweis?'<div>🔑 '+esc(__T('Der Schlüssel der Wallbox fehlt noch. Zum Weitergeben:'))+' <b>'+esc(__T(d.hinweis||'Im Auto unter Wallbox → Weitergeben erlauben'))+'</b></div>'+
   '<button type="button" class="wb-zweit" id="wb-va-neu">'+esc(__T('Erneut prüfen'))+'</button>':'';
  if(d.gleich){z.innerHTML=hw;el('wb-va-neu').addEventListener('click',()=>vomAuto(true));return;}
  const was=d.quelle==='tuya'?(d.geraete||[]).map(g=>'<b>'+esc(g.titel||'Wallbox')+'</b> · Tuya · '+esc(g.ip)+(g.modell?' · '+esc(g.modell):'')+(g.schluessel?' · 🔑 '+esc(__T('Schlüssel dabei')):'')).join('<br>')
   :'<b>Home Assistant</b> · '+esc(d.ha.url)+((d.ha.ladepunkte||[]).length?' · '+esc(d.ha.ladepunkte.join(', ')):'');
  z.innerHTML='<div>🚗 '+esc(__T('Im Auto ist eine Wallbox eingerichtet. Ins Cockpit übernehmen?'))+'</div><div class="wb-hinweis">'+was+'</div>'+
   (d.ueberschreibt?'<div>⚠️ '+esc(__T('Ersetzt die Wallbox-Einrichtung im Cockpit. Freigaben zum Steuern werden dabei zurückgesetzt.'))+'</div>':'')+
   '<div><button type="button" id="wb-va-ok">'+esc(__T('Vom Auto übernehmen'))+'</button> <button type="button" class="wb-zweit" id="wb-va-nein">'+esc(__T('Nicht jetzt'))+'</button></div>'+
   hw+'<div id="wb-va-msg" class="wb-hinweis"></div>';
  if(hw)el('wb-va-neu').addEventListener('click',()=>vomAuto(true));
  el('wb-va-ok').addEventListener('click',()=>vaUebernehmen(d));
  el('wb-va-nein').addEventListener('click',async()=>{try{await fetch('/wallbox/vom-auto',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({aktion:'spaeter'})});}catch(e){}z.style.display='none';});}
 async function vaUebernehmen(d){const m=el('wb-va-msg'),o=x=>({method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(x)});
  if(d.ueberschreibt&&!confirm(__T(VA_ERSETZEN)))return;
  m.textContent='⌛ '+__T('Übernehme …');
  try{let r=await fetch('/wallbox/vom-auto',o({aktion:'uebernehmen',ueberschreiben:!!d.ueberschreibt})),x=await r.json();
   if(r.status===409&&x.grund==='ueberschreiben_bestaetigen'){if(!confirm(__T(VA_ERSETZEN))){m.textContent='';return;}
    r=await fetch('/wallbox/vom-auto',o({aktion:'uebernehmen',ueberschreiben:true}));x=await r.json();}
   if(!x.ok){m.textContent='⚠️ '+vaFe(x.grund);return;}
   el('wb-vomauto').innerHTML='<div>✓ '+esc(__T('Vom Auto übernommen. Steuern ist noch aus – dafür „Steuern erlauben“ an der Wallbox-Karte.'))+'</div>';laden();
  }catch(e){m.textContent='⚠️ '+e.message;}}
 laden();vomAuto(false);setInterval(()=>{if(document.visibilityState==='visible'&&el('wb-quelle').value)status();},30000);
})();
</script>'''
