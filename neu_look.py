# -*- coding: utf-8 -*-
"""1.21: EIN Aussehen fuer alle Unterseiten (Einstellungen, Wallbox & Energie, Panoptes-Einstellungen, Ueber, Laden, Fahrten,
Aufnahmen, Karte ...): dieselben Kacheln, Karten, Knoepfe und Formularfelder wie auf "Mein Auto". Gross, wenig Text, Symbole.
Die Seiten behalten ihre Inhalte und Funktionen; ihr altes <style> wird durch dieses Stylesheet ersetzt (neu())."""
import re

import gemeinsame_daten as gd

UNI_CSS = r"""<style id=uni>
*{box-sizing:border-box}
:root{@@FARBEN@@}
html,body{margin:0}
body{color:var(--txt);min-height:100vh;font:16px/1.5 'Manrope',system-ui,sans-serif;padding:0 0 60px}
.w,.wrap{max-width:980px;margin:0 auto;padding:6px 22px 24px}
h1{font:700 26px 'Sora',system-ui,sans-serif;letter-spacing:-.01em;margin:6px 0 4px}
h2{font:700 15px 'Sora',system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-2);margin:0 0 10px}
h3{font:700 17px 'Sora',system-ui,sans-serif;margin:0 0 6px}
a{color:var(--aqua)}
small,.sub,.h,.hint,.rhint,.lock{color:var(--ink-2)}
.sub{margin:0 0 16px;font-size:15px}
code{background:rgba(7,26,43,.55);padding:1px 6px;border-radius:7px;font-size:13px}
/* Karten */
.card,.panel,.tile,.chk,.nfe,details.akkd,.energy-shell,.energy-card{background:rgba(255,255,255,.045);border:1px solid var(--line);border-radius:20px;padding:16px 18px;margin:0 0 14px;backdrop-filter:none;position:relative}
.card h2:first-child,.panel h2:first-child{margin-top:0}
.chk{display:flex;align-items:flex-start;gap:14px;margin:10px 0 0;border-radius:16px;padding:14px 16px;cursor:pointer}
.chk:has(input:checked){border-color:var(--lime);background:rgba(181,242,61,.07)}
.chk input{width:26px;height:26px;margin:2px 0 0;flex:0 0 auto;accent-color:#B5F23D}
.chk .h{font:700 17px 'Manrope',system-ui,sans-serif;color:var(--txt);margin:0}
.chk small{display:block;font-size:13.5px;margin-top:3px}
.warn,.warnb{background:rgba(255,194,102,.09);border:1px solid rgba(255,194,102,.5);border-radius:16px;padding:14px 16px;margin:0 0 14px;color:var(--txt)}
.warn b:first-child{color:var(--amber)}
.ok{background:rgba(181,242,61,.07);border:1px solid rgba(181,242,61,.35);border-radius:16px;padding:14px 16px;margin:0 0 14px;color:var(--txt)}
.err{color:var(--amber)}
/* Formulare */
label{display:block;color:var(--ink-2);font-size:13px;font-weight:700;letter-spacing:.03em;margin:14px 0 6px}
.chk label,label.chk{margin:0}
input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=file]),select,textarea{width:100%;min-height:52px;padding:12px 14px;border-radius:14px;border:1px solid var(--line);
 background:rgba(7,26,43,.55);color:var(--txt);font:600 16px 'Manrope',system-ui,sans-serif}
input[type=file]{width:100%;padding:12px;border-radius:14px;border:1px dashed var(--line);background:rgba(7,26,43,.35);color:var(--ink-2)}
input[type=file]::file-selector-button{background:var(--lime);color:var(--lime-ink);border:0;border-radius:10px;padding:9px 14px;margin-right:12px;font-weight:700;cursor:pointer}
input[type=checkbox],input[type=radio]{accent-color:#B5F23D;width:24px;height:24px}
input[type=range]{width:100%;accent-color:#B5F23D}
input:focus,select:focus,textarea:focus{outline:2px solid rgba(95,214,230,.6);outline-offset:1px}
.row{display:grid;grid-template-columns:1fr 1fr;gap:14px}
/* Knoepfe: gross, Limette = die eine Hauptaktion, Glas = alles andere */
button,.btn,a.btn{min-height:52px;padding:12px 22px;border:0;border-radius:16px;background:var(--lime);color:var(--lime-ink);font:700 16px 'Manrope',system-ui,sans-serif;
 cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:9px;text-decoration:none;line-height:1.2}
button.sec,.sec,.rsec,.sbtn,button.zweit,.btn.glas,a.btn.glas,.cpknoepfe button.zweit,.nfe button.nfs{background:rgba(255,255,255,.085);color:var(--txt);border:1px solid var(--line)}
button:hover,.btn:hover{filter:brightness(1.07)}
button.sec:hover,.sec:hover,.rsec:hover{border-color:var(--aqua)}
button:disabled,button[disabled]{opacity:.45;cursor:not-allowed}
.nav{display:flex;justify-content:space-between;gap:12px;margin-top:18px}
.nav button{min-width:150px}
.msg{margin-top:10px;min-height:20px;font-size:14.5px}
/* Fortschritt (Assistent) */
.dots{display:flex;gap:8px;margin:0 0 18px}
.dot2{flex:1;display:flex;flex-direction:column;align-items:center;gap:6px;position:relative}
.dot2 i{width:40px;height:40px;border-radius:50%;background:rgba(255,255,255,.07);border:1px solid var(--line);display:grid;place-items:center;font:700 16px 'Sora',sans-serif;font-style:normal;color:var(--ink-2);z-index:2}
.dot2 b{font-size:12px;color:var(--ink-2);font-weight:600;text-align:center}
.dot2:not(:last-child):after{content:"";position:absolute;top:20px;left:50%;width:100%;height:2px;background:var(--line);z-index:1}
.dot2.on i{background:var(--lime);color:var(--lime-ink);border-color:transparent}.dot2.on b{color:var(--txt)}
.dot2.done i{background:rgba(181,242,61,.2);border-color:rgba(181,242,61,.55);color:var(--lime)}
.pan{display:none}.pan.on{display:block}
/* Ausklappbares: wie eine Karte */
details{background:rgba(255,255,255,.045);border:1px solid var(--line);border-radius:18px;padding:0 16px;margin:10px 0}
details>summary{list-style:none;cursor:pointer;padding:15px 0;font:700 16px 'Manrope',system-ui,sans-serif;display:flex;align-items:center;gap:10px;color:var(--txt)}
details>summary::-webkit-details-marker{display:none}
details>summary::after{content:"▾";margin-left:auto;color:var(--aqua)}
details[open]>summary::after{content:"▴"}
details[open]{padding-bottom:14px}
details>summary span{color:var(--ink-2);font-weight:500;font-size:13.5px}
/* Tabellen */
table{border-collapse:collapse;width:100%}
th,td{padding:10px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
th{color:var(--ink-2);font-size:12.5px;font-weight:700}th:first-child,td:first-child{text-align:left}
/* Kacheln-Menue (Mehr) */
.hub{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:8px 0 18px}
.hub a{display:flex;flex-direction:column;gap:6px;min-height:118px;padding:16px 18px;border-radius:20px;border:1px solid var(--line);background:rgba(255,255,255,.045);color:var(--txt);text-decoration:none}
.hub a:hover{border-color:var(--aqua)}
.hub a svg{width:30px;height:30px;color:var(--aqua)}
.hub a b{font:700 18px 'Sora',system-ui,sans-serif}
.hub a small{font-size:13.5px}
.bereich{display:flex;align-items:center;gap:10px;font:700 17px 'Sora',system-ui,sans-serif;letter-spacing:.04em;text-transform:uppercase;color:var(--txt);margin:0}
.bereichkarte .hub{margin:10px 0 4px}
.bereich svg{width:24px;height:24px;color:var(--aqua)}
.hub a.neu{background:linear-gradient(135deg,rgba(11,92,102,.45),rgba(10,34,56,.35))}
@media(max-width:760px){.hub{grid-template-columns:1fr 1fr}.row{grid-template-columns:1fr}}
@media(max-width:480px){.hub{grid-template-columns:1fr}.w,.wrap{padding:6px 14px 24px}.dot2 b{display:none}}
</style>""".replace("@@FARBEN@@", gd.farb_variablen())

