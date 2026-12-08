# -*- coding: utf-8 -*-
"""Hell-Modus (1.28, F-7): eine helle Fassung JEDER Cockpit-Seite aus den Farben von F:/panoptes-gemeinsam/farben.json (Thema "hell").

Die Seiten sind ueber Jahre mit festen dunklen Farben gewachsen (LOOK_CSS, RAHMEN_CSS, mein_auto_seite.py, neu_look.py und viele Seiten
mit eigenem <style>). Statt jede Farbe von Hand doppelt zu pflegen, baut einbauen() beim Ausliefern aus allen <style>-Bloecken der Seite
ein zweites Stylesheet, das NUR die Farb-Angaben enthaelt - mit den hellen Farben. Es steht nach allen anderen und gewinnt dadurch bei
gleicher Spezifitaet. Feste Farben in style="..." (auch aus JavaScript) tauscht ein kleines Skript ueber dieselbe Tabelle.

Schalter: localStorage "evc_thema" = auto (wie das System, prefers-color-scheme) | hell | dunkel. Die Palette selbst ist unten
fest eingetragen (Stand farben.json 2026-12-08, hell.hauptaktion #3F7A00); test_hell_look prueft sie gegen die Datei, wenn es sie gibt.
Kontrast: Text mindestens 4,5:1 (WCAG 2.1), geprueft in test_hell_look und im Browser."""
import colorsys
import hashlib
import json
import re

# farben.json, themen.dunkel -> themen.hell (Rolle fuer Rolle)
DUNKEL = {"hintergrund": "#071A2B", "flaeche": "#0A2238", "flaeche_hoch": "#133248", "linie": "#1F4256", "text": "#EAF6F8",
          "text_leise": "#A9C7CE", "text_gedaempft": "#6E8E97", "hauptaktion": "#B5F23D", "auf_hauptaktion": "#1D2A00",
          "info": "#5FD6E6", "auf_info": "#002A33", "warnung": "#FFC266", "fehler": "#FF8A6B", "erfolg": "#B5F23D", "akzent_tief": "#0B5C66"}
HELL = {"hintergrund": "#EEF6F8", "flaeche": "#F6FBFC", "flaeche_hoch": "#E0EDF1", "linie": "#BCD3DA", "text": "#0A2238",
        "text_leise": "#3A5862", "text_gedaempft": "#5F7C86", "hauptaktion": "#3F7A00", "auf_hauptaktion": "#FFFFFF",
        "info": "#00758A", "auf_info": "#FFFFFF", "warnung": "#9A5B00", "fehler": "#B3361B", "erfolg": "#3F7A00", "akzent_tief": "#C9F5FB"}

# Feste Zuordnung: Palette und die haeufigen Nachbarn aus den alten Seiten
FEST = {DUNKEL[k].lower(): HELL[k] for k in DUNKEL}
FEST.update({
    "#0b2740": HELL["flaeche"], "#0f2c40": HELL["flaeche_hoch"], "#1d4152": HELL["linie"], "#43c9db": HELL["info"],
    "#e8fbfd": HELL["text"], "#ffffff": HELL["text"], "#8fb0b9": "#4F6B75", "#16506a": "#C9F5FB",
    "#04101b": HELL["hintergrund"], "#0d3a4a": "#DDF1F5", "#38bdf8": HELL["info"], "#22c55e": HELL["erfolg"],
})
FLAECHE_HELL = (0xE0, 0xED, 0xF1)      # dunkelste helle Flaeche: Text muss AUCH darauf 4,5:1 schaffen
# Abweichung von farben.json (begruendet): text_gedaempft (#5F7C86, dort "nur Nebensachen, mind. 3:1") steht im Cockpit auch in
# Ueberschriften und Beschriftungen. Die Karte F-7 verlangt fuer allen Text 4,5:1 - darum hier etwas dunkler (gleicher Farbton).
GEDAEMPFT_TEXT = "#4F6B75"
FEST[DUNKEL["text_gedaempft"].lower()] = GEDAEMPFT_TEXT
WEISS_TEXT = HELL["text"]

_FARBE = re.compile(r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b|rgba?\(\s*[0-9.%\s,/]+\)|(?<![-\w])white(?![-\w])")


# ---------------------------------------------------------------- Farbrechnung
def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def leuchtdichte(rgb):
    r, g, b = rgb[:3]
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def kontrast(a, b):
    la, lb = leuchtdichte(a), leuchtdichte(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in range(0, 6, 2)), (int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0)


def rgb_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(x)))) for x in rgb)


def _hls(rgb):
    return colorsys.rgb_to_hls(*(x / 255.0 for x in rgb))


