# -*- coding: utf-8 -*-
"""Seite "Clips am PC" (/clips): Oberflaeche und Webwege zu clips_archiv.py.

Nur am Rechner selbst (Verbindung von 127.0.0.1/::1 auf localhost), auch wenn das Cockpit im Heimnetz-Modus laeuft: hier werden
Ordner dieses Rechners gezeigt, das geht andere Geraete nichts an. Dazu gilt der normale Zugangsschutz (H._tor)."""
import json
import os
import urllib.parse

import clips_archiv as ca
import zugang

ARCHIV = ca.Archiv()


def am_rechner(h):
    return zugang.client_lokal(h.client_address[0] if h.client_address else "") and zugang.host_lokal(h.headers.get("Host"))


def _json(h, d, code=200):
    h._send(json.dumps(d, ensure_ascii=False, default=str).encode("utf-8", "replace"), "application/json", code)


def _fehler(h, schluessel, code=200):
    _json(h, {"ok": False, "fehler": schluessel}, code)


def holen(h, p, i18n):
    """GET /clips und /clips/..."""
    if not am_rechner(h):
        return h._send(i18n(NUR_HIER), code=403) if p == "/clips" else _fehler(h, "clips.f.nur_hier", 403)
    q = urllib.parse.parse_qs(urllib.parse.urlparse(h.path).query)

    def g(k):
        return (q.get(k) or [""])[0]
    try:
        if p == "/clips":
            return h._send(i18n(SEITE))
        if p == "/clips/lage":
            return _json(h, dict(ARCHIV.lage(), ok=True))
        if p == "/clips/start":
            return _json(h, {"ok": True, "vorschlaege": ca.vorschlaege(), "ziel": ca.kopierziel()})
        if p == "/clips/ordner":
            return _json(h, dict(ca.unterordner(g("pfad")), ok=True))
        if p == "/clips/liste":
            seite = int(g("seite")) if g("seite").isascii() and g("seite").isdigit() and len(g("seite")) < 7 else 1
            return _json(h, dict(ARCHIV.suche(seite, g("ids") == "1", was=g("was").split(","), art=g("art"), ort=g("ort"), von=g("von"),
                                              bis=g("bis"), uvon=g("uvon"), ubis=g("ubis")), ok=True))
        if p == "/clips/clip":
            return _json(h, dict(ARCHIV.details(g("id")), ok=True))
        if p.startswith("/clips/bild/"):
            b = ARCHIV.bild(p[len("/clips/bild/"):])
            return h._send(b, "image/jpeg") if b else h._send(b"", "text/plain", 404)
        if p.startswith("/clips/video/"):
            return _video(h, ARCHIV.video(p[len("/clips/video/"):]))
    except ca.Fehler as e:
        return _fehler(h, str(e))
    h._send(b"", "text/plain", 404)


def absenden(h, p, raw):
    """POST /clips/..."""
    if not am_rechner(h):
        return _fehler(h, "clips.f.nur_hier", 403)
    try:
        b = json.loads(raw or "{}")
    except (ValueError, RecursionError):
        b = None
    if not isinstance(b, dict):
        return _fehler(h, "clips.f.anfrage", 400)
    try:
        if p == "/clips/oeffnen":
            ARCHIV.oeffnen(b.get("pfad"))
        elif p == "/clips/schliessen":
            ARCHIV.schliessen()
        elif p == "/clips/kopieren":
            ARCHIV.kopieren(b.get("ids"), b.get("ziel"), b.get("begleit") is True)
        elif p == "/clips/abbrechen":
            ARCHIV.kopie_abbrechen()
    except ca.Fehler as e:
        return _fehler(h, str(e))
    _json(h, {"ok": True})