# 1.23.1: Einklappen wie Panoptes 0.1.38.4 (EINKLAPPEN_MUSTER.md). Abschnitt = .card, deren erstes Kind eine Ueberschrift (h2/h3) ist,
# oder [data-abschnitt]. Regeln: 1 Standard zu (nur der Kopf mit Pfeil), 2 nur einer offen, 3 eine einzige sichtbare Karte bleibt offen,
# 4 #sprung oeffnet den passenden Abschnitt, 5 data-collapse-default="open" startet offen, 6 kein Merken ueber Seitenwechsel,
# 7 Kopf >= 56 px, ganze Zeile tippbar (Knoepfe/Links darin behalten ihre Wirkung). Ausnahme: data-collapse="off".
# Nie eingeklappt: Karten im Assistenten (.pan) und neu gezeichnete Karten behalten den offenen Abschnitt (gleiche id/Ueberschrift).
EINKLAPPEN_CSS = r"""<style id=einklappen>
.abschn>.abkopf{display:flex;align-items:center;gap:10px;min-height:56px;margin:-6px 0;cursor:pointer;user-select:none}
.abschn>.abkopf::after{content:"";margin-left:auto;flex:0 0 auto;width:11px;height:11px;border-right:2.5px solid var(--aqua);border-bottom:2.5px solid var(--aqua);
 transform:rotate(-135deg);margin-top:6px;transition:transform .15s}
.abschn.zu>.abkopf::after{transform:rotate(45deg);margin-top:-4px}
.abschn.zu>:not(.abkopf){display:none!important}
.abschn.zu{padding-top:14px;padding-bottom:14px}
.abschn:not(.zu)>.abkopf{margin-bottom:6px}
.abkopf .abzustand{margin-left:auto;font:600 14px 'Manrope',system-ui,sans-serif;letter-spacing:0;text-transform:none;color:var(--ink-2)}
.abkopf .abzustand.neu{color:var(--lime)}
.abkopf:has(.abzustand:not(:empty))::after{margin-left:4px}
</style>"""
EINKLAPPEN_JS = r"""<script>(function(){
 var OFFEN=null,AN=false;
 function schluessel(k){return k.id||((kopf(k)||{}).textContent||'').trim().slice(0,60);}
 function kopf(k){var h=k.firstElementChild;return (h&&/^H[23]$/.test(h.tagName))?h:(k.hasAttribute('data-abschnitt')?h:null);}
 function karten(){return [].slice.call(document.querySelectorAll('.card,[data-abschnitt]')).filter(function(k){
  return k.getAttribute('data-collapse')!=='off'&&!k.closest('.pan')&&!k.parentElement.closest('.abschn,[data-abschnitt]')&&kopf(k);});}
 function sichtbar(k){return !(k.offsetParent===null&&getComputedStyle(k).position!=='fixed');}
 function setze(k,auf){k.classList.toggle('zu',!auf);var h=k.querySelector(':scope > .abkopf');if(h)h.setAttribute('aria-expanded',auf?'true':'false');}
 function oeffne(k,scrollen){var alle=karten();if(typeof k==='string')k=document.getElementById(k);if(!k)return;
  var a=k.closest('.abschn');if(!a)return;OFFEN=schluessel(a);
  alle.forEach(function(x){if(x.classList.contains('abschn'))setze(x,x===a);});
  if(scrollen)a.scrollIntoView({block:'start',behavior:'smooth'});}
 function verdrahte(){var alle=karten(),vis=alle.filter(sichtbar);
  if(vis.length<2){alle.forEach(function(k){if(k.classList.contains('abschn'))setze(k,true);});return;}
  alle.forEach(function(k){if(k.classList.contains('abschn'))return;var h=kopf(k);
   k.classList.add('abschn');h.classList.add('abkopf');h.setAttribute('role','button');h.setAttribute('tabindex','0');
   var los=function(ev){var t=ev.target;while(t&&t!==h){if(/^(A|BUTTON|INPUT|SELECT|LABEL|TEXTAREA)$/.test(t.tagName))return;t=t.parentNode;}
    if(k.classList.contains('zu'))oeffne(k,false);else{setze(k,false);OFFEN='';}};
   h.addEventListener('click',los);h.addEventListener('keydown',function(ev){if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();los(ev);}});
   var auf=(OFFEN!==null&&OFFEN===schluessel(k))||(OFFEN===null&&k.getAttribute('data-collapse-default')==='open');
   setze(k,auf);if(auf)OFFEN=schluessel(k);});}
 function sprung(){var id=decodeURIComponent((location.hash||'').slice(1));if(!id)return;var z=document.getElementById(id);if(z&&z.closest('.abschn'))oeffne(z,true);}
 var T=null;function spaeter(){clearTimeout(T);T=setTimeout(function(){verdrahte();if(!AN){AN=true;sprung();}},60);}
 window.EvcEinklappen={oeffne:oeffne,schliesseAlle:function(){OFFEN='';karten().forEach(function(k){if(k.classList.contains('abschn'))setze(k,false);});},neu:verdrahte};
 function start(){verdrahte();sprung();AN=true;new MutationObserver(spaeter).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['style','hidden']});
  window.addEventListener('hashchange',sprung);
  document.addEventListener('toggle',function(ev){var d=ev.target;if(d.tagName==='DETAILS'&&d.open&&d.classList.contains('akkd'))
   [].slice.call(document.querySelectorAll('details.akkd[open]')).forEach(function(o){if(o!==d)o.open=false;});},true);}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();})();</script>"""


