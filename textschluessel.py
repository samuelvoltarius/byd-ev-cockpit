# -*- coding: utf-8 -*-
"""Textschluessel (1.28, F-7): Texte ueber einen festen Schluessel statt "deutschen Satz suchen und ersetzen".

Bisher uebersetzt das Cockpit, indem es im fertigen Dokument jeden deutschen Text sucht und durch den englischen ersetzt (_I18N in
evcockpit.py, I18N_BODY). Das bricht, sobald sich ein Komma im deutschen Satz aendert. Neu: jeder Text hat einen Schluessel
(z. B. "einrichtung.weiter"); Deutsch ist nur eine Sprache von mehreren.

So wird es benutzt:
  HTML    <h1 data-t=einrichtung.titel></h1>         leer lassen - beim Ausliefern kommt der deutsche Text hinein (geht auch ohne JS),
                                                     im Browser setzt __K den Text der gewaehlten Sprache.
          data-t-title / data-t-aria-label / data-t-placeholder = Schluessel fuer diese Attribute.
  JS      __K("einrichtung.weiter")  oder  __K("x.y", {n: 3})  fuer "{n}" im Text.
  Python  t("einrichtung.weiter", "en")

Verhaeltnis zum alten Weg: _I18N bleibt unveraendert und gilt weiter fuer alles, was noch nicht umgestellt ist. Jeder Schluessel traegt
zusaetzlich sein Paar Deutsch -> Englisch in _I18N ein (nur wenn es dort noch fehlt), damit auch alte Stellen mit demselben Satz
uebersetzt bleiben. Umgestellt sind (1.28): der Rahmen (Kopf jeder Unterseite, Startseite oben, Darstellung, Sprache) und die
Einrichtung (Titel, Schritte, Knoepfe, erster Schritt). Neue Sprachen: hier je Schluessel ergaenzen; fehlt eine, gilt Deutsch."""
import json
import re

SPRACHEN = ("de", "en")

TEXTE = {
    # ---------------------------------------------------------------- Rahmen
    "rahmen.mein_auto": {"de": "← Mein Auto", "en": "← My car"},
    "rahmen.darstellung": {"de": "Darstellung", "en": "Appearance"},
    "rahmen.darstellung.titel": {"de": "Darstellung: Automatisch, Hell oder Dunkel", "en": "Appearance: automatic, light or dark"},
    "rahmen.thema.auto": {"de": "Automatisch", "en": "Automatic"},
    "rahmen.thema.hell": {"de": "Hell", "en": "Light"},
    "rahmen.thema.dunkel": {"de": "Dunkel", "en": "Dark"},
    "rahmen.thema.kachel": {"de": "Hell / Dunkel", "en": "Light / Dark"},
    "rahmen.aktualisieren": {"de": "Aktualisieren", "en": "Refresh"},
    "rahmen.mehr": {"de": "Mehr", "en": "More"},
    "rahmen.sprache": {"de": "Deutsch / English", "en": "Deutsch / English"},
    "rahmen.sprache.unter": {"de": "Sprache wechseln", "en": "Change language"},
    # ---------------------------------------------------------------- Einrichtung
    "einrichtung.seite": {"de": "Einrichtung", "en": "Setup"},          # Unterzeile im Kopf (aus dem Seitentitel)
    "einrichtung.titel": {"de": "EV-Cockpit einrichten", "en": "Set up EV-Cockpit"},
    "einrichtung.unter": {"de": "Dein Auto, dein Rechner, deine Daten.", "en": "Your car, your computer, your data."},
    "einrichtung.schritt.1": {"de": "Hinweise", "en": "Notes"},
    "einrichtung.schritt.2": {"de": "Datenquelle", "en": "Data source"},
    "einrichtung.schritt.3": {"de": "Dein Auto", "en": "Your car"},
    "einrichtung.schritt.4": {"de": "Aussehen", "en": "Look"},
    "einrichtung.schritt.5": {"de": "Extras", "en": "Extras"},
    "einrichtung.titel.1": {"de": "Bevor es losgeht", "en": "Before we start"},
    "einrichtung.unter.1": {"de": "Kurz die Hinweise lesen und bestätigen.", "en": "Please read and confirm the notes."},
    "einrichtung.titel.2": {"de": "Deine Datenquelle", "en": "Your data source"},
    "einrichtung.unter.2": {"de": "Woher kommen die Werte deines Autos?", "en": "Where do your car's values come from?"},
    "einrichtung.titel.3": {"de": "Dein Auto", "en": "Your car"},
    "einrichtung.unter.3": {"de": "Welches Fahrzeug, und wie groß ist der Akku?", "en": "Which vehicle, and how big is the battery?"},
    "einrichtung.titel.4": {"de": "Dein Cockpit", "en": "Your cockpit"},
    "einrichtung.unter.4": {"de": "Ein Foto und wie oft nachgefragt wird.", "en": "A photo and how often it's polled."},
    "einrichtung.titel.5": {"de": "Extras", "en": "Extras"},
    "einrichtung.unter.5": {"de": "Alles freiwillig — lass ruhig alles aus.", "en": "All optional — feel free to leave everything off."},
    "einrichtung.weiter": {"de": "Weiter →", "en": "Next →"},
    "einrichtung.zurueck": {"de": "← Zurück", "en": "← Back"},
    "einrichtung.fertig": {"de": "✅ Fertig — Cockpit starten", "en": "✅ Done — start cockpit"},
    "einrichtung.daten_lokal": {"de": "Deine Daten bleiben auf diesem Rechner.", "en": "Your data stays on this computer."},
    "einrichtung.kurz_vorab": {"de": "Kurz vorab", "en": "Quick note first"},
    "einrichtung.alle_hinweise": {"de": "Alle Hinweise lesen", "en": "Read all notes"},
    "einrichtung.einverstanden": {"de": "Gelesen und einverstanden", "en": "Read and agreed"},
    "einrichtung.panoptes.frage": {"de": "⏳ Frage das Auto …", "en": "⏳ Asking the car …"},
    "einrichtung.panoptes.verbunden": {"de": "Verbunden — Akku {soc} %", "en": "Connected — battery {soc} %"},
    "einrichtung.panoptes.verbunden_internet": {"de": "Verbunden über das Internet. Bitte jetzt speichern.",
                                                "en": "Connected over the internet. Please save now."},
}