def _aus_hls(h, l, s):
    return tuple(x * 255.0 for x in colorsys.hls_to_rgb(h, max(0.0, min(1.0, l)), max(0.0, min(1.0, s))))


def _dunkler_bis(h, l, s, gegen, ziel):
    """Helligkeit senken, bis der Kontrast gegen `gegen` mindestens `ziel` ist."""
    while l > 0.02 and kontrast(_aus_hls(h, l, s), gegen) < ziel:
        l -= 0.01
    return _aus_hls(h, l, s)


def hell_rgb(rgb):
    """Eine Farbe der dunklen Seite -> ihre helle Entsprechung (ohne Alpha)."""
    fest = FEST.get(rgb_hex(rgb).lower())
    if fest:
        return hex_rgb(fest)[0]
    if max(rgb) <= 10:
        return rgb                                   # Schwarz (Schatten, Video) bleibt
    h, l, s = _hls(rgb)
    y = leuchtdichte(rgb)
    if s >= 0.35 and y >= 0.12:
        # leuchtende Signalfarbe (Aqua, Limette, Koralle, Bernstein ...): Farbton bleibt, dunkel genug fuer Text auf hellen Flaechen
        return _dunkler_bis(h, min(l, 0.5), min(s, 0.9), FLAECHE_HELL, 4.6)
    if y < 0.12:
        # dunkle Flaeche/Verlauf -> helle Flaeche im selben Farbton
        return _aus_hls(h, max(0.86, min(0.97, 1.0 - l * 0.5)), s * 0.55)
    # helle oder mittlere Neutralfarbe (Text, Linien) -> dunkel genug fuer Text
    return _dunkler_bis(h, 1.0 - l, s * 0.6, FLAECHE_HELL, 4.6)


TEXT_GRUND = (0xD6, 0xE5, 0xE9)        # Text liegt oft auf Kachel-auf-Kachel: auch darauf 4,5:1


def _als_text(rgb):
    """Als Schriftfarbe (color): falls noetig etwas dunkler, damit sie auch auf gestapelten hellen Flaechen 4,5:1 schafft."""
    if leuchtdichte(rgb) > 0.4 or kontrast(rgb, TEXT_GRUND) >= 4.6:
        return rgb
    h, l, s = _hls(rgb)
    return _dunkler_bis(h, l, s, TEXT_GRUND, 4.6)


def _zahl(t, max_=255.0):
    t = t.strip()
    return float(t[:-1]) * max_ / 100.0 if t.endswith("%") else float(t)


def hell_farbe(text, art=""):
    """Eine Farbangabe als Text (#hex, rgb(), rgba(), white) -> helle Farbangabe als Text. Unbekanntes bleibt.
    art: "linie" (Rahmen, Trennlinie) | "flaeche" (Hintergrund) | "" (unbekannt, z. B. style-Attribut) - steuert nur die Deckkraft."""
    t = text.strip()
    try:
        if t.lower() == "white":
            return WEISS_TEXT
        if t.startswith("#"):
            rgb, a = hex_rgb(t)
            neu = rgb_hex(_als_text(hell_rgb(rgb)) if art == "text" else hell_rgb(rgb))
            return neu if a >= 1.0 else "rgba(%d,%d,%d,%s)" % (hex_rgb(neu)[0] + (_alpha(rgb, a, art),))
        teile = re.split(r"[\s,/]+", t[t.index("(") + 1:t.rindex(")")].strip())
        rgb = tuple(_zahl(x) for x in teile[:3])
        a = _zahl(teile[3], 1.0) if len(teile) > 3 else 1.0
        neu = hex_rgb(rgb_hex(_als_text(hell_rgb(rgb)) if art == "text" else hell_rgb(rgb)))[0]
        if a >= 1.0 and not t.lower().startswith("rgba"):
            return rgb_hex(neu)
        return "rgba(%d,%d,%d,%s)" % (neu + (_alpha(rgb, a, art),))
    except (ValueError, IndexError):
        return text


def _alpha(rgb, a, art=""):
    if max(rgb) <= 10:
        a = a * 0.45                                  # Schatten auf hell: leiser
    elif a < 0.3 and leuchtdichte(rgb) > 0.4 and _hls(rgb)[2] < 0.2:
        a = a * 0.5                                   # weisser Schleier (Kachel auf Kachel): auf hell nur halb so dunkel, sonst sinkt der Kontrast
    elif a < 0.3 and art == "linie":
        a = min(1.0, a * 1.4)                         # farbige Linien: etwas kraeftiger, damit sie auf hell sichtbar bleiben
    elif a < 0.5 and art in ("flaeche", ""):
        a = a * 0.7                                   # farbige Toenung hinter Text: zarter, damit Warn-/Fehlertext darauf 4,5:1 schafft
    return ("%.3f" % a).rstrip("0").rstrip(".") or "0"