ICONS = r"""<svg width="0" height="0" style="position:absolute">
 <symbol id="n-gear" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M18.7 5.3l-2.1 2.1M7.4 16.6l-2.1 2.1" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
 <symbol id="n-flash" viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></symbol>
 <symbol id="n-plug" viewBox="0 0 24 24"><path d="M9 2v5M15 2v5M6 7h12v4a6 6 0 0 1-12 0zM12 17v5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
 <symbol id="n-book" viewBox="0 0 24 24"><path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3zM5 17a3 3 0 0 1 3-3h11M9 8h6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
 <symbol id="n-eye" viewBox="0 0 24 24"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/></symbol>
 <symbol id="n-map" viewBox="0 0 24 24"><path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></symbol>
 <symbol id="n-sat" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M6 12a6 6 0 0 1 6-6M3 12a9 9 0 0 1 9-9M18 12a6 6 0 0 1-6 6M21 12a9 9 0 0 1-9 9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
 <symbol id="n-info" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 11v6M12 7.5v.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
 <symbol id="n-globe" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18" fill="none" stroke="currentColor" stroke-width="1.8"/></symbol>
 <symbol id="n-bell" viewBox="0 0 24 24"><path d="M6 17V11a6 6 0 0 1 12 0v6l1.5 2h-15zM10 21h4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
 <symbol id="n-phone" viewBox="0 0 24 24"><rect x="7" y="2.5" width="10" height="19" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M11 18.5h2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
 <symbol id="n-card" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3 10h18M7 15h4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
 <symbol id="n-home" viewBox="0 0 24 24"><path d="M3 11.5 12 4l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></symbol>
 <symbol id="n-car" viewBox="0 0 24 24"><path d="M4 16v-3l2-5a2 2 0 0 1 1.9-1.4h8.2A2 2 0 0 1 18 8l2 5v3M3 16h18v3h-3v-1.5H6V19H3z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><circle cx="7.5" cy="13.5" r="1" fill="currentColor"/><circle cx="16.5" cy="13.5" r="1" fill="currentColor"/></symbol>
 <symbol id="n-route" viewBox="0 0 24 24"><circle cx="6" cy="18" r="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="18" cy="6" r="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8.5 18H15a3.5 3.5 0 0 0 0-7H9a3.5 3.5 0 0 1 0-7h6.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
 <symbol id="n-bolt" viewBox="0 0 24 24"><path d="M13 2.5 4.5 13.5H11l-1 8 8.5-11H12z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></symbol>
 <symbol id="n-grid" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3.5" y="3.5" width="7" height="7" rx="1.6"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.6"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.6"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.6"/></g></symbol>
 <symbol id="n-tacho" viewBox="0 0 24 24"><path d="M4 17a8 8 0 1 1 16 0" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M12 17l4-5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
 <symbol id="n-up" viewBox="0 0 24 24"><path d="M12 19V5M6 11l6-6 6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
 <symbol id="n-coin" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M14.5 9a3 3 0 0 0-5 1.5c0 3 5 1.5 5 4.5a3 3 0 0 1-5 1.5M12 6.5v1.5M12 16v1.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></symbol>
 <symbol id="n-film" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10 9.2v5.6l4.8-2.8z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></symbol>
</svg>"""