_PLATZ = re.compile(r"\{(\w+)\}")


def t(schluessel, sprache="de", **werte):
    """Text zum Schluessel in der Sprache (fehlt sie: Deutsch; fehlt der Schluessel: der Schluessel selbst, damit es auffaellt)."""
    e = TEXTE.get(schluessel)
    if e is None:
        return schluessel
    s = e.get(sprache) or e["de"]
    return _PLATZ.sub(lambda m: str(werte.get(m.group(1), m.group(0))), s)


def fuer_i18n():
    """Deutsch -> Englisch aller Schluessel ohne Platzhalter, fuer den alten Ersetzen-Weg (_I18N)."""
    return {e["de"].strip(): e["en"].strip() for e in TEXTE.values() if "{" not in e["de"] and e.get("en")}


def js_kopf():
    """<script> fuer den Kopf jeder Seite: window.__TK__ und __K(schluessel, werte). Steht nach __LANG__ (I18N_HEAD)."""
    return ("<script>window.__TK__=" + json.dumps(TEXTE, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + ";"
            "window.__K=function(k,w){var e=window.__TK__[k];if(!e)return k;var s=e[window.__LANG__]||e.de;"
            "return w?s.replace(/\\{(\\w+)\\}/g,function(m,n){return w[n]!=null?w[n]:m;}):s;};"
            "window.__KSetzen=function(r){if(!r||!r.querySelectorAll)return;var l=[r].concat(Array.prototype.slice.call(r.querySelectorAll("
            "'[data-t],[data-t-title],[data-t-aria-label],[data-t-placeholder]')));for(var i=0;i<l.length;i++){var x=l[i];if(!x.getAttribute)continue;"
            "var k=x.getAttribute('data-t');if(k&&window.__TK__[k])x.textContent=window.__K(k);"
            "['title','aria-label','placeholder'].forEach(function(a){var q=x.getAttribute('data-t-'+a);if(q&&window.__TK__[q])x.setAttribute(a,window.__K(q));});}};"
            "</script>")


_LEER = re.compile(r'(<(\w+)\b[^>]*?\sdata-t=["\']?([\w.]+)["\']?[^>]*>)(</\2>)')
_ATTR = re.compile(r'\sdata-t-(title|aria-label|placeholder)=["\']?([\w.]+)["\']?')


def fuellen(h, sprache="de"):
    """Leere Elemente mit data-t bekommen beim Ausliefern ihren Text (Deutsch), Attribute mit data-t-* ihren Wert.
    So bleibt die Seite ohne JavaScript lesbar und der alte Ersetzen-Weg findet den deutschen Text wie bisher."""
    def esc(s):
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    h = _LEER.sub(lambda m: m.group(1) + esc(t(m.group(3), sprache)) + m.group(4), h)

    def tag(m):
        x = m.group(0)
        ende = "/>" if x.endswith("/>") else ">"
        for a, k in _ATTR.findall(x):
            if not re.search(r"\s%s=" % re.escape(a), x):
                x = x[:-len(ende)] + ' %s="%s"' % (a, esc(t(k, sprache)).replace('"', "&quot;")) + ende
        return x
    return re.sub(r"<\w[^>]*\sdata-t-(?:title|aria-label|placeholder)=[^>]*>", tag, h)