def norm(text):
    return re.sub(r"\s+", "", text).lower()


def tausche(text, tabelle=None, art=""):
    return _FARBE.sub(lambda m: (tabelle or {}).get(norm(m.group(0))) or hell_farbe(m.group(0), art), text)


def _art(k):
    """Art der Angabe aus dem Eigenschaftsnamen (steuert Deckkraft und ob als Schrift nachgedunkelt wird)."""
    if any(x in k for x in ("border", "outline", "line", "shadow", "stroke")):
        return "linie"
    if "background" in k or k.startswith("--") and any(x in k for x in ("bg", "surface", "soft", "flaeche", "card", "deep", "ocean")):
        return "flaeche"
    if k == "color" or k.startswith("--"):
        return "text"                                 # Variablen wie --amber/--coral stehen meist (auch) als Schriftfarbe
    return ""


# ---------------------------------------------------------------- CSS
def _bloecke(css):
    """Oberste Ebene: (Vorspann, Inhalt) je {...}-Block. Kommentare fallen weg; Strings werden respektiert."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    i, n, start = 0, len(css), 0
    while i < n:
        c = css[i]
        if c in "\"'":
            j = css.find(c, i + 1)
            i = n if j < 0 else j + 1
            continue
        if c == "{":
            tief, j = 1, i + 1
            while j < n and tief:
                if css[j] in "\"'":
                    k = css.find(css[j], j + 1)
                    j = n if k < 0 else k + 1
                    continue
                tief += {"{": 1, "}": -1}.get(css[j], 0)
                j += 1
            yield css[start:i].strip(), css[i + 1:j - 1]
            i = start = j
            continue
        if c == ";" and css[start:i].strip().startswith("@"):
            start = i + 1                             # @import/@charset ohne Block
        i += 1


def _angaben(body):
    """Deklarationen an ';' trennen, ausser in Klammern und Strings (data:-URLs)."""
    teile, tief, akt, q = [], 0, "", ""
    for c in body:
        if q:
            akt += c
            if c == q:
                q = ""
            continue
        if c in "\"'":
            q = c
        elif c == "(":
            tief += 1
        elif c == ")":
            tief -= 1
        elif c == ";" and tief == 0:
            teile.append(akt)
            akt = ""
            continue
        akt += c
    teile.append(akt)
    return [t.strip() for t in teile if t.strip()]


def hell_css(css):
    """Aus einem Stylesheet nur die Farb-Angaben, mit hellen Farben (fuer das Zusatz-Stylesheet hinter allen anderen)."""
    out = []
    for vor, inhalt in _bloecke(css):
        v = vor.lower()
        if v.startswith("@font-face") or v.startswith("@import") or v.startswith("@charset") or v.startswith("@page"):
            continue
        if re.match(r"@(-webkit-)?keyframes", v):
            if _FARBE.search(inhalt):
                out.append(vor + "{" + tausche(inhalt) + "}")
            continue
        if v.startswith("@"):
            innen = hell_css(inhalt)
            if innen:
                out.append(vor + "{" + innen + "}")
            continue
        neu = []
        for d in _angaben(inhalt):
            if ":" not in d:
                continue
            k, w = d.split(":", 1)
            k = k.strip().lower()
            if k == "color-scheme":
                neu.append("color-scheme:" + w.replace("dark", "light"))
            elif k.startswith("--") or _FARBE.search(w):
                if k.startswith("--") and not _FARBE.search(w):
                    continue
                neu.append(k + ":" + tausche(w, art=_art(k)))
        if neu:
            out.append(vor + "{" + ";".join(neu) + "}")
    return "\n".join(out)


# ---------------------------------------------------------------- Seite
_CACHE = {}

SKRIPT = r"""<script>(function(){var M=__MAP__,K='evc_thema',A=['style','fill','stroke','stop-color'],mo=null;
var RX=/#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b|rgba?\([0-9.%\s,\/]+\)|(?<![-\w])white(?![-\w])/g;
function modus(){try{var m=localStorage.getItem(K);return m==='hell'||m==='dunkel'?m:'auto';}catch(e){return 'auto';}}
function hell(){var m=modus();return m==='hell'||(m==='auto'&&!!(window.matchMedia&&matchMedia('(prefers-color-scheme: light)').matches));}
function um(t){return t.replace(RX,function(c){return M[c.replace(/\s+/g,'').toLowerCase()]||c;});}
function el(e){if(!e||e.nodeType!==1)return;for(var i=0;i<A.length;i++){var a=A[i],v=e.getAttribute(a);if(!v)continue;
 var o=e['__evc_'+a];if(o&&o.s===v)continue;var n=um(v);if(n!==v){e['__evc_'+a]={o:v,s:n};e.setAttribute(a,n);}}}
function alle(r){if(!r||r.nodeType!==1)return;el(r);var l=r.querySelectorAll('[style],[fill],[stroke],[stop-color]');for(var i=0;i<l.length;i++)el(l[i]);}
function zurueck(){var l=document.querySelectorAll('*');for(var i=0;i<l.length;i++)for(var j=0;j<A.length;j++){var o=l[i]['__evc_'+A[j]];
 if(o){if(l[i].getAttribute(A[j])===o.s)l[i].setAttribute(A[j],o.o);delete l[i]['__evc_'+A[j]];}}}
function anwenden(){var h=hell(),s=document.getElementById('evc-hell');if(s)s.media=h?'all':'not all';
 document.documentElement.setAttribute('data-thema',h?'hell':'dunkel');
 var tc=document.querySelector('meta[name=theme-color]');if(tc)tc.setAttribute('content',h?'#F6FBFC':'#0A2238');
 if(!document.body)return;
 if(h){alle(document.body);if(!mo&&window.MutationObserver){mo=new MutationObserver(function(ms){ms.forEach(function(m){
  if(m.type==='attributes')el(m.target);else for(var i=0;i<m.addedNodes.length;i++)alle(m.addedNodes[i]);});});
  mo.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:A});}}
 else{if(mo){mo.disconnect();mo=null;}zurueck();}
 var T=window.__T||function(x){return x},w={auto:T('Automatisch'),hell:T('Hell'),dunkel:T('Dunkel')}[modus()];
 var b=document.querySelectorAll('.evc-thema-knopf');for(var i=0;i<b.length;i++){var t=b[i].querySelector('.evc-thema-wert');if(t)t.textContent=w;
  b[i].setAttribute('aria-label',T('Darstellung')+': '+w);}}