def neu(html):
    """Altes <style> der Seite durch das gemeinsame neue Stylesheet ersetzen (nur das erste im <head>)."""
    return re.sub(r"<style>.*?</style>", lambda m: "", html, count=1, flags=re.S)


# --- Seiten, die aus der alten Ansicht (/klassisch) hervorgehen: jede zeigt GENAU EINEN Bereich, im neuen Look ---------------
# (Skript und Markup der alten Ansicht bleiben die Quelle, damit keine Funktion verloren geht; nur der gewuenschte Bereich ist sichtbar.)
SEITEN = {
    # pfad: (titel, sichtbare Bereiche, aufzuklappende Bereiche)
    "/laden":      ("Laden & Kosten", ("kt_laden", "kt_wb", "d_ladungen"), ("d_ladungen",)),
    "/fahrten":    ("Fahrtenbuch", ("fbbox",), ("fbdet",)),
    "/aufnahmen":  ("Aufnahmen", ("kt_waechter", "aufnbox"), ("aufndet",)),
    "/karte":      ("Karte & Ladesäulen", ("d_karte",), ("d_karte",)),
    "/energie":    ("Wallbox & Energie", ("d_energie", "kt_wb"), ("d_energie",)),
    "/takt":       ("Abfrage & Meldungen", ("taktseite",), ()),
}
ALLE_BEREICHE = ("overview", "kt_waechter", "kt_route", "kt_laden", "kt_wb", "d_klima", "d_karte", "d_camping", "d_energie",
                 "aufnbox", "fbbox", "d_ladungen", "taktseite")

