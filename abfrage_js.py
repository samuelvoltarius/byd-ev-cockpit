"""EV-Cockpit: die eine /data-Abfrage im Browser, gemeinsam fuer Startseite (mein_auto_seite) und Cockpit-Seite (cockpit_seiten).

Jede Abfrage meldet mit `sichtbar=1`, dass jemand hinschaut. Bleibt das laenger als SICHTBAR_FRIST (evcockpit.py) aus,
fragt der Server das Auto nicht mehr. Darum darf der Abstand hoechstens MAX_ABSTAND_MS sein. Reines Textmodul ohne Abhaengigkeiten.
"""

MAX_ABSTAND_MS = 20000

# evcAbfrage({abstand: () => ms, daten: (s, latenz_ms) => ..., start, fehler, ende}) -> {hole, plane, jetzt}
ABFRAGE_JS = r"""// Gemeinsame Abfrage (abfrage_js.py): eine Schleife fuer beide Ansichten
function evcAbfrage(o){
 let timer=null,laeuft=false;
 function plane(){
  clearTimeout(timer);
  if(document.hidden)return;          // Tab verborgen: nichts abrufen -> der Server pausiert die Abfragen beim Auto
  timer=setTimeout(hole,Math.min(__MAX_MS__,o.abstand()));}
 async function hole(){
  if(laeuft)return;laeuft=true;clearTimeout(timer);if(o.start)o.start();
  const t0=performance.now();
  try{
   const r=await fetch('/data?sichtbar='+(document.hidden?0:1),{cache:'no-store'});
   if(!r.ok)throw Error('HTTP '+r.status);
   const s=await r.json();o.daten(s,Math.round(performance.now()-t0));
  }catch(e){if(o.fehler)o.fehler(e);}
  finally{laeuft=false;if(o.ende)o.ende();plane();}}
 function jetzt(){clearTimeout(timer);fetch('/jetzt',{method:'POST'}).catch(function(){}).then(function(){setTimeout(hole,1500);});}
 document.addEventListener('visibilitychange',function(){if(document.hidden)clearTimeout(timer);else hole();});
 return {hole:hole,plane:plane,jetzt:jetzt};}
""".replace("__MAX_MS__", str(MAX_ABSTAND_MS))