def _video(h, pfad):
    """Clip mit Range ausliefern (Springen im Video), stueckweise, nur lesend."""
    try:
        f = open(pfad, "rb") if pfad else None
    except OSError:
        f = None
    if f is None:
        return h._send(b"", "text/plain", 404)
    with f:
        groesse = os.fstat(f.fileno()).st_size
        r = ca.bereich(h.headers.get("Range"), groesse)
        try:
            if r is False:
                h.send_response(416)
                h.send_header("Content-Range", "bytes */%d" % groesse)
                h.send_header("Content-Length", "0")
                return h.end_headers()
            a, z = r or (0, groesse - 1)
            h.send_response(206 if r else 200)
            h.send_header("Content-Type", "video/mp4")
            h.send_header("Accept-Ranges", "bytes")
            h.send_header("Content-Length", str(z - a + 1))
            if r:
                h.send_header("Content-Range", "bytes %d-%d/%d" % (a, z, groesse))
            h.send_header("Cache-Control", "no-store")
            h.end_headers()
            f.seek(a)
            rest = z - a + 1
            while rest > 0:
                b = f.read(min(262144, rest))
                if not b:
                    break
                h.wfile.write(b)
                rest -= len(b)
        except OSError:
            h.close_connection = True          # Browser springt im Clip, schliesst ihn, oder die Karte ist weg


_KOPF = """<!doctype html><html lang=de><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>EV-Cockpit — Aufnahmen am PC</title>
<meta name=evc-neu content=1>
<style>x</style>"""

NUR_HIER = _KOPF + """</head><body><div class=w><h1 data-t=clips.titel></h1>
<div class=card data-collapse=off><b data-t=clips.nur_hier></b><div class=sub data-t=clips.nur_hier.unter></div></div></div></body></html>"""