SEK_CSS = r"""<style id=sek>
.top,#statuszeile,#schnell,#schnellmsg,#wbhinweis,.quicknav,.akk>div>.sect,#taktbox{display:none!important}
.kgrid{display:block}.kspalte{display:block}.akk{display:block}
.ktile,.akk>details,.akk #aufndet,.akk #fbdet{background:rgba(255,255,255,.045);border:1px solid var(--line);border-radius:20px;padding:16px 18px;margin:0 0 14px}
.khead{display:flex;justify-content:space-between;align-items:center;gap:10px;font:700 15px 'Sora',system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-2);margin:0 0 12px}
.khead a{letter-spacing:0;text-transform:none;font:600 14px 'Manrope',sans-serif;color:var(--aqua);text-decoration:none}
.ksub,.sect{color:var(--ink-2);font:700 13px 'Sora',sans-serif;letter-spacing:.06em;text-transform:uppercase;margin:16px 2px 8px}
.grid{display:grid;gap:12px}.tile{padding:14px 16px;margin:0}.tile .k{color:var(--ink-3);font:700 12px 'Sora',sans-serif;letter-spacing:.08em}
.tile .v{font:700 26px 'Sora',sans-serif;letter-spacing:-.02em;margin-top:4px}.tile .v small{font-size:14px;color:var(--ink-2)}
.lkz{display:flex;justify-content:space-between;gap:10px;border-top:1px solid var(--line);padding:11px 2px;font-size:16px}.lkz:first-child{border-top:0}
.lkz .m{color:var(--ink-2);font-size:14px;text-align:right}
.lkk{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}.lkk b{font:700 36px 'Sora',sans-serif}.lkk b small{font-size:16px;color:var(--ink-2)}
.lkk .lkkl,.lkk2{color:var(--ink-2);font-size:14px}.lkk select{width:auto;min-height:44px}.lkunv,#lk_nachfrage,#lk_nachfrage a,.lkk2 a{color:var(--amber)}
.nfe{margin:6px 0 10px;padding:14px}.nfz{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:10px}
.nfe select{flex:1 1 200px;width:auto}.nfe input.nfp{width:110px}.nfe input.nfn{flex:1 1 180px;width:auto}.nfmsg{color:var(--ink-2);font-size:13px}
.rhint{font-size:13.5px;line-height:1.5;margin-top:8px}.rmsg{font-size:14.5px;margin-top:8px}.rmsg-laut{color:var(--amber);font-weight:700}
.rsec{margin-top:12px;display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 20px;border-radius:16px;font:700 16px 'Manrope',sans-serif;text-decoration:none;cursor:pointer}.rgo{background:var(--lime);color:var(--lime-ink);min-height:56px;padding:0 24px;border:0;border-radius:16px;font:700 17px 'Manrope',sans-serif;cursor:pointer}
#taktbox{background:rgba(255,255,255,.045);border:1px solid var(--line);border-radius:20px;padding:18px 20px;font-size:16px}#taktbox b{font:700 18px 'Sora',sans-serif}#taktbox p{color:var(--ink-2)}
.top .on{padding:0}
.fbtab{min-width:560px;font-size:15px}.fbtab tfoot td{font-weight:700;border-top:2px solid var(--line)}.fbtab tr.ladmon td{text-align:left;font-weight:700;padding-top:16px;white-space:normal}
@media(max-width:620px){.fbtab{display:block;min-width:0!important}.fbtab thead{display:none}.fbtab tbody,.fbtab tfoot{display:block}
.fbtab tr{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px 10px;padding:12px 0;border-bottom:1px solid var(--line)}
.fbtab th,.fbtab td{border:0!important;padding:0!important;text-align:left!important;white-space:normal!important;overflow-wrap:anywhere}
.fbtab td[data-l]::before{content:attr(data-l);display:block;font-size:12px;font-weight:500;opacity:.75}
.fbtab td:first-child{grid-column:1/-1;font-weight:700}.fbtab td:empty{display:none}.fbtab tr.ladmon{display:block}}
.aufnfilter{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 6px}.aufnfilter select{width:auto;flex:1 1 170px}
.aufngrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:12px;margin-top:12px}
.aufn{border:1px solid var(--line);border-radius:16px;overflow:hidden;cursor:pointer;background:var(--soft);font-size:14px}
.aufn img,.aufn .leer{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;background:#071A2B}.aufn .leer{display:flex;align-items:center;justify-content:center;color:var(--ink-2)}
.aufn .t{padding:9px 11px;line-height:1.35}.aufn .t b{display:block;font-size:15px}.aufn.weg{opacity:.5;cursor:default}
.bars{display:flex;align-items:flex-end;gap:3px;height:120px;margin-top:12px;padding:14px 10px 0;background:rgba(7,26,43,.45);border:1px solid var(--line);border-radius:16px}
.bar{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;position:relative}
.bar i{display:block;width:100%;border-radius:4px 4px 0 0;background:rgba(169,199,206,.35)}
.bar.now i{background:var(--aqua)}.bar.cheap i{background:var(--lime)}
.bar b{font-size:10px;color:var(--ink-2);margin-top:4px;font-weight:500}.bar.now b,.bar.cheap b{color:var(--txt);font-weight:700}
.bar span.t{position:absolute;top:-14px;font-size:10px;color:var(--ink-2);white-space:nowrap}
.pschalter{font-size:14px;margin:8px 2px 0}.pschalter a{color:var(--aqua)}
.map{border:1px solid var(--line);border-radius:20px;overflow:hidden;height:420px;position:relative;z-index:0}
#lmap{width:100%;height:100%;background:#071A2B}
.chg{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:13px 6px;border-bottom:1px solid var(--line)}
.chg:last-child{border-bottom:0}.chg .nm{font-size:16px;font-weight:600}.chg .sub{color:var(--ink-2);font-size:13.5px;margin-top:2px}.chg .km{color:var(--aqua);font:700 17px 'Sora',sans-serif;white-space:nowrap}.chg a{color:inherit;text-decoration:none}
.leaflet-tile{filter:grayscale(.55) brightness(.72) contrast(1.06)}.leaflet-container{background:#071A2B;font:inherit}
.leaflet-popup-content-wrapper,.leaflet-popup-tip{background:#0A2238;color:#EAF6F8}.leaflet-popup-content b{color:#5FD6E6}
.leaflet-control-attribution{background:rgba(10,34,56,.8)!important;color:#A9C7CE!important}.leaflet-control-attribution a{color:#A9C7CE!important}
.leaflet-bar a{background:#0A2238!important;color:#EAF6F8!important;border-color:rgba(169,199,206,.2)!important}
.mk-car{width:22px;height:22px;border-radius:50%;background:var(--aqua);border:2px solid #EAF6F8;box-shadow:0 0 0 6px rgba(95,214,230,.28)}
.mk-chg{width:20px;height:20px;border-radius:50%;background:var(--lime);border:2px solid #071A2B;display:flex;align-items:center;justify-content:center;font-size:11px;color:#1D2A00;font-weight:700}
.wbzeile .wbk{display:flex;flex-wrap:wrap;gap:8px 28px;align-items:center}.wbzeile .wbk div{min-width:96px}.wbzeile small{display:block;color:var(--ink-2);font-size:13px}.wbzeile b{font:700 22px 'Sora',sans-serif}.wbzeile .gesp{color:var(--amber);font-weight:600}
.chips{display:flex;gap:10px;flex-wrap:wrap}.chip{border:1px solid var(--line);border-radius:999px;padding:8px 14px;font-size:14px;background:rgba(255,255,255,.04)}
.pill{display:inline-flex;align-items:center;gap:8px;min-height:52px;padding:0 20px;border-radius:16px;border:1px solid var(--line);background:rgba(255,255,255,.085);font-weight:700;cursor:pointer;color:var(--txt)}
.altband,.hinweis{margin:0 0 14px;padding:12px 16px;border-radius:14px;border:1px solid rgba(255,194,102,.55);background:rgba(255,194,102,.08);color:var(--amber);font-weight:600}
.err{background:rgba(255,138,107,.1);border:1px solid rgba(255,138,107,.45);border-radius:14px;padding:12px 16px;color:var(--coral);margin-bottom:14px;display:none}
#updbar{display:none!important}
#d_energie,#d_karte{background:none;border:0;padding:0;margin:0}#d_energie>summary,#d_karte>summary{display:none}
.sekleer{display:none}
.sekleer.on{display:block}
.sekleer .grosz{font-size:42px;line-height:1}
#kt_takt label{display:flex;justify-content:space-between;align-items:center;gap:14px;margin:12px 0}
#kt_takt select{width:auto;min-width:160px}
#glocke{display:inline-flex;align-items:center;gap:10px;min-height:56px;padding:0 20px;border-radius:16px;border:1px solid var(--line);background:rgba(255,255,255,.085);font-size:22px;cursor:pointer;opacity:1}
#glocke.an{background:var(--lime);color:var(--lime-ink)}
</style>"""

