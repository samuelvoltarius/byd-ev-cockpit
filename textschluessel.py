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
    "rahmen.anordnen": {"de": "Anordnen", "en": "Arrange"},
    "rahmen.ansicht": {"de": "Hell/Dunkel", "en": "Light/dark"},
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
    # ---------------------------------------------------------------- Clips am PC (clips_seite.py)
    "clips.titel": {"de": "Aufnahmen am PC", "en": "Recordings on this PC"},
    "clips.unter": {"de": "Aufnahmen von der SD-Karte des Autos oder aus einem Ordner ansehen und aussortieren. Alles bleibt auf diesem Rechner, die Originale werden nur gelesen.",
        "en": "View and pick recordings from the car's SD card or from a folder. Everything stays on this computer; the originals are only read."},
    "clips.karte": {"de": "Karte öffnen: {p}", "en": "Open card: {p}"},
    "clips.pfad": {"de": "Ordner mit Panoptes-Aufnahmen", "en": "Folder with Panoptes recordings"},
    "clips.oeffnen": {"de": "Öffnen", "en": "Open"},
    "clips.durchsuchen": {"de": "Durchsuchen", "en": "Browse"},
    "clips.hoch": {"de": "Eine Ebene höher", "en": "Up one level"},
    "clips.keine_ordner": {"de": "Keine Unterordner", "en": "No subfolders"},
    "clips.neu_lesen": {"de": "Neu einlesen", "en": "Read again"},
    "clips.anderer": {"de": "Anderer Ordner", "en": "Other folder"},
    "clips.sucht": {"de": "Suche Aufnahmen … {n} gefunden", "en": "Looking for recordings … {n} found"},
    "clips.liest": {"de": "Lese Aufnahmen … {a} von {n}", "en": "Reading recordings … {a} of {n}"},
    "clips.anzahl": {"de": "{n} Aufnahmen · {g} · {von} bis {bis}", "en": "{n} recordings · {g} · {von} to {bis}"},
    "clips.leer": {"de": "Hier sind keine Aufnahmen von Panoptes. Auf der Karte liegen sie meist im Ordner „Panoptes“.",
        "en": "There are no Panoptes recordings here. On the card they are usually in the folder “Panoptes”."},
    "clips.gekuerzt": {"de": "Der Ordner ist sehr groß, es wurde nicht alles eingelesen. Bitte einen kleineren Ordner öffnen.",
        "en": "The folder is very large and was not read completely. Please open a smaller folder."},
    "clips.nicht_lesbar": {"de": "{n} Einträge ließen sich nicht lesen.", "en": "{n} entries could not be read."},
    "clips.was": {"de": "Was ist zu sehen?", "en": "What can be seen?"},
    "clips.was.person": {"de": "Person", "en": "Person"},
    "clips.was.auto": {"de": "Auto", "en": "Car"},
    "clips.was.rad": {"de": "Zweirad", "en": "Two-wheeler"},
    "clips.was.tier": {"de": "Tier", "en": "Animal"},
    "clips.was.stoss": {"de": "Stoß", "en": "Impact"},
    "clips.was.bremsen": {"de": "Starkes Bremsen", "en": "Hard braking"},
    "clips.was.schleudern": {"de": "Schleudern", "en": "Skidding"},
    "clips.stoss_hinweis": {"de": "Gezeigt wird, was das Auto erkannt und zum Clip dazugeschrieben hat. Einen Stoß am geparkten Auto vermerkt es erst ab Panoptes 0.1.43.57, bei älteren Aufnahmen fehlt er.",
        "en": "Shows what the car recognised and stored with the clip. It notes an impact on the parked car from Panoptes 0.1.43.57 on; older recordings do not have it."},
    "clips.art": {"de": "Art", "en": "Type"},
    "clips.art.waechter": {"de": "Wächter", "en": "Guard"},
    "clips.art.fahrt": {"de": "Fahrtaufnahme", "en": "Drive recording"},
    "clips.art.annaeherung": {"de": "Annäherung", "en": "Approach"},
    "clips.art.ereignis": {"de": "Ereignis", "en": "Event"},
    "clips.art.rueckblick": {"de": "Rückblick", "en": "Replay"},
    "clips.art.dashcam": {"de": "Dashcam", "en": "Dashcam"},
    "clips.art.verbunden": {"de": "Verbundene Aufnahmen", "en": "Joined recordings"},
    "clips.grund.bremsen": {"de": "starkes Bremsen", "en": "hard braking"},
    "clips.grund.stoss": {"de": "Stoß", "en": "Impact"},
    "clips.grund.bewegung": {"de": "Bewegung", "en": "motion"},
    "clips.grund.person": {"de": "Person", "en": "Person"},
    "clips.grund.manuell": {"de": "von Hand", "en": "by hand"},
    "clips.grund.sonstiges": {"de": "Sonstiges", "en": "other"},
    "clips.grund.schleudern": {"de": "Schleudern", "en": "Skidding"},
    "clips.grund.ueberschlag": {"de": "Überschlag", "en": "rollover"},
    "clips.ort": {"de": "Ort", "en": "Place"},
    "clips.orte": {"de": "Orte", "en": "Places"},
    "clips.alle": {"de": "Alle", "en": "All"},
    "clips.ohne_ort": {"de": "Ohne Ort", "en": "No place"},
    "clips.von": {"de": "Von Tag", "en": "From day"},
    "clips.bis": {"de": "Bis Tag", "en": "To day"},
    "clips.uvon": {"de": "Uhrzeit ab", "en": "Time from"},
    "clips.ubis": {"de": "Uhrzeit bis", "en": "Time to"},
    "clips.platz": {"de": "Parkplatz {n}", "en": "Parking spot {n}"},
    "clips.plaetze": {"de": "Wiederkehrende Parkplätze", "en": "Recurring parking spots"},
    "clips.plaetze.unter": {"de": "Aufnahmen des Wächters im Umkreis von rund 80 m. Antippen zeigt nur diesen Platz.",
        "en": "Guard recordings within about 80 m. Tap to show only this spot."},
    "clips.plaetze.alle": {"de": "Alle Parkplätze zeigen", "en": "Show all parking spots"},
    "clips.platz.zeile": {"de": "{b}-mal geparkt · {c} Aufnahmen · {p} mit Person",
        "en": "parked {b} times · {c} recordings · {p} with a person"},
    "clips.platz.zuletzt": {"de": "zuletzt {t}", "en": "last {t}"},
    "clips.treffer": {"de": "{n} Treffer · {g}", "en": "{n} matches · {g}"},
    "clips.keine_treffer": {"de": "Keine Treffer", "en": "No matches"},
    "clips.filter_weg": {"de": "Filter löschen", "en": "Clear filters"},
    "clips.alle_waehlen": {"de": "Alle Treffer auswählen", "en": "Select all matches"},
    "clips.mehr": {"de": "Mehr anzeigen", "en": "Show more"},
    "clips.waehlen": {"de": "Clip vom {t} auswählen", "en": "Select clip from {t}"},
    "clips.gewaehlt": {"de": "{n} ausgewählt", "en": "{n} selected"},
    "clips.keine": {"de": "Auswahl aufheben", "en": "Clear selection"},
    "clips.kopieren": {"de": "Auswahl kopieren", "en": "Copy selection"},
    "clips.ziel": {"de": "Wohin kopieren?", "en": "Copy to where?"},
    "clips.los": {"de": "Jetzt kopieren", "en": "Copy now"},
    "clips.begleit": {"de": "Begleitdaten mitkopieren", "en": "Copy the companion data too"},
    "clips.begleit.unter": {"de": "Erkanntes, Vorschaubild und genauer Standort. Zum Weitergeben besser weglassen. Auch im Video selbst kann der Standort stehen.",
        "en": "Detections, preview image and exact location. Better left out when sharing. The video itself may also contain the location."},
    "clips.abbrechen": {"de": "Abbrechen", "en": "Cancel"},
    "clips.kopiert_lauf": {"de": "Kopiere … {a} von {n}", "en": "Copying … {a} of {n}"},
    "clips.kopiert": {"de": "{n} Aufnahmen kopiert nach {z}.", "en": "{n} recordings copied to {z}."},
    "clips.schon_da": {"de": "{n} waren schon dort.", "en": "{n} were already there."},
    "clips.nicht_kopiert": {"de": "{n} ließen sich nicht kopieren: {l}", "en": "{n} could not be copied: {l}"},
    "clips.abgebrochen": {"de": "Abgebrochen.", "en": "Cancelled."},
    "clips.neuer": {"de": "Neuerer", "en": "Newer"},
    "clips.aelter": {"de": "Älterer", "en": "Older"},
    "clips.schliessen": {"de": "Schließen", "en": "Close"},
    "clips.nah": {"de": "nah am Auto", "en": "close to the car"},
    "clips.kamera.front": {"de": "vorne", "en": "front"},
    "clips.kamera.right": {"de": "rechts", "en": "right"},
    "clips.kamera.rear": {"de": "hinten", "en": "rear"},
    "clips.kamera.left": {"de": "links", "en": "left"},
    "clips.beschaedigt": {"de": "beschädigt", "en": "damaged"},
    "clips.beschaedigt_lang": {"de": "Diese Datei ist beschädigt oder unvollständig und lässt sich nicht abspielen. Das passiert, wenn beim Aufnehmen der Strom oder die Karte weg war.",
        "en": "This file is damaged or incomplete and cannot be played. This happens when power or the card was lost while recording."},
    "clips.daten_kaputt": {"de": "Begleitdaten nicht lesbar", "en": "companion data not readable"},
    "clips.h265": {"de": "Dieser Browser spielt H.265 nicht ab. Bitte Edge oder Chrome versuchen oder den Clip kopieren und mit VLC öffnen.",
        "en": "This browser does not play H.265. Please try Edge or Chrome, or copy the clip and open it with VLC."},
    "clips.spielt_nicht": {"de": "Dieser Browser kann den Clip nicht abspielen. Bitte kopieren und mit VLC öffnen.",
        "en": "This browser cannot play the clip. Please copy it and open it with VLC."},
    "clips.nur_hier": {"de": "Das geht nur am Rechner, auf dem das Cockpit läuft.",
        "en": "This only works on the computer the Cockpit runs on."},
    "clips.nur_hier.unter": {"de": "Dort im Browser http://127.0.0.1 mit dem Port des Cockpits öffnen, normalerweise http://127.0.0.1:8099/clips.",
        "en": "Open http://127.0.0.1 with the Cockpit's port in the browser there, normally http://127.0.0.1:8099/clips."},
    "clips.f.nur_hier": {"de": "Das geht nur am Rechner, auf dem das Cockpit läuft.",
        "en": "This only works on the computer the Cockpit runs on."},
    "clips.f.ordner": {"de": "Diesen Ordner gibt es nicht. Bitte den ganzen Pfad angeben, zum Beispiel E:\\Panoptes.",
        "en": "This folder does not exist. Please enter the full path, for example E:\\Panoptes."},
    "clips.f.lesen": {"de": "Der Ordner lässt sich nicht lesen. Steckt die Karte noch?",
        "en": "The folder cannot be read. Is the card still inserted?"},
    "clips.f.weg": {"de": "Dieser Clip ist nicht mehr da. Steckt die Karte noch?",
        "en": "This clip is no longer there. Is the card still inserted?"},
    "clips.f.anfrage": {"de": "Das hat nicht geklappt.", "en": "That did not work."},
    "clips.f.nichts": {"de": "Es ist kein Clip ausgewählt.", "en": "No clip is selected."},
    "clips.f.ziel": {"de": "In diesen Zielordner kann nicht kopiert werden. Gibt es ihn, und darfst du dort speichern?",
        "en": "Cannot copy to this folder. Does it exist, and are you allowed to save there?"},
    "clips.f.ziel_quelle": {"de": "Der Zielordner liegt bei den Originalen. Bitte einen Ordner außerhalb wählen.",
        "en": "The target folder is among the originals. Please choose a folder outside."},
    "clips.f.platz": {"de": "Im Zielordner ist zu wenig Platz.", "en": "There is not enough space in the target folder."},
    "clips.f.kopie": {"de": "Das Kopieren wurde wegen eines Fehlers beendet.", "en": "Copying stopped because of an error."},
    "clips.f.kopie_laeuft": {"de": "Es wird gerade schon kopiert.", "en": "A copy is already running."},
    "clips.weg_cockpit": {"de": "Das Cockpit antwortet nicht. Bitte neu starten.",
        "en": "The Cockpit does not respond. Please restart it."},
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