SEITE = _KOPF + r"""<style>
body .w{max-width:1280px;padding-bottom:120px}.msg:empty{display:none}
.zeile{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.zeile>.gr{flex:1 1 260px;min-width:0}
.zeile input[type=text]{width:100%}
.pfad{overflow-wrap:anywhere;font-weight:700}
.vor{display:grid;gap:10px;margin:0 0 14px}.vor button{text-align:left;overflow-wrap:anywhere}
.ordn{max-height:320px;overflow:auto;border:1px solid var(--line);border-radius:14px;margin-top:10px}
.ordn button{display:block;width:100%;min-height:44px;text-align:left;background:none;border:0;border-bottom:1px solid var(--line);border-radius:0;color:var(--txt);padding:8px 14px;font:600 15px 'Manrope',sans-serif;cursor:pointer;margin:0}
.ordn button:hover{background:var(--soft)}
progress{width:100%;height:12px;accent-color:var(--lime)}
.wahl{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 6px}
.wahl button{min-height:44px;margin:0;padding:0 14px;border-radius:999px;border:1px solid var(--line);background:var(--soft);color:var(--txt);font:600 15px 'Manrope',sans-serif;cursor:pointer}
.wahl button small{margin-left:6px}
.wahl button[aria-pressed=true]{background:var(--lime);color:var(--lime-ink);border-color:transparent}.wahl button[aria-pressed=true] small{color:inherit}
.fil{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:0 12px;align-items:end}
.plz{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}
.plz button{display:block;text-align:left;min-height:64px;margin:0;padding:10px 14px;border-radius:14px;border:1px solid var(--line);background:var(--soft);color:var(--txt);font:600 15px 'Manrope',sans-serif;cursor:pointer}
.plz button[aria-pressed=true]{border-color:var(--lime)}.plz small{display:block;font-weight:500}
.cg{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;margin-top:12px}
.c{position:relative;border:1px solid var(--line);border-radius:16px;overflow:hidden;background:var(--soft);content-visibility:auto;contain-intrinsic-size:auto 220px}
.c.an{border-color:var(--lime)}
.c .sp{display:block;width:100%;margin:0;padding:0;border:0;border-radius:0;background:none;color:var(--txt);text-align:left;cursor:pointer;font:500 14px/1.4 'Manrope',sans-serif;min-height:0}
.c .b{display:grid;place-items:center;aspect-ratio:16/9;background:var(--deep);color:var(--ink-2);font-size:28px;overflow:hidden}
.c .b img{width:100%;height:100%;object-fit:cover;display:block}
.c .t{display:block;padding:9px 11px 11px}.c .t b{display:block;font-size:15px}.c .t span{display:block;color:var(--ink-2);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.c label{position:absolute;top:0;right:0;margin:0;width:48px;height:48px;display:grid;place-items:center;cursor:pointer}
.c label input{width:26px;height:26px;margin:0;accent-color:var(--lime)}
#leiste{position:fixed;left:0;right:0;bottom:0;z-index:20;background:var(--deep);border-top:1px solid var(--line);padding:10px 16px;max-height:80vh;overflow:auto}
#leiste>div{max-width:1236px;margin:0 auto}
#leiste button{margin:0}
dialog{width:min(1100px,96vw);max-height:96vh;overflow:auto;background:var(--deep);color:var(--txt);border:1px solid var(--line);border-radius:20px;padding:16px}
dialog::backdrop{background:rgba(0,0,0,.7)}
dialog video{display:block;width:100%;max-height:62vh;background:#000;border-radius:14px;margin:10px 0}
dialog button{margin:0}
[hidden]{display:none!important}
</style></head><body><div class=w>
<h1 data-t=clips.titel></h1>
<div class=sub data-t=clips.unter></div>
<div class=card data-collapse=off id=auf>
 <div class=vor id=vor></div>
 <label for=pfad data-t=clips.pfad></label>
 <div class=zeile><div class=gr><input type=text id=pfad spellcheck=false autocomplete=off></div>
 <button type=button id=b_auf data-t=clips.oeffnen></button><button type=button class=sec id=b_such data-t=clips.durchsuchen></button></div>
 <div class=ordn id=ordn hidden></div>
</div>
<div class=card data-collapse=off id=offen hidden>
 <div class=zeile><div class=gr><div class=pfad id=o_pfad></div><small id=o_info></small></div>
 <button type=button class=sec id=b_neu data-t=clips.neu_lesen></button><button type=button class=sec id=b_zu data-t=clips.anderer></button></div>
 <progress id=o_bal hidden></progress>
 <div class=msg id=o_msg role=status></div>
</div>
<div class=msg id=msg role=alert></div>
<div id=inhalt hidden>
 <div class=card data-collapse=off>
  <div class=wahl id=was role=group data-t-aria-label=clips.was></div>
  <div class=hint data-t=clips.stoss_hinweis></div>
  <div class=fil>
   <div><label for=f_art data-t=clips.art></label><select id=f_art></select></div>
   <div><label for=f_ort data-t=clips.ort></label><select id=f_ort></select></div>
   <div><label for=f_von data-t=clips.von></label><input type=date id=f_von></div>
   <div><label for=f_bis data-t=clips.bis></label><input type=date id=f_bis></div>
   <div><label for=f_uvon data-t=clips.uvon></label><input type=time id=f_uvon></div>
   <div><label for=f_ubis data-t=clips.ubis></label><input type=time id=f_ubis></div>
  </div>
 </div>
 <div class=card data-collapse=off id=plk hidden><h2 data-t=clips.plaetze></h2><div class=sub data-t=clips.plaetze.unter></div><div class=plz id=plz></div>
  <button type=button class=sec id=b_plz data-t=clips.plaetze.alle hidden></button></div>
 <div class=zeile><b id=treffer class=gr role=status></b><button type=button class=sec id=b_filter data-t=clips.filter_weg hidden></button>
  <button type=button class=sec id=b_alle data-t=clips.alle_waehlen></button></div>
 <div class=cg id=cg></div>
 <button type=button class=sec id=b_mehr data-t=clips.mehr hidden></button>
</div>
</div>
<div id=leiste hidden><div>
 <div class=zeile><b class=gr id=l_text></b><button type=button class=sec id=l_keine data-t=clips.keine></button><button type=button id=l_kop data-t=clips.kopieren></button></div>
 <div id=l_ziel hidden>
  <label for=ziel data-t=clips.ziel></label><div class=zeile><div class=gr><input type=text id=ziel spellcheck=false autocomplete=off></div>
  <button type=button class=sec id=z_such data-t=clips.durchsuchen></button><button type=button id=z_los data-t=clips.los></button></div>
  <div class=ordn id=z_ordn hidden></div>
  <label class=chk><input type=checkbox id=begleit><span><span class=h data-t=clips.begleit></span><small data-t=clips.begleit.unter></small></span></label>
 </div>
 <div id=l_lauf hidden><progress id=l_bal max=1 value=0></progress><button type=button class=sec id=l_stopp data-t=clips.abbrechen></button></div>
 <div class=msg id=l_msg role=status></div>
</div></div>
<dialog id=pl aria-labelledby=p_titel><div class=zeile><h3 class=gr id=p_titel></h3>
 <button type=button class=sec id=p_vor data-t=clips.neuer></button><button type=button class=sec id=p_nach data-t=clips.aelter></button><button type=button id=p_zu data-t=clips.schliessen></button></div>
 <video id=v controls playsinline preload=metadata></video><div class=warn id=p_warn role=alert hidden></div>
 <div class=wahl id=p_mark></div><div class=sub id=p_info></div></dialog>
<script>
const el=id=>document.getElementById(id),LOK=window.__LANG__==='en'?'en-GB':'de-AT';
const SYM={person:'🚶',auto:'🚗',rad:'🚲',tier:'🐾',stoss:'💥',bremsen:'🛑',schleudern:'🌀'};
let L=null,WAS=new Set(),SEITE=0,SEITEN=0,LAUF=0,LADT=false,LISTE=[],WAHL=new Map(),PI=-1,PLZALLE=false,T=null,KT=null;
function neu(tag,klasse,text){const e=document.createElement(tag);if(klasse)e.className=klasse;if(text!=null)e.textContent=text;return e;}
function gr(b){return b>=1e9?__Z(b/1e9,1)+' GB':__Z(Math.max(b>0?1:0,b/1e6))+' MB';}
function zeit(s,kurz){return new Date(s).toLocaleString(LOK,kurz?{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'}:{weekday:'long',day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',second:'2-digit'});}
function tag(s){return new Date(s).toLocaleDateString(LOK,{day:'2-digit',month:'2-digit',year:'numeric'});}
function uhr(s){return Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');}
function platzName(p){return __K('clips.platz',{n:p.nr})+(p.ort?' · '+p.ort:'');}
function ortVon(c){const p=c.platz&&L.plaetze.find(x=>x.id===c.platz);return p?platzName(p):c.ort;}
function sag(k){el('msg').textContent=k?'⚠️ '+__K(k):'';}
async function hol(w,b){try{const r=await fetch(w,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:{});return await r.json();}
 catch(e){return {ok:false,fehler:'clips.weg_cockpit'};}}
// ---- Ordner waehlen
async function stoebern(kasten,feld,pfad){const r=await hol('/clips/ordner?pfad='+encodeURIComponent(pfad||''));
 if(!r.ok){if(pfad)return stoebern(kasten,feld,'');sag(r.fehler);return;}
 kasten.hidden=false;kasten.textContent='';if(r.pfad)feld.value=r.pfad;
 const zeile=(t,p)=>{const b=neu('button','',t);b.type='button';b.onclick=()=>stoebern(kasten,feld,p);kasten.append(b);};
 if(r.eltern!==null)zeile('⬆️ '+__K('clips.hoch'),r.eltern);
 r.ordner.forEach(o=>zeile('📁 '+o.name,o.pfad));
 if(!r.ordner.length)kasten.append(neu('div','sub',__K('clips.keine_ordner')));kasten.scrollTop=0;}
async function oeffnen(p){sag('');const r=await hol('/clips/oeffnen',{pfad:p});if(!r.ok)return sag(r.fehler);WAHL.clear();filterLeer();leiste();lage();}
async function start(){const r=await hol('/clips/start');if(!r.ok)return sag(r.fehler);
 if(!el('ziel').value)el('ziel').value=r.ziel;const v=el('vor');v.textContent='';
 r.vorschlaege.forEach(p=>{const b=neu('button','','💾 '+__K('clips.karte',{p:p}));b.type='button';b.onclick=()=>oeffnen(p);v.append(b);});}
async function lage(){clearTimeout(T);const r=await hol('/clips/lage');if(!r.ok)return sag(r.fehler);L=r;
 const zu=!r.ordner;el('auf').hidden=!zu;el('offen').hidden=zu;el('inhalt').hidden=!r.fertig||!r.anzahl;
 if(r.kopie.laeuft)kopieStand();
 if(zu){start();return;}
 el('o_pfad').textContent=r.ordner;el('o_bal').hidden=!r.laeuft;
 if(r.laeuft){const b=el('o_bal');if(r.gelesen){b.max=r.gefunden;b.value=r.gelesen;}else b.removeAttribute('value');
  el('o_info').textContent=__K(r.gelesen?'clips.liest':'clips.sucht',{a:__Z(r.gelesen),n:__Z(r.gefunden)});el('o_msg').textContent='';T=setTimeout(lage,400);return;}
 if(r.fehler){el('o_info').textContent='';el('o_msg').textContent='⚠️ '+__K(r.fehler);return;}
 el('o_info').textContent=r.anzahl?__K('clips.anzahl',{n:__Z(r.anzahl),g:gr(r.groesse),von:tag(r.von+'T00:00'),bis:tag(r.bis+'T00:00')}):'';
 el('o_msg').textContent=[r.anzahl?'':__K('clips.leer'),r.gekuerzt?__K('clips.gekuerzt'):'',r.nicht_lesbar?__K('clips.nicht_lesbar',{n:r.nicht_lesbar}):''].filter(Boolean).join(' ');
 if(r.anzahl){filterBauen();laden();}}
// ---- Filter
function opt(s,wert,text){const o=neu('option','',text);o.value=wert;s.append(o);}
function filterBauen(){const a=el('f_art'),o=el('f_ort'),av=a.value,ov=o.value;a.textContent='';o.textContent='';
 opt(a,'',__K('clips.alle'));Object.keys(L.arten).sort().forEach(k=>opt(a,k,__K('clips.art.'+k)+' ('+__Z(L.arten[k])+')'));
 opt(o,'',__K('clips.alle'));
 const grp=(t,l)=>{if(!l.length)return;const g=neu('optgroup');g.label=t;l.forEach(x=>opt(g,x[0],x[1]));o.append(g);};
 grp(__K('clips.plaetze'),L.plaetze.slice(0,300).map(p=>[p.id,platzName(p)+' ('+__Z(p.clips)+')']));
 grp(__K('clips.orte'),L.orte.map(x=>['o:'+x.name,x.name+' ('+__Z(x.clips)+')']));
 if(L.ohne_ort)opt(o,'ohne',__K('clips.ohne_ort')+' ('+__Z(L.ohne_ort)+')');
 a.value=av;if(a.selectedIndex<0)a.value='';o.value=ov;if(o.selectedIndex<0)o.value='';
 const w=el('was');w.textContent='';Object.keys(SYM).forEach(k=>{const n=L.was[k]||0,b=neu('button','',SYM[k]+' '+__K('clips.was.'+k));b.type='button';b.append(neu('small','',__Z(n)));
  b.disabled=!n;b.setAttribute('aria-pressed',WAS.has(k));b.onclick=()=>{WAS.has(k)?WAS.delete(k):WAS.add(k);b.setAttribute('aria-pressed',WAS.has(k));laden();};w.append(b);});
 plaetze();}
function plaetze(){const oft=L.plaetze.filter(p=>p.besuche>1),z=el('plz');el('plk').hidden=!oft.length;z.textContent='';
 (PLZALLE?oft:oft.slice(0,8)).forEach(p=>{const b=neu('button','',platzName(p));b.type='button';b.setAttribute('aria-pressed',el('f_ort').value===p.id);
  b.append(neu('small','',__K('clips.platz.zeile',{b:__Z(p.besuche),c:__Z(p.clips),p:__Z(p.personen)})),neu('small','',__K('clips.platz.zuletzt',{t:zeit(p.letzter,true)})));
  b.onclick=()=>{const o=el('f_ort');o.value=o.value===p.id?'':p.id;if(o.selectedIndex<0){opt(o,p.id,platzName(p));o.value=p.id;}laden();};z.append(b);});
 el('b_plz').hidden=PLZALLE||oft.length<=8;}
function filterLeer(){WAS.clear();['f_art','f_ort','f_von','f_bis','f_uvon','f_ubis'].forEach(i=>el(i).value='');}
function frage(){const p=new URLSearchParams();if(WAS.size)p.set('was',[...WAS].join(','));
 ['art','ort','von','bis','uvon','ubis'].forEach(k=>{const v=el('f_'+k).value;if(v)p.set(k,v);});return p;}
function laden(){LAUF++;SEITE=0;SEITEN=1;LISTE=[];LADT=false;plaetze();el('b_filter').hidden=![...frage()].length;mehr(true);}
async function mehr(erste){if(LADT||SEITE>=SEITEN)return;LADT=true;const lauf=LAUF,p=frage();p.set('seite',SEITE+1);const r=await hol('/clips/liste?'+p);
 if(lauf!==LAUF)return;LADT=false;if(!r.ok)return sag(r.fehler);
 SEITE=r.seite;SEITEN=r.seiten;const g=el('cg'),f=document.createDocumentFragment();if(erste)g.textContent='';
 r.clips.forEach(c=>{LISTE.push(c);f.append(karte(c,LISTE.length-1));});g.append(f);
 el('treffer').textContent=r.treffer?__K('clips.treffer',{n:__Z(r.treffer),g:gr(r.groesse)}):__K('clips.keine_treffer');
 el('b_alle').hidden=!r.treffer;el('b_mehr').hidden=SEITE>=SEITEN;if(SEITE<SEITEN){SICHT.unobserve(el('b_mehr'));SICHT.observe(el('b_mehr'));}}
const SICHT=new IntersectionObserver(e=>{if(e.some(x=>x.isIntersecting))mehr();},{rootMargin:'600px'});
function was(c){return c.was.map(w=>SYM[w]+' '+__K('clips.was.'+w)).join(' · ');}
function karte(c,i){const d=neu('div','c'+(WAHL.has(c.id)?' an':'')),b=neu('button','sp'),bild=neu('span','b'),t=neu('span','t');b.type='button';d.dataset.id=c.id;
 if(c.bild){const im=neu('img');im.loading='lazy';im.decoding='async';im.alt='';im.src='/clips/bild/'+c.id;im.onerror=()=>{bild.textContent='🎞️';};bild.append(im);}else bild.textContent=c.leer?'⚠️':'🎞️';
 t.append(neu('b','',zeit(c.zeit,true)),neu('span','',__K('clips.art.'+c.art)+(c.dauer?' · '+uhr(c.dauer):'')+' · '+gr(c.groesse)),neu('span','',c.leer?__K('clips.beschaedigt'):was(c)||'–'),neu('span','',ortVon(c)||'–'));
 b.append(bild,t);b.onclick=()=>spiel(i);
 const l=neu('label'),h=neu('input');h.type='checkbox';h.checked=WAHL.has(c.id);h.setAttribute('aria-label',__K('clips.waehlen',{t:zeit(c.zeit,true)}));
 h.onchange=()=>{h.checked?WAHL.set(c.id,c.groesse):WAHL.delete(c.id);d.classList.toggle('an',h.checked);leiste();};l.append(h);d.append(b,l);return d;}
function haken(){el('cg').querySelectorAll('.c').forEach(d=>{const an=WAHL.has(d.dataset.id);d.classList.toggle('an',an);d.querySelector('input').checked=an;});leiste();}
async function alle(){const p=frage();p.set('ids','1');const r=await hol('/clips/liste?'+p);if(!r.ok)return sag(r.fehler);r.ids.forEach(i=>WAHL.set(i,0));haken();}
// ---- Auswahl kopieren
function leiste(){const n=WAHL.size,k=L&&L.kopie.laeuft;el('leiste').hidden=!n&&!k&&!el('l_msg').textContent;el('l_text').textContent=n?__K('clips.gewaehlt',{n:__Z(n)}):'';
 el('l_kop').hidden=el('l_keine').hidden=!n||k;if(!n||k)el('l_ziel').hidden=true;el('l_lauf').hidden=!k;}
async function kopieren(){const m=el('l_msg');m.textContent='';const r=await hol('/clips/kopieren',{ids:[...WAHL.keys()],ziel:el('ziel').value,begleit:el('begleit').checked});
 if(!r.ok){m.textContent='⚠️ '+__K(r.fehler);return;}kopieStand();}
async function kopieStand(){clearTimeout(KT);const r=await hol('/clips/lage');if(!r.ok)return;L.kopie=r.kopie;const k=r.kopie,m=el('l_msg');
 el('l_bal').value=k.summe?Math.min(1,k.bytes/k.summe):0;
 if(k.laeuft){m.textContent=__K('clips.kopiert_lauf',{a:__Z(k.fertig),n:__Z(k.anzahl)});leiste();KT=setTimeout(kopieStand,500);return;}
 const f=k.fehlgeschlagen.length;
 m.textContent=[k.fehler?'⚠️ '+__K(k.fehler):'',k.abgebrochen?__K('clips.abgebrochen'):'',(f||k.fehler||k.abgebrochen?'':'✅ ')+__K('clips.kopiert',{n:__Z(k.kopiert),z:k.ziel}),k.schon_da?__K('clips.schon_da',{n:__Z(k.schon_da)}):'',
  f?'⚠️ '+__K('clips.nicht_kopiert',{n:__Z(f),l:k.fehlgeschlagen.slice(0,5).join(', ')+(f>5?' …':'')}):''].filter(Boolean).join(' ');leiste();}
// ---- Abspielen
async function spiel(i){if(i<0||i>=LISTE.length)return;PI=i;const c=LISTE[i],v=el('v'),w=el('p_warn');w.hidden=true;el('p_mark').textContent='';
 el('p_titel').textContent=zeit(c.zeit);el('p_info').textContent='';el('p_vor').disabled=i===0;el('p_nach').disabled=i>=LISTE.length-1&&SEITE>=SEITEN;
 if(!el('pl').open)el('pl').showModal();v.pause();v.removeAttribute('src');v.load();
 const d=await hol('/clips/clip?id='+c.id);if(PI!==i||!el('pl').open)return;
 const warn=k=>{w.textContent='⚠️ '+__K(k);w.hidden=false;};
 if(!d.ok){v.hidden=true;return warn(d.fehler);}
 el('p_info').textContent=[__K('clips.art.'+d.art)+(d.grund?' ('+__K('clips.grund.'+d.grund)+(d.kmh!=null?', '+d.kmh+' km/h':'')+')':''),was(d),d.nah?__K('clips.nah'):'',ortVon(d),(d.ordner?d.ordner+'/':'')+d.name,gr(d.groesse)].filter(Boolean).join(' · ')
  +(d.daten_kaputt?' · '+__K('clips.daten_kaputt'):'');
 v.hidden=!d.spielbar;if(!d.spielbar)return warn('clips.beschaedigt_lang');
 v.onerror=()=>{if(v.getAttribute('src'))warn(d.codec==='h265'?'clips.h265':'clips.spielt_nicht');};
 v.onloadedmetadata=()=>{if(!v.videoWidth)warn(d.codec==='h265'?'clips.h265':'clips.spielt_nicht');};
 v.src='/clips/video/'+c.id;v.play().catch(()=>{});
 d.marken.slice(0,40).forEach(m=>{const b=neu('button','',uhr(m.von)+' '+SYM[m.was]+' '+__K('clips.was.'+m.was));b.type='button';
  if(m.kameras.length)b.append(neu('small','',m.kameras.map(x=>__K('clips.kamera.'+x)).join(', ')));b.onclick=()=>{v.currentTime=m.von;v.play().catch(()=>{});};el('p_mark').append(b);});}
async function weiter(n){if(PI+n>=LISTE.length){LADT=false;await mehr();}spiel(PI+n);}
el('pl').addEventListener('close',()=>{const v=el('v');v.pause();v.removeAttribute('src');v.load();PI=-1;});
el('p_zu').onclick=()=>el('pl').close();el('p_vor').onclick=()=>weiter(-1);el('p_nach').onclick=()=>weiter(1);
el('b_auf').onclick=()=>oeffnen(el('pfad').value);el('pfad').onkeydown=e=>{if(e.key==='Enter')oeffnen(el('pfad').value);};
el('b_such').onclick=()=>stoebern(el('ordn'),el('pfad'),el('pfad').value);el('z_such').onclick=()=>stoebern(el('z_ordn'),el('ziel'),el('ziel').value);
el('b_neu').onclick=()=>oeffnen(L.ordner);
el('b_zu').onclick=async()=>{await hol('/clips/schliessen',{});WAHL.clear();filterLeer();leiste();lage();};
['art','ort','von','bis','uvon','ubis'].forEach(k=>el('f_'+k).onchange=laden);
el('b_filter').onclick=()=>{filterLeer();filterBauen();laden();};el('b_plz').onclick=()=>{PLZALLE=true;plaetze();};
el('b_mehr').onclick=()=>mehr();el('b_alle').onclick=alle;
el('l_keine').onclick=()=>{WAHL.clear();el('l_msg').textContent='';haken();};
el('l_kop').onclick=()=>{el('l_msg').textContent='';el('l_ziel').hidden=!el('l_ziel').hidden;};el('z_los').onclick=kopieren;
el('l_stopp').onclick=()=>hol('/clips/abbrechen',{});
lage();
</script></body></html>"""