window.evcThema=function(m){try{localStorage.setItem(K,m);}catch(e){}anwenden();};
window.evcThemaWeiter=function(){var r={auto:'hell',hell:'dunkel',dunkel:'auto'};window.evcThema(r[modus()]);return false;};
window.evcThemaModus=modus;window.evcThemaZeigen=anwenden;
anwenden();
if(window.matchMedia){var q=matchMedia('(prefers-color-scheme: light)');if(q.addEventListener)q.addEventListener('change',anwenden);}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',anwenden);})();</script>"""


def einbauen(h):
    """Fertige Seite -> Seite mit hellem Zusatz-Stylesheet (id evc-hell) und Schalter-Skript. Steht hinter dem letzten <style>."""
    if 'id=evc-hell' in h or "<style" not in h:
        return h
    styles = re.findall(r"<style[^>]*>(.*?)</style>", h, flags=re.S)
    roh = "\n".join(styles)
    schl = hashlib.sha1(roh.encode("utf-8")).hexdigest()
    css = _CACHE.get(schl)
    if css is None:
        css = hell_css(roh)
        if len(_CACHE) > 64:
            _CACHE.clear()
        _CACHE[schl] = css
    tabelle = {}
    ohne_style = re.sub(r"<style[^>]*>.*?</style>", "", h, flags=re.S)
    for m in _FARBE.finditer(ohne_style):
        k = norm(m.group(0))
        if k not in tabelle and len(tabelle) < 600:
            neu = hell_farbe(m.group(0))
            if neu != m.group(0):
                tabelle[k] = neu
    block = ('<style id=evc-hell media="(prefers-color-scheme: light)">' + css.replace("</", "<\\/") + "</style>"
             + SKRIPT.replace("__MAP__", json.dumps(tabelle, separators=(",", ":"))))
    letzt = h.rfind("</style>")
    kopf_ende = h.find("</head>")
    if kopf_ende >= 0 and letzt < kopf_ende:
        return h[:kopf_ende] + block + h[kopf_ende:]
    return h[:letzt + 8] + block + h[letzt + 8:]


KNOPF = ('<button type=button class="btn evc-thema-knopf" onclick="return evcThemaWeiter()" title="Darstellung: Automatisch, Hell oder Dunkel">'
         '<span aria-hidden=true>◐</span><span class=bl> <span class=evc-thema-wert>Automatisch</span></span></button>')