LEER_TEXT = {
    "/laden": ("🔌", "Hier erscheinen Kosten, Ladungen und Ladekarten, sobald dein Auto Daten liefert.",
               "Dafür braucht es Panoptes im Auto (Einstellungen → Panoptes verbinden)."),
    "/fahrten": ("📖", "Das Fahrtenbuch kommt direkt von Panoptes im Auto.", "Verbinde das Cockpit zuerst mit Panoptes (Einstellungen)."),
    "/aufnahmen": ("👁️", "Die Aufnahmen kommen von Panoptes im Auto.", "Verbinde das Cockpit zuerst mit Panoptes (Einstellungen)."),
    "/karte": ("🗺️", "Die Karte mit Ladesäulen braucht einen Standort deines Autos.", "Sobald das Auto Daten liefert, erscheint sie hier."),
}


def sektion_html(cockpit, pfad):
    """Alte Ansicht -> eine Seite mit genau einem Bereich im neuen Look (Skript bleibt vollstaendig, nur andere Bereiche sind verborgen)."""
    titel, sicht, auf = SEITEN[pfad]
    h = cockpit.replace("<title>EV-Cockpit</title>", "<title>EV-Cockpit — %s</title>\n<meta name=evc-neu content=1>" % titel.replace("&", "&amp;"), 1)
    regeln = "".join("#%s{display:none!important}" % i for i in ALLE_BEREICHE if i not in sicht and i != "taktseite")
    if "taktseite" in sicht:
        regeln += ("#taktbox{display:block!important;position:static!important;max-width:none!important;margin:0 0 14px!important}"
                   ".top{display:block!important;margin:0}.top>div:first-child,.top .on>*:not(#glocke){display:none!important}"
                   "#glocke::after{content:' Meldung, wenn das Laden fertig ist';font-size:16px;font-weight:700}"
                   "html[lang=en] #glocke::after{content:' Notify me when charging is finished'}")
    else:
        regeln += "#taktbox{display:none!important}"
    leer = ""
    if pfad in LEER_TEXT:
        ic, a, b = LEER_TEXT[pfad]
        leer = '<div class="card sekleer" id=sekleer><div class=grosz>%s</div><h3>%s</h3><div class=sub>%s</div></div>' % (ic, a, b)
    kopf = '<style id=sekregeln>%s</style>' % regeln
    h = h.replace("<body>", "<body>" + SEK_CSS + kopf, 1)
    h = h.replace("<div class=wrap>", "<div class=wrap>" + leer, 1)
    if auf:
        # aufklappen erst NACH dem Skript (ontoggle ruft Funktionen, die erst am Seitenende stehen)
        h = h.replace("</body>", "<script>window.addEventListener('load',function(){%r.forEach(function(i){var e=document.getElementById(i);if(e)e.open=true;});});</script></body>" % (list(auf),), 1)
    if pfad in LEER_TEXT:
        js = ("<script>setTimeout(function(){var ids=%r,s=false;ids.forEach(function(i){var e=document.getElementById(i);if(e&&e.offsetHeight>0)s=true;});"
              "if(!s){var l=document.getElementById('sekleer');if(l)l.classList.add('on');}},6000);</script>") % (list(sicht),)
        h = h.replace("</body>", js + "</body>", 1)
    return h


# 1.23: "Mehr" in den 7 Bereichen von Panoptes 0.1.38 (UI_AUFBAU_HANDY_VORGABE.md: dieselben Begriffe, Reihenfolge und Icons).
# Was das Cockpit nicht kann, steht nicht da (ausgeblendet statt ausgegraut). sicht: "panoptes" = gekoppelt, "steuern" = Handy-Kopplung.
BEREICHE = (
    # (id, Icon, Name, Kacheln: (Pfad, Symbol, Titel, Untertitel, Bedingung))
    ("start", "home", "Start", (("/", "home", "Mein Auto", "Akku, Reichweite, Status", None),)),
    ("car", "car", "Steuerung", (("/#k-klima", "car", "Klima & Sitze", "Klima an, Sitzheizung, Zusperren", "steuern"),
                                  ("/#k-camping", "car", "Camping", "Über Nacht im Auto", "panoptes"))),
    ("guard", "eye", "Kameras & Wächter", (("/aufnahmen", "eye", "Aufnahmen", "Vom Wächter aufgenommen", None),
                                              ("/clips", "film", "Aufnahmen am PC", "SD-Karte oder Ordner auswerten", None))),
    ("drive", "route", "Fahrten & Laden", (("/fahrten", "book", "Fahrtenbuch", "Fahrten ansehen, als CSV", None),
                                            ("/routenplaner", "route", "Route planen", "Mit Ladestopps, ins Auto schicken", None),
                                            ("/laden", "coin", "Laden & Kosten", "Kosten, Ladungen, Ladekarten", None),
                                            ("/energie", "plug", "Wallbox & Energie", "Wallbox, Solar, evcc", None),
                                            ("/karte", "map", "Karte", "Ladesäulen in der Nähe", None))),
    ("auto", "bolt", "Regeln", (("/takt", "bell", "Abfrage & Meldungen", "Wie oft nachfragen, Laden fertig", None),)),
    ("apps", "grid", "Apps & Display", (("/tacho", "tacho", "Tacho", "Was zeigt der Tacho?", "panoptes"),
                                         ("/launcher", "grid", "Launcher einrichten", "Startseite im Auto anordnen", "panoptes"))),
    ("system", "gear", "Einstellungen", (("/setup", "gear", "Einstellungen", "Datenquelle, Panoptes verbinden, Aussehen", None),
                                          ("/panoptes", "sat", "Panoptes", "Einstellungen aus dem Auto", "panoptes"),
                                          ("/handy", "phone", "Handy verbinden", "Panoptes-App mit QR koppeln", "panoptes"),
                                          ("/updates", "up", "Updates", "Panoptes, Launcher, Cockpit", None),
                                          ("/about", "info", "Über", "Lizenzen, Datenschutz, Version", None))),
)
KACHELN = tuple((p, i, t, u) for _b, _i, _n, ks in BEREICHE for p, i, t, u, _w in ks)


def hub_html(version="", sicht=None):
    """Seite "Mehr": die 7 Bereiche, je Bereich grosse Kacheln mit Symbol, wenig Text (REGEL 50+). sicht=None zeigt alles."""
    nl = chr(10)
    teile = []
    for bid, ico, name, ks in BEREICHE:
        k = "".join('<a href="%s"><svg><use href="#n-%s"/></svg><b>%s</b><small>%s</small></a>' % (p, i, t.replace("&", "&amp;"), u)
                    for p, i, t, u, w in ks if sicht is None or w is None or sicht.get(w))
        if bid == "system":
            k += ('<a href="#" onclick="try{localStorage.setItem(' + "'evc_lang'" + ',window.__LANG__===' + "'en'" + '?' + "'de'" + ':' + "'en'" +
                  ');}catch(e){}location.reload();return false"><svg><use href="#n-globe"/></svg><b data-t=rahmen.sprache></b><small data-t=rahmen.sprache.unter></small></a>')
            k += ('<a href="#" class=evc-thema-knopf onclick="return evcThemaWeiter()"><svg><use href="#n-gear"/></svg><b data-t=rahmen.thema.kachel></b>'
                  '<small><span data-t=rahmen.darstellung></span>: <span class=evc-thema-wert></span></small></a>')
        if k:
            teile.append('<div class="card bereichkarte" id="b_%s" data-collapse=off><h2 class=bereich><svg><use href="#n-%s"/></svg>%s</h2><div class=hub>%s</div></div>' % (bid, ico, name.replace("&", "&amp;"), k))
    import textschluessel
    return textschluessel.fuellen(nl.join(["<!doctype html><html lang=de><head><meta charset=utf-8>",
                    '<meta name=viewport content="width=device-width,initial-scale=1">',
                    "<title>EV-Cockpit — Mehr</title>", "<meta name=evc-neu content=1>", "<style>x</style></head><body><div class=w>",
                    "<h1>Mehr</h1>%s<div class=sub>EV-Cockpit %s</div></div></body></html>" % ("".join(teile), version)]))


EN = {
    "Aufnahmen am PC": "Recordings on this PC", "Aufnahmen": "Recordings", "Vom Wächter aufgenommen": "Recorded by the guard", "SD-Karte oder Ordner auswerten": "Go through an SD card or folder",
    "Start": "Home", "Steuerung": "Controls", "Kameras & Wächter": "Cameras & guard", "Fahrten & Laden": "Trips & charging",
    "Regeln": "Rules", "Apps & Display": "Apps & display", "Einstellungen": "Settings",
    "Mein Auto": "My car", "Akku, Reichweite, Status": "Battery, range, status", "Klima & Sitze": "Climate & seats",
    "Klima an, Sitzheizung, Zusperren": "Climate on, seat heating, lock", "Über Nacht im Auto": "Overnight in the car",
    "Route planen": "Plan a route", "Mit Ladestopps, ins Auto schicken": "With charging stops, send to the car", "Tacho": "Instrument display",
    "Startseite im Auto anordnen": "Arrange the home screen in the car", "Panoptes, Launcher, Cockpit": "Panoptes, launcher, Cockpit",
}
