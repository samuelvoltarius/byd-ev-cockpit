"""Baut die Projektseite byd.serveone.at/panoptes/ (DE + EN) nach website/panoptes/.

Aufruf: python website/bau_panoptes.py <ordner-mit-screenshots>
Inhalt: von Alfred abgenommene Panoptes-README + DISCLAIMER.md Fassung 1. Bilder: 24 Screenshots (hell/dunkel,
PC/Handy), Musterdaten. Die Seite folgt hell/dunkel dem Geraet; die Screenshots wechseln passend mit.
"""
import html
import os
import shutil
import sys

# Version, Download-Link, Prüfsumme: NICHT hier, sondern in byd-community/public/versionen.json (siehe versionen_laden)
HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.environ.get("BYD_PANOPTES_ZIEL") or os.path.join(HIER, "panoptes")   # anderer Ordner nur fuer Vorschauen
VORSCHAU = ""                   # mit --vorschau: noindex (Vorschau unter nicht verlinktem Pfad)
NAME = "Alfred Aigner"
QUELLE = ""                      # Ordner mit den Screenshots (aus main())          # laut Impressum (Medieninhaber), fuer den Haftungstext

T = {
    "de": {
        "lang": "de", "andere": "en/", "andere_name": "English", "pfad": "",
        "title": "Panoptes – die Community-App für deinen BYD",
        "desc": "Panoptes ist eine kostenlose Community-App für BYD-Autos mit DiLink 3, 4 und 5, derzeit in der Beta-Phase: Wächter mit Kamera, Fahrten und Laden mit Kosten, Wallbox, Fernzugang, Telegram-Meldungen, Karte mit Ladesäulen und Verbindung zum Routenplaner.",
        "zurueck": "← BYD EU Community",
        "eyebrow": "Kostenlos · für BYD mit DiLink 3, 4 und 5 · Beta",
        "h1a": "Panoptes", "h1b": "dein BYD, wach und vernetzt",
        "sub": "Eine App, die direkt am Bildschirm in deinem Auto läuft. Dazu eine Oberfläche, die du am Handy oder PC öffnest: Wächter mit Kamera, Fahrten und Laden mit Kosten, deine Wallbox, Fernzugang, Meldungen über Telegram, eine eigene Karte mit Ladesäulen und die Verbindung zum Routenplaner.",
        "wichtig": "<b>Neu:</b> Panoptes gibt es jetzt öffentlich als <b>Beta-Version {V}</b>, mit Quellcode und <a href=\"#installieren\">Schritt-für-Schritt-Anleitung</a>. Getestet ist es bisher vor allem auf einem BYD Dolphin Surf (DiLink 3). Panoptes ist ein privates Freizeitprojekt und nicht von BYD. Bitte lies vor der Installation die <a href=\"hinweise.html\">Hinweise</a>.",
        "hero_alt_pc": "Panoptes 0.1.39 am Bildschirm im Auto: Startseite mit Ladestand, Reichweite und Schnellknöpfen",
        "hero_alt_handy": "Panoptes 0.1.39 am Handy: Startseite",
        "h_camp": "Camping-Modus <span class=\"bald\">Beta</span>",
        "camp_lead": "Seit 0.1.16.1: Du schläfst im Auto, und Panoptes passt auf Strom, Wächter und Bildschirm auf. Heizen ist noch in der Beta-Phase. Ab Werk läuft nur ein Probelauf; die Heizart wählst du auf der Camping-Seite.",
        "camp": [
            ("Was er tut", "<ul class=\"liste\"><li><b>Wächter „bewohnt“:</b> Solange Camping läuft, schreckt der Wächter nicht ab (kein Bildschirm, Licht oder Hupe) und meldet keinen Erschütterungsalarm, wenn du dich bewegst.</li><li><b>Nachtbildschirm:</b> Nach einer einstellbaren Zeit ohne Berührung wird der Bildschirm fast schwarz, mit großer Uhr und ein paar Zahlen. Ohne Töne.</li><li><b>Akku-Schutz und Restdauer:</b> Du legst eine Untergrenze fest (ab Werk 20 %). Panoptes zeigt, wie lange der Akku für die Heizung reicht, und hört vor der Grenze auf. Das Auto schaltet Panoptes nie ab.</li></ul>"),
            ("Einschalten", "<ul class=\"liste\"><li>Per Tipp am Bildschirm im Auto, nur im Stand (Gang P).</li><li>Am Handy über die Oberfläche von Panoptes.</li><li>Über Telegram mit <code>/camping</code>.</li><li>Planen zu einer festen Zeit (Start und Weckzeit) geht ab 0.1.17 über die Schnittstelle von Panoptes; die Bedienung im EV-Cockpit folgt.</li><li>Beim Losfahren endet Camping von selbst.</li></ul>"),
            ("Heizen: Beta", "<p><b>Panoptes heizt erst, wenn du auf der Camping-Seite eine Heizart wählst.</b> Bis dahin läuft ein Probelauf: Panoptes zeigt nur, was es tun würde, und schaltet nichts.</p><ul class=\"liste\"><li><b>Auto an:</b> Panoptes schaltet die Klimaanlage direkt.</li><li><b>Auto aus:</b> über die BYD-Cloud, dafür brauchst du ein BYD-Konto. Das weckt das Auto bei jedem Heizgang.</li></ul>"),
            ("Grenzen", "<ul class=\"liste\"><li><b>Kein Innenraumfühler:</b> Der Dolphin Surf hat keinen. Panoptes zeigt deshalb nie eine Innentemperatur und heizt in Intervallen nach der Außentemperatur („alle x Minuten für y Minuten“). Optional kannst du einen externen Fühler dazunehmen.</li><li><b>Verbrauch:</b> Grob 1,5 bis 3 % Akku pro Stunde bei 0 °C, wenn geheizt wird. Das ist eine Schätzung, kein Messwert; Panoptes lernt aus deinem echten Verbrauch.</li><li><b>Nach DC-Ladeende:</b> BYD schaltet das Auto dann selbst ab.</li><li>Camping ersetzt keine Aufsicht. Lass nie Kinder oder Tiere allein im Auto.</li></ul>"),
        ],
        "camp_bilder_lead": "Die Bilder stammen aus einem Emulator, nicht aus einem Auto. Darum steht bei den Werten „nicht verfügbar“, und die Modellangabe oben ist die des Emulators. Im Auto siehst du hier deine echten Werte. Klick auf ein Bild zum Vergrößern.",
        "camp_bilder": [
            ("Camping-Seite am Bildschirm im Auto: Einschalten, Akku, Heizdauer; oben der Hinweis „Probelauf“.", [("camping38", "display", "Camping-Seite von Panoptes: Camping ist aus, Knopf Einschalten, Hinweis Probelauf, Werte noch nicht verfügbar")]),
            ("Einstellungen: Wärme, Heizweg, Akku-Untergrenze, 12-V-Warnung.", [("camping-einstellungen", "display", "Camping-Einstellungen: Wärme, Heizweg Probelauf, Vorheizen, Akku-Untergrenze 20 Prozent, 12-Volt-Warnung")]),
            ("Nachtbildschirm: fast schwarz, große Uhr, Rückmeldung „Zu kalt / Passt / Zu warm“. Daneben die Camping-Seite am Handy.", [("nacht", "display", "Nachtbildschirm: schwarzer Hintergrund, große Uhr und Datum, Tasten Zu kalt, Passt, Zu warm"), ("camping38", "handy", "Camping-Seite am Handy bei 390 Pixel Breite")]),
        ],
        # Alle Funktionen nach den 7 Bereichen (FUNKTIONEN_ABGLEICH.md, 04.11.2026). PFLEGE bei jeder Version; Zeichen nur A (nur bestimmte Autos) und B (Beta), kein „Testauto“ (Alfred 04.11.2026).
        "alle": {"h": "Alles, was Panoptes {V} kann",
                 "lead": "Nach Bereichen. Ohne Zeichen heißt: fertig.",
                 "chips": {"A": "nur bestimmte Autos", "B": "Beta"},
                 "gruppen": [
            ("Start", [
                ("Leiste mit sieben Bereichen: Start, Navi & Fahrten, Steuerung, Kameras & Wächter, Regeln, Apps & Display, Einstellungen", ""),
                ("Startseite mit Ladestand, Reichweite, Standort, Zustand des Autos, Wächter heute und letzten Fahrten", ""),
                ("Reichweite „heute“, gelernt aus deinen eigenen Fahrten", ""),
                ("Schnellknöpfe: zusperren, vorklimatisieren, Kofferraum", "A"),
                ("Großer Knopf „Heizen stoppen“", ""),
                ("Frag Panoptes (KI-Assistent), nur wenn du ihn einrichtest; bedient etwas erst nach deinem „Ja“", ""),
            ]),
            ("Steuerung", [
                ("Auto zu- und aufsperren, Kofferraum, Fenster, Schiebedach, Sonnenrollo", "A"),
                ("Klima, Temperatur, Gebläse; vorklimatisieren mit Zeitplan", "A"),
                ("Sitzheizung, Sitzlüftung, Lenkradheizung", "A"),
                ("Akku heizen (über die BYD-Cloud)", "A"),
                ("Laden am Auto: Ladegrenze, Ladestrom, Zeitplan, „Jetzt laden“", "A"),
                ("Auto finden (Blinken, Hupe), Tagfahrlicht, Ambientelicht", "A"),
                ("Töne nach außen (z. B. Gong), nur in P", "A"),
                ("Sitzpositionen speichern, Fahrzeugtasten selbst belegen", "A"),
                ("Sicherheitssysteme (z. B. Spurhalten) ausschalten nur nach Bestätigung", ""),
                ("3D-Auto in deiner Farbe", ""),
                ("Camping-Modus mit Nachtbildschirm und Akku-Schutz", ""),
                ("Camping-Heizen, Heizart auf der Camping-Seite wählen", "B"),
                ("Tiermodus: hält das Klima für dein Tier an (nur eine Hilfe, keine Garantie)", "A"),
            ]),
            ("Kameras & Wächter", [
                ("Wächter mit großem Schalter, ab Werk an (nur Erschütterung), nach einmal bestätigtem Rechtshinweis. KI überall oder nur an privaten Orten wählst du selbst", ""),
                ("Abschreckung am Bildschirm, nur wenn eine Person da ist", ""),
                ("Schutz der 12-V-Batterie: Wächter legt sich rechtzeitig schlafen", ""),
                ("Zeitplan für den Wächter, Bildbereiche festlegen, private Orte", ""),
                ("Beim Einsteigen: „Während du weg warst: n Aufnahmen“", ""),
                ("Dashcam-Clip bei Vollbremsung oder Stoß, merkt sich den Auslöser (ohne Ort)", ""),
                ("Live-Bild aller Kameras", ""),
                ("Aufnahmen ansehen, nach Tag und Art (Person, Fahrzeug, Fahrrad, Tier)", ""),
                ("Aufnahme-Einstellungen: Dauer-Aufnahme beim Fahren, Qualität, Speicherort", ""),
                ("Parkprotokoll: wer neben dir stand", ""),
                ("Durchsage nach außen: sprechen oder Text", ""),
                ("Toter Winkel beim Blinken als ein Bild", "A"),
            ]),
            ("Fahrten & Laden", [
                ("Karte mit Ladesäulen und freien Plätzen; Kartenquelle wählst du", ""),
                ("Orte suchen und als Ziel ins Navi schicken; Ziel aus Google-Maps- oder Waze-Link", ""),
                ("Ziel mit bis zu 5 Zwischenstopps direkt im Auto planen, Etappen mit Akku bei Ankunft. „Starten“ öffnet die Panoptes-Karte mit eigener Führung, das Werksnavi ist der zweite Knopf. Die Führung ist neu und läuft im Alltag in einem BYD Dolphin Surf. Die Karte spricht nur, wenn du Sprachansagen einschaltest (ab Werk aus)", "B"),
                ("„Reicht es noch?“ mit Ladestopp-Vorschlag", ""),
                ("Günstigste Säule in der Nähe, mit deinem Preis", ""),
                ("Fahrtenbuch mit großem Schalter, Verbrauch", ""),
                ("Fahrstil, Strecken vergleichen", ""),
                ("Verbrauch nach Außentemperatur, Verlust im Stand", ""),
                ("Fahrtenbuch als Datei (ohne Orte), verlorene Fahrten zurückholen", ""),
                ("Monatsbericht, auch zum Drucken", ""),
                ("Ladekosten mit geschätztem Ladeverlust; „Laut Säule“ eintragen", ""),
                ("Ladesäule automatisch erkennen; „Wo hast du geladen?“", ""),
                ("Ladeleistung, Zelltemperatur, Akku-Gesundheit im Verlauf", ""),
                ("Ladekarten und Netze im Auto", ""),
                ("Zu Hause laden mit Zeitfenster, auf Wunsch zum Börsenpreis", ""),
                ("Warm zur Abfahrt (ab Werk aus)", "A"),
                ("Wallbox über evcc, Home Assistant, Tuya oder direkt", "B"),
                ("Straßenzustand: Schlaglöcher erkennen und warnen", ""),
            ]),
            ("Regeln", [
                ("Regeln „Wenn … / Dann …“ selbst bauen, sichern und wiederherstellen", ""),
                ("Regeln der Community übernehmen (ab Werk aus)", ""),
                ("Gewohnheiten: Panoptes schlägt Regeln vor, die Daten bleiben im Auto", ""),
                ("Deine Orte: Zuhause, Garage, Ladeplatz mit Preis", ""),
                ("Alle Meldungen auf einer Seite: Handy und Telegram je Thema, Nachtruhe", ""),
                ("Telegram-Bot mit Menü und großen Knöpfen; Befehle wie /status, /wo, /camping gehen weiter", ""),
                ("Abschaltbericht in Telegram nach dem Abstellen", ""),
            ]),
            ("Apps & Display", [
                ("Alles fürs Display auf einer Seite „Display“: Tacho, Hintergrundbild, Sperre, Launcher", ""),
                ("Zwei Apps nebeneinander am Bildschirm", "A"),
                ("„Handy im Auto“: Android Auto und CarPlay, wenn dein Auto sie hat", "A"),
                ("Eigenes Bild, Bildschirm-Sperre mit Zahlencode, Apps aus und an", ""),
                ("Bildschirm reinigen, USB-Stick lesen, Dateien zwischen Handy und Auto", ""),
                ("Rotes Band, solange der Bildschirm geteilt wird", ""),
                ("Tacho: Anzeigen, Navi und Apps, läuft ruhiger; „Tacho wieder normal“", "A"),
                ("Abbiegepfeile im BYD-Tacho (ab Werk aus)", "A"),
                ("Panoptes Launcher: eigene App, frei einrichtbar, auch am Handy oder im Cockpit (nur mit Erlaubnis), mit App-Schublade und Klima im Dock", ""),
                ("Hell oder dunkel, fünf Startansichten", ""),
                ("Blitzer-Warnung (nur Österreich, ab Werk aus)", ""),
            ]),
            ("Einstellungen", [
                ("Kurze Einrichtung; freiwillige Schritte unter Einstellungen → Einrichtung → „Noch einrichten“", ""),
                ("Updates in der App, per Knopf aus Telegram, vom Handy oder Cockpit (nur mit Erlaubnis); danach richtet es sich selbst wieder ein. Updates laden ab Werk auch über Mobilfunk; schaltest du das aus, lädt Panoptes nur im WLAN oder fragt vorher. Der Launcher folgt derselben Regel (ab 0.1.38.10)", ""),
                ("Fehler melden in der App", ""),
                ("Fernzugang über Tailscale, Brücke für Handy und PC (ab Werk aus)", ""),
                ("Geräte koppeln mit Prüfzahl; Rechte je Gerät, Zusatzrechte nie von selbst", ""),
                ("Protokoll „Wer hat was gemacht?“", ""),
                ("Home Assistant über MQTT, Routenplaner, EV-Cockpit", ""),
                ("ABRP-Anbindung", ""),
                ("Umstieg von OverDrive", ""),
                ("Einstellungen sichern und wiederherstellen", ""),
                ("Panoptes prüft täglich seine Rechte; Logs bleiben bei Updates", ""),
                ("Zehn Sprachen", ""),
            ]),
                 ]},
        "h_kann": "Was Panoptes kann",
        "kann": [
            ("🚗", "Am Bildschirm im Auto", "Panoptes läuft als eigene App im Vollbild, mit großen Tasten. Während der Fahrt sind Einstellungen gesperrt; Start, Navigation, Karte und Wächter bleiben erreichbar. Beim Start siehst du je Dienst, ob er bereit ist."),
            ("🧩", "Einrichtungshilfe", "Beim ersten Start führen dich drei kurze Bildschirme durch das Nötigste, alle Freigaben stehen auf einem Bildschirm. Alles Weitere findest du später unter „Noch einrichten“. Fast nichts ist vorausgewählt (nur „Gewohnheiten merken“ steht auf Ja, das bleibt im Auto); alles, was Daten nach außen schickt, bleibt aus, bis du es einschaltest. Was dein Auto nicht kann, überspringt er mit einer Erklärung."),
            ("🛡️", "Wächter mit KI-Erkennung", "Steht dein Auto, achten die Kameras auf das Umfeld. Du entscheidest selbst, wann aufgenommen wird: nur bei Erschütterung, mit KI-Erkennung überall oder nur an deinen privaten Orten wie Garage oder Einfahrt. Ohne Wahl nimmt er nur bei Erschütterung auf. Damit die 12-V-Batterie geschont wird, legt er sich schlafen; die Grenze richtet sich nach dem Batterietyp (Blei, AGM oder LFP)."),
            ("📹", "Dashcam <span class=\"bald\">ab 0.1.27</span>", "Bei einer Vollbremsung oder einem Stoß sichert Panoptes von selbst einen kurzen Clip aus allen Kameras, etwa 20 Sekunden davor und danach. Ohne Daueraufnahme. Die Clips bleiben im Auto oder auf dem USB-Stick und werden nie von selbst verschickt. Clips am Handy ansehen und speichern geht mit der <a href=\"/app/\">Handy-App</a> (Beta 4). Panoptes fragt dann „Behalten?“, sonst wird der Clip nach 72 Stunden gelöscht. Ab 0.1.36 merkt sich jeder Clip, was ihn ausgelöst hat (ohne Ort). In der Schweiz ist die Dashcam ab Werk aus. Ob Aufnahmen beim Fahren bei dir erlaubt sind, ist je nach Land verschieden, siehe <a href=\"hinweise.html\">Hinweise</a>."),
            ("📒", "Fahrten und Laden", "Fahrten, Verbrauch und Ladungen werden im Auto mitgeschrieben. Panoptes zeigt die Kosten je Ladung, je Monat und als Ø Kosten je 100 km, ab 0.1.35 mit geschätztem Ladeverlust (Zeichen „~“). Fehlt ein Preis, steht dort „Preis fehlt“ statt einer erfundenen Zahl; Gratis-Laden lässt sich ausdrücklich eintragen."),
            ("🔌", "„Wo hast du geladen?“", "Nach dem Laden fragt Panoptes im Stand, nie während der Fahrt, nach Station und Preis. Mit „Ort merken“ kennt es den Preis beim nächsten Mal. Mit „Laut Säule“ trägst du kWh und Kosten der Säule ein; dein Preis gilt dann bei „Günstigste in der Nähe“ (AC und DC getrennt). Die Frage lässt sich abschalten."),
            ("💳", "Deine Ladekarten im Auto", "Ladekarten und Netze, Mindestleistung, Stecker und Ankunfts-Ladestand stellst du im Auto ein. Der Routenplaner rechnet damit; gespeichert wird das nur im Auto."),
            ("🏠", "Wallbox <span class=\"bald\">Beta</span>", "Deine Wallbox über evcc, Home Assistant oder Tuya einrichten, ab Version 0.1.12 auch direkt (z. B. go-e, KEBA, openWB, Easee, Zaptec): Ladestand sehen, Modus, Ladegrenze und Strom einstellen. Steuern nur, wenn das Auto steht, mit Rückfrage und je Ladepunkt eigens freigegeben. Bisher nur mit Demo- und Testgeräten geprüft."),
            ("📍", "Deine Orte", "Eine Liste für alles: Zuhause, Garage, Arbeit oder der Ladeplatz mit eigenem Preis. Je Ort legst du fest, ob er privat ist (Wächter), ein Ladepreis gilt oder er als Ziel im Navi steht. Die Orte verlassen das Auto nicht."),
            ("🌍", "Fernzugang", "Über Tailscale erreichst du dein Auto von überall. Eingerichtet wird das mit einem QR-Code am Bildschirm im Auto und deinem eigenen Tailscale-Konto. Für Fortgeschrittene gibt es ab 0.1.14 zusätzlich einen unabhängigen Notzugang, ab Werk aus."),
            ("💬", "Meldungen über Telegram", "Dein eigener Bot meldet Wächter-Ereignisse, Laden, schwache Starterbatterie, Reifendruck und Updates. Jede Kategorie einzeln schaltbar, mit Ruhezeit für die Nacht. Ab 0.1.38.2: Schreib dem Bot irgendetwas, dann kommt ein Menü mit großen Knöpfen. Bilder und Aufnahmen vom Wächter kommen ab 0.1.38.11 von selbst mit (abschaltbar mit /bilder aus). <a href=\"telegram.html\">So verbindest du Telegram</a>"),
            ("🗺️", "Karte mit Ladesäulen", "Du wählst selbst, woher die Karte kommt: vom Community-Server (mit Gelände und freien Ladeplätzen, wo Betreiber Daten liefern), von OpenStreetMap oder gar nicht. Solange du nichts wählst, bleibt die Karte leer. Blitzer zeigt sie nur in Österreich, ab Werk aus und mit Rechtshinweis."),
            ("🔋", "„Reicht es noch?“", "Mit einer Route aus dem Routenplaner, auch mit Zwischenzielen, sagt dir Panoptes unterwegs, ob der Akku bis zum nächsten Stopp reicht, und schlägt bei Bedarf einen Ladestopp vor."),
            ("📊", "Monatsbericht", "Gefahrene Kilometer, Verbrauch, Laden und Kosten, Standverlust und Wächter-Ereignisse eines Monats auf einen Blick, auch zum Drucken. Gerechnet wird im Auto."),
            ("🔁", "Umstieg von OverDrive", "Wer bisher die App OverDrive genutzt hat, übernimmt Fahrten, Ladungen und Einstellungen, mit Vorschau und ohne Doppelte. Einwilligungen und riskante Schalter übernimmt Panoptes nie, die stellst du selbst ein."),
            ("🧭", "Verbindung zum Routenplaner", "Panoptes lässt sich mit deinem Konto auf <a href=\"/ev/\">byd.serveone.at/ev/</a> verbinden: Code am Auto anzeigen, am Handy bestätigen, fertig. Jederzeit trennbar."),
            ("🖥️", "EV-Cockpit am PC", "Das <a href=\"/ev-cockpit/\">EV-Cockpit</a> zeigt die Daten von Panoptes am PC, auch Ladungen und Kosten, und kann die Einstellungen ändern. Koppeln bestätigst du mit einem Tipp und einer vierstelligen Prüfzahl. Ab Cockpit 1.23 auch Tacho wählen, Launcher einrichten und Updates installieren, nur mit deiner Erlaubnis. Ab 1.24 planst du im Cockpit auch eine Route und schickst sie ins Auto."),
            ("⬆️", "Updates in der App", "Panoptes sucht auf Wunsch selbst nach neuen Versionen. Unter Einstellungen → Alle Einstellungen → App-Updates wählst du: „Nur melden“, „Kleine Updates von selbst, große melden“ (Standard) oder „Alles automatisch“. Kleine Updates (nur die letzte Zahl ändert sich) kommen still, große meldet Panoptes vorher mit einer Zusammenfassung. Wer „Nur melden“ hatte, wurde einmal umgestellt und hat das gesagt bekommen. Installiert wird nie während der Fahrt: Startest du ein Update selbst, läuft es sofort, wenn das Auto in P steht, auch mit Zündung an; von selbst erst, wenn das Auto mindestens 10 Minuten aus ist; geht etwas schief, kommt die vorige Version nach spätestens 30 Minuten von selbst zurück. Ab 0.1.38.2 auch per Knopf aus Telegram, vom Handy oder Cockpit, nur mit deiner Erlaubnis. Nach einem Update richtet sich Panoptes selbst wieder ein und meldet, wenn alles läuft. Ab 0.1.13 verändert Panoptes von selbst keine dauerhaften Android-Einstellungen mehr (etwa „Bildschirm immer an“); früher gesetzte Werte lassen sich zurücksetzen. Was du selbst änderst (eigenes Bild, Apps ausschalten), bleibt, bis du es zurückstellst. Ab 0.1.36 bleiben die Logs bei Updates erhalten."),
            ("🏕️", "Camping-Modus <span class=\"bald\">Beta</span>", "Wächter „bewohnt“, Nachtbildschirm, Akku-Schutz mit Restdauer. Einschalten per Tipp, am Handy oder mit /camping in Telegram. Die Heizart wählst du auf der Camping-Seite; ab Werk nur Probelauf. <a href=\"#camping\">Mehr dazu</a>"),
            ("🖼️", "Bildschirm <span class=\"bald\">ab 0.1.37</span>", "Eigenes Bild für den Startbildschirm. Bildschirm mit Zahlencode sperren (nur in P). Apps aus- und einschalten. USB-Stick lesen."),
            ("🚀", "Panoptes Launcher <span class=\"bald\">ab 0.1.37</span>", "Eigene App, freiwillig: Startbildschirm mit Klima im Dock, Android Auto und CarPlay (wenn dein Auto sie hat) und Update-Hinweis. Installieren per Knopf in Panoptes, nie von selbst. Ab 0.1.38 richtest du ihn bequem am Handy oder im Cockpit ein, nur wenn du es bei der Kopplung erlaubst. Das Haus links führt immer zum BYD-Startbildschirm zurück. <a href=\"#tacho-launcher\">Bilder</a>"),
            ("🐾", "Tiermodus <span class=\"bald\">ab 0.1.36</span>", "Hält das Klima für dein Tier an und meldet Probleme aufs Handy und in Telegram. Nur eine Hilfe, keine Garantie, du bleibst verantwortlich."),
            ("🤖", "KI-Assistent", "Nur, wenn du ihn selbst einrichtest. Er beantwortet Fragen und schlägt Klima, Sitzheizung oder Sonnenrollo vor; passieren tut es erst nach deinem „Ja“. Fenster und Kofferraum nur, wenn du das extra einschaltest. Auf deinem Haupt-Handy kann er mit eigenem Schalter mehr vorschlagen, zum Beispiel Aufsperren oder den Wächter. Nie Ladegrenze oder Fahrsysteme."),
            ("🧰", "Kleine Helfer <span class=\"bald\">ab 0.1.36</span>", "Bildschirm reinigen (30 Sekunden gesperrt, nur in P). Ziel aus einem Google-Maps- oder Waze-Link übernehmen. Dateien zwischen Handy und Auto (eigenes Recht, ab Werk aus, keine Apps). Panoptes prüft täglich seine Rechte und repariert, was geht."),
            ("🌐", "Zehn Sprachen", "Deutsch, Englisch, Französisch, Italienisch, Niederländisch, Spanisch, Portugiesisch, Türkisch, Polnisch und Ungarisch."),
        ],
        "h_bilder": "So sieht Panoptes aus",
        "bilder_lead": "Panoptes 0.1.39 (einige Bilder noch 0.1.38) am Bildschirm im Auto und am Handy, aufgenommen im Emulator mit Musterdaten, nicht aus einem Auto. Bilder mit gelbem Band „Musterdaten“ kommen aus einem Demo-Profil: keine echten Fahrten, Orte oder Befehle, die Karte ist eine vereinfachte Musterkarte. Andere Seiten ohne Daten zeigen „nicht verfügbar“ oder „--“. Klick auf ein Bild zum Vergrößern.",
        "bilder": [
            ("Start: Ladestand, Reichweite und Schnellknöpfe.", [("startd39", "display", "Startseite mit Musterdaten: 86 Prozent, 236 km, Schnellknöpfe, Standort-Karte und Ladekosten"), ("startd39", "handy", "Startseite am Handy mit Musterdaten")]),
            ("Fahrtenbuch: jede Fahrt mit Strecke, Dauer, Verbrauch und Kosten.", [("fahrt39", "display", "Fahrtenbuch mit Musterdaten: Fahrt um 06:50, 22 km, 25 Minuten, 3,16 kWh"), ("fahrt39", "handy", "Fahrtenbuch am Handy mit Musterdaten")]),
            ("Karte und Navigation, hier mit einer vereinfachten Musterkarte.", [("karte38", "display", "Navigation mit vereinfachter Musterkarte, Suchfeld Wohin und Favoriten"), ("karte38", "handy", "Navigation am Handy mit Musterkarte")]),
            ("Laden: Ladungen, Energie, Kosten und Wallbox.", [("laden39", "display", "Laden mit Musterdaten: Wallbox, 6 Ladungen, 149 kWh"), ("laden39", "handy", "Laden am Handy mit Musterdaten")]),
            ("Kameras & Wächter: ein großer Schalter. Ein gesichertes Ereignis behältst du mit „Behalten“ bis zu 30 Tage.", [("waechter39", "display", "Wächter am Bildschirm im Auto mit Musterdaten: Wächter passt auf, Knopf Wächter ausschalten, Frage Ereignis behalten"), ("waechter39", "handy", "Wächter am Handy mit großem Schalter")]),
            ("Apps & Display → Display: „Was zeigt der Tacho?“ Ein Bild antippen.", [("display39", "display", "Seite Display: Tacho, Hintergrund und Sperre, Launcher; Auswahl Was zeigt der Tacho"), ("display39", "handy", "Seite Display am Handy")]),
            ("Monatsbericht: Kilometer, Verbrauch, Laden, Standverlust und Wächter, auch zum Drucken.", [("berichtd39", "display", "Monatsbericht Oktober 2026 mit Musterdaten: 1010 km, 14,6 kWh pro 100 km, 149 kWh geladen"), ("berichtd39", "handy", "Monatsbericht am Handy mit Musterdaten")]),
            ("Regeln: „Wenn … / Dann …“ selbst bauen.", [("regeln39", "display", "Wenn-dann-Regeln mit Musterregel: Klima vor Abfahrt werktags 7:15"), ("regeln39", "handy", "Regeln am Handy mit Musterregel")]),
            ("Telegram: in drei kurzen Schritten einrichten.", [("telegram39", "display", "Telegram-Meldungen einrichten in drei Schritten"), ("telegram39", "handy", "Telegram einrichten am Handy")]),
            ("Gerät koppeln: Handy oder EV-Cockpit, nur mit deiner Bestätigung.", [("koppeln38", "display", "Gerät koppeln: Knopf Neues Gerät koppeln, noch kein Gerät gekoppelt"), ("koppeln38", "handy", "Gerät koppeln am Handy")]),
            ("Einstellungen: „Was möchtest du einstellen?“, mit Suche.", [("einstellungen39", "display", "Alle Einstellungen: Verbindungen, Auto und Anzeige, App und Daten, Erweitert"), ("einstellungen39", "handy", "Alle Einstellungen am Handy")]),
            ("Erweitert: Einrichtung, Notzugang, Systemeingriffe, Tunnel und Dienste. Hier musst du im Alltag nichts tun.", [("einstellungen39-erweitert", "display", "Bereich Erweitert aufgeklappt: Einrichtung, Notzugang für die Fernwartung, Systemeingriffe, Tunnel und Dienste"), ("einstellungen39-erweitert", "handy", "Bereich Erweitert am Handy")]),
            ("Dein Zugangscode: unter Verbindungen, verdeckt. „Zeigen“ fragt erst nach.", [("zugangscode39", "display", "Karte Dein Zugangscode aufgeklappt, Code verdeckt, Knopf Zeigen")]),
            ("Einrichtung: unter „Noch einrichten“ stehen freiwillige Schritte.", [("einrichtung38", "display", "Einrichtung: Liste Noch einrichten mit freiwilligen Schritten"), ("einrichtung38", "handy", "Noch einrichten am Handy")]),
            ("Steuerung am Handy: Kacheln für Sicherheit, Kofferraum, Klima und Sitze, Favoriten mit Stern.", [("steuerung39", "handy", "Steuerung am Handy mit Kacheln Sicherheit, Kofferraum, Klima, Sitze")]),
            ("Apps & Display → Apps nebeneinander: zwei Apps auf dem Mittelschirm einrichten.", [("apps39", "display", "Seite Apps nebeneinander: Bereiche Zwei Apps auf dem Mittelschirm und Apps ausschalten"), ("apps39", "handy", "Apps nebeneinander am Handy")]),
        ],
        "handy": "am Handy", "pc": "am PC",
        "zus_block": '<style>\n/* So gehört alles zusammen – Fassung 2 (04.11.2026). Farben aus dem Seiten-Theme. */\n.zus{--za:var(--accent-2,#c6f24e);--zl:var(--accent,#4fd1e8);--zp:var(--panel,rgba(127,127,127,.08));--zb:var(--line,rgba(127,127,127,.3));--zt:var(--text,currentColor);--zu:var(--muted,#8aa);position:relative}\n.zus h2{font-size:clamp(1.7rem,3.2vw,2.4rem);letter-spacing:-.02em;margin:0 0 .35em}\n.zus .zlead{max-width:62ch;color:var(--zu);font-size:1.08rem;margin:0 0 28px}\n.zus .zi{width:26px;height:26px;flex:none}\n.zus .znetz{position:relative;display:grid;grid-template-columns:1fr minmax(220px,.8fr) 1fr;grid-template-rows:auto auto;gap:28px 64px;align-items:stretch}\n.zus .zlinien{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:0}\n.zus .zlinien line{stroke:var(--zl);stroke-opacity:.55;stroke-width:2;vector-effect:non-scaling-stroke}\n.zus .zlinien circle{fill:var(--za)}\n.zus .zk{position:relative;z-index:1;background:var(--zp);border:1px solid var(--zb);border-radius:16px;padding:20px 20px 18px;display:flex;flex-direction:column}\n.zus .zk .zkopf{display:flex;align-items:center;gap:12px;margin:0 0 10px}\n.zus .zk .zkopf .zi{color:var(--zl)}\n.zus .zk h3{margin:0;font-size:1.12rem;line-height:1.25}\n.zus .zk .zart{display:block;font-size:.74rem;letter-spacing:.08em;text-transform:uppercase;color:var(--zu);margin-top:2px}\n.zus .zk p{margin:0 0 10px;line-height:1.5}\n.zus .zk .zmehr{margin-top:auto;font-weight:600}\n.zus .zk.zh{grid-column:2;grid-row:1/3;align-self:center;border:2px solid var(--za);padding:26px 22px;text-align:left}\n.zus .zk.zh .zgross{width:56px;height:56px;color:var(--za);margin:0 0 12px}\n.zus .zk.zh h3{font-size:1.5rem}\n.zus .zk.zh .zart{color:var(--za)}\n.zus .p1{grid-column:1;grid-row:1}.zus .p2{grid-column:3;grid-row:1}.zus .p3{grid-column:1;grid-row:2}.zus .p4{grid-column:3;grid-row:2}\n.zus .zfakten{display:grid;grid-template-columns:repeat(4,1fr);gap:22px;margin:36px 0 0;padding:22px 0 0;list-style:none;border-top:1px solid var(--zb)}\n.zus .zfakten li{display:flex;gap:12px;align-items:flex-start;line-height:1.45}\n.zus .zfakten .zi{width:22px;height:22px;color:var(--zl);margin-top:2px}\n@media(max-width:1080px){.zus .znetz{grid-template-columns:1fr 1fr;gap:18px}.zus .zlinien{display:none}\n .zus .zk.zh{grid-column:1/3;grid-row:auto}.zus .p1,.zus .p2,.zus .p3,.zus .p4{grid-column:auto;grid-row:auto}\n .zus .zfakten{grid-template-columns:1fr 1fr}}\n@media(max-width:640px){.zus .znetz{grid-template-columns:1fr;gap:0;padding-left:22px}\n .zus .znetz::before{content:"";position:absolute;left:6px;top:28px;bottom:28px;width:2px;background:var(--zb)}\n .zus .zk.zh{grid-column:auto;margin-left:-22px;margin-bottom:18px}\n .zus .zk:not(.zh){margin-bottom:14px}\n .zus .zk:not(.zh)::before{content:"";position:absolute;left:-21px;top:30px;width:12px;height:12px;border-radius:50%;background:var(--za);box-shadow:0 0 0 4px var(--bg,#0b1620)}\n .zus .zfakten{grid-template-columns:1fr}}\n</style>\n<div class="zus" id="zusammen"><h2>So gehört alles zusammen</h2><p class="zlead">Panoptes ist ein Projekt. In der Mitte steht die App im Auto. Alles andere ist freiwillig: Du verbindest es nur, wenn du willst, und kannst es jederzeit wieder trennen.</p><div class="znetz"><svg class="zlinien" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><line x1="38" y1="50" x2="31" y2="25"/><line x1="62" y1="50" x2="69" y2="25"/><line x1="38" y1="50" x2="31" y2="75"/><line x1="62" y1="50" x2="69" y2="75"/></svg><div class="zk zh"><svg class="zi zgross" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><path d="M9 17h6"/><circle cx="17" cy="17" r="2"/></svg><h3>Panoptes im Auto</h3><span class="zart">brauchst du</span><p style="margin-top:10px">Die App läuft am Bildschirm in deinem BYD. Sie ist die Mitte: Wächter mit Kamera, Fahrten, Laden, Karte, Tacho. Alle anderen Teile holen ihre Daten von hier.</p><a class="zmehr" href="/panoptes/">Panoptes ansehen →</a></div><div class="zk p1"><div class="zkopf"><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/></svg><div><h3>Handy-App</h3><span class="zart">freiwillig</span></div></div><p>Dein Auto am Handy sehen und steuern, zum Beispiel vorheizen. Bringst du Panoptes mit dem Handy ins Auto, ist es danach gleich verbunden. Sonst verbindest du es einmal mit einem QR-Code am Auto. Android als App, iPhone als Web-App.</p><a class="zmehr" href="/app/">Zur Handy-App →</a></div><div class="zk p2"><div class="zkopf"><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="20" height="14" x="2" y="3" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/></svg><div><h3>EV-Cockpit</h3><span class="zart">freiwillig</span></div></div><p>Alles am PC, groß und übersichtlich. Du erlaubst das Cockpit einmal mit einer Prüfzahl am Auto. Es geht auch ohne Panoptes, dann mit Daten aus der BYD-Cloud oder Home Assistant.</p><a class="zmehr" href="/ev-cockpit/">Zum EV-Cockpit →</a></div><div class="zk p3"><div class="zkopf"><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/></svg><div><h3>Routenplaner</h3><span class="zart">freiwillig</span></div></div><p><b>Unser Routenplaner, die Alternative zu ABRP</b> (A Better Route Planner): Er plant deine Fahrt mit Ladestopps nach Akku und Ladekurve. Wetter, Wind und Berge rechnet er in den Verbrauch ein. Er zeigt die Kosten je Ladekarte, Land und Uhrzeit, und in Österreich, der Schweiz und Deutschland, ob eine Säule gerade frei ist. Für Europa und Asien, im Browser, ohne Anmeldung.</p><p>Die Ankunftszeit rechnet bekannte Staus mit ein. Verbindest du ihn einmal mit deinem Auto, kommt das Ziel mit Ladestopps direkt ins Auto, und Panoptes sagt dir unterwegs mit „Reicht es noch?“, ob der Akku reicht.</p><a class="zmehr" href="/ev/">Zum Routenplaner →</a></div><div class="zk p4"><div class="zkopf"><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/></svg><div><h3>Panoptes Launcher</h3><span class="zart">freiwillig</span></div></div><p>Ein eigener Startbildschirm für den Bildschirm im Auto, mit Klima und Apps unten in der Leiste. Du installierst ihn per Knopf in Panoptes. Er braucht Panoptes.</p><a class="zmehr" href="/panoptes/#bildschirm">Bilder ansehen →</a></div></div><ul class="zfakten"><li><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg><span><b>Ein Projekt.</b> Alle Teile sind von uns, kostenlos und passen zusammen.</span></li><li><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="20" height="12" x="2" y="6" rx="6"/><circle cx="16" cy="12" r="2"/></svg><span><b>Du entscheidest.</b> Jede Verbindung schaltest du selbst ein, mit Rückfrage am Auto. Trennen geht jederzeit.</span></li><li><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg><span><b>Unterwegs.</b> Handy und PC erreichen das Auto auch übers Internet, verschlüsselt, über die Verbindung, die du einrichtest.</span></li><li><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/><path d="M12 8v8"/></svg><span><b>Noch dabei, wenn du willst:</b> Meldungen über deinen eigenen Telegram-Bot, Home Assistant, deine Wallbox.</span></li></ul></div>',
        "h_zus": "Wie alles zusammenhängt",
        "zus_lead": "Panoptes läuft im Auto. Alles andere ist freiwillig und lässt sich einzeln verbinden und wieder trennen.",
        "svg": {"auto": "Panoptes", "auto2": "im Auto", "cockpit": "EV-Cockpit", "cockpit2": "am PC", "planer": "Routenplaner", "planer2": "byd.serveone.at/ev/",
                "karte": "Community-Karte", "karte2": "Kacheln, Ladesäulen", "tg": "Telegram-Bot", "tg2": "dein eigener", "ha": "Home Assistant", "ha2": "dein eigener",
                "wb": "Wallbox", "wb2": "Beta",
                "t1": "Kopplung", "t2": "Konto, Ziel, Fahrtenbuch E2E", "t3": "Karte (wenn gewählt)", "t4": "Meldungen", "t5": "Heimnetz", "t6": "direkt", "t7": "Route, Ladekarten",
                "aria": "Grafik: Panoptes im Auto in der Mitte, verbunden mit EV-Cockpit am PC, Routenplaner, Community-Karte, Telegram-Bot, Wallbox und Home Assistant"},
        "verb": [
            ("1", "Panoptes ↔ EV-Cockpit (Kopplung)", "Du erlaubst das Cockpit einmal mit einer Prüfzahl, in Telegram oder auf der Panoptes-Seite. Dann holt das Cockpit Fahrzeugwerte, Einstellungen und das Fahrtenbuch direkt aus dem Auto, über dein Heimnetz oder Tailscale.",
             "Nicht dabei: Fernzugang, Passwort und Anschlüsse. Nichts davon läuft über unsere Server, das Fahrtenbuch bleibt auf deinem PC. Den Zugang hebt das Cockpit im Schlüsselbund deines Rechners auf. Was es sonst an Server schickt (Karte, 3D-Modell, Routenplaner, Zählung), entscheidest du mit eigenen Häkchen; ohne Häkchen nichts."),
            ("2", "Panoptes ↔ Routenplaner", "Nach dem Verbinden kommt dein Ziel mit Ladestopps ins Auto. Panoptes meldet Ladestand, Verbrauchsfaktor und Fahrstatus, damit der Plan stimmt. Schaltest du es ein (standardmäßig aus) und rufst auf /ev/ dein Fahrtenbuch ab, kommt es Ende-zu-Ende verschlüsselt direkt vom Auto in deinen Browser.",
             "Nicht dabei: Der Server kann das Fahrtenbuch nicht lesen; er bekommt nur verschlüsselte Daten und hält sie laut Routenplaner höchstens 2 Minuten im Arbeitsspeicher. Die ungefähre Position geht nur mit, wenn Panoptes unterwegs einen neuen Ladestopp vorschlägt."),
            ("3", "Panoptes ↔ Community-Karte", "Wenn du sie als Kartenquelle wählst, kommen Kartenkacheln und Ladesäulen-Daten von byd.serveone.at, mit Live-Belegung, wo es offene Daten gibt. Ohne Wahl lädt Panoptes keine Karte.",
             "Nicht dabei: Fahrten und Aufnahmen. Der Server sieht nur deine IP-Adresse und den Kartenausschnitt. Geteilte Regeln gehen nur an den Community-Server, wenn du sie selbst teilst (standardmäßig aus)."),
            ("4", "Panoptes → Telegram", "Dein eigener Bot schickt dir Meldungstexte und die Bilder des Wächters (Standard an, abschaltbar). Sie liegen dann auf den Servern von Telegram. Darauf sind oft fremde Menschen zu sehen.",
             "Nicht dabei: Keine Videos auf unseren Servern, kein Umweg über das Projekt."),
            ("5", "Panoptes ↔ Wallbox (Beta)", "Panoptes spricht deine Wallbox im Heimnetz an, über evcc, Home Assistant, Tuya oder direkt. Steuern geht nur, wenn das Auto steht und du den Ladepunkt freigegeben hast, jede Änderung mit Rückfrage. Die Freigabe nimmst du jederzeit zurück.",
             "Nicht dabei: Nichts davon läuft über unsere Server. Zugangsdaten liegen verschlüsselt im Auto. Hersteller-Clouds (Easee, Zaptec, Tuya) nur mit deiner Einwilligung je Gerät."),
            ("6", "Panoptes ↔ Home Assistant", "Dein Auto verbindet sich direkt mit deinem eigenen Home Assistant, ohne unsere Server. Dort siehst du Werte wie Ladestand und Reichweite, baust eigene Automationen und bekommst Meldungen. Das geht über MQTT, das du unter Panoptes einstellst. Die eigene <a href=\"https://github.com/samuelvoltarius/panoptes-homeassistant\" target=\"_blank\" rel=\"noopener\">Integration für Home Assistant</a> ist eine Beta und lässt sich über HACS installieren. Unterwegs im Mobilfunk geht sie nur über Tailscale.",
             "Nicht dabei: Die Daten liegen bei dir, nicht bei uns."),
            ("7", "EV-Cockpit ↔ Routenplaner", "Das Cockpit zeigt die bereitliegende Route und deine Ladekarten. Ist es mit Panoptes gekoppelt, meldet nur Panoptes den Ladestand, damit nichts doppelt ankommt.",
             "Nicht dabei: Deine Fahrten bleiben auf dem PC."),
        ],
        "nicht": "Das bleibt privat",
        "h_ds": "Datenschutz: was wohin geht",
        "ds_lead": "Grundsatz: Deine Aufnahmen, Fahrten und Positionen bleiben im Auto. Schaust du Aufnahmen unterwegs am Handy an, laufen sie Ende-zu-Ende verschlüsselt durch unsere Brücke; der Server kann sie nicht lesen und speichert sie nicht. Das meiste, was Daten nach außen schickt, ist standardmäßig aus; du schaltest es einzeln ein, und Panoptes sagt dir vorher, wohin die Daten gehen. Ausnahmen sind die Update-Prüfung und die Kartensuche, beide stehen unten in der Tabelle. Hast du Telegram eingerichtet, schickt der Wächter seine Bilder mit (abschaltbar). Es gibt keine Werbung und kein Tracking.",
        "ds_kopf": ("Wohin", "Was", "Wann"),
        "ds": [
            ("Im Auto (USB-Stick, App)", "Wächter-Aufnahmen, Fahrtenbuch, Ladungen und Preise, Monatsbericht, deine Orte, Ladekarten, Einstellungen; Zugangsdaten (z. B. für die Wallbox) verschlüsselt", "immer. Bei neuer Einrichtung löscht Panoptes Aufnahmen nach 72 Stunden, einzelne kannst du behalten. Fehlt eine Datei (z. B. USB-Stick nicht eingesteckt), wird die Fahrt markiert, nicht gelöscht."),
            ("EV-Cockpit auf deinem PC", "Fahrzeugwerte, Fahrten, Ladungen und Kosten; deine Orte nur mit Namen, nie mit Koordinaten", "nur nach dem Koppeln, direkt vom Auto über dein Heimnetz oder Tailscale"),
            ("Kartenquelle (Community-Server byd.serveone.at oder OpenStreetMap Deutschland)", "Deine IP-Adresse und der Kartenausschnitt, also ungefähr, wo dein Auto steht. Beim Community-Server zusätzlich die Abfrage freier Ladeplätze für den Ausschnitt.", "erst, wenn du unter Einstellungen → Alle Einstellungen → Kartenquelle eine Quelle wählst. Am Bildschirm im Auto gilt die Wahl fürs ganze Auto; Handy und PC fragen getrennt."),
            ("Brücke: Handy und PC übers Internet (byd.serveone.at)", "Daten, Befehle und Aufnahmen zwischen Auto und deinen gekoppelten Geräten, Ende-zu-Ende verschlüsselt. Der Server sieht nur unlesbare Daten und speichert keine Inhalte, <a href=\"/datenschutz#bruecke\">Details</a>.", "nur, wenn du die Brücke im Auto einschaltest"),
            ("Gekoppelte Dienste und Heimserver (zum Beispiel Home Assistant)", "Meldungen zu Wächter-Ereignissen: Art und Zeit, keine Koordinaten. Mit dem Schalter „Standbild bei Ereignis“ ein Foto je Ereignis, kein Video, nichts Älteres als 15 Minuten. Wächter-Aufnahmen nur mit dem eigenen Schalter „Aufnahmen“. Fotos können Passanten zeigen.", "nur für Dienste, die du selbst koppelst; jedes Recht mit eigenem Schalter"),
            ("Meldungen aufs Handy (ntfy oder Google)", "Die Meldung, Ende-zu-Ende verschlüsselt: Der Zustelldienst sieht nur, dass eine Meldung kommt, und ihre ungefähre Größe, <a href=\"/datenschutz#handy-meldungen\">Details</a>.", "nur mit gekoppelter Handy-App und eingeschalteten Meldungen"),
            ("Web-App fürs iPhone (panoptes.serveone.at)", "Die Seite kommt von unserem Server, ohne Cookies und ohne Zugriffsprotokoll. Zum Auto geht es über die Brücke, Ende-zu-Ende verschlüsselt; der Kopplungsschlüssel bleibt auf deinem iPhone. Bei der Ortssuche geht dein Suchtext an byd.serveone.at, <a href=\"/datenschutz#handy-orte\">Details</a>.", "nur, wenn du die Web-App nutzt"),
            ("Telegram", "Meldungstexte und Wächter-Bilder (Standard an, abschaltbar; sie liegen dann bei Telegram)", "nur mit eigenem Bot"),
            ("Tailscale", "Verbindung für den Fernzugang und den Notzugang, in deinem eigenen Tailscale-Netz", "nur mit eingerichtetem Fernzugang; der Notzugang ist ab Werk aus"),
            ("Deine Wallbox", "Ladebefehle im Heimnetz; Easee, Zaptec und die Tuya-Cloud über die Hersteller-Cloud", "nur, wenn du eine Wallbox einrichtest; Hersteller-Cloud nur mit eigener Einwilligung je Gerät"),
            ("Routenplaner (byd.serveone.at/ev)", "Ladestand, Verbrauchsfaktor, Fahrstatus und deine Ladekarten für die Preisabfrage (der Server speichert sie nicht); die ungefähre Position nur für einen neu vorgeschlagenen Ladestopp oder, wenn du es erlaubst, für Preisvorschläge nach dem Laden. Das Fahrtenbuch nur, wenn du es einschaltest (standardmäßig aus) und auf /ev/ selbst abrufst: Ende-zu-Ende verschlüsselt, der Server bekommt nur verschlüsselte Daten und hält sie laut Routenplaner höchstens 2 Minuten im Arbeitsspeicher.", "nur nach dem Verbinden, jederzeit trennbar"),
            ("Community-Server (byd.serveone.at/community)", "geteilte Regeln, nur wenn du sie teilst; Straßenschäden, nur wenn du sie meldest, <a href=\"/datenschutz#panoptes-community\">Details</a>", "standardmäßig aus"),
            ("Wetter (über unseren Server byd.serveone.at, der fragt Open-Meteo)", "ein grobes Feld von etwa 10 km, ohne Kennung", "nur mit deiner Einwilligung, standardmäßig aus"),
            ("Panoptes-Zählung (freiwillig, Standard aus)", "Zufalls-ID und Version, einmal am Tag; Automodell und DiLink-Version nur, wenn du das eigens bestätigt hast. Keine IP-Speicherung, keine Fahrgestellnummer, kein Ort. Ausschalten löscht die Einträge am Server; Einträge ohne Meldung seit 90 Tagen werden anonym zu einer Monatszahl zusammengefasst.", "nur, wenn du unter Einstellungen → Datenschutz „Anonym mitzählen“ einschaltest (byd.serveone.at/panoptes/ping, ab 0.1.17)"),
            ("Fehler melden und Tacho-Test (byd.serveone.at)", "dein Text oder der Testbericht, Version, Automodell, DiLink-Version, Sprache; ein geschwärzter Diagnose-Auszug nur mit Haken. Keine Kennung, keine IP-Speicherung, kein Ort. Nach 180 Tagen gelöscht, <a href=\"/datenschutz#fehler-melden\">Details</a>.", "nur, wenn du selbst absendest"),
            ("Luftbild auf der Karte (basemap.at, nur Österreich)", "Deine IP-Adresse und der Kartenausschnitt, also ungefähr, wo dein Auto steht oder welche Gegend du ansiehst. Die Bilder kommen direkt von basemap.at.", "nur, wenn du das Luftbild auf der Karte einschaltest; ab Werk aus"),
            ("Kartensuche und Orte entlang der Route (Karte im Auto)", "Nur dein Suchtext geht an unseren Server byd.serveone.at, ohne die Position des Autos; findet er in seiner eigenen Ortssuche nichts, fragt er Nominatim (OpenStreetMap). Wählst du einen Punkt in der Karte, geht dieser Punkt genau an unseren Server, damit dort die Adresse steht. Für Ladesäulen und Tankstellen entlang der Strecke geht ein gerundeter Kartenausschnitt an Overpass (overpass-api.de).", "nur, wenn du in der Karte suchst oder diese Anzeige nutzt; ab Werk an, in den Einstellungen abschaltbar"),
            ("Adressen zu Parkplätzen und Aufnahmen", "die Koordinaten und die Sprache, zuerst an unseren Server, nur bei unbekanntem Ort an Nominatim (OpenStreetMap)", "nur mit eingeschaltetem Online-Schalter, ab Werk aus"),
            ("Update-Prüfung (GitHub)", "GitHub sieht die IP-Adresse des Autos und die Uhrzeit. Auch die Update-Datei selbst kommt von GitHub. Über dich oder dein Auto wird nichts mitgeschickt.", "alle 6 Stunden; abschaltbar (automatische Suche nach Updates), die Einrichtung fragt danach"),
            ("Besucherzählung dieser Webseite (eigenes Umami, analytics.serveone.at)", "aufgerufene Seite, Herkunftsseite, Browser, Gerätetyp, Land; Klicks auf den Download-Knopf als Zahl. Keine Cookies, keine IP-Adresse; bei „Do Not Track“ wird nicht gezählt. Das betrifft nur diese Webseite, nicht die App.", "beim Besuch der Webseite; Details in der <a href=\"/datenschutz#zaehlung\">Datenschutzerklärung</a>"),
            ("Ziel aus einem Google-Maps-Kurzlink", "Nur der Kurzlink selbst geht vom Auto an Google (maps.app.goo.gl), um das Ziel zu lesen. Keine Position.", "nur, wenn du nach dem Einfügen auf „Nachfragen“ tippst; lange Links und Waze-Links liest Panoptes ohne Anfrage"),
            ("Weitere Dienste (BYD-Konto, MQTT/Smart Home, ABRP, Stadia Maps, KI-Assistent)", "je nach Dienst; an der Eingabe steht, wohin deine Anfragen gehen", "nur, wenn du sie selbst einrichtest"),
        ],
        "h_stand": "Stand der Entwicklung",
        # PFLEGE: Diese Tabelle bei JEDER Version mitpruefen. Nur Belegtes (FADEN_KOORDINATION.md, ROADMAP.md, FREEZE_*.md), Unsicheres nach unten.
        "stand_lead": "Ehrlich, was wo läuft, Stand 0.1.43.29. „Fertig“ heißt: gebaut und getestet. „Nur bestimmte Autos“ heißt: hängt vom Modell ab. „Beta“ heißt: läuft, hat aber Einschränkungen.",
        "stand_kopf": ("Funktion", "Stand"),
        "stand": [
            ("Wächter mit Personen-Erkennung, Abschreckung nur bei einer Person, Meldungen über Telegram", "Fertig"),
            ("Karte, Monatsbericht, Routenplaner, EV-Cockpit", "Fertig"),
            ("Fahrtenbuch, Ladekosten, Ladekarten im Auto, „Wo hast du geladen?“", "Fertig"),
            ("Einrichtungshilfe, Orte, Umstieg von OverDrive", "Fertig"),
            ("Handy-App über die Brücke: Auto sehen, Vorheizen, Live-Bild unterwegs", "Fertig"),
            ("Web-App fürs iPhone", "Beta: am iPhone geprüft; Aufsperren und Meldungen gehen dort nicht"),
            ("Update direkt in der App", "Fertig"),
            ("Home Assistant über MQTT", "Fertig"),
            ("Camping-Modus: Wächter „bewohnt“, Nachtbildschirm, Akku-Schutz", "Fertig"),
            ("Dashcam-Clips bei Vollbremsung oder Stoß", "Fertig"),
            ("Hinweis auf neue Versionen am Bildschirm", "Fertig"),
            ("Fehler melden in der App", "Fertig"),
            ("Navi und Apps am Tacho", "Nur bestimmte Autos: nicht am Dolphin Surf und Seagull, auf DiLink 5 vorerst gesperrt"),
            ("Videos und Fahrtenbuch-Tabelle in der Handy-App", "Fertig"),
            ("Notzugang", "Fertig; ab Werk aus"),
            ("Warnung bei schwacher 12-Volt-Batterie", "Beta: gerade nach Fehlalarmen neu abgestimmt"),
            ("Wallbox über evcc, Home Assistant, Tuya oder direkt", "Beta: Steuern an einer echten Wallbox noch nicht belegt"),
            ("Telegram mit Menü und großen Knöpfen", "Fertig"),
            ("Updates per Knopf aus Telegram, vom Handy oder Cockpit (nur mit Erlaubnis, nur im Stand)", "Fertig"),
            ("Panoptes richtet sich nach einem Update selbst wieder ein und meldet, wenn alles läuft", "Fertig"),
            ("Neue Leiste mit sieben Bereichen, Seite „Display“", "Fertig"),
            ("Wächter und Fahrten mit großem Schalter, Regeln als „Wenn … / Dann …“", "Fertig"),
            ("Launcher am Handy oder im Cockpit einrichten (nur mit deiner Erlaubnis)", "Fertig"),
            ("Bildschirm: eigenes Bild, Sperre mit Zahlencode, Apps aus und an, USB-Stick", "Fertig"),
            ("Tacho: „Was zeigt der Tacho?“, Anzeigen, „auch beim Fahren“ je App, „Tacho wieder normal“", "Nur bestimmte Autos: nicht am Dolphin Surf und Seagull, auf DiLink 5 vorerst gesperrt"),
            ("Panoptes Launcher (eigene App)", "Fertig"),
            ("Launcher: Sitzheizung, Sitzlüftung, Lenkradheizung, Umluft, Entfrosten", "Nur bestimmte Autos: nur, was dein Auto meldet"),
            ("Updates: Nur melden, Kleine Updates von selbst (Standard) oder Alles automatisch", "Fertig"),
            ("Akku: Gesundheitswert von BYD neben der eigenen Schätzung", "Fertig"),
            ("Launcher als Startbildschirm (Schalter)", "Beta: ab Werk aus"),
            ("Home Assistant meldet smarte Geräte, Panoptes zeigt sie an", "Beta: ab Werk aus, nur Anzeige"),
            ("Home Assistant schaltet freigegebene Tore und Haustüren", "Beta: ab Werk aus, je Gerät einzeln erlauben"),
            ("Eigene Schalter für Hupe, Licht, Warnblinker, Aufsperren; Notaus /aktionen in Telegram", "Fertig; ab Werk aus. Die Rechte dafür vergibst du nur am Bildschirm im Auto, nie aus der Ferne"),
            ("Kleine Updates von selbst, wenn das Auto 10 Minuten steht", "Fertig"),
            ("Sicherheitssysteme ausschalten nur nach Bestätigung", "Fertig"),
            ("„Laut Säule“ und „Günstigste in der Nähe“", "Fertig"),
            ("KI-Assistent mit freien Fragen, bedient nur nach deinem „Ja“", "Fertig"),
            ("Kleine Helfer: Bildschirm reinigen, Ziel aus Link, Dateien Handy ↔ Auto, Rechte-Prüfung", "Fertig"),
            ("Abschaltbericht in Telegram, Logs bleiben bei Updates, Auslöser je Clip", "Fertig"),
            ("Tiermodus: Klima für dein Tier", "Fertig. Nur eine Hilfe, keine Garantie, du bleibst verantwortlich"),
            ("Camping: Heizen", "Beta: ab Werk nur Probelauf. Heizt nach deiner Freigabe, auf eigenen Wunsch auch bei ausgeschaltetem Auto über die BYD-Cloud"),
            ("Eigene Integration für Home Assistant (über HACS)", "Beta: unterwegs im Mobilfunk nur über Tailscale"),
        ],
        "h_brauch": "Was du brauchst",
        "brauch": [
            "Einen BYD mit DiLink 3, 4 oder 5 und Android 9 oder neuer am Bildschirm im Auto.",
            "Getestet ist Panoptes bisher vor allem mit dem <b>BYD Dolphin Surf (DiLink 3)</b>. Auf anderen Modellen kann manches fehlen oder anders sein; was dein Auto nicht kann, blendet Panoptes aus.",
            "Speicherplatz für die Kamera-Aufnahmen, am besten einen USB-Stick im Auto.",
            "Für den Fernzugang ein kostenloses Tailscale-Konto, für Meldungen einen eigenen Telegram-Bot. Panoptes zeigt dir, wie das geht.",
        ],
        "h_dl": "Herunterladen und installieren",
        "dl_anker": "installieren",
        "dl_bald": "Beta-Version {V}",
        # „Neu in …“-Kasten beim Download; erscheint nur, solange versionen.json genau diese Version meldet
        "neu_version": "0.1.43.62", "neu_titel": "Neu in 0.1.43.62",
        "neu": ["<b>Einstellen vom Handy aus:</b> Dein Haupt-Handy kann jetzt viel mehr, ohne dass du ins Auto musst: Rechte, alte Geräte entfernen, Aufsperren beim Annähern, Display, Launcher und Assistent. Du bestätigst jede Änderung mit Face ID oder Fingerabdruck. Dafür brauchst du die Handy-App oder Web-App 0.6.9.",
                "<b>Hell ist jetzt hell:</b> Auch Startseite, Navigation und Karten wechseln mit. Links und Knöpfe sind gut lesbar. Umschalten kannst du unter Apps &amp; Display → Display.",
                "<b>Aufgeräumt:</b> „Steuerung“ zeigt große Kacheln, bei den Aufnahmen siehst du sofort die Videos, und am Handy ist nichts mehr abgeschnitten.",
                "<b>Muss ich etwas tun?</b> Panoptes aktualisieren. Ein installierter Launcher kommt von selbst mit.",
                "<b>Ehrlich:</b> Netz, Zugangsdaten, Sicherung, Update-Quelle und die Freigabe für den Tiermodus gehen weiter nur am Auto. Das Neue ist mit automatischen Tests geprüft, aber noch nicht im Auto."],
        # B-6 (08.12.2026): die bisherige Liste bleibt vollständig, aber eingeklappt
        "neu_frueher_titel": "Neu in 0.1.43.61 und davor (zurück bis 0.1.43)",
        "neu_frueher": ["<b>Aus 0.1.43.61:</b> Sag „Navigiere mich nach Wien über Linz“, und der Assistent plant die Route samt Ladestopps. Er rechnet mit deinen eigenen Fahrten statt mit der Anzeige im Auto. „Akku heizen“ ist auch auf der Startseite.",
                "<b>Aus 0.1.43.60:</b> Alle 31 Autos in Panoptes und im Launcher sind unsere eigenen 3D-Modelle. Die Startseite zeigt dein Auto in deiner Lackfarbe, und der KI-Assistent antwortet auch bei weiteren Fragen zuverlässiger.",
                "<b>Aus 0.1.43.59:</b> Unter „Fahrten“ → „Pflege“ steht, wie lange es laut Auto noch bis zum Service ist. Hat BYD neue Software für dein Auto, siehst du das auf der Startseite. Ein schlafendes Auto am Ladekabel wird viel seltener geweckt, und beim Fernstart der Klima kannst du das Gebläse wählen.",
                "<b>Aus 0.1.43.58:</b> Du kannst dein Auto frei fragen und dir die Antwort vorlesen lassen, wenn du eine KI mit eigenem Schlüssel einrichtest (ab Werk aus). Seitenfenster gehen am Bildschirm auch während der Fahrt, wenn dein Auto das zulässt, und der Wächter behält Menschen am Auto besser im Blick.",
                "<b>Aus 0.1.43.57:</b> Die Statistik schätzt, wohin der Strom beim Parken ging. Handys können Hinweise am Auto leise bekommen, und ein kalter Akku lässt sich vor der Abfahrt über die BYD-Cloud heizen (beides ab Werk aus). Neu waren auch Türkisch, Polnisch und Ungarisch.",
                "<b>Aus 0.1.43.56:</b> Dein Haupt-Handy darf in der Weboberfläche alles steuern, wenn am Auto „Vom Handy und PC aus komplett steuern“ an ist; Öffnen geht nur im Stand. Andere Handys brauchen für Wächter, Automationen und Einstellungen das passende Recht. Neue Automodelle von BYD und Denza, Akkus bis 150 kWh.",
                "<b>Aus 0.1.43.55:</b> Der Abschleppalarm meldet, wenn dein geparktes Auto angehoben oder wegbewegt wird (ab Werk aus). Der Werkstattmodus sperrt Fahrten, Orte, Aufnahmen und Einstellungen am Autobildschirm mit einer PIN. Aus mehreren Aufnahmen wird ein Video. Neu sind Spanisch und Portugiesisch.",
                "<b>Aus 0.1.43.54:</b> Hältst du auf der Karte den Finger auf einen Punkt, steht dort die Adresse. Sie kommt von unserem eigenen Server, abschalten kannst du das mit „Karte: Suche im Internet“. Der 3D-Knopf wirkt auch auf der Community-Karte.",
                "<b>Aus 0.1.43.53:</b> Luftbild auf der Karte, nur in Österreich und nur mit der Community-Karte. Es ist ab Werk aus, die Bilder kommen direkt von basemap.at. Der Rand der Ruhezonen ist wieder zu sehen.",
                "<b>Aus 0.1.43.52:</b> Launcher-Vorlage „Fahrt 3D“ mit Straße in 3D, Karte und deinem Auto, mit der Community-Karte auch mit Ampeln, Fahrspuren, Abbiegepfeilen und Zebrastreifen, soweit sie in OpenStreetMap eingetragen sind. Es gelten immer die Schilder und Markierungen auf der Straße.",
                "<b>Aus 0.1.43.51:</b> Warnung bei einem Stoß am geparkten Auto und wenn es offen geblieben ist (ab Werk an), abgebrochene Videos werden nach Möglichkeit gerettet, Fahrtenbuch mit Zweck, Kilometergeld und Export, „Pflege“ mit Erinnerungen, „Nur Wächter“, eigener Speicher über WebDAV, und das Annähern sperrt nicht auf, wenn dein Handy lange still liegt.",
                "<b>Aus 0.1.43.50:</b> Koordinaten stehen auch beim Start, bei Fahrt- und Ladebeginn und beim Vorladen der Karte nicht mehr in den Protokollzeilen auf dem Gerät.",
                "<b>Aus 0.1.43.49:</b> „Verlauf“ zeigt nur noch den Verlauf, die Ruhezeit steht an einer einzigen Stelle, klarere Namen im Menü, das drehende 3D-Auto bleibt nach einer Minute stehen, hängende Abfragen brechen nach 15 Sekunden ab, viel alter Code ist weg; Launcher 0.1.43.49 mit Zwischenüberschriften unter „Mehr“.",
                "<b>Aus 0.1.43.48:</b> Panoptes schaltet WLAN und mobile Daten im Stand nur noch bei Bedarf ein und sonst alle 5 Minuten einmal, statt alle 10 Sekunden; Launcher 0.1.43.48.",
                "<b>Aus 0.1.43.47:</b> Von außen werden Seiten, Skripte und Texte gepackt übertragen, verdeckte Seiten fragen nichts mehr ab, der Launcher blendet seine Leisten bei ausgeschalteter Zündung aus und fragt seltener nach, klarere Namen im Menü; Launcher 0.1.43.47.",
                "<b>Aus 0.1.43.46:</b> Die Abbiegepfeile der Panoptes-Navigation stimmen, Zwischenstopps werden abgehakt, eine Rundfahrt endet nicht mehr schon am Start, Hinweise bei fehlendem GPS oder gescheiterter Neuberechnung, Tiermodus und Camping melden einen Fehlschlag; Launcher 0.1.43.46.",
                "<b>Aus 0.1.43.45:</b> Weniger Strom im Stand, wenn der Wächter aus und nichts gekoppelt ist oder der Batterieschutz greift, MQTT im Stand höchstens alle 60 Sekunden (ohne eigenen Wert), Monatsbericht mit Standverlust und tiefster 12-V-Spannung; Launcher 0.1.43.45.",
                "<b>Aus 0.1.43.44:</b> Geplant gegen tatsächlich auf der Ladeseite, Home Assistant erfährt den Grund für eine fehlende Position, Wallbox-Übernahme durch EV-Cockpit ab 1.29.0 und Home-Assistant-Integration ab 0.5.0 (Weitergeben ab Werk aus); Launcher 0.1.43.44.",
                "<b>Aus 0.1.43.43:</b> Die Launcher-Installation steht mit Uhrzeit als eigene Zeile im Update-Protokoll, die Routenplaner-Verbindung meldet ihren Stand immer in fester Form, ein ungenutzter Text ist entfernt; Launcher 0.1.43.43.",
                "<b>Aus 0.1.43.42:</b> Der Launcher wird nachgeholt, wenn er beim gemeinsamen Update hängen bleibt (nur im Stand, gleiche Prüfungen), die Prüfung liest den frisch gemeldeten Gang, Abbrüche stehen im Update-Protokoll, ehrliche Wallbox-Texte; Launcher 0.1.43.42.",
                "<b>Aus 0.1.43.41:</b> Bestätigen der Autowerte scheitert nie mehr still, sichtbar, was zuletzt an den Planer ging, „Reicht nicht – neue Route?“ aufs Handy, die Wallbox nur einmal im Auto einrichten, zwei große Programmteile ohne Verhaltensänderung aufgeteilt; Launcher 0.1.43.41.",
                "<b>Aus 0.1.43.40:</b> Der Routenplaner rechnet mit den Werten deines Autos (Akku in Prozent, Akku-Gesundheit, Temperatur), nach jeder Fahrt ohne Laden nur Kennzahlen ohne Ort und Uhrzeit, Planen mit dem aktuellen Ladestand, alles nur mit deiner Zustimmung am Schalter; Launcher 0.1.43.40 mit neuer Versionsnummer.",
                "<b>Aus 0.1.43.39:</b> „Ankunft teilen“ als Link mit Ziel und Ankunftszeit (ohne Position), „Problem oder Wunsch melden“ direkt aus der App, einheitliche Wörter (Wächter „scharf“ oder „aus“), Einrichtung im Stil der Oberfläche, Fahrzeugnamen aus der gemeinsamen Liste, auch im Launcher 0.1.43.39.",
                "<b>Aus 0.1.43.38:</b> ruhigere Seiten (Überschrift und Uhr nur einmal oben), Regeln als Satz, ein Knopf für den Kameradienst direkt auf der Meldung, „Handy koppeln“ statt „Handy verbinden“, Fahrzeugliste und Farben aus einer gemeinsamen Quelle, auch im Launcher 0.1.43.38.",
                "<b>Aus 0.1.43.37, besser lesbar:</b> größere Schrift und Knöpfe, Rückfragen als großes Fenster statt kleiner Android-Meldung. Menü und Seitentitel heißen gleich, Reifendruck in bar, Zahlen und Datum im gewohnten Format. Das Schloss heißt überall „zugesperrt“, der Wächter „scharf“.", "<b>Aus 0.1.43.37, Handy verbinden:</b> eigener Eintrag ganz vorne, auf der Karte nur noch ein QR-Code zum Koppeln, die Frage „auch unterwegs?“ kommt vor dem Code. Ohne Fahrzeugdaten zeigt die Startseite einen Satz und den Knopf „Modell wählen“.", "<b>Aus 0.1.43.37, Sicherheit:</b> Andere Apps im Auto kommen nicht mehr ohne Anmeldung an Panoptes heran, und der Gerätetoken steht nicht mehr im Protokoll.", "<b>Aus 0.1.43.37, Routenplaner:</b> Wenn du es erlaubst (Einstellung „Eigenen Verbrauchsfaktor senden“, ab Werk aus), lernt der Planer nach jeder Fahrt deinen echten Verbrauch.", "<b>Panoptes Launcher 0.1.43.37:</b> Nach drei Abstürzen hintereinander startet eine einfache Notansicht. Nach Import, Vorlage oder Zurücksetzen kannst du 10 Sekunden lang „Rückgängig“ tippen. Rückfragen sehen aus wie der Launcher, das Dock zeigt keine doppelten Knöpfe mehr.", "<b>Aus 0.1.43.36, Handy und PC:</b> Der Autobildschirm fragt einmal, ob du dein Auto auch vom Handy und PC aus komplett steuern willst (ab Werk aus). Im Browser holst du dir den vollen Zugriff mit „Vollzugriff holen“, Telegram fragt nur noch Ja oder Nein, und angemeldete Geräte meldest du auf der Seite System ab.", "<b>Aus 0.1.43.35, klarer im Web:</b> Was in deiner Sitzung gesperrt ist, zeigt „Nur mit vollem Login“ mit Knopf zur Anmeldung statt einer leeren Karte. Bei langsamer Verbindung lädt die Seite selbst neu. Am PC höchstens zwei Ebenen, größere Kartenüberschriften.", "<b>Aus 0.1.43.35, Monatsbericht:</b> „Kosten gesamt“ ist die Summe der bekannten Teile, Laden zu Hause ohne Preis steht getrennt, Beträge im gewohnten Format.", "<b>Aus 0.1.43.35, Sicherheit:</b> „Shell-Befehle erlauben“ nur noch am Autobildschirm oder mit dem Zugangscode; eine Web-Sitzung vom Handy bekam beim Erneuern zu viele Rechte, das ist behoben.", "<b>Aus 0.1.43.34, Launcher je Zustand:</b> eigene Startseiten für Parken, Fahren und Laden; auf Wunsch wechselt der Launcher selbst (ab Werk aus). Dazu die Vorlage „Studio“, die Karte „Wohin?“ für Zuhause und Arbeit, eine Steigungs-Kachel und eine dritte Fläche im geteilten Bildschirm.", "<b>Aus 0.1.43.34, Tacho „Zwilling“:</b> zwei gleich geformte Skalen für Tempo und Leistung/Rekuperation, dazu die Seiten Umgebung, Steigung und Navi. Umschalten über eine Karte oder eine Regel, zum Beispiel auf einer Lenkradtaste.", "<b>Aus 0.1.43.34, Regeln und Komfort:</b> HTTP an eine fremde Adresse als Regel-Aktion (ab Werk aus, nur https, nur Adressen aus deiner Liste), Innenraum-Motorsound über die Medienlautstärke (ab Werk aus), Sitzpositionen auch nur teilweise abrufen, selbst gezählte mobile Daten.", "<b>Aus 0.1.43.34, Fahrzeug-Übergabe beim Verkauf:</b> nur am Autobildschirm und im Stand, mit Code und Bestätigungssatz. Entfernt Kopplungen und Konten und sagt, was du noch selbst erledigen musst.", "<b>Aus 0.1.43.34, Wächter:</b> Radar mit geschätzter Richtung der Erkennungen, „Moment markieren“ (auch vom Handy), Warnung am Autobildschirm nur im Stand, Ruhezonen pausieren zuverlässiger.", "<b>Aus 0.1.43.33, Sprache über die Cloud:</b> Sprachbefehle können Erkennen und Sprechen an OpenAI oder MiniMax geben, mit deinem eigenen Schlüssel. Ab Werk aus; einschalten unter System → Datenfreigaben, erst nach deiner Freigabe des Datenstandorts je Anbieter. Die Ladegrenze lässt sich nie per Sprache ändern.", "<b>Aus 0.1.43.33, Assistent für Handy und Web:</b> Die gekoppelte App schickt nur Text, gedacht wird im Auto. Er liest den Fahrzeugstand und schaltet, mit dem Recht Klima und nach einer Rückfrage, das Klima ein oder aus. Laden, Türen, Fenster und Ähnliches bleiben gesperrt.", "<b>Aus 0.1.43.32, Tacho-Navi auf Englisch:</b> Im Kreisverkehr steht jetzt „2nd exit“ statt „2. exit“. Die anderen Sprachen bleiben wie bisher.", "<b>Aus 0.1.43.31, Tacho-Design übers Handy:</b> Ein selbst gestaltetes Tacho-Design schickst du jetzt direkt aus der gekoppelten Handy-App ans Auto. Dafür gibt es unter Gekoppelte Geräte das neue Recht „Tacho-Design senden“ (ab Werk aus, nur am Autobildschirm einschaltbar). Das Auto nimmt ein Design nur im Stand an und meldet es jedes Mal mit „Rückgängig“.", "<b>Aus 0.1.43.31: 20 fertige Hintergründe</b> für eigene Tacho-Designs. Über Link oder QR-Code kommt nur ihr Name an, das Bild hat Panoptes selbst dabei. <a href=\"designer/\">Zum Tacho-Designer</a>", "<b>Aus 0.1.43.30, Tacho:</b> neues Design-Format mit Skalenzahlen, Segment-Balken, Symbolen, Beschriftungen, Akku-Temperatur, Fahrmodus und einem Feld für das Kamerabild, 12 neue Vorlagen, eigene Designs per Link oder QR-Code teilen. Abbiegehinweise aus Google Maps und Waze sowie Blitzer-Hinweise (ab Werk aus), nach dem Parken „Während du weg warst“.", "<b>Aus 0.1.43.30, Fernansicht und mehr:</b> Am Handy oder PC das ganze Display aus der Ferne sehen und im Stand bedienen (eigenes Recht, Bestätigung am Auto, rotes Band, solange jemand zusieht). Apps (APK) lassen sich ins Auto schicken, installiert wird nur nach Bestätigung am Autobildschirm (ab Werk aus). Dazu Video als Hintergrund (nur im Stand), Sperre auch mit Passwort oder Muster und im Launcher die Vorlage „Bühne“ mit drehbarem 3D-Auto.", "<b>Muss ich etwas tun?</b> Panoptes aktualisieren. Für die Vorlage „Bühne“ brauchst du auch den Panoptes Launcher 0.1.43.30, für „An mein Auto senden“ die <a href=\"/app/\">Handy-App 0.5.3</a>. Deine Einstellungen bleiben erhalten. Für Home Assistant gibt es die Integration 0.4.1, siehe <a href=\"#home-assistant\">Panoptes in Home Assistant</a>.", "<b>Ehrlich:</b> Die Neuerungen aus 0.1.43.30 bis 0.1.43.37 sind am Auto noch nicht ausprobiert. Wenn bei dir etwas anders aussieht, sag uns bitte Bescheid.", "<b>Aus 0.1.43.29:</b> Die Überschlag-Erkennung meldet beim Abbiegen keinen Fehlalarm mehr. Im Launcher gibt es bei den Fenstern den Knopf „Alle“ (auf, zu oder ein Spalt, nur im Stand und nach einer Rückfrage).", "<b>Aus 0.1.43.28:</b> Unfall-Clips kommen sofort per Telegram aufs Handy. Neuer Knopf „Vorheizen + Entfrosten“ in der Weboberfläche, aus Home Assistant nur mit einem eigenen Recht. „Alles verbinden“ koppelt Handy, EV-Cockpit und Home Assistant mit einem Knopf. Am Tacho neue Werte und deutlich hervorgehobene Warnungen (im Tacho selbst nur bei Autos, deren Tacho das erlaubt). Dazu das Support-Paket für Fehlerberichte.", "<b>Aus 0.1.43.27:</b> Panoptes braucht beim Start und im geparkten Auto deutlich weniger Arbeitsspeicher, die Tacho-Ansicht ruht im Hintergrund, und wer von unterwegs zugreift, muss sich in jedem Fall anmelden.", "<b>Aus 0.1.43.26:</b> Das offizielle Fahrzeugbild von BYD erscheint auf der Startkarte. Im Launcher zeigt die Fahrzeug-Kachel es, wenn das 3D-Modell nicht lädt. Das Bild bleibt im Auto. Neue Aktion für Automationen: „Vorheizen + Entfrosten“ – Panoptes heizt über die BYD-Cloud vor und schaltet erst danach das Entfrosten der Frontscheibe ein. Ob das Entfrosten wirkt, kann Panoptes über die Cloud noch nicht ablesen. „Heizen stoppen“ zeigt die Restlaufzeit. Der Reiter „Statistik“ bei den Fahrten lädt wieder.", "<b>Aus 0.1.43.25:</b> Neu in der Fahrten-Statistik: deine Woche im Vergleich zum Schnitt des gleichen Modells. Die Wochenkurve holt Panoptes höchstens einmal am Tag von BYD. Ladegrenze und Ladeende laut BYD-Cloud stehen in der App und in Home Assistant. Meldet das Auto nichts zu Türen, Haube oder Kofferraum, nimmt Panoptes frische Werte aus der BYD-Cloud.", "<b>Aus 0.1.43.24, geteiltes Konto:</b> Ist Panoptes mit einem geteilten Konto (Gast) verbunden, gehen Vorheizen und andere Befehle über die BYD-Cloud wieder. Lehnt die Cloud einen Befehl wegen des Kontos ab, sagt Panoptes das klar.", "<b>Aus 0.1.43.23:</b> Das Hotspot-Passwort erscheint erst nach „Zeigen“ und verschwindet nach einer Minute wieder. Panoptes prüft Anfragen und Anmeldung strenger und wartet nicht mehr endlos auf hängende Systembefehle. Die Wächter-KI läuft mit einer neueren, sparsameren Erkennung und gibt ihren Speicher frei, solange der Wächter aus ist. Ein beschädigtes Verzeichnis der Aufnahmen repariert Panoptes selbst, und der Leistungsmonitor zeigt Prozessor und Grafik genauer.", "<b>Aus 0.1.43.22:</b> Der Proxy im Hotspot des Autos nimmt nur noch Geräte aus dem eigenen Hotspot an. Die Geräte-ID steht nicht mehr im Protokoll. Den BYD-Autostart-Schalter legt Panoptes nur im Stand selbst um. Automationen laufen getrennt, eine fehlerhafte Regel hält die anderen nicht mehr auf. Neue Taste: Lüfter eine Stufe schneller oder langsamer. Der Wächter prüft alle Bildbereiche der Reihe nach, Kamera und Aufnahmen laufen stabiler.", "<b>Aus 0.1.43.21:</b> Die Ersparnis gegenüber Benzin oder Diesel steht als Schätzung da, die CSV-Tabelle der Ladekosten hat Kilometer und Ersparnis je Monat. Der Autostart-Hinweis richtet sich nach deinem Modell. Home Assistant bekommt mehr Daten, nur zum Lesen und ohne doppelte Einträge. Die Starterbatterie (12 V) wird im Stand 14 Tage mitgeschrieben, unter 12,2 V kommt einmal eine Telegram-Nachricht. Hängt Tailscale, versucht Panoptes es nach kurzer Zeit neu.", "<b>Aus 0.1.43.20:</b> Unter Fahrtenbuch → Zahlen zeigt eine Karte den Verbrauch laut BYD und die Ersparnis gegenüber Benziner oder Diesel. Ladungen und Ladekosten lassen sich als CSV-Tabelle speichern. Eine Kachel zeigt Meldungen des Autos, etwa zu Reifendruck oder ABS. Knöpfe öffnen die BYD-Seiten für Autostart, Berechtigungen und Softwarestand. Bei zwei Bewegungssensoren nutzt der Wächter beide und erkennt Schleudern und Überschlag. Am Tacho zeigt Panoptes nur etwas, wenn Warnleuchten und Tempo sichtbar bleiben. Noch ist dafür kein Modell freigegeben, die Anzeige lässt sich im Stand selbst freischalten, und „Zurück zur BYD-Anzeige“ holt sie immer zurück.", "<b>Aus 0.1.43.19:</b> Andere Apps im Auto können Panoptes keine Befehle mehr unterschieben. Nach starkem Bremsen oder einem Stoß wird der Dashcam-Clip sofort ohne Rückfrage gesichert, auch wenn die Zündung gleich danach ausgeht. Er bleibt 30 Tage, mit „Behalten“ in der Clip-Liste, bis du ihn löschst. „Was kann mein Tacho?“ erkennt den Baustein für die Tacho-Anzeige jetzt richtig.", "<b>Aus 0.1.43.18, Kameras:</b> Nach dem Start oder der Zündung steht „Kameras starten noch …“ statt einer Fehlermeldung, bis die Kameras bereit sind. Im Stand startet Panoptes die Kameras seltener unnötig neu. Mit automatischen Tests geprüft, im Auto noch nicht.", "<b>Aus 0.1.43.17:</b> Der Hinweis auf fehlende Rechte und die Wächter-Frage kommen nur im Stand und gehen beim Losfahren zu. Die Wächter-Frage kommt höchstens dreimal. Die Telegram-Nachricht kommt nach einem Neustart nicht noch einmal. Nach dem Anmelden im Browser gibt es keine leere Seite mehr. Im eigenen Tacho-Design ist die Karte heller (beim Dolphin Surf nur als Vorschau). Mit automatischen Tests geprüft, einzeln im Auto noch nicht.", "<b>Aus 0.1.43.15, Ladeanbieter:</b> Bei „Wo hast du geladen?“ kannst du einen Ladeanbieter auswählen oder gleich einen neuen mit deinem Preis anlegen. Mit automatischen Tests geprüft, auf dem Bildschirm im Auto noch nicht. Die Preise trägst du selbst ein, Panoptes bringt keine Preise der Anbieter mit.", "<b>Aus 0.1.43.14, Kamera:</b> Hängt der Kamera-Encoder, räumt Panoptes jetzt selbst auf und startet den Kamera-Dienst neu, statt immer mehr Speicher zu belegen. Mit automatischen Tests und am PC geprüft. Ob die Kamera im echten Auto so hängen bleibt, ist noch nicht geprüft.", "<b>Aus 0.1.43.13, Wächter-Frage:</b> Die Frage, ob der Wächter an sein soll, kommt nach einem Update nur noch, wenn das Auto steht – nie während der Fahrt. Am PC geprüft, im Auto noch nicht.", "<b>Aus 0.1.43.12:</b> Im Launcher steht „km/h“ unter dem Tempo jetzt auch mit „Große Bedienung“ vollständig da. Am PC geprüft, im Auto noch nicht.", "<b>Aus 0.1.43.11:</b> Im Launcher steht der Hinweis zum 3D-Modell jetzt unter dem Auto und verdeckt Akku und Tempo nicht mehr. Ebenso am PC geprüft, im Auto noch nicht.", "<b>Aus 0.1.43.10, BYD-Cloud geht wieder:</b> Seit Mitte November hat die BYD-Cloud bei manchen Konten nur mit einem Fehler geantwortet. Werte wie die Türschlösser kamen nicht mehr an. Panoptes fragt jetzt so, wie BYD es neu verlangt, damit die Verbindung wieder klappt.", "<b>Aus 0.1.43.10, Klima-Werte:</b> Lüfterstufe, Luftrichtung, Frischluft oder Umluft, Klimaanlage an oder aus und die eingestellte Temperatur werden jetzt richtig gelesen. Panoptes liest sie nur, an der Klima-Steuerung ändert sich nichts.", "<b>Aus 0.1.43.10, laufende Meldungen der Cloud:</b> Sie brechen nicht mehr gleich nach dem Verbinden ab.", "<b>Handy-App 0.5.1:</b> Nach „Ins Auto installieren“ ist das Handy gleich mit dem Auto verbunden, ohne QR-Code. <a href=\"#handy\">Bilder dazu</a>", "<b>Zur BYD-Cloud ehrlich:</b> In einem Dolphin Surf geprüft: Die Verbindung steht wieder und die Türschlösser kommen an. Ob sie bei jedem Konto klappt, zeigt sich erst im Alltag. Ändert BYD wieder etwas, kann es erneut haken.", "<b>Aus 0.1.43.9:</b> Karte und App-Fenster im eigenen Tacho (<a href=\"#tacho-karte\">mehr dazu</a>), zwei neue Designs „Kombi“ und „Kasten“, und „Was kann mein Tacho?“ prüft auch das App-Fenster. Karte und App-Fenster sind noch an keinem echten Tacho gelaufen.", "<b>Aus 0.1.43.8:</b> Updates zuverlässiger ab Android 11, die Oberfläche lädt nach Updates zuverlässiger neu, Schloss-Symbol und Dock-Namen im Launcher gut lesbar, das Handy gleich koppeln nach „Ins Auto installieren“ (mit der kommenden Handy-App). 0.1.43.8 ist im Auto installiert und läuft (App und Launcher). Einzeln am Auto geprüft sind die Neuerungen noch nicht.", "<b>Aus 0.1.43.7:</b> Hinweise nachts besser lesbar, die Oberfläche lädt nach einem Update einmal von selbst neu, der Wächter startet nach einem Update ohne Fehlmeldung, der Notzugang bleibt bei Updates erhalten. 0.1.43.7 ist im Auto installiert. Einzeln am Auto geprüft sind die Neuerungen aus 0.1.43.5 bis 0.1.43.7 noch nicht.", "<b>Aus 0.1.43.6 (mit 0.1.43.5):</b> Fahrzeugbilder ohne Hintergrund mit Namensnennung (Fotos CC BY-SA und CC0, 3D-Modelle Nazh Design, CC BY 4.0), ein Foto vom Tang, Panoptes wahlweise im Launcher-Stil (Einstellungen → Auto &amp; Anzeige → „Aussehen“, ab Werk wie bisher), ein robusterer Wächter und bessere Lesbarkeit bei Nacht.", "<b>Aus 0.1.43.4:</b> Launcher neu gestaltet mit Plaketten und Fahrzeugbild, Auto antippen (Fenster nur im Stand), Kamera-Kachel und „Aufnahmen“, Datei per QR, der Launcher läuft auch ohne Panoptes, dazu Spanisch, Portugiesisch und Türkisch. 0.1.43.4 ist im Auto installiert und läuft (App und Launcher). Einzeln am Auto geprüft sind diese Neuerungen noch nicht.", "<b>Aus 0.1.43.3:</b> Namen unter den Dock-Symbolen, Sitzheizung (Fahrer) und Umluft in der festen Leiste, der Assistent-Knopf und ein zuverlässiges Launcher-Update. 0.1.43.3 ist im Auto installiert und läuft (App und Launcher).", "<b>Aus 0.1.43.2:</b> „Einfach“ oder „Alle Funktionen“, Einrichtung mit höchstens drei Empfehlungen, ein einfacherer Launcher mit dem einmaligen Angebot „Als Startbildschirm einrichten?“ und das Sprachmodell per Tipp. 0.1.43.2 ist im Auto installiert und läuft (App und Launcher).", "<b>Aus 0.1.43.1:</b> Die Startkarte zeigt nur, was du eingeschaltet hast. Die Wächter-Anzeige zeigt nicht mehr fälschlich „aus“. Der Musiktitel kommt auch ohne Benachrichtigungszugriff. „Bildschirm im Auto“ hat einen eigenen Reiter. 0.1.43.1 ist im Auto installiert und läuft.", "<b>Aus 0.1.43:</b> Launcher-Vorlage „Fahrzeug“, Launcher und Tacho frei gestalten (nur im Stand), „Große Bedienung“ und „Alles zurück auf BYD“, Haus-Kachel, zwei Fahrerprofile, Tempolimit-Schild (wenn die Route ein Limit liefert), Sprachbefehle ohne Internet und Live-Umgebung. 0.1.43 ist im Auto installiert und läuft.", "<b>Nur bei bestimmten Autos:</b> Navi-Hinweise im BYD-Kombi nur bei Dual-OS-Autos mit DiLink 3 und 4, nie beim Dolphin Surf. Tacho-Designs, „Tacho gestalten“ und „Kamera &amp; Video im Tacho“ erscheinen im Tacho nur bei Autos, deren Tacho fremde Anzeigen erlaubt. Beim Dolphin Surf gibt es sie nur als Vorschau unter Display → Tacho."],
        # Abschnitt „Tacho und Launcher“ ab 0.1.37 (Koordination 03.11.2026), Bilder: Vorschau/Emulator, Musterdaten
        "tl": {"h": "Tacho und Launcher <span class=\"bald\">ab 0.1.37</span>",
               "lead": "Seit 0.1.37, in 0.1.38 auf der Seite Apps &amp; Display → Display. Die Bilder sind Vorschaubilder und Emulator-Aufnahmen mit Musterdaten, nicht aus einem Auto. <a href=\"launcher.html\">Alles zum Panoptes Launcher</a>",
               "bilder": [("Panoptes-Tacho „Horizont“: Tempo, Akku, Reichweite und der nächste Abbiegepfeil. Ab 0.1.42 gibt es 20 Designs, im Tacho nur bei Autos, deren Tacho fremde Anzeigen erlaubt.", [("tacho-horizont", "tacho", "Panoptes-Tacho Horizont: 101 km/h, 64 Prozent Akku, 287 km Reichweite, in 350 m rechts")]),
                          ("„Was zeigt der Tacho?“: ein Bild antippen. „Normal“ holt den BYD-Tacho zurück.", [("tacho-auswahl", "kachel", "Auswahl Was zeigt der Tacho: Normal, Klar, Sport, Nacht, Horizont, Route und freigegebene Apps")]),
                          ("Panoptes Launcher: eigene App, freiwillig. Status mit Auto und Musik, Klima im Dock. Das Haus links führt immer zum BYD-Startbildschirm zurück.", [("launcher60-start", "display", "Panoptes Launcher 0.1.43.60 mit Musterdaten: Fahrzeug, 86 Prozent, Reifendruck, Musik und Klima im Dock")]),
                          ("Bildschirm sperren: nur in P, mit PIN, Passwort oder Muster. Rückfahrkamera, Klima, Anrufe und Notruf bleiben frei. Aufnahme aus dem Emulator.", [("sperre30-de", "display", "Display sperren in Panoptes 0.1.43.30: Auswahl PIN, Passwort oder Muster, Knöpfe Display sperren und Sperre aufheben")])]},
        # Tacho-Test (Beta), Text von Kern Tacho 30.10.2026 (TACHO_BETA_WEBTEXT.md), freigegeben mit 0.1.30
        "tacho": {
            "h": "Tacho: Navi und Apps auf dem Tacho",
            "intro": ["Auf manchen BYD zeigt Panoptes am Tacho eine eigene Anzeige, eine Navi-App wie Google Maps oder Waze oder eine andere App, die du freigibst."],
            "h_schritte": "So geht's:",
            "schritte": ["In Panoptes: <b>Apps &amp; Display</b> → <b>Display</b> → <b>Was zeigt der Tacho?</b>",
                         "Eine Anzeige, ein Navi oder eine App antippen.",
                         "Zurück zum BYD-Tacho: <b>Tacho wieder normal</b>."],
            "bekommen": "<b>Hilf uns:</b> Unter Apps &amp; Display → „Was kann mein Tacho?“ siehst du, was dein Tacho kann. Du hast ein anderes Modell? Schreib uns über die <a href=\"/#wunsch\">Wunsch-Box</a> dein Modell und ob es geht (ja oder nein).",
            "h_gut": "Gut zu wissen:",
            "gut": ["Ab Werk bleiben beim Fahren am Tacho nur Navi-Apps aus einer festen Liste (z. B. Google Maps, Waze, OsmAnd, ABRP). Andere Apps laufen nur im Stand.",
                    "Du kannst je App „auch beim Fahren“ einschalten, nach einem einmaligen Hinweis. Dann bist du selbst verantwortlich. <b>Videos beim Fahren sind in vielen Ländern verboten.</b>",
                    "Beim ersten Mal bestätigst du einen Hinweis: Tempo und Warnleuchten müssen sichtbar bleiben.",
                    "Beim <b>Dolphin Surf</b> und <b>Seagull</b> geht es nicht. Auf Autos mit <b>DiLink 5</b> ist es vorerst gesperrt."],
        },
        "dl_text": "Panoptes {V} ist eine <b>Beta-Version</b>. Panoptes läuft im Alltag in einem BYD Dolphin Surf (DiLink 3), neue Versionen kommen dort nach und nach dazu. Auf anderen Modellen kann manches fehlen oder anders sein. Die Installation ist nichts für jeden: Du brauchst etwas Geduld, einmalig einen PC oder Laptop und musst am Auto eine Entwickler-Freigabe einschalten. Danach kommen Updates von selbst in der App. Nutzung auf eigenes Risiko, siehe <a href=\"hinweise.html\">Hinweise</a>.",
        "dl_knopf": "⬇️ Panoptes {V} herunterladen (APK, {MB} MB)",
        "hero_dl": "⬇️ Panoptes {V} herunterladen", "hero_anl": "Anleitung", "kopf_dl": "⬇️ Download",
        "dl_release": "Release auf GitHub", "dl_quelle": "Quellcode",
        "dl_pruef": "Prüfsumme (SHA-256)", "dl_zert": "Signaturzertifikat (SHA-256)",
        "dl_update": "Ab 0.1.19.1 kommen Updates über Einstellungen → Alle Einstellungen → App-Updates. Wer 0.1.17 oder 0.1.18 hat, installiert die aktuelle Version einmal von Hand (<a href=\"#schritte\">Anleitung</a>); die Daten bleiben erhalten.",
        "h_anl": "Schritt für Schritt",
        "anl": [
            ("Vorher lesen.", "Panoptes ist für dein eigenes Auto gedacht, privat und auf eigenes Risiko. Lies die <a href=\"hinweise.html\">Hinweise</a>. Für die Installation schaltest du am Auto Entwickler-Funktionen ein. Ob das für deine Garantie eine Rolle spielt, klärst du im Zweifel mit deinem Händler."),
            ("Herunterladen.", "Lade die Datei <code>{APK}</code> mit dem Knopf oben auf deinen PC oder Laptop. <b>Freiwillig, für Geübte:</b> Vergleiche vorher die Prüfsumme. Unter Windows tippst du in der Eingabeaufforderung <code>certutil -hashfile {APK} SHA256</code>, am Mac oder unter Linux <code>shasum -a 256 {APK}</code>. Die Ausgabe muss genau die Prüfsumme oben ergeben. Weicht sie ab, installiere die Datei <b>nicht</b>."),
            ("Entwickler-Freigabe (ADB) am Auto einschalten.", "Panoptes startet seine Hintergrunddienste, zum Beispiel für die Kameras, über die ADB-Schnittstelle des Autos. Diese Verbindung bleibt im Auto (127.0.0.1). Ab Werk ist die Schnittstelle aus. Eingeschaltet wird sie im BYD-Entwicklermenü, mit den Schaltern für USB-Debugging bzw. kabelloses ADB. Wie du in dieses Menü kommst, hängt stark von Modell und Software-Stand ab; bei neuerer BYD-Software ist es mit einem Code gesperrt. Geprüft haben wir diesen Schritt bisher nur am Dolphin Surf (DiLink 3). Ohne diese Freigabe läuft Panoptes nicht vollständig."),
            ("App aufs Auto bringen.", "<b>Geprüfter Weg, einmalig mit PC oder Laptop:</b> Installiere die Android-Plattform-Tools von Google (darin ist <code>adb</code>). PC und Auto müssen im selben Netz sein, zum Beispiel im WLAN-Hotspot deines Handys. Tippe dann <code>adb connect &lt;Adresse-des-Autos&gt;:5555</code> und <code>adb install -r {APK}</code>. Die Adresse des Autos siehst du in den WLAN-Einstellungen am Auto oder in der Geräteliste deines Hotspots. Am Ende muss <code>Success</code> erscheinen. Danach kommen Updates von selbst in der App. <b>Statt PC mit einem Android-Handy (von uns noch nicht geprüft):</b> Das geht auch mit einer adb-App am Handy, im selben WLAN oder Hotspot wie das Auto, siehe <a href=\"/guide#handy-adb\">Anleitung</a>. Mit dem iPhone geht das nicht. <b>USB-Stick oder BYD-Dateimanager: wird gerade geprüft.</b> Der Dateimanager gibt die Datei nach einer Warnung an die Installation weiter; ob sie danach durchläuft, ist noch nicht belegt. Fragt Android nach „Installation aus unbekannten Quellen“, erlaubst du das nur für diese Installation."),
            ("Erster Start mit der Einrichtungshilfe.", "Öffne Panoptes am Bildschirm im Auto. Kurze Schritte führen dich durch das Nötigste, zum Beispiel Sprache, Hinweise bestätigen, <b>Autostart</b>, Anzeige über anderen Apps, Berechtigungen und <b>USB-Freigabe</b>. Alles Weitere (Wächter, Kartenquelle, Daten teilen, Blitzer, Telegram, Routenplaner, EV-Cockpit, Fernzugang) findest du danach unter „Noch einrichten“. Fast nichts ist vorausgewählt. Was Daten nach außen schickt, bleibt aus, bis du es selbst einschaltest."),
            ("Autostart freigeben.", "Damit Panoptes nach dem Einsteigen von selbst läuft, muss es in der BYD-App-Verwaltung erlaubt sein. Die Einrichtungshilfe öffnet die richtige Seite; dort nimmst du bei Panoptes den Haken bei der Autostart-Sperre weg. <b>BYD setzt diesen Schalter nach jeder Installation und jedem Update zurück.</b> Panoptes gibt ihn nach einem Update selbst wieder frei und sagt Bescheid, falls das nicht klappt. Auf DiLink 5 gibt es diese Verwaltung nicht, der Schritt entfällt."),
            ("USB-Freigabe bestätigen.", "Android fragt einmal „USB-Debugging zulassen?“. Setze den Haken bei <b>„Immer von diesem Computer zulassen“</b> und tippe auf <b>Zulassen</b>. Der „Computer“ ist dabei Panoptes selbst im Auto. Ohne Haken fragt Android nach jedem Neustart wieder."),
            ("Am Handy oder PC öffnen (freiwillig).", "Mit eingerichtetem Fernzugang (Tailscale) öffnest du die Adresse deines Autos im Browser. Zum Anmelden brauchst du den <b>Zugangscode</b>, den du am Bildschirm im Auto unter <b>Einstellungen → Alle Einstellungen → Verbindungen → „Dein Zugangscode“</b> findest (ab 0.1.38.14; „Zeigen“ fragt erst und verdeckt ihn nach 60 Sekunden wieder). Mit Telegram geht die Anmeldung auch per Prüfzahl. Weitere Geräte, etwa das EV-Cockpit, erlaubst du unter <b>Einstellungen → Alle Einstellungen → Gerät koppeln</b>."),
        ],
        "h_stolper": "Wenn etwas hakt",
        "stolper": [
            "<b>Panoptes startet nach einem Update nicht von selbst:</b> Autostart wieder freigeben (Schritt 6). BYD setzt ihn nach jeder Installation zurück. Panoptes macht das nach einem Update selbst. Kommt eine Meldung, am Display „Autostart wieder einschalten“ antippen.",
            "<b>Panoptes hat kein Internet:</b> Der eingebaute BYD-Verkehrsmonitor kann das Internet anderer Apps blockieren. Panoptes bietet dir an, ihn auszuschalten. Danach ist ein Neustart des Bildschirms nötig.",
            "<b>Kameras oder Wächter laufen nicht:</b> Prüfe, ob die USB-Freigabe mit „Immer zulassen“ bestätigt ist (Schritt 7) und die ADB-Freigabe noch an ist; ein BYD-Software-Update kann sie zurücksetzen.",
            "<b>Wohin mit den Aufnahmen?</b> Am besten auf einen USB-Stick im Auto.",
            "<b>Wieder entfernen:</b> In den Android-Einstellungen am Auto unter Apps deinstallieren. Daten in der App gehen dabei verloren; Aufnahmen auf dem USB-Stick bleiben.",
        ],
        "dl_code": "<b>Quellcode und Lizenz:</b> Der vollständige Quellcode genau dieser Version steht öffentlich auf <a href=\"https://github.com/samuelvoltarius/panoptes\">GitHub (samuelvoltarius/panoptes)</a>. Der eigene Code steht unter der MIT-Lizenz. Die APK enthält Teile unter anderen Lizenzen, darunter das Programm fast_cam_capture (GPL-3.0) und die Erkennungsmodelle YOLO (AGPL-3.0). Die vollständige Liste steht in den <a href=\"https://github.com/samuelvoltarius/panoptes/blob/main/THIRD_PARTY_NOTICES.md\">Lizenzhinweisen</a>. Fehler und Vorschläge meldest du dort unter Issues.",
        "dl_ds": "<b>Datenschutz:</b> Panoptes schickt nur dann Daten nach außen, wenn du es selbst einschaltest (siehe <a href=\"#datenschutz\">Datenschutz</a>). Die App enthält keine Werbung und kein Tracking. Der Download selbst kommt von GitHub; dafür gelten die Datenschutzregeln von GitHub.",
        "h_hinweise": "Hinweise",
        "hinweise_kurz": "Privates Freizeitprojekt, kostenlos und ohne Gewähr. Nutzung auf eigenes Risiko und nur privat mit dem eigenen Fahrzeug. Für eine rechtmäßige Nutzung (Datenschutz, Kamera-Aufnahmen, Fernbefehle, Straßenverkehr) sind allein die Nutzer verantwortlich. Wächter-Aufnahmen sind nur für den eigenen Privatgrund gedacht, ohne öffentlichen Raum oder Nachbargrund. Soweit gesetzlich zulässig, übernimmt der Entwickler keine Haftung; Haftung für Vorsatz, grobe Fahrlässigkeit, Personenschäden und zwingende Verbraucherrechte bleiben unberührt. Nicht mit BYD verbunden; alle Marken gehören ihren Inhabern.",
        "alle_hinweise": "Alle Hinweise lesen",
        "h_links": "Mehr aus der Community",
        "links": [("/ev/", "🧭 Routenplaner"), ("/ev-cockpit/", "🖥️ EV-Cockpit"), ("/app/", "📱 Handy-App (BETA)"), ("/app/#iphone", "🍏 iPhone: Web-App (BETA)"), ("/", "🗺️ Community-Karte")],
        "footer": "Privates Freizeitprojekt, ohne Gewähr, nicht mit BYD verbunden. Nutzung auf eigenes Risiko.",
        "f_hinweise": "Hinweise", "f_impressum": "Impressum", "f_datenschutz": "Datenschutz",
        "lizenz": "Kartendaten © OpenStreetMap-Mitwirkende (ODbL). 3D-Automodelle: eigene Modelle von Panoptes, an Fotos von Wikimedia Commons vermessen",
        # Hinweis-Seite (DISCLAIMER.md Fassung 1, Grundtext)
        "hw_title": "Wichtige Hinweise – Panoptes, EV-Cockpit, Routenplaner",
        "hw_h1": "Wichtige Hinweise",
        "hw_stand": "Gilt für Panoptes, das EV-Cockpit und den Routenplaner. Stand 21.10.2026.",
        "hw": [
            ("Freizeitprojekt.", "Panoptes, das EV-Cockpit und der Routenplaner sind ein privates Freizeitprojekt von {name}. Sie werden kostenlos und ohne Gewähr angeboten."),
            ("Ohne Gewähr.", "Es gibt keine Garantie, dass alles fehlerfrei, vollständig oder jederzeit verfügbar ist. Das gilt auch für Ladestände, Reichweiten, Preise, Belegung von Ladesäulen, Routen, Blitzer- und Gefahrenhinweise. Prüfe Wichtiges selbst; im Straßenverkehr gilt immer, was du siehst und was die Schilder sagen."),
            ("Eigenes Risiko.", "Du nutzt alles auf eigenes Risiko. Soweit gesetzlich zulässig, übernimmt {name} keine Haftung für Schäden, die aus der Nutzung entstehen, auch nicht für Schäden am Fahrzeug, an Daten oder durch Fernbefehle."),
            ("Du bist verantwortlich.", "Du allein entscheidest, wie du die Funktionen einsetzt, und bist dafür verantwortlich, dass das erlaubt ist. Das betrifft vor allem Datenschutz, Kamera-Aufnahmen, Fernbefehle über das BYD-Konto und die Regeln im Straßenverkehr."),
            ("Nur privat.", "Gedacht ist alles nur für die private Nutzung mit deinem eigenen Fahrzeug. Ein gewerblicher Einsatz (z. B. Flotten, Vermietung, Taxi, Firmenwagen-Überwachung) ist nicht vorgesehen."),
            ("Wächter nur auf eigenem Grund.", "Kamera-Aufnahmen des Wächters sind für deinen eigenen Privatgrund gedacht (z. B. Garage, Einfahrt). Richte die Kameras so aus, dass weder öffentlicher Raum (Straße, Gehweg, öffentlicher Parkplatz) noch das Grundstück der Nachbarn erfasst wird. Aufnahmen nicht veröffentlichen."),
            ("Nicht von BYD.", "Dieses Projekt ist nicht mit BYD verbunden und wird von BYD weder unterstützt noch geprüft. „BYD“, „DiLink“ und alle anderen genannten Namen und Marken gehören ihren jeweiligen Inhabern."),
            ("Gesetzliche Rechte bleiben.", "Die Haftung für Vorsatz und grobe Fahrlässigkeit, für Personenschäden sowie zwingende Rechte von Verbraucherinnen und Verbrauchern werden durch diese Hinweise nicht eingeschränkt."),
        ],
        "hw_zurueck": "← Zurück zu Panoptes",
    },
    "en": {
        "lang": "en", "andere": "../", "andere_name": "Deutsch", "pfad": "../",
        "title": "Panoptes – the community app for your BYD",
        "desc": "Panoptes is a free community app for BYD cars with DiLink 3, 4 and 5, currently in beta: camera guard, trips and charging with costs, wallbox, remote access, Telegram notifications, a map with chargers and a link to the route planner.",
        "zurueck": "← BYD EU Community",
        "eyebrow": "Free · for BYD with DiLink 3, 4 and 5 · beta",
        "h1a": "Panoptes", "h1b": "your BYD, awake and connected",
        "sub": "An app that runs right on your car's screen, plus an interface you open on your phone or PC: a camera guard, trips and charging with costs, your wallbox, remote access, Telegram notifications, its own map with chargers and a link to the route planner.",
        "wichtig": "<b>New:</b> Panoptes is now publicly available as <b>beta version {V}</b>, with source code and a <a href=\"#install\">step-by-step guide</a>. So far it has mainly been tested on a BYD Dolphin Surf (DiLink 3). Panoptes is a private hobby project and not made by BYD. Please read the <a href=\"hinweise.html\">notes</a> before installing.",
        "hero_alt_pc": "Panoptes 0.1.39 on the car screen: home page with charge level, range and quick buttons",
        "hero_alt_handy": "Panoptes 0.1.39 on a phone: home page",
        "h_camp": "Camping mode <span class=\"bald\">beta</span>",
        "camp_lead": "Since 0.1.16.1: you sleep in the car, and Panoptes looks after power, the guard and the screen. Heating is still in beta. By default only a dry run runs; you choose the heating type on the camping page.",
        "camp": [
            ("What it does", "<ul class=\"liste\"><li><b>Guard \u201coccupied\u201d:</b> While camping runs, the guard does not scare anyone off (no screen, lights or horn) and raises no shake alarm when you move.</li><li><b>Night screen:</b> After a time without touch that you can set, the screen turns almost black, with a big clock and a few numbers. No sounds.</li><li><b>Battery protection and time left:</b> You set a lower limit (20 % by default). Panoptes shows how long the battery lasts for heating and stops before the limit. Panoptes never switches the car off.</li></ul>"),
            ("Switching on", "<ul class=\"liste\"><li>With a tap on the car screen, only while parked (gear P).</li><li>On your phone, in Panoptes\u2019 web interface.</li><li>In Telegram with <code>/camping</code>.</li><li>Scheduling for a set time (start and wake-up time) works from 0.1.17 through Panoptes\u2019 interface; operating it from the EV Cockpit follows.</li><li>Camping ends by itself when you drive off.</li></ul>"),
            ("Heating: beta", "<p><b>Panoptes only heats once you choose a heating type on the camping page.</b> Until then it runs a dry run: it only shows what it would do and switches nothing.</p><ul class=\"liste\"><li><b>Car on:</b> Panoptes switches the climate control directly.</li><li><b>Car off:</b> through the BYD cloud, which needs a BYD account. This wakes the car for every heating run.</li></ul>"),
            ("Limits", "<ul class=\"liste\"><li><b>No cabin sensor:</b> the Dolphin Surf has none. Panoptes therefore never shows an interior temperature and heats in intervals based on the outside temperature (\u201cevery x minutes for y minutes\u201d). You can add an external sensor if you like.</li><li><b>Consumption:</b> roughly 1.5 to 3 % battery per hour at 0 \u00b0C while heating. That is an estimate, not a measurement; Panoptes learns from your real consumption.</li><li><b>After DC charging ends:</b> BYD then switches the car off by itself.</li><li>Camping is no substitute for supervision. Never leave children or animals alone in the car.</li></ul>"),
        ],
        "camp_bilder_lead": "The pictures come from an emulator, not from a car. That is why the values read \u201cnot available\u201d and the model name at the top is the emulator\u2019s. In the car you see your real values here. Click a picture to enlarge it. The interface is shown in German.",
        "camp_bilder": [
            ("Camping page on the car screen: switch on, battery, heating time; the \u201cdry run\u201d notice at the top.", [("camping38", "display", "Panoptes camping page: camping is off, Switch on button, dry run notice, values not yet available")]),
            ("Settings: warmth, heating route, battery limit, 12 V warning.", [("camping-einstellungen", "display", "Camping settings: warmth, heating route dry run, pre-heating, battery limit 20 percent, 12-volt warning")]),
            ("Night screen: almost black, big clock, feedback \u201ctoo cold / fine / too warm\u201d. Next to it the camping page on a phone.", [("nacht", "display", "Night screen: black background, big clock and date, buttons too cold, fine, too warm"), ("camping38", "handy", "Camping page on a phone at 390 pixels wide")]),
        ],
        "alle": {"h": "Everything Panoptes {V} can do",
                 "lead": "By area. No label means: done.",
                 "chips": {"A": "only some cars", "B": "beta"},
                 "gruppen": [
            ("Start", [
                ("Bar with seven areas: Home, Navigation & trips, Controls, Cameras & guard, Rules, Apps & display, Settings", ""),
                ("Home page with charge, range, location, car status, guard today and recent trips", ""),
                ("Range \u201ctoday\u201d, learned from your own trips", ""),
                ("Quick buttons: lock, pre-condition, boot", "A"),
                ("Big \u201cstop heating\u201d button", ""),
                ("Ask Panoptes (AI assistant), only if you set it up; operates things only after you confirm", ""),
            ]),
            ("Control", [
                ("Lock and unlock, boot, windows, sunroof, sunshade", "A"),
                ("Climate, temperature, fan; pre-conditioning with a schedule", "A"),
                ("Seat heating, seat ventilation, steering wheel heating", "A"),
                ("Battery heating (via the BYD cloud)", "A"),
                ("Charging in the car: charge limit, current, schedule, \u201ccharge now\u201d", "A"),
                ("Find the car (flash, horn), daytime lights, ambient light", "A"),
                ("Sounds outside (e.g. a chime), only in P", "A"),
                ("Save seat positions, assign the car's buttons yourself", "A"),
                ("Safety systems (e.g. lane keeping) can only be turned off after a confirmation", ""),
                ("3D car in your colour", ""),
                ("Camping mode with night screen and battery protection", ""),
                ("Camping heating, choose the heating type on the camping page", "B"),
                ("Pet mode: keeps the climate running for your pet (only an aid, no guarantee)", "A"),
            ]),
            ("Cameras & guard", [
                ("Guard with a big switch, on by default (bump only), after you confirm the legal notice once. AI everywhere or only at private places is your choice", ""),
                ("Deterrent on the screen, only when a person is there", ""),
                ("12-volt battery protection: the guard goes to sleep in time", ""),
                ("Guard schedule, watch areas, private places", ""),
                ("When you get in: \u201cWhile you were away: n recordings\u201d", ""),
                ("Dashcam clip on hard braking or a bump, remembers the trigger (without location)", ""),
                ("Live picture of all cameras", ""),
                ("Watch recordings by day and type (person, vehicle, bicycle, animal)", ""),
                ("Recording settings: continuous recording while driving, quality, storage", ""),
                ("Parking log: who parked next to you", ""),
                ("Announcement outside: speak or text", ""),
                ("Blind spot when indicating, as one picture", "A"),
            ]),
            ("Trips & charging", [
                ("Map with chargers and free spots; you choose the map source", ""),
                ("Search places and send them to the navigation; destination from a Google Maps or Waze link", ""),
                ("Plan a destination with up to 5 stops right in the car, legs with battery on arrival. “Start” opens the Panoptes map with its own guidance; the car navigation is the second button. The guidance is new and runs in daily use in a BYD Dolphin Surf. The map only speaks if you switch on voice prompts (off by default)", "B"),
                ("\u201cWill it reach?\u201d with a charging stop suggestion", ""),
                ("Cheapest charger nearby, with your price", ""),
                ("Trip log with a big switch, consumption", ""),
                ("Driving style, compare routes", ""),
                ("Consumption by outside temperature, loss while parked", ""),
                ("Trip log as a file (without places), recover lost trips", ""),
                ("Monthly report, also for printing", ""),
                ("Charging costs with estimated charging loss; enter \u201cLaut S\u00e4ule\u201d", ""),
                ("Recognise the charger automatically; \u201cWhere did you charge?\u201d", ""),
                ("Charging power, cell temperature, battery health over time", ""),
                ("Charge cards and networks in the car", ""),
                ("Charging at home with a time window, at the market price if you like", ""),
                ("Warm for departure (off by default)", "A"),
                ("Wallbox via evcc, Home Assistant, Tuya or directly", "B"),
                ("Road condition: detect potholes and warn", ""),
            ]),
            ("Rules", [
                ("Build your own \u201cWhen \u2026 / Then \u2026\u201d rules, back up and restore", ""),
                ("Take over community rules (off by default)", ""),
                ("Habits: Panoptes suggests rules, the data stays in the car", ""),
                ("Your places: home, garage, charging spot with price", ""),
                ("All notifications on one page: phone and Telegram per topic, quiet hours", ""),
                ("Telegram bot with a menu and big buttons; commands like /status, /wo, /camping still work", ""),
                ("Parked report in Telegram after parking", ""),
            ]),
            ("Apps & display", [
                ("Everything for the display on one page \u201cDisplay\u201d: cluster, background picture, lock, launcher", ""),
                ("Two apps side by side on the screen", "A"),
                ("\u201cPhone in the car\u201d: Android Auto and CarPlay if your car has them", "A"),
                ("Own picture, screen lock with a number code, apps off and on", ""),
                ("Screen cleaning, read USB sticks, files between phone and car", ""),
                ("Red band while the screen is being shared", ""),
                ("Cluster: displays, navigation and apps, runs smoothly; \u201ccluster back to normal\u201d", "A"),
                ("Turn arrows in the BYD cluster (off by default)", "A"),
                ("Panoptes Launcher: separate app, freely arranged, also on your phone or in the Cockpit (only with permission), with app drawer and climate in the dock", ""),
                ("Light or dark, five start views", ""),
                ("Speed camera warning (Austria only, off by default)", ""),
            ]),
            ("Settings", [
                ("Short setup; optional steps under Settings \u2192 Setup \u2192 \u201cNoch einrichten\u201d (still to set up)", ""),
                ("Updates in the app, by button from Telegram, phone or Cockpit (only with permission); afterwards it sets itself up again. By default updates also download over mobile data; if you switch that off, Panoptes only downloads on Wi-Fi or asks first. The launcher follows the same rule (from 0.1.38.10)", ""),
                ("Report a problem in the app", ""),
                ("Remote access via Tailscale, bridge for phone and PC (off by default)", ""),
                ("Pair devices with a check number; permissions per device, extra permissions never by themselves", ""),
                ("Log \u201cwho did what?\u201d", ""),
                ("Home Assistant via MQTT, route planner, EV Cockpit", ""),
                ("ABRP connection", ""),
                ("Switching from OverDrive", ""),
                ("Back up and restore settings", ""),
                ("Panoptes checks its permissions daily; logs are kept through updates", ""),
                ("Ten languages", ""),
            ]),
                 ]},
        "h_kann": "What Panoptes does",
        "kann": [
            ("🚗", "On the car screen", "Panoptes runs as its own full-screen app with large buttons. While driving, settings are locked; home, navigation, map and guard stay available. At start-up you see for each service whether it is ready."),
            ("🧩", "Setup assistant", "On first start, three short screens guide you through the essentials, with all permissions on one screen. Everything else is under \u201cNoch einrichten\u201d (still to set up) later. Almost nothing is preselected (only \u201cremember habits\u201d is set to yes, and that stays in the car); anything that sends data out stays off until you turn it on. Whatever your car cannot do is skipped with an explanation."),
            ("🛡️", "Guard with AI detection", "While your car is parked, the cameras watch its surroundings. You decide when it records: only on impact, with AI detection everywhere, or only at your own private places such as your garage or driveway. Without a choice it only records on impact. To protect the 12 V battery it goes to sleep; the threshold follows the battery type (lead-acid, AGM or LFP)."),
            ("📹", "Dashcam <span class=\"bald\">from 0.1.27</span>", "On hard braking or a bump Panoptes saves a short clip from all cameras by itself, about 20 seconds before and after. No continuous recording. The clips stay in the car or on the USB stick and are never sent anywhere by themselves. You can watch and save clips on your phone with the <a href=\"/app/en/\">phone app</a> (beta 4). Panoptes then asks “Keep?”, otherwise the clip is deleted after 72 hours. From 0.1.36 every clip remembers what triggered it (without location). In Switzerland the dashcam is off by default. Whether recording while driving is allowed where you live differs by country, see the <a href=\"hinweise.html\">notes</a>."),
            ("📒", "Trips and charging", "Trips, consumption and charging sessions are recorded in the car. Panoptes shows the cost per session, per month and as average cost per 100 km, from 0.1.35 including the estimated charging loss (sign \u201c~\u201d). If a price is missing it says \u201cprice missing\u201d instead of inventing a number; free charging can be entered explicitly."),
            ("🔌", "\u201cWhere did you charge?\u201d", "After charging, Panoptes asks for the station and price while parked, never while driving. With \u201cremember place\u201d it knows the price next time. With \u201cLaut S\u00e4ule\u201d (as shown by the charger) you enter the charger's kWh and cost; your price is then used for \u201cCheapest nearby\u201d (AC and DC separately). The question can be switched off."),
            ("💳", "Your charge cards in the car", "Charge cards and networks, minimum power, plug and arrival charge level are set in the car. The route planner uses them; they are only stored in the car."),
            ("🏠", "Wallbox <span class=\"bald\">beta</span>", "Set up your wallbox via evcc, Home Assistant or Tuya, and from version 0.1.12 also directly (e.g. go-e, KEBA, openWB, Easee, Zaptec): see the status, set mode, charge limit and current. Control only while the car is parked, with confirmation and enabled per charge point. So far only checked with demo and test devices."),
            ("📍", "Your places", "One list for everything: home, garage, work or the charging spot with its own price. For each place you decide whether it is private (guard), a charging price applies or it is a destination in the navigation. Places never leave the car."),
            ("🌍", "Remote access", "Reach your car from anywhere via Tailscale. Setup uses a QR code on the car screen and your own Tailscale account. For advanced users, 0.1.14 adds an independent emergency access, off by default."),
            ("💬", "Telegram notifications", "Your own bot reports guard events, charging, a weak starter battery, tyre pressure and updates. Each category can be switched on its own, with quiet hours for the night. From 0.1.38.2: write anything to the bot and you get a menu with big buttons. From 0.1.38.11 guard pictures and clips come along by themselves (turn off with /bilder aus). <a href=\"telegram.html\">How to connect Telegram</a>"),
            ("🗺️", "Map with chargers", "You choose where the map comes from: the community server (with terrain and free charging spots where operators provide data), OpenStreetMap, or none. Until you choose, the map stays empty. Speed cameras are shown in Austria only, off by default and with a legal notice."),
            ("🔋", "\u201cWill it make it?\u201d", "With a route from the route planner, including waypoints, Panoptes tells you on the road whether the battery will last to the next stop and suggests a charging stop if needed."),
            ("📊", "Monthly report", "Distance, consumption, charging and costs, standby loss and guard events of a month at a glance, also for printing. Calculated in the car."),
            ("🔁", "Switching from OverDrive", "If you used the OverDrive app before, you can take over trips, charging sessions and settings, with a preview and without duplicates. Panoptes never takes over consents or risky switches; you set those yourself."),
            ("🧭", "Route planner link", "Connect Panoptes to your account on <a href=\"/ev/\">byd.serveone.at/ev/</a>: show a code in the car, confirm on your phone, done. Disconnect at any time."),
            ("🖥️", "EV Cockpit on your PC", "The <a href=\"/ev-cockpit/\">EV Cockpit</a> shows Panoptes data on your PC, including charging sessions and costs, and can change its settings. You confirm the pairing with one tap and a four-digit check number. From Cockpit 1.23 also choose the cluster display, set up the launcher and install updates, only with your permission. From 1.24 you can also plan a route in the Cockpit and send it to the car."),
            ("⬆️", "Updates in the app", "If you like, Panoptes looks for new versions itself. Under Settings → All settings → App updates you choose: “Only notify”, “Small updates on their own, report big ones” (default) or “Everything automatically”. Small updates (only the last number changes) arrive quietly; Panoptes announces big ones first with a summary. If you had “Only notify”, you were switched over once and told so. It never installs while driving: if you start an update yourself, it runs right away when the car is in P, even with the ignition on; on its own only once the car has been off for at least 10 minutes; if something goes wrong, the previous version comes back by itself within 30 minutes. From 0.1.38.2 also by button from Telegram, your phone or the Cockpit, only with your permission. After an update Panoptes sets itself up again and reports when everything runs. From 0.1.13 Panoptes no longer changes permanent Android settings by itself (such as \u201cscreen always on\u201d); values set earlier can be reset. What you change yourself (own picture, turning apps off) stays until you change it back. From 0.1.36 the logs are kept through updates."),
            ("🏕️", "Camping mode <span class=\"bald\">beta</span>", "Guard \u201coccupied\u201d, night screen, battery protection with time left. Switch on with a tap, on your phone or with /camping in Telegram. You choose the heating type on the camping page; by default only a dry run. <a href=\"#camping\">More</a>"),
            ("🖼️", "Screen <span class=\"bald\">from 0.1.37</span>", "Your own picture for the home screen. Lock the screen with a number code (only in P). Turn apps off and on. Read USB sticks."),
            ("🚀", "Panoptes Launcher <span class=\"bald\">from 0.1.37</span>", "Separate app, optional: home screen with climate in the dock, Android Auto and CarPlay (if your car has them) and update notice. Install by button in Panoptes, never by itself. From 0.1.38 you set it up comfortably on your phone or in the Cockpit, only if you allow it when pairing. The house on the left always takes you back to the BYD home screen. <a href=\"#tacho-launcher\">Pictures</a>"),
            ("🐾", "Pet mode <span class=\"bald\">from 0.1.36</span>", "Keeps the climate running for your pet and reports problems to your phone and Telegram. Only an aid, no guarantee, you stay responsible."),
            ("🤖", "AI assistant", "Only if you set it up yourself. It answers questions and suggests climate, seat heating or sunshade; nothing happens until you confirm. Windows and boot only if you turn that on separately. On your main phone, with its own switch, it can suggest more, such as unlocking or the guard. Never the charge limit or driving systems."),
            ("🧰", "Small helpers <span class=\"bald\">from 0.1.36</span>", "Screen cleaning (locked for 30 seconds, only in P). Take over a destination from a Google Maps or Waze link. Files between phone and car (own permission, off by default, no apps). Panoptes checks its permissions daily and repairs what it can."),
            ("🌐", "Ten languages", "German, English, French, Italian, Dutch, Spanish, Portuguese, Turkish, Polish and Hungarian."),
        ],
        "h_bilder": "What Panoptes looks like",
        "bilder_lead": "Panoptes 0.1.39 (some pictures still 0.1.38) on the car screen and on a phone, taken in the emulator with sample data, not from a car. Pictures with a yellow \u201csample data\u201d band come from a demo profile: no real trips, places or commands, the map is a simplified sample map. Other pages without data show \u201cnot available\u201d or \u201c--\u201d. Click a picture to enlarge it.",
        "bilder": [
            ("Home: charge level, range and quick buttons.", [("startd39", "display", "Home page with sample data: 86 percent, 236 km, quick buttons, location map and charging costs"), ("startd39", "handy", "Home page on a phone with sample data")]),
            ("Trip log: every trip with distance, duration, consumption and cost.", [("fahrt39", "display", "Trip log with sample data: trip at 06:50, 22 km, 25 minutes, 3.16 kWh"), ("fahrt39", "handy", "Trip log on a phone with sample data")]),
            ("Map and navigation, here with a simplified sample map.", [("karte38", "display", "Navigation with a simplified sample map, search field and favourites"), ("karte38", "handy", "Navigation on a phone with a sample map")]),
            ("Charging: sessions, energy, costs and wallbox.", [("laden39", "display", "Charging with sample data: wallbox, 6 sessions, 149 kWh"), ("laden39", "handy", "Charging on a phone with sample data")]),
            ("Cameras & guard: one big switch. Keep a saved event for up to 30 days with “Keep”.", [("waechter39", "display", "Guard on the car screen with sample data: guard is watching, button switch guard off, question keep event"), ("waechter39", "handy", "Guard on a phone with a big switch")]),
            ("Apps & display → Display: “What does the cluster show?” Tap a picture.", [("display39", "display", "Page Display: cluster, background and lock, launcher; choice what the cluster shows"), ("display39", "handy", "Page Display on a phone")]),
            ("Monthly report: distance, consumption, charging, standby loss and guard, also for printing.", [("berichtd39", "display", "Monthly report October 2026 with sample data: 1010 km, 14.6 kWh per 100 km, 149 kWh charged"), ("berichtd39", "handy", "Monthly report on a phone with sample data")]),
            ("Rules: build your own “When … / Then …”.", [("regeln39", "display", "When-then rules with a sample rule: climate before departure on weekdays at 7:15"), ("regeln39", "handy", "Rules on a phone with a sample rule")]),
            ("Telegram: set up in three short steps.", [("telegram39", "display", "Set up Telegram notifications in three steps"), ("telegram39", "handy", "Set up Telegram on a phone")]),
            ("Pair a device: phone or EV Cockpit, only with your confirmation.", [("koppeln38", "display", "Pair a device: button pair new device, no device paired yet"), ("koppeln38", "handy", "Pair a device on a phone")]),
            ("Settings: “What would you like to set?”, with search.", [("einstellungen39", "display", "All settings: connections, car and display, app and data, advanced"), ("einstellungen39", "handy", "All settings on a phone")]),
            ("Advanced: setup, emergency access, system changes, tunnel and services. Nothing to do here in daily use.", [("einstellungen39-erweitert", "display", "Advanced section expanded: setup, emergency access for remote maintenance, system changes, tunnel and services"), ("einstellungen39-erweitert", "handy", "Advanced section on a phone")]),
            ("Your access code: under Connections, hidden. “Show” asks first.", [("zugangscode39", "display", "Card your access code expanded, code hidden, button show")]),
            ("Setup: optional steps under “Noch einrichten” (still to set up).", [("einrichtung38", "display", "Setup: list of optional steps still to set up"), ("einrichtung38", "handy", "Still to set up on a phone")]),
            ("Controls on a phone: tiles for security, boot, climate and seats, favourites with a star.", [("steuerung39", "handy", "Controls on a phone with tiles security, boot, climate, seats")]),
            ("Apps & display → Apps side by side: set up two apps on the centre screen.", [("apps39", "display", "Page apps side by side: sections two apps on the centre screen and switch apps off"), ("apps39", "handy", "Apps side by side on a phone")]),
        ],
        "handy": "on a phone", "pc": "on a PC",
        "zus_block": '<style>\n/* So gehört alles zusammen – Fassung 2 (04.11.2026). Farben aus dem Seiten-Theme. */\n.zus{--za:var(--accent-2,#c6f24e);--zl:var(--accent,#4fd1e8);--zp:var(--panel,rgba(127,127,127,.08));--zb:var(--line,rgba(127,127,127,.3));--zt:var(--text,currentColor);--zu:var(--muted,#8aa);position:relative}\n.zus h2{font-size:clamp(1.7rem,3.2vw,2.4rem);letter-spacing:-.02em;margin:0 0 .35em}\n.zus .zlead{max-width:62ch;color:var(--zu);font-size:1.08rem;margin:0 0 28px}\n.zus .zi{width:26px;height:26px;flex:none}\n.zus .znetz{position:relative;display:grid;grid-template-columns:1fr minmax(220px,.8fr) 1fr;grid-template-rows:auto auto;gap:28px 64px;align-items:stretch}\n.zus .zlinien{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:0}\n.zus .zlinien line{stroke:var(--zl);stroke-opacity:.55;stroke-width:2;vector-effect:non-scaling-stroke}\n.zus .zlinien circle{fill:var(--za)}\n.zus .zk{position:relative;z-index:1;background:var(--zp);border:1px solid var(--zb);border-radius:16px;padding:20px 20px 18px;display:flex;flex-direction:column}\n.zus .zk .zkopf{display:flex;align-items:center;gap:12px;margin:0 0 10px}\n.zus .zk .zkopf .zi{color:var(--zl)}\n.zus .zk h3{margin:0;font-size:1.12rem;line-height:1.25}\n.zus .zk .zart{display:block;font-size:.74rem;letter-spacing:.08em;text-transform:uppercase;color:var(--zu);margin-top:2px}\n.zus .zk p{margin:0 0 10px;line-height:1.5}\n.zus .zk .zmehr{margin-top:auto;font-weight:600}\n.zus .zk.zh{grid-column:2;grid-row:1/3;align-self:center;border:2px solid var(--za);padding:26px 22px;text-align:left}\n.zus .zk.zh .zgross{width:56px;height:56px;color:var(--za);margin:0 0 12px}\n.zus .zk.zh h3{font-size:1.5rem}\n.zus .zk.zh .zart{color:var(--za)}\n.zus .p1{grid-column:1;grid-row:1}.zus .p2{grid-column:3;grid-row:1}.zus .p3{grid-column:1;grid-row:2}.zus .p4{grid-column:3;grid-row:2}\n.zus .zfakten{display:grid;grid-template-columns:repeat(4,1fr);gap:22px;margin:36px 0 0;padding:22px 0 0;list-style:none;border-top:1px solid var(--zb)}\n.zus .zfakten li{display:flex;gap:12px;align-items:flex-start;line-height:1.45}\n.zus .zfakten .zi{width:22px;height:22px;color:var(--zl);margin-top:2px}\n@media(max-width:1080px){.zus .znetz{grid-template-columns:1fr 1fr;gap:18px}.zus .zlinien{display:none}\n .zus .zk.zh{grid-column:1/3;grid-row:auto}.zus .p1,.zus .p2,.zus .p3,.zus .p4{grid-column:auto;grid-row:auto}\n .zus .zfakten{grid-template-columns:1fr 1fr}}\n@media(max-width:640px){.zus .znetz{grid-template-columns:1fr;gap:0;padding-left:22px}\n .zus .znetz::before{content:"";position:absolute;left:6px;top:28px;bottom:28px;width:2px;background:var(--zb)}\n .zus .zk.zh{grid-column:auto;margin-left:-22px;margin-bottom:18px}\n .zus .zk:not(.zh){margin-bottom:14px}\n .zus .zk:not(.zh)::before{content:"";position:absolute;left:-21px;top:30px;width:12px;height:12px;border-radius:50%;background:var(--za);box-shadow:0 0 0 4px var(--bg,#0b1620)}\n .zus .zfakten{grid-template-columns:1fr}}\n</style>\n<div class="zus" id="zusammen"><h2>How it all belongs together</h2><p class="zlead">Panoptes is one project. In the middle is the app in the car. Everything else is optional: you only connect it if you want to, and you can disconnect it at any time.</p><div class="znetz"><svg class="zlinien" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><line x1="38" y1="50" x2="31" y2="25"/><line x1="62" y1="50" x2="69" y2="25"/><line x1="38" y1="50" x2="31" y2="75"/><line x1="62" y1="50" x2="69" y2="75"/></svg><div class="zk zh"><svg class="zi zgross" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><path d="M9 17h6"/><circle cx="17" cy="17" r="2"/></svg><h3>Panoptes in the car</h3><span class="zart">you need it</span><p style="margin-top:10px">The app runs on the screen in your BYD. It is the centre: guard with camera, trips, charging, map, cluster. All other parts get their data from here.</p><a class="zmehr" href="/panoptes/en/">See Panoptes →</a></div><div class="zk p1"><div class="zkopf"><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/></svg><div><h3>Phone app</h3><span class="zart">optional</span></div></div><p>See and control your car on your phone, for example preheat it. If you bring Panoptes into the car with the phone, it is connected right away. Otherwise you connect it once with a QR code in the car. Android as an app, iPhone as a web app.</p><a class="zmehr" href="/app/en/">To the phone app →</a></div><div class="zk p2"><div class="zkopf"><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="20" height="14" x="2" y="3" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/></svg><div><h3>EV Cockpit</h3><span class="zart">optional</span></div></div><p>Everything on your PC, big and clear. You allow the Cockpit once with a check number in the car. It also works without Panoptes, then with data from the BYD cloud or Home Assistant.</p><a class="zmehr" href="/ev-cockpit/en/">To the EV Cockpit →</a></div><div class="zk p3"><div class="zkopf"><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/></svg><div><h3>Route planner</h3><span class="zart">optional</span></div></div><p><b>Our route planner, the alternative to ABRP</b> (A Better Route Planner): it plans your trip with charging stops based on battery and charging curve. It includes weather, wind and hills in the consumption. It shows the cost per charge card, country and time of day, and in Austria, Switzerland and Germany whether a charger is free right now. For Europe and Asia, in the browser, without signing up.</p><p>The arrival time includes known traffic jams. Once you connect it to your car, the destination with charging stops goes straight into the car, and on the road Panoptes tells you with “Reicht es noch?” (will it still be enough?) whether the battery will last.</p><a class="zmehr" href="/ev/">To the route planner →</a></div><div class="zk p4"><div class="zkopf"><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/></svg><div><h3>Panoptes Launcher</h3><span class="zart">optional</span></div></div><p>Its own home screen for the car screen, with climate and apps in the bottom bar. You install it by button in Panoptes. It needs Panoptes.</p><a class="zmehr" href="/panoptes/en/#bildschirm">See pictures →</a></div></div><ul class="zfakten"><li><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg><span><b>One project.</b> All parts are ours, free and made to work together.</span></li><li><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="20" height="12" x="2" y="6" rx="6"/><circle cx="16" cy="12" r="2"/></svg><span><b>You decide.</b> You switch on every connection yourself, with a confirmation in the car. You can disconnect at any time.</span></li><li><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg><span><b>On the road.</b> Phone and PC also reach the car over the internet, encrypted, through the connection you set up.</span></li><li><svg class="zi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/><path d="M12 8v8"/></svg><span><b>Also there if you want:</b> notifications through your own Telegram bot, Home Assistant, your wallbox.</span></li></ul></div>',
        "h_zus": "How it all fits together",
        "zus_lead": "Panoptes runs in the car. Everything else is optional and can be connected and disconnected one by one.",
        "svg": {"auto": "Panoptes", "auto2": "in the car", "cockpit": "EV Cockpit", "cockpit2": "on your PC", "planer": "Route planner", "planer2": "byd.serveone.at/ev/",
                "karte": "Community map", "karte2": "tiles, chargers", "tg": "Telegram bot", "tg2": "your own", "ha": "Home Assistant", "ha2": "your own",
                "wb": "Wallbox", "wb2": "beta",
                "t1": "pairing", "t2": "account, destination, trip log E2E", "t3": "map (if chosen)", "t4": "notifications", "t5": "home network", "t6": "direct", "t7": "route, charge cards",
                "aria": "Diagram: Panoptes in the car in the middle, connected to the EV Cockpit on a PC, the route planner, the community map, a Telegram bot, a wallbox and Home Assistant"},
        "verb": [
            ("1", "Panoptes ↔ EV Cockpit (pairing)", "You allow the cockpit once with a check number, in Telegram or on the Panoptes page. The cockpit then fetches vehicle data, settings and the trip log straight from the car, over your home network or Tailscale.",
             "Not included: remote access, password and ports. None of this goes through our servers; the trip log stays on your PC. The cockpit keeps the access key in your computer's keyring. Anything else it sends to servers (map, 3D model, route planner, usage count) needs its own tick; without a tick, nothing."),
            ("2", "Panoptes ↔ route planner", "Once linked, your destination with charging stops goes into the car. Panoptes reports charge level, consumption factor and driving status so the plan is right. If you turn it on (off by default) and fetch your trip log on /ev/, it comes end-to-end encrypted straight from the car to your browser.",
             "Not included: the server cannot read the trip log; it only receives encrypted data and, according to the route planner, keeps it in memory for 2 minutes at most. Your approximate position is only sent when Panoptes suggests a new charging stop on the road."),
            ("3", "Panoptes ↔ community map", "If you choose it as map source, map tiles and charger data come from byd.serveone.at, with live availability where open data exists. Without a choice Panoptes loads no map.",
             "Not included: trips and recordings. The server only sees your IP address and the map area. Shared rules only go to the community server if you share them yourself (off by default)."),
            ("4", "Panoptes → Telegram", "Your own bot sends you message texts and the guard's pictures (on by default, can be turned off). They are then stored on Telegram's servers. They often show other people.",
             "Not included: no videos on our servers, no detour through the project."),
            ("5", "Panoptes ↔ wallbox (beta)", "Panoptes talks to your wallbox in your home network, via evcc, Home Assistant, Tuya or directly. Control only works while the car is parked and you have enabled the charge point, each change with confirmation. You can withdraw the permission at any time.",
             "Not included: none of this goes through our servers. Credentials are stored encrypted in the car. Manufacturer clouds (Easee, Zaptec, Tuya) only with your consent per device."),
            ("6", "Panoptes ↔ Home Assistant", "Your car connects directly to your own Home Assistant, without our servers. There you see values like charge level and range, build your own automations and get notifications. This works over MQTT, which you set up in Panoptes. The dedicated <a href=\"https://github.com/samuelvoltarius/panoptes-homeassistant\" target=\"_blank\" rel=\"noopener\">integration for Home Assistant</a> is a beta and can be installed through HACS. On the road over mobile data it only works through Tailscale.",
             "Not included: The data stays with you, not with us."),
            ("7", "EV Cockpit ↔ route planner", "The cockpit shows the route waiting for you and your charge cards. When it is paired with Panoptes, only Panoptes reports the charge level, so nothing arrives twice.",
             "Not included: your trips stay on your PC."),
        ],
        "nicht": "What stays private",
        "h_ds": "Privacy: what goes where",
        "ds_lead": "Principle: your recordings, trips and positions stay in the car. If you watch recordings on your phone on the road, they pass through our bridge end-to-end encrypted; the server cannot read them and does not store them. Most things that send data out are off by default; you turn each item on separately, and Panoptes tells you beforehand where the data goes. The exceptions are the update check and the map search, both listed in the table below. If you set up Telegram, the guard sends its pictures along (can be turned off). No ads, no tracking.",
        "ds_kopf": ("Where", "What", "When"),
        "ds": [
            ("In the car (USB stick, app)", "guard recordings, trip log, charging sessions and prices, monthly report, your places, charge cards, settings; credentials (e.g. for the wallbox) encrypted", "always. On a new setup Panoptes deletes recordings after 72 hours; you can keep individual ones. If a file is missing (e.g. USB stick not plugged in), the trip is marked, not deleted."),
            ("EV Cockpit on your PC", "vehicle data, trips, charging sessions and costs; your places by name only, never with coordinates", "only after pairing, straight from the car over your home network or Tailscale"),
            ("Map source (community server byd.serveone.at or OpenStreetMap Germany)", "your IP address and the map area, so roughly where your car is. With the community server also the query for free charging spots in that area.", "only once you choose a source under Settings → All settings → Map source. On the car screen the choice applies to the whole car; phone and PC ask separately."),
            ("Aerial view on the map (basemap.at, Austria only)", "your IP address and the map area, so roughly where your car is or which area you are looking at. The images come straight from basemap.at.", "only when you turn on the aerial view on the map; off by default"),
            ("Bridge: phone and PC over the internet (byd.serveone.at)", "data, commands and recordings between the car and your paired devices, end-to-end encrypted. The server only sees unreadable data and stores no content, <a href=\"/en/datenschutz#bruecke\">details</a>.", "only if you switch on the bridge in the car"),
            ("Paired services and home servers (for example Home Assistant)", "notices about guard events: type and time, no coordinates. With the switch “Standbild bei Ereignis” (still picture on event) one photo per event, no video, nothing older than 15 minutes. Guard recordings only with the separate switch “Aufnahmen” (recordings). Photos may show passers-by.", "only for services you pair yourself; each permission has its own switch"),
            ("Notifications on your phone (ntfy or Google)", "the notification, end-to-end encrypted: the delivery service only sees that a message arrives and its approximate size, <a href=\"/en/datenschutz#handy-meldungen\">details</a>.", "only with a paired phone app and notifications switched on"),
            ("Web app for iPhone (panoptes.serveone.at)", "the page comes from our server, without cookies and without an access log. It reaches the car through the bridge, end-to-end encrypted; the pairing key stays on your iPhone. For place search your search text goes to byd.serveone.at, <a href=\"/en/datenschutz#handy-orte\">details</a>.", "only when you use the web app"),
            ("Telegram", "message texts and guard pictures (on by default, can be turned off; they are then stored at Telegram)", "only with your own bot"),
            ("Tailscale", "connection for remote access and emergency access, in your own Tailscale network", "only with remote access set up; emergency access is off by default"),
            ("Your wallbox", "charging commands in your home network; Easee, Zaptec and the Tuya cloud via the manufacturer cloud", "only if you set up a wallbox; manufacturer cloud only with your own consent per device"),
            ("Route planner (byd.serveone.at/ev)", "charge level, consumption factor, driving status and your charge cards for the price query (the server does not store them); your approximate position only for a newly suggested charging stop or, if you allow it, for price suggestions after charging. The trip log only if you turn it on (off by default) and fetch it yourself on /ev/: end-to-end encrypted; the server only receives encrypted data and, according to the route planner, keeps it in memory for 2 minutes at most.", "only after linking, can be disconnected at any time"),
            ("Community server (byd.serveone.at/community)", "shared rules, only if you share them; road damage, only if you report it, <a href=\"/en/datenschutz#panoptes-community\">details</a>", "off by default"),
            ("Weather (via our server byd.serveone.at, which asks Open-Meteo)", "a rough area of about 10 km, no identifier", "only with your consent, off by default"),
            ("Panoptes counting (optional, off by default)", "random ID and version, once a day; car model and DiLink version only if you have confirmed that separately. No IP address stored, no VIN, no location. Switching it off deletes the entries on the server; entries without a report for 90 days are merged into an anonymous monthly number.", "only if you switch on \u201cCount anonymously\u201d under Settings \u2192 Privacy (byd.serveone.at/panoptes/ping, from 0.1.17)"),
            ("Reporting a problem and cluster test (byd.serveone.at)", "your text or the test report, version, car model, DiLink version, language; a redacted diagnostic extract only if you tick the box. No identifier, no IP address stored, no location. Deleted after 180 days, <a href=\"/en/datenschutz#fehler-melden\">details</a>.", "only when you send it yourself"),
            ("Map search and places along the route (map in the car)", "only your search text goes to our server byd.serveone.at, without the car's position; if its own place search finds nothing, it asks Nominatim (OpenStreetMap). If you pick a point on the map, that exact point goes to our server so that you see its address. For chargers and fuel stations along the route, a rounded map area goes to Overpass (overpass-api.de).", "only when you search in the map or use this display; on by default, can be switched off in the settings"),
            ("Addresses for parking spots and recordings", "the coordinates and the language, to our server first, to Nominatim (OpenStreetMap) only if the place is unknown", "only with the online switch turned on, off by default"),
            ("Update check (GitHub)", "GitHub sees the car's IP address and the time. The update file itself also comes from GitHub. Nothing about you or your car is sent.", "every 6 hours; can be switched off (automatic search for updates), the setup asks about it"),
            ("Visitor counting on this website (own Umami, analytics.serveone.at)", "page viewed, referring page, browser, device type, country; clicks on the download button as a number. No cookies, no IP address; nothing is counted with “Do Not Track”. This only concerns this website, not the app.", "when you visit the website; details in the <a href=\"/datenschutz#zaehlung\">privacy policy</a> (German)"),
            ("Destination from a Google Maps short link", "only the short link itself goes from the car to Google (maps.app.goo.gl) to read the destination. No position.", "only if you tap \u201cNachfragen\u201d (ask) after pasting; long links and Waze links are read without any request"),
            ("Other services (BYD account, MQTT/smart home, ABRP, Stadia Maps, AI assistant)", "depends on the service; the input field tells you where your requests go", "only if you set them up yourself"),
        ],
        "h_stand": "Development status",
        "stand_lead": "Honestly, what runs where, as of 0.1.43.29. \u201cDone\u201d means: built and tested. \u201cOnly some cars\u201d means: depends on the model. \u201cBeta\u201d means: it runs, but has limits.",
        "stand_kopf": ("Feature", "Status"),
        "stand": [
            ("Guard with person detection, deterrent only for a person, Telegram notifications", "Done"),
            ("Map, monthly report, route planner, EV Cockpit", "Done"),
            ("Trip log, charging costs, charge cards in the car, \u201cWhere did you charge?\u201d", "Done"),
            ("Setup assistant, places, switching from OverDrive", "Done"),
            ("Phone app over the bridge: see the car, preheat, live picture on the road", "Done"),
            ("Web app for iPhone", "Beta: checked on an iPhone; unlocking and notifications do not work there"),
            ("Update right in the app", "Done"),
            ("Home Assistant over MQTT", "Done"),
            ("Camping mode: guard \u201coccupied\u201d, night screen, battery protection", "Done"),
            ("Dashcam clips on hard braking or a bump", "Done"),
            ("Notice about new versions on the screen", "Done"),
            ("Reporting a problem in the app", "Done"),
            ("Navigation and apps on the cluster", "Only some cars: not on the Dolphin Surf and Seagull, locked on DiLink 5 for now"),
            ("Videos and trip log table in the phone app", "Done"),
            ("Emergency access", "Done; off by default"),
            ("Warning for a weak 12-volt battery", "Beta: just retuned after false alarms"),
            ("Wallbox via evcc, Home Assistant, Tuya or directly", "Beta: control on a real wallbox not confirmed yet"),
            ("Telegram with a menu and big buttons", "Done"),
            ("Updates by button from Telegram, phone or Cockpit (only with permission, only when parked)", "Done"),
            ("Panoptes sets itself up again after an update and reports when everything runs", "Done"),
            ("New bar with seven areas, page \u201cDisplay\u201d", "Done"),
            ("Guard and trips with a big switch, rules as \u201cWhen \u2026 / Then \u2026\u201d", "Done"),
            ("Set up the launcher on your phone or in the Cockpit (only with your permission)", "Done"),
            ("Screen: own picture, lock with number code, apps off and on, USB stick", "Done"),
            ("Cluster: \u201cWhat does the cluster show?\u201d, displays, \u201calso while driving\u201d per app, \u201cCluster back to normal\u201d", "Only some cars: not on the Dolphin Surf and Seagull, locked on DiLink 5 for now"),
            ("Panoptes Launcher (separate app)", "Done"),
            ("Turning off safety systems only after a confirmation", "Done"),
            ("\u201cLaut S\u00e4ule\u201d and \u201cCheapest nearby\u201d", "Done"),
            ("AI assistant for free questions, operates only after you confirm", "Done"),
            ("Small helpers: screen cleaning, destination from a link, files phone \u2194 car, permission check", "Done"),
            ("Parked report in Telegram, logs kept through updates, trigger per clip", "Done"),
            ("Pet mode: climate for your pet", "Done. Only an aid, no guarantee, you stay responsible"),
            ("Camping: heating", "Beta: dry run by default. Heats after you allow it, if you choose also with the car off via the BYD cloud"),
            ("Own integration for Home Assistant (via HACS)", "Beta: on the road over mobile data only through Tailscale"),
        ],
        "h_brauch": "What you need",
        "brauch": [
            "A BYD with DiLink 3, 4 or 5 and Android 9 or newer on the car screen.",
            "So far Panoptes has mainly been tested on the <b>BYD Dolphin Surf (DiLink 3)</b>. On other models some things may be missing or work differently; Panoptes hides what your car cannot do.",
            "Storage for camera recordings, ideally a USB stick in the car.",
            "A free Tailscale account for remote access and your own Telegram bot for notifications. Panoptes shows you how.",
        ],
        "h_dl": "Download and install",
        "dl_anker": "install",
        "dl_bald": "Beta version {V}",
        "neu_version": "0.1.43.62", "neu_titel": "New in 0.1.43.62",
        "neu": ["<b>Set things from your phone:</b> your main phone can now do much more without going to the car: permissions, removing old devices, unlocking on approach, display, Launcher and assistant. You confirm every change with Face ID or fingerprint. You need the phone app or web app 0.6.9.",
                "<b>Light is now really light:</b> the start page, navigation and maps switch too. Links and buttons are easy to read. You switch under Apps &amp; display → Display.",
                "<b>Tidied up:</b> “Controls” shows large tiles, recordings show the videos right away, and nothing is cut off on the phone any more.",
                "<b>Do I need to do anything?</b> Update Panoptes. An installed Launcher comes along by itself.",
                "<b>Honestly:</b> network, credentials, backup, the update source and the pet mode approval still only work in the car. The new parts have been checked with automated tests, but not yet in a car."],
        "neu_frueher_titel": "New in 0.1.43.61 and before (back to 0.1.43)",
        "neu_frueher": ["<b>From 0.1.43.61:</b> say “Navigate to Vienna via Linz” and the assistant plans the route with charging stops. It uses your own trips instead of the range shown by the car. “Heat battery” is on the home page too.",
                "<b>From 0.1.43.60:</b> all 31 cars in Panoptes and the Launcher are our own 3D models. The home page shows your car in your paint colour, and the AI assistant answers follow-up questions more reliably.",
                "<b>From 0.1.43.59:</b> under “Trips” → “Car care” you see how long it is until the next service, according to the car. If BYD has new software for your car, the home page tells you. A sleeping car on the charging cable is woken far less often, and you can choose the fan level when starting the climate remotely.",
                "<b>From 0.1.43.58:</b> you can ask your car freely and have the answer read aloud if you set up an AI with your own key (off by default). Side windows also work on the screen while driving, if your car allows it, and the Guardian keeps better track of people at the car.",
                "<b>From 0.1.43.57:</b> statistics estimate where the energy went while parked. Phones can receive tips silently at the car, and a cold battery can be heated before departure via the BYD cloud (both off by default). Turkish, Polish and Hungarian were also new.",
                "<b>From 0.1.43.56:</b> your main phone can control everything in the web interface when full control from phone and PC is on in the car; opening only works while parked. Other phones need the matching permission for guard, automations and settings. New BYD and Denza models, batteries up to 150 kWh.",
                "<b>From 0.1.43.55:</b> the towing alert tells you when your parked car is lifted or moved away (off by default). Workshop mode locks trips, places, clips and settings on the car screen with a PIN. Several clips become one video. Spanish and Portuguese are new.",
                "<b>From 0.1.43.54:</b> hold your finger on a point on the map and you see the address. It comes from our own server, and you can switch this off with “Map: search on the internet”. The 3D button also works on the community map.",
                "<b>From 0.1.43.53:</b> aerial view on the map, only in Austria and only with the community map. It is off by default and the images come straight from basemap.at. The outline of the quiet zones is visible again.",
                "<b>From 0.1.43.52:</b> launcher template “Drive 3D” with a 3D road, a map and your car, and with the community map also traffic lights, lanes, turn arrows and zebra crossings where OpenStreetMap has them. The signs and markings on the road always apply.",
                "<b>From 0.1.43.51:</b> alerts for a knock on the parked car and when it was left open (on by default), interrupted videos are rescued where possible, a trip log with purpose, mileage allowance and export, “Car care” with reminders, “Guardian only”, your own storage via WebDAV, and approaching no longer unlocks the car if your phone has been lying still for a long time.",
                "<b>From 0.1.43.50:</b> coordinates no longer appear in the log lines on the device at startup, when a trip or a charge begins, or when the map is preloaded.",
                "<b>From 0.1.43.49:</b> “History” shows only the history, the quiet hours are set in one single place, clearer menu names, the rotating 3D car stops after a minute, stuck queries end after 15 seconds, a lot of old code is gone; Launcher 0.1.43.49 with subheadings under “More”.",
                "<b>From 0.1.43.48:</b> while parked, Panoptes only switches Wi-Fi and mobile data on when needed and otherwise once every 5 minutes instead of every 10 seconds; Launcher 0.1.43.48.",
                "<b>From 0.1.43.47:</b> pages, scripts and texts are sent compressed when opened from outside, hidden pages stop polling, the Launcher hides its bars with the ignition off and checks less often, clearer names in the menu; Launcher 0.1.43.47.",
                "<b>From 0.1.43.46:</b> correct turn arrows in Panoptes navigation, reached stops are ticked off, a round trip no longer ends at its start, notices when GPS is missing or recalculating fails, pet mode and camping report a failure; Launcher 0.1.43.46.",
                "<b>From 0.1.43.45:</b> less power when parked if the guard is off and nothing is paired or battery protection kicks in, MQTT at most every 60 seconds while parked (without your own value), monthly report with standby loss and lowest 12 V voltage; Launcher 0.1.43.45.",
                "<b>From 0.1.43.44:</b> planned vs. actual on the charging page, Home Assistant learns why a position is missing, wallbox takeover by the EV Cockpit from 1.29.0 and the Home Assistant integration from 0.5.0 (passing it on is off by default); Launcher 0.1.43.44.",
                "<b>From 0.1.43.43:</b> the Launcher installation shows up on its own line with the time in the update log, the route planner connection always reports its status in a fixed form, an unused text has been removed; Launcher 0.1.43.43.",
                "<b>From 0.1.43.42:</b> the Launcher is installed later if it gets stuck during the joint update (only when parked, same checks), the check reads the freshly reported gear, aborts are in the update log, honest wallbox texts; Launcher 0.1.43.42.",
                "<b>From 0.1.43.41:</b> confirming the car's values never fails silently, you see what last went to the planner, “Charge will not reach – new route?” on your phone, set up the wallbox only once in the car, two large program parts split up without changing behaviour; Launcher 0.1.43.41.",
                "<b>From 0.1.43.40:</b> the route planner calculates with your car's values (battery %, battery health, temperature), after each trip without charging only figures without location or time of day, planning from the current charge, all only with your consent via the switch; Launcher 0.1.43.40 with a new version number.",
                "<b>From 0.1.43.39:</b> “Share arrival” as a link with destination and arrival time (no position), “Report a problem or idea” right from the app, consistent words (Guard “armed” or “off”), setup in the style of the interface, vehicle names from the shared list, also in Launcher 0.1.43.39.",
                "<b>From 0.1.43.38:</b> calmer pages (heading and clock only once at the top), rules as sentences, a button for the camera service right on the message, “Pair phone” instead of “Connect phone”, vehicle list and colours from one shared source, also in Launcher 0.1.43.38.",
                "<b>From 0.1.43.37, easier to read:</b> larger text and buttons, confirmations as a large window instead of a small Android prompt. Menu and page titles match, tyre pressure in bar, numbers and dates in your usual format. The lock is always “locked”, the guard “armed”.", "<b>From 0.1.43.37, connect phone:</b> its own entry at the very front, only one QR code for pairing on the card, the question “use it on the go?” comes before the code. Without vehicle data the start page shows a sentence and the button “Choose model”.", "<b>From 0.1.43.37, security:</b> other apps in the car can no longer reach Panoptes without signing in, and the device token no longer appears in the log.", "<b>From 0.1.43.37, route planner:</b> if you allow it (setting “Send own consumption factor”, off by default), the planner learns your real consumption after every trip.", "<b>Panoptes Launcher 0.1.43.37:</b> after three crashes in a row a simple emergency view starts. After an import, a template or a reset you can tap “Undo” for 10 seconds. Confirmations look like the launcher, and the dock no longer shows duplicate buttons.", "<b>From 0.1.43.36, phone and PC:</b> the car screen asks you once whether you want to fully control your car from your phone and PC too (off by default). In the browser you get full access with “Get full access”, Telegram simply asks Yes or No, and you sign out devices on the System page.", "<b>From 0.1.43.35, clearer on the web:</b> anything blocked in your session shows “Full login only” with a sign-in button instead of an empty card. On a slow connection the page reloads by itself. On a PC at most two levels, larger card titles.", "<b>From 0.1.43.35, monthly report:</b> “Total costs” is the sum of the known parts, charging at home without a price is listed separately, amounts in the usual format.", "<b>From 0.1.43.35, security:</b> “Allow shell commands” only at the car screen or with the access code; a web session from the phone got too many rights when renewed, this is fixed.", "<b>From 0.1.43.34, launcher per state:</b> separate home screens for parked, driving and charging; on request the launcher switches by itself (off by default). Plus the “Studio” template, the “Where to?” card for home and work, a slope tile and a third area in split screen.", "<b>From 0.1.43.34, cluster “Twin”:</b> two matching scales for speed and power/regeneration, plus pages for surroundings, slope and navigation. Switch with a card or a rule, for example on a steering wheel button.", "<b>From 0.1.43.34, rules and comfort:</b> HTTP to an external address as a rule action (off by default, https only, only addresses from your list), cabin engine sound through the media volume (off by default), recall seat positions partly, mobile data counted by the car itself.", "<b>From 0.1.43.34, vehicle handover when selling:</b> only on the car screen and while stationary, with a code and a confirmation phrase. Removes pairings and accounts and tells you what you still have to do yourself.", "<b>From 0.1.43.34, guard:</b> radar with the estimated direction of detections, “Mark moment” (also from the phone), warning on the car screen only while stationary, quiet zones pause more reliably.", "<b>From 0.1.43.33, speech via the cloud:</b> voice commands can send recognition and speech to OpenAI or MiniMax, using your own key. Off by default; switch it on under System → Data sharing, only after you approve the data location for each provider. The charge limit can never be changed by voice.", "<b>From 0.1.43.33, assistant for phone and web:</b> the paired app only sends text, the thinking happens in the car. It reads the vehicle status and, with the climate permission and after a confirmation, switches the climate on or off. Charging, doors, windows and similar stay locked.", "<b>From 0.1.43.32, cluster navigation in English:</b> roundabouts now show “2nd exit” instead of “2. exit”. Other languages stay as before.", "<b>From 0.1.43.31, cluster design from your phone:</b> you can now send a cluster design you made yourself straight from the paired phone app to the car. Under Paired devices there is a new permission “Send cluster design” (off by default, can only be switched on at the car screen). The car only accepts a design while parked and shows a notice with “Undo” every time.", "<b>From 0.1.43.31: 20 ready-made backgrounds</b> for your own cluster designs. A link or QR code only carries their name, Panoptes has the picture on board. <a href=\"designer/\">Open the cluster designer</a>", "<b>From 0.1.43.30, cluster:</b> new design format with scale numbers, segment bars, symbols, labels, battery temperature, drive mode and a field for the camera picture, 12 new templates, share your own designs by link or QR code. Turn hints from Google Maps and Waze and speed camera hints (off by default), and “While you were away” after parking.", "<b>From 0.1.43.30, remote view and more:</b> see the whole display from your phone or PC and use it while parked (own permission, confirmation in the car, red band while someone is watching). Apps (APK) can be sent to the car and are only installed after confirming on the car screen (off by default). Also video as background (parked only), lock with password or pattern, and the launcher template “Stage” with a rotating 3D car.", "<b>Do I need to do anything?</b> Update Panoptes. For the “Stage” template you also need Panoptes Launcher 0.1.43.30, for “Send to my car” the <a href=\"/app/en/\">phone app 0.5.3</a>. Your settings stay. For Home Assistant there is integration 0.4.1, see <a href=\"#home-assistant\">Panoptes in Home Assistant</a>.", "<b>Honestly:</b> the new features from 0.1.43.30 to 0.1.43.37 have not been tried in a car yet. If something looks different for you, please let us know.", "<b>From 0.1.43.29:</b> rollover detection no longer raises false alarms when you turn. The launcher has an “All” button for the windows (open, close or a small gap, only while parked and after a confirmation).", "<b>From 0.1.43.28:</b> accident clips go straight to your phone via Telegram. New “Preheat + defrost” button in the web interface, from Home Assistant only with its own permission. “Connect everything” pairs your phone, EV Cockpit and Home Assistant with one button. New values and clearly highlighted warnings for the instrument cluster (in the cluster itself only on cars whose cluster allows it). Plus the support package for bug reports.", "<b>From 0.1.43.27:</b> Panoptes needs much less memory at start-up and while parked, the cluster view rests in the background, and anyone reaching it from on the road always has to log in.", "<b>From 0.1.43.26:</b> BYD’s official picture of your car appears on the start card. In the launcher, the vehicle tile shows it when the 3D model does not load. The picture stays in the car. New action for automations: “Preheat + defrost” – Panoptes preheats via the BYD cloud and only then turns on windscreen defrosting. Whether defrosting works cannot yet be read back via the cloud. “Stop heating” shows the time left. The “Statistics” tab for trips loads again.", "<b>From 0.1.43.25:</b> new in trip statistics: your week compared with the average of the same model. Panoptes fetches BYD’s weekly curve at most once a day. Charge limit and charging end from the BYD cloud are shown in the app and in Home Assistant. If the car reports nothing about doors, bonnet or boot, Panoptes uses fresh values from the BYD cloud.", "<b>From 0.1.43.24, shared account:</b> if Panoptes is connected with a shared (guest) account, preheating and other commands via the BYD cloud work again. If the cloud rejects a command because of the account, Panoptes says so clearly.", "<b>From 0.1.43.23:</b> the hotspot password only appears after “Show” and disappears again after a minute. Panoptes checks requests and logins more strictly and no longer waits forever for hanging system commands. The guard AI runs with newer, leaner detection and frees its memory while the guard is off. Panoptes repairs a damaged recordings folder by itself, and the performance monitor shows processor and graphics load more accurately.", "<b>From 0.1.43.22:</b> the proxy on the car’s hotspot only accepts devices on your own hotspot. The device ID is no longer in the log. Panoptes only flips the BYD autostart switch by itself when parked. Automations run separately, so one faulty rule no longer holds up the others. New key: fan one step faster or slower. The guard checks all image areas in turn, and camera and recordings run more stably.", "<b>From 0.1.43.21:</b> savings compared with petrol or diesel are shown as an estimate, and the CSV table of charging costs has kilometres and savings per month. The autostart note adapts to your model. Home Assistant gets more data, read-only and without duplicate entries. The starter battery (12 V) is logged for 14 days while parked; below 12.2 V you get one Telegram message. If Tailscale hangs, Panoptes tries again after a short time.", "<b>From 0.1.43.20:</b> under Trip log → Numbers a card shows the consumption according to BYD and the savings compared with a petrol or diesel car. Charging sessions and charging costs can be saved as a CSV table. A tile shows messages from the car, for example about tyre pressure or ABS. Buttons open the BYD pages for autostart, permissions and software version. With two motion sensors the guard uses both and detects skidding and rollover. On the cluster Panoptes only shows something when warning lights and speed stay visible. No model has been cleared for this yet; you can enable the display yourself while parked, and “Back to the BYD display” always brings it back.", "<b>From 0.1.43.19:</b> other apps in the car can no longer slip commands to Panoptes. After hard braking or a knock, the dashcam clip is saved at once without asking, even if the ignition goes off right after. It stays for 30 days, with “Keep” in the clip list until you delete it. “What can my cluster do?” now correctly detects the component for the cluster display.", "<b>From 0.1.43.18, cameras:</b> after starting or switching on the ignition, “Cameras are still starting …” is shown instead of an error message until the cameras are ready. While parked, Panoptes restarts the cameras less often for no reason. Checked with automated tests, not yet in the car.", "<b>From 0.1.43.17:</b> the notice about missing permissions and the guard question only appear while parked and close when you drive off. The guard question comes at most three times. The Telegram message no longer comes again after a restart. After signing in in the browser there is no empty page any more. In your own cluster design the map is brighter (on the Dolphin Surf only as a preview). Checked with automated tests, not yet one by one in the car.", "<b>From 0.1.43.15, charging provider:</b> at “Where did you charge?” you can choose a charging provider or right away add a new one with your price. Checked with automated tests, not yet on the screen in the car. You enter the prices yourself, Panoptes does not bring any provider prices.", "<b>From 0.1.43.14, camera:</b> if the camera encoder gets stuck, Panoptes now cleans up by itself and restarts the camera service instead of using more and more memory. Checked with automated tests and on a PC. Whether the camera gets stuck like this in a real car has not been checked yet.", "<b>From 0.1.43.13, guard question:</b> after an update, the question whether the guard should be on now only comes when the car is parked – never while driving. Checked on a PC, not yet in the car.", "<b>From 0.1.43.12:</b> in the launcher “km/h” below the speed is now shown in full, also with “Large controls”. Checked on a PC, not yet in the car.", "<b>From 0.1.43.11:</b> in the launcher the note about the 3D model now sits below the car and no longer covers the battery and speed. Also checked on a PC, not yet in the car.", "<b>From 0.1.43.10, BYD cloud works again:</b> since mid-November the BYD cloud answered some accounts only with an error. Values such as the door locks no longer came through. Panoptes now asks the way BYD newly requires, so the connection works again.", "<b>From 0.1.43.10, climate values:</b> fan level, air direction, fresh air or recirculation, air conditioning on or off and the set temperature are now read correctly. Panoptes only reads them, nothing changes in the climate control.", "<b>From 0.1.43.10, ongoing cloud messages:</b> they no longer stop right after connecting.", "<b>Phone app 0.5.1:</b> After “Install in the car” the phone is connected to the car straight away, without a QR code. <a href=\"#handy\">Pictures</a>", "<b>About the BYD cloud, honestly:</b> checked in a Dolphin Surf: the connection works again and the door locks come through. Whether it works for every account will only show in daily use. If BYD changes something again, it may fail again.", "<b>From 0.1.43.9:</b> map and app window in your own cluster (<a href=\"#tacho-karte\">more</a>), two new designs “Kombi” and “Kasten”, and “What can my cluster do?” also checks the app window. Map and app window have not yet run on a real cluster.", "<b>From 0.1.43.8:</b> more reliable updates on Android 11 and later, the screens reload more reliably after updates, lock symbol and dock names in the launcher easy to read, pair the phone right after “Install in the car” (with the coming phone app). 0.1.43.8 is installed and running in the car (app and launcher). The new features have not yet been checked one by one in the car.", "<b>From 0.1.43.7:</b> hints easier to read at night, the screens reload once by themselves after an update, the Guard starts without an error message after an update, emergency access stays in place through updates. 0.1.43.7 is installed in the car. The new features from 0.1.43.5 to 0.1.43.7 have not yet been checked one by one in the car.", "<b>From 0.1.43.6 (with 0.1.43.5):</b> vehicle pictures without a background, with the credit (photos CC BY-SA and CC0, 3D models Nazh Design, CC BY 4.0), a photo of the Tang, Panoptes optionally in launcher style (Settings → Car &amp; display → “Appearance”, by default as before), a more robust Guard and better readability at night.", "<b>From 0.1.43.4:</b> launcher redesigned with badges and vehicle picture, tap the car (windows only when parked), camera tile and “Recordings”, file via QR, the launcher also runs without Panoptes, plus Spanish, Portuguese and Turkish. 0.1.43.4 is installed and running in the car (app and launcher). These new features have not yet been checked one by one in the car.", "<b>From 0.1.43.3:</b> names under the dock icons, seat heating (driver) and recirculation in the fixed bar, the assistant button and a reliable launcher update. 0.1.43.3 is installed and running in the car (app and launcher).", "<b>From 0.1.43.2:</b> “Simple” or “All features”, setup with at most three recommendations, a simpler launcher with the one-time offer “Set up as home screen?” and the voice model with a tap. 0.1.43.2 is installed and running in the car (app and launcher).", "<b>From 0.1.43.1:</b> the start card only shows what you have switched on. The Guard display no longer wrongly shows “off”. The music title also comes without notification access. “Screen in the car” has a tab of its own. 0.1.43.1 is installed and running in the car.", "<b>From 0.1.43:</b> launcher template “Vehicle”, design the launcher and cluster freely (only when parked), “Large controls” and “Everything back to BYD”, Home tile, two driver profiles, speed limit sign (when the route provides a limit), voice commands without internet and live surroundings. 0.1.43 is installed and running in the car.", "<b>Only on some cars:</b> navigation hints in the BYD instrument cluster only on dual-OS cars with DiLink 3 and 4, never on the Dolphin Surf. Cluster designs, “Design the cluster” and “Camera &amp; video in the cluster” appear in the cluster only on cars whose cluster allows other displays. On the Dolphin Surf they are only a preview under Display → Instrument cluster."],
        "tl": {"h": "Cluster and launcher <span class=\"bald\">from 0.1.37</span>",
               "lead": "Since 0.1.37, in 0.1.38 on the page Apps &amp; display → Display. The pictures are previews and emulator shots with sample data, not from a car. <a href=\"launcher.html\">All about the Panoptes Launcher</a>",
               "bilder": [("Panoptes cluster “Horizont”: speed, battery, range and the next turn arrow. From 0.1.42 there are 20 designs, in the cluster only on cars whose cluster allows other displays.", [("tacho-horizont", "tacho", "Panoptes cluster Horizont: 101 km/h, 64 percent battery, 287 km range, turn right in 350 m")]),
                          ("“What does the cluster show?”: tap a picture. “Normal” brings back the BYD cluster.", [("tacho-auswahl", "kachel", "Choice What does the cluster show: Normal, Klar, Sport, Nacht, Horizont, Route and allowed apps")]),
                          ("Panoptes Launcher: separate app, optional. Status with car and music, climate in the dock. The house on the left always takes you back to the BYD home screen.", [("launcher60-start", "display", "Panoptes Launcher 0.1.43.60 with sample data: car, 86 percent, tyre pressure, music and climate in the dock")]),
                          ("Lock the screen: only in P, with a PIN, password or pattern. Reversing camera, climate, calls and emergency call stay free. Taken in the emulator.", [("sperre30-en", "display", "Lock display in Panoptes 0.1.43.30: choice of PIN, password or pattern, buttons Lock display and Unlock")])]},
        "tacho": {
            "h": "Cluster: navigation and apps on the instrument cluster",
            "intro": ["On some BYD models Panoptes shows its own display, a navigation app like Google Maps or Waze, or another app you allow on the instrument cluster."],
            "h_schritte": "How it works:",
            "schritte": ["In Panoptes: <b>Apps &amp; display</b> → <b>Display</b> → <b>What does the cluster show?</b>",
                         "Tap a display, a navigation app or an app.",
                         "Back to the BYD cluster: <b>Cluster back to normal</b>."],
            "bekommen": "<b>Help us:</b> Under Apps &amp; display → “What can my cluster do?” you see what your cluster can do. Do you have a different model? Tell us through the <a href=\"/en/#wunsch\">wish box</a> your model and whether it works (yes or no).",
            "h_gut": "Good to know:",
            "gut": ["By default, while driving the cluster only shows navigation apps from a fixed list (e.g. Google Maps, Waze, OsmAnd, ABRP). Other apps only run while parked.",
                    "You can switch on \u201calso while driving\u201d for each app after a one-time notice. You are then responsible yourself. <b>Watching videos while driving is illegal in many countries.</b>",
                    "The first time, you confirm a notice: the speed and warning lights must stay visible.",
                    "It does not work on the <b>Dolphin Surf</b> and <b>Seagull</b>. On cars with <b>DiLink 5</b> it is locked for now."],
        },
        "dl_text": "Panoptes {V} is a <b>beta version</b>. Panoptes runs in everyday use in a BYD Dolphin Surf (DiLink 3), new versions are added there step by step. On other models some things may be missing or work differently. Installing it is not for everyone: you need some patience, a PC or laptop once, and you have to turn on a developer setting in the car. After that, updates arrive in the app by themselves. Use at your own risk, see the <a href=\"hinweise.html\">notes</a>.",
        "dl_knopf": "⬇️ Download Panoptes {V} (APK, {MB} MB)",
        "hero_dl": "⬇️ Download Panoptes {V}", "hero_anl": "Guide", "kopf_dl": "⬇️ Download",
        "dl_release": "Release on GitHub", "dl_quelle": "Source code",
        "dl_pruef": "Checksum (SHA-256)", "dl_zert": "Signing certificate (SHA-256)",
        "dl_update": "From 0.1.19.1 on, updates arrive via Settings → All settings → App updates. If you have 0.1.17 or 0.1.18, install the current version once by hand (<a href=\"#schritte\">guide</a>); your data is kept.",
        "h_anl": "Step by step",
        "anl": [
            ("Read first.", "Panoptes is meant for your own car, for private use and at your own risk. Read the <a href=\"hinweise.html\">notes</a>. To install it you turn on developer functions in the car. If in doubt whether this matters for your warranty, ask your dealer."),
            ("Download.", "Download <code>{APK}</code> to your PC or laptop with the button above. <b>Optional, for experienced users:</b> compare the checksum first. On Windows type <code>certutil -hashfile {APK} SHA256</code> in a command prompt, on a Mac or Linux <code>shasum -a 256 {APK}</code>. The output must match the checksum above exactly. If it differs, do <b>not</b> install the file."),
            ("Turn on developer access (ADB) in the car.", "Panoptes starts its background services, for example for the cameras, through the car's ADB interface. This connection stays inside the car (127.0.0.1). It is off by default. You turn it on in the BYD developer menu, with the switches for USB debugging or wireless ADB. How to reach this menu depends a lot on model and software version; on newer BYD software it is locked with a code. So far we have only tested this step on the Dolphin Surf (DiLink 3). Without it Panoptes will not fully work."),
            ("Get the app onto the car.", "<b>Tested way, once with a PC or laptop:</b> install Google's Android platform tools (they contain <code>adb</code>). PC and car must be on the same network, for example your phone's Wi-Fi hotspot. Then type <code>adb connect &lt;car-address&gt;:5555</code> and <code>adb install -r {APK}</code>. You find the car's address in its Wi-Fi settings or in your hotspot's device list. At the end it must say <code>Success</code>. After that, updates arrive in the app by themselves. <b>An Android phone instead of a PC (not yet tested by us):</b> this also works with an adb app on the phone, on the same Wi-Fi or hotspot as the car, see the <a href=\"/en/guide#handy-adb\">guide</a>. It does not work with an iPhone. <b>USB stick or BYD file manager: being checked.</b> The file manager passes the file to the installer after a warning; whether it then completes is not confirmed yet. If Android asks about “installing from unknown sources”, allow it only for this installation."),
            ("First start with the setup assistant.", "Open Panoptes on the car screen. Short steps guide you through the essentials, for example language, confirming the notes, <b>autostart</b>, display over other apps, permissions and <b>USB access</b>. Everything else (guard, map source, data sharing, speed cameras, Telegram, route planner, EV Cockpit, remote access) is under \u201cNoch einrichten\u201d (still to set up) afterwards. Almost nothing is preselected. Anything that sends data out stays off until you turn it on yourself."),
            ("Allow autostart.", "For Panoptes to start by itself when you get in, it has to be allowed in BYD's app management. The setup assistant opens the right page; untick the autostart block for Panoptes there. <b>BYD resets this switch after every installation and update.</b> Panoptes turns it back on by itself after an update and tells you if that fails. DiLink 5 has no such app management, so the step is skipped."),
            ("Confirm USB access.", "Android asks once “Allow USB debugging?”. Tick <b>“Always allow from this computer”</b> and tap <b>Allow</b>. The “computer” is Panoptes itself in the car. Without the tick Android asks again after every restart."),
            ("Open on your phone or PC (optional).", "With remote access (Tailscale) set up, open your car's address in a browser. To log in you need the <b>access code</b>, found on the car screen under <b>Settings → All settings → Connections → “Your access code”</b> (from 0.1.38.14; “Show” asks first and hides it again after 60 seconds). With Telegram you can also log in with a check number. You allow other devices, such as the EV Cockpit, under <b>Settings → All settings → Pair a device</b>."),
        ],
        "h_stolper": "If something goes wrong",
        "stolper": [
            "<b>Panoptes does not start by itself after an update:</b> allow autostart again (step 6). BYD resets it after every installation. Panoptes does this itself after an update. If a message appears, tap “Autostart wieder einschalten” (turn autostart back on) on the display.",
            "<b>Panoptes has no internet:</b> BYD's built-in traffic monitor can block the internet for other apps. Panoptes offers to switch it off; the screen then needs a restart.",
            "<b>Cameras or guard do not run:</b> check that USB access was confirmed with “Always allow” (step 7) and that ADB access is still on; a BYD software update can reset it.",
            "<b>Where to store recordings?</b> Ideally on a USB stick in the car.",
            "<b>Removing it again:</b> uninstall in the car's Android settings under Apps. Data inside the app is lost; recordings on the USB stick stay.",
        ],
        "dl_code": "<b>Source code and licence:</b> the complete source code of exactly this version is public on <a href=\"https://github.com/samuelvoltarius/panoptes\">GitHub (samuelvoltarius/panoptes)</a>. Our own code is under the MIT licence. The APK contains parts under other licences, including the program fast_cam_capture (GPL-3.0) and the YOLO detection models (AGPL-3.0). The full list is in the <a href=\"https://github.com/samuelvoltarius/panoptes/blob/main/THIRD_PARTY_NOTICES.md\">licence notices</a>. Report bugs and ideas there under Issues.",
        "dl_ds": "<b>Privacy:</b> Panoptes only sends data out if you turn it on yourself (see <a href=\"#datenschutz\">privacy</a>). The app has no ads and no tracking. The download itself is served by GitHub; GitHub's privacy rules apply to it.",
        "h_hinweise": "Notes",
        "hinweise_kurz": "Private hobby project, free and without warranty. Use at your own risk, for private use with your own vehicle only. Users alone are responsible for lawful use (data protection, camera recordings, remote commands, traffic rules). Guardian recordings are intended for your own private property only, without capturing public space or neighbouring property. To the extent permitted by law, the developer accepts no liability; liability for intent, gross negligence, personal injury and mandatory consumer rights remains unaffected. Not affiliated with BYD; all trademarks belong to their owners.",
        "alle_hinweise": "Read all notes",
        "h_links": "More from the community",
        "links": [("/ev/", "🧭 Route planner"), ("/ev-cockpit/", "🖥️ EV Cockpit"), ("/app/en/", "📱 Phone app (BETA)"), ("/app/en/#iphone", "🍏 iPhone: web app (BETA)"), ("/", "🗺️ Community map")],
        "footer": "Private hobby project, no warranty, not affiliated with BYD. Use at your own risk.",
        "f_hinweise": "Notes", "f_impressum": "Imprint (German)", "f_datenschutz": "Privacy (German)",
        "lizenz": "Map data © OpenStreetMap contributors (ODbL). 3D car models: our own Panoptes models, measured from photos on Wikimedia Commons",
        "hw_title": "Important notes – Panoptes, EV Cockpit, route planner",
        "hw_h1": "Important notes",
        "hw_stand": "Applies to Panoptes, the EV Cockpit and the route planner. As of 21 Oct 2026.",
        "hw": [
            ("Hobby project.", "Panoptes, EV Cockpit and the route planner are a private hobby project by {name}. They are provided free of charge and without warranty."),
            ("No warranty.", "There is no guarantee that everything is correct, complete or always available. This includes charge levels, range, prices, charger availability, routes, speed camera and hazard warnings. Check anything important yourself; on the road, what you see and the road signs always come first."),
            ("Your own risk.", "You use everything at your own risk. To the extent permitted by law, {name} accepts no liability for any damage resulting from its use, including damage to your vehicle, to data, or caused by remote commands."),
            ("You are responsible.", "You alone decide how you use the features, and you are responsible for making sure that use is legal. This applies especially to data protection, camera recordings, remote commands via your BYD account, and traffic rules."),
            ("Private use only.", "Everything is intended for private use with your own vehicle only. Commercial use (e.g. fleets, rental, taxi, monitoring company cars) is not intended."),
            ("Guardian on your own property only.", "Guardian recordings are intended for your own private property (e.g. garage, driveway). Point the cameras so that neither public space (street, pavement, public car park) nor your neighbours' property is captured. Do not publish recordings."),
            ("Not BYD.", "This project is not affiliated with BYD and is not supported or reviewed by BYD. “BYD”, “DiLink” and all other names and trademarks mentioned belong to their respective owners."),
            ("Your legal rights remain.", "Liability for intent and gross negligence, for personal injury, and mandatory consumer rights are not limited by these notes."),
        ],
        "hw_zurueck": "← Back to Panoptes",
    },
}

NEU = {   # Homepage einfach (27.10.2026): 3 Sätze oben, "Ist das was für mich?", kurze Schritte, Details aufklappbar
    "de": {
        "hero_anl": "So installierst du es",
        "drei": [("Was ist das?", "Eine kostenlose App, die am Bildschirm in deinem BYD läuft."),
                 ("Für wen?", "Für BYD-Fahrer, die Wächter mit Kamera, Fahrtenbuch und Ladekosten wollen."),
                 ("Wie fange ich an?", "Datei herunterladen und einmalig mit PC oder Laptop aufs Auto bringen. Wir zeigen dir jeden Schritt.")],
        "h_fuer_mich": "Ist das was für mich?",
        "handy_link": "<b>Dein Auto am Handy:</b> als <a href=\"/app/\">Android-App</a> oder als <a href=\"/app/#iphone\">Web-App fürs iPhone</a>, beide BETA.",
        "wa_h": "WhatsApp-Community", "wa_knopf": "In die WhatsApp-Community",
        "wa_was": "Was es gibt: Ankündigungen, Treffpunkt, Hilfe bei der Installation, Beta-Test und Tacho, Fehler und Wünsche, Wächter und Dashcam, Laden und Wallbox.",
        "wa_hinweis": "Wer beitritt, sieht die Telefonnummer des Admins. Auch deine Nummer kann für andere sichtbar sein.",
        "wa_frei": "Privates Projekt, nicht von BYD. Mehr dazu im <a href=\"/datenschutz#whatsapp\">Datenschutz</a>.",
        "fuer_mich": [("✅", "Du hast einen BYD", "mit einem neueren Bildschirm-System (DiLink 3, 4 oder 5). Am besten getestet ist der Dolphin Surf."),
                      ("💻", "Du hast einmalig einen PC oder Laptop", "und etwa eine Stunde Zeit. Am Auto schaltest du einen Entwickler-Schalter ein, die Einrichtung führt dich durch."),
                      ("⚠️", "Bitte zuerst die Hinweise lesen", "Ein privates Freizeitprojekt, kostenlos und ohne Gewähr. Bitte lies vorher die <a href=\"hinweise.html\">Hinweise</a>.")],
        "alle_funktionen": "Alle weiteren Funktionen ansehen",
        "camp_detail": "🏕️ Camping-Modus im Detail (Beta)",
        "mehr_bilder": "Mehr Bilder ansehen",
        "echtheit": "Echtheit der Datei prüfen (für Fortgeschrittene)",
        "echtheit_text": "Das ist freiwillig. Wie du die Prüfsumme vergleichst, steht in der ausführlichen Anleitung unten (Schritt 2).",
        "aelter": "Ich habe schon eine ältere Version",
        "h_kurz": "In 5 Schritten aufs Auto",
        "kurz": [("Hinweise lesen.", "Panoptes ist für dein eigenes Auto, privat und auf eigenes Risiko. <a href=\"hinweise.html\">Zu den Hinweisen</a>."),
                 ("Entwickler-Schalter am Auto einschalten.", "Das ist der Entwickler-Zugang (ADB). Wie du hinkommst, hängt vom Modell ab: siehe <a href=\"/guide\">Anleitungen</a>."),
                 ("Datei mit PC oder Laptop aufs Auto bringen.", "PC und Auto ins selbe WLAN, dann zwei Befehle. Sie stehen in der ausführlichen Anleitung. Das ist nur einmal nötig. Der Weg mit USB-Stick wird gerade geprüft."),
                 ("Panoptes am Auto öffnen.", "Kurze Schritte fragen dich das Nötigste. Fast nichts ist vorausgewählt."),
                 ("Autostart erlauben.", "Damit Panoptes von selbst startet. Der Assistent öffnet die richtige Seite.")],
        "ausfuehrlich": "Ausführliche Anleitung (8 Schritte)",
        "ds_detail": "Genau nachlesen: was geht wohin?",
        # ab 0.1.21 (Kern 12): aWATTar-Börsenpreise; Telegram-Anmeldung, /wo, HTTPS/CT, Sitzheizung (Kern 12, DATENSCHUTZ_0.1.21_ENTWURF.md)
        # ab 0.1.22 (Kern 11, DATENSCHUTZ_GEWOHNHEITEN_ZEILE.md): Gewohnheiten, nur lokal im Auto
        "ds_ab_0122": [
            ('Nirgends – bleibt im Auto', 'Gewohnheiten: welche Bedienung (z. B. Klima, Sitzheizung, Wallbox, Wächter) wann, an welchem Ort (zu Hause oder ein gespeicherter Ort, keine Koordinaten), Außentemperatur, Akkustand, von wo bedient (Bildschirm, Handy, Cockpit, Tasten im Auto)', 'Nur wenn du beim Einrichten „Gewohnheiten merken“ bejaht hast. 60 Tage aufbewahrt, „Alles vergessen“ löscht sofort, jederzeit abschaltbar'),
        ],
        "ds_ab_0121": [
            ("aWATTar (aWATTar GmbH bzw. Deutschland GmbH, api.awattar.at / api.awattar.de)", "Panoptes holt höchstens einmal je Stunde (meist einmal am Tag) die öffentlichen Börsenstrompreise für AT bzw. DE. Es gibt kein Konto, und es werden keine Daten über dich oder dein Auto gesendet; aWATTar sieht nur die Internetadresse des Autos.", "nur wenn du im Ladeplan „Ich habe einen dynamischen Stromtarif“ einschaltest (Standard aus) und als Strompreis zu Hause „Börsenpreis“ wählst. Schalter „dynamischer Stromtarif“ aus: ab sofort kein Abruf mehr."),
            ('Telegram: Anmeldung an der Weboberfläche', 'Eine kurze Nachricht an deinen eigenen Telegram-Chat mit einer 4-stelligen Prüfzahl und zwei Knöpfen (Erlauben/Ablehnen). Kein Gerätename, kein Browsername, keine IP-Adresse.', 'Nur wenn du im Browser auf „Per Telegram anmelden“ drückst und Telegram in Panoptes eingerichtet ist.'),
            ('Telegram: Standort bei /wo', 'Die Parkposition des Autos.', 'Nur wenn du /wo schickst UND die Standort-Freigabe dafür eingeschaltet hast. Sonst antwortet Panoptes ohne Position.'),
            ("Let's Encrypt und öffentliche Certificate-Transparency-Protokolle (über Tailscale)", "Für die App am Handy über HTTPS: Tailscale holt für dein Auto ein Zertifikat bei Let's Encrypt. Dabei wird der Tailscale-Name deines Autos (z. B. auto.dein-tailnet.ts.net) öffentlich und dauerhaft in den Certificate-Transparency-Protokollen eingetragen. Jeder kann diese Namen einsehen. Erreichbar ist das Auto dadurch nicht: Ins Tailnet kommen weiter nur deine eigenen Geräte.", 'Nur wenn du HTTPS in Panoptes selbst einschaltest. Ab Werk ist es aus.'),
            ('BYD-Cloud: Steuern bei ausgeschaltetem Auto', 'Der Befehl über deine BYD-Anmeldung, zum Beispiel Sitzheizung, Klima und Vorheizen oder Heizen im Camping-Modus. Das Auto wird dafür geweckt.', 'Nur wenn das Auto aus ist, du die BYD-Cloud eingerichtet und die Funktion gewählt hast. Ist das Auto an, schaltet Panoptes direkt im Auto und schickt nichts in die Cloud.'),
        ],
        # Datenschutz-Zeilen ab 0.1.20 (Kern 12, 27.10.2026): erscheinen automatisch, sobald versionen.json >= 0.1.20 meldet
        "ds_ab_0120": [
            ("go-e Cloud (go-e GmbH, *.api.v3.go-e.io)", "Status und Befehle deiner go-e-Wallbox (laden ja/nein, Ladestrom, Leistung) und dein API-Token. Der Token wird einmal per Handy direkt an dein Auto übergeben und liegt dort verschlüsselt; er geht nie über Panoptes-Server.", "nur wenn du bei der Wallbox „go-e Charger (Cloud)“ wählst und ausdrücklich einwilligst (Standard aus). Einwilligung ausschalten oder Gerät entfernen beendet es sofort."),
            ("Wallbox-Konto (Wallbox Chargers S.L., api.wall-box.com / user-api.wall-box.com)", "Anmeldung mit deinem Wallbox-Konto (E-Mail und Passwort, verschlüsselt im Auto gespeichert), Status und Befehle deines Ladegeräts. Inoffizielle Schnittstelle (wie bei Home Assistant).", "nur wenn du „Wallbox Pulsar / Commander (Cloud)“ wählst und ausdrücklich einwilligst (Standard aus). Einwilligung ausschalten oder Gerät entfernen beendet es sofort."),
        ],
        # Brücke (Koordination 28.10.2026): eigener Anker #bruecke, der Zustimmungssatz in Panoptes 0.1.24 verlinkt hierher
        "bruecke_h": "Handy und PC übers Internet (Brücke)",
        "bruecke": "Unterwegs erreicht die Handy-App oder das EV-Cockpit am PC dein Auto über einen kleinen Vermittlungsdienst auf unserem Server. Er ist aus, bis du ihn im Auto einschaltest. <b>Ende-zu-Ende verschlüsselt</b>: Der Server reicht nur unlesbare Daten weiter und sieht keine Fahrzeugdaten, Orte oder Befehle. <b>Keine IP-Protokolle</b>, pro Stunde nur eine Zählzeile für den ganzen Dienst. Server im Rechenzentrum von Hetzner in Falkenstein, Deutschland. Schaltest du die Brücke aus, wird dein Postfach gelöscht. Rechtsgrundlage: Art. 6 Abs. 1 lit. b DSGVO (eine Funktion, die du selbst einschaltest). <a href=\"/datenschutz#bruecke\">Alle Einzelheiten</a>",
        "zus_detail": "Wie Panoptes mit Cockpit, Routenplaner, Karte und Wallbox verbunden ist",
    },
    "en": {
        "hero_anl": "How to install",
        "drei": [("What is this?", "A free app that runs on the screen in your BYD."),
                 ("Who is it for?", "For BYD drivers who want a camera guard, a trip log and charging costs."),
                 ("How do I start?", "Download the file and put it on the car once with a PC or laptop. We show you every step.")],
        "h_fuer_mich": "Is this for me?",
        "handy_link": "<b>Your car on your phone:</b> as an <a href=\"/app/en/\">Android app</a> or as a <a href=\"/app/en/#iphone\">web app for iPhone</a>, both BETA.",
        "wa_h": "WhatsApp community", "wa_knopf": "Join the WhatsApp community",
        "wa_was": "What you get: announcements, a meeting place, help with installing, beta test and cluster, bugs and wishes, guard and dashcam, charging and wallbox.",
        "wa_hinweis": "Anyone who joins sees the admin's phone number. Your number may also be visible to others.",
        "wa_frei": "Private project, not made by BYD. More in the <a href=\"/en/datenschutz#whatsapp\">privacy policy</a>.",
        "fuer_mich": [("✅", "You have a BYD", "with a newer screen system (DiLink 3, 4 or 5). Best tested on the Dolphin Surf."),
                      ("💻", "You have a PC or laptop once", "and about an hour. You switch on a developer setting in the car, the setup guides you through it."),
                      ("⚠️", "Please read the notes first", "A private hobby project, free and without warranty. Please read the <a href=\"hinweise.html\">notes</a> first.")],
        "alle_funktionen": "See all other features",
        "camp_detail": "🏕️ Camping mode in detail (beta)",
        "mehr_bilder": "See more pictures",
        "echtheit": "Check that the file is genuine (advanced)",
        "echtheit_text": "This is optional. How to compare the checksum is explained in the detailed guide below (step 2).",
        "aelter": "I already have an older version",
        "h_kurz": "Onto the car in 5 steps",
        "kurz": [("Read the notes.", "Panoptes is for your own car, private and at your own risk. <a href=\"hinweise.html\">Read the notes</a>."),
                 ("Switch on the developer setting in the car.", "This is the developer access (ADB). How to get there depends on the model: see the <a href=\"/en/guide\">guides</a>."),
                 ("Put the file on the car with a PC or laptop.", "PC and car on the same Wi-Fi, then two commands. They are in the detailed guide. You only need this once. The way with a USB stick is being checked."),
                 ("Open Panoptes in the car.", "Short steps ask you the essentials. Almost nothing is preselected."),
                 ("Allow autostart.", "So Panoptes starts by itself. The assistant opens the right page.")],
        "ausfuehrlich": "Detailed guide (8 steps)",
        "ds_detail": "In detail: what goes where?",
        "ds_ab_0122": [
            ('Nowhere – stays in the car', 'Habits: which control (e.g. climate, seat heating, wallbox, guardian) at what time, at which place (home or a saved place, no coordinates), outside temperature, battery level, where it was operated from (screen, phone, cockpit, car buttons)', 'Only if you said yes to “Remember habits” during setup. Kept for 60 days, “Forget everything” deletes it at once, can be switched off at any time'),
        ],
        "ds_ab_0121": [
            ("aWATTar (aWATTar GmbH / Deutschland GmbH, api.awattar.at / api.awattar.de)", "Panoptes fetches the public exchange electricity prices for AT or DE at most once per hour (usually once a day). There is no account, and no data about you or your car is sent; aWATTar only sees the car’s internet address.", "only if you switch on “I have a dynamic electricity tariff” in the charge plan (off by default) and choose “Exchange price” as your home electricity price. Switch “dynamic electricity tariff” off: no more requests from then on."),
            ('Telegram: web interface sign-in', 'A short message to your own Telegram chat with a 4-digit check number and two buttons (Allow/Deny). No device name, no browser name, no IP address.', 'Only when you tap “Sign in with Telegram” in the browser and Telegram is set up in Panoptes.'),
            ('Telegram: location with /wo', "The car's parking position.", 'Only when you send /wo AND have switched on location sharing for it. Otherwise Panoptes replies without a position.'),
            ("Let's Encrypt and public Certificate Transparency logs (via Tailscale)", "For the phone app over HTTPS: Tailscale gets a certificate for your car from Let's Encrypt. This puts your car's Tailscale name (e.g. car.your-tailnet.ts.net) into the Certificate Transparency logs, publicly and permanently. Anyone can see these names. It does not make the car reachable: only your own devices can get into your tailnet.", 'Only if you switch HTTPS on yourself. It is off by default.'),
            ('BYD cloud: control while the car is off', 'The command via your BYD login, for example seat heating, climate and preheating, or heating in camping mode. The car is woken for this.', 'Only when the car is off and you have set up the BYD cloud and chosen the function. When the car is on, Panoptes switches directly in the car and sends nothing to the cloud.'),
        ],
        "ds_ab_0120": [
            ("go-e Cloud (go-e GmbH, *.api.v3.go-e.io)", "Status and commands of your go-e wallbox (charging on/off, charging current, power) and your API token. The token is handed to your car once via your phone and stored there encrypted; it never passes through Panoptes servers.", "only if you choose “go-e Charger (Cloud)” for your wallbox and explicitly consent (off by default). Turning consent off or removing the device stops it immediately."),
            ("Wallbox account (Wallbox Chargers S.L., api.wall-box.com / user-api.wall-box.com)", "Login with your Wallbox account (e-mail and password, stored encrypted in the car), status and commands of your charger. Unofficial interface (as used by Home Assistant).", "only if you choose “Wallbox Pulsar / Commander (Cloud)” and explicitly consent (off by default). Turning consent off or removing the device stops it immediately."),
        ],
        "bruecke_h": "Phone and PC over the internet (bridge)",
        "bruecke": "On the road, the phone app or EV Cockpit on your PC reaches your car through a small relay service on our server. It is off until you switch it on in the car. <b>End-to-end encrypted</b>: the server only forwards unreadable data and cannot see vehicle data, places or commands. <b>No IP logs</b>, only one count line per hour for the whole service. Server in the Hetzner data centre in Falkenstein, Germany. If you switch the bridge off, your mailbox is deleted. Legal basis: Art. 6(1)(b) GDPR (a feature you switch on yourself). <a href=\"/en/datenschutz#bruecke\">All details</a>",
        "zus_detail": "How Panoptes connects to the cockpit, route planner, map and wall box",
    },
}


CSS = """
:root{--card:var(--panel);--card2:var(--panel-2);--txt:var(--text);--mut:var(--muted);--grn:var(--accent-2);--grn2:var(--accent-2);--blue:var(--accent);--amber:var(--warn);--lime:var(--accent-2);--link:var(--accent);--node:var(--panel);--note-bg:var(--panel);--note-bd:var(--line-2);--note-tx:var(--text)}
*{box-sizing:border-box}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:980px;margin:0 auto;padding:22px 16px 70px}
.top{display:flex;justify-content:space-between;align-items:center;font-size:14px;margin-bottom:6px;gap:12px}
.top a{color:var(--mut);font-weight:600}
.kopfbereich{text-align:center;padding:28px 0 6px}.kopfbereich .bd-knoepfe{justify-content:center;margin:20px 0 4px}.drei{max-width:680px;margin:0 auto;text-align:left;font-size:18px}.drei p{margin:.35em 0}.bd-nav-dl{color:var(--accent-2)!important;font-weight:700!important}.wrap details.bd-auf{margin:14px 0}.wrap details.bd-auf .raster,.wrap details.bd-auf .verb,.wrap details.bd-auf .galerie{margin:6px 0 14px}
.eyebrow{color:var(--grn);font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:12px}
h1{font-size:clamp(30px,6vw,48px);line-height:1.12;margin:.3em 0 .25em}
.grad{background:linear-gradient(90deg,var(--grn),var(--blue));-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:var(--mut);font-size:19px;max-width:680px;margin:0 auto}
h2{font-size:26px;margin:46px 0 6px}
.lead{color:var(--mut);margin:.3em 0 1.1em}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px;margin:14px 0}
.note{background:var(--note-bg);border:1px solid var(--note-bd);border-radius:12px;padding:13px 16px;color:var(--note-tx);font-size:15.5px;margin:18px 0}
.note a{color:inherit;text-decoration:underline}
.hero{display:grid;grid-template-columns:3fr 1fr;gap:16px;align-items:end;margin-top:22px}
.hero img,.galerie img{width:100%;height:auto;display:block;border-radius:12px;border:1px solid var(--line);background:var(--card)}
.raster{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px}
.feat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.feat .ic{font-size:24px}.feat h3{margin:4px 0 4px;font-size:17.5px}.feat p{margin:0;color:var(--mut);font-size:15.5px}
.galerie{display:grid;grid-template-columns:1fr;gap:30px}
.galerie figure{margin:0}
.paar{display:grid;grid-template-columns:3fr 1fr;gap:10px;align-items:end}
.zwei{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:start}
.reihe{display:flex;gap:12px;justify-content:center;align-items:flex-start;margin-top:22px}
.galerie .reihe{margin-top:0}
.reihe>a{display:block;min-width:0}
.reihe img{width:100%;height:100%;object-fit:cover;display:block;border-radius:12px;border:1px solid var(--line);background:var(--card)}
.reihe>a.allein.hoch{max-width:300px}.reihe>a.allein.breit{max-width:820px}
.galerie figcaption{color:var(--mut);font-size:14.5px;margin-top:8px;text-align:center}
.galerie figcaption b{color:var(--txt)}
.diagramm{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:10px;margin:8px 0 14px}
.diagramm svg{width:100%;height:auto;display:block}
.diagramm .schmal{display:none}@media(max-width:640px){.diagramm .breit{display:none}.diagramm .schmal{display:block}}
.verb{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}
.verb .card{margin:0}
.verb h3{margin:0 0 6px;font-size:16.5px;display:flex;gap:8px;align-items:center}
.nr{flex:0 0 auto;width:24px;height:24px;border-radius:50%;background:var(--grn);color:#04110a;font-size:13px;font-weight:800;display:grid;place-items:center}
.verb p{margin:0 0 8px;font-size:15px}.verb p.nicht{color:var(--mut);margin:0;font-size:14.5px}
.verb p.nicht b{color:var(--amber)}
.tab{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:15px;min-width:560px}
table.stand{min-width:0}
th,td{border:1px solid var(--line);padding:9px 12px;text-align:left;vertical-align:top}
th{background:var(--card2)}
ul.liste{margin:.2em 0;padding-left:1.2em}ul.liste li{margin:.35em 0}
.bald{display:inline-block;background:var(--card2);border:1px solid var(--line);border-radius:999px;padding:2px 12px;font-size:13px;font-weight:700;color:var(--amber);margin-left:8px;vertical-align:middle}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin:8px 0}
.btn{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--line);background:var(--card2);color:var(--txt);font-weight:700;padding:10px 16px;border-radius:12px;font-size:15.5px}
.btn:hover{text-decoration:none;border-color:var(--grn)}
.foot{color:var(--mut);font-size:13.5px;text-align:center;margin-top:46px;border-top:1px solid var(--line);padding-top:18px}
.foot a{color:var(--mut);text-decoration:underline}
ol.hw{padding-left:1.3em}ol.hw li{margin:.7em 0}
ol.anl{padding-left:1.4em;margin:.2em 0}ol.anl li{margin:.8em 0}
.anl-h{font-size:19px;margin:26px 0 4px}
code{background:var(--card2);border:1px solid var(--line);border-radius:6px;padding:1px 5px;font-size:.9em;overflow-wrap:anywhere}
.hash{font-size:14px;color:var(--mut);overflow-wrap:anywhere;margin:12px 0}
.topr{display:flex;align-items:center;gap:14px}.topr .topdl{background:var(--grn);color:#04110a;border-radius:999px;padding:4px 12px;font-weight:700}.topr .topdl:hover{text-decoration:none;background:var(--grn2)}
.herobtns{justify-content:center;margin:22px 0 4px}.btn.gross{font-size:17px;padding:14px 22px}
.btn.dl{background:var(--grn);color:#04110a;border-color:var(--grn)}.btn.dl:hover{background:var(--grn2);text-decoration:none}
@media(max-width:720px){.reihe{flex-direction:column;align-items:center}.reihe>a{flex:none!important;width:100%}.reihe>a.hoch{max-width:260px}.hero,.galerie,.paar,.zwei{grid-template-columns:1fr}.hero .handy,.paar .handy{max-width:260px;margin:0 auto}h2{font-size:23px}}
"""


GROESSE = {"pc": (1440, 900), "handy": (780, 1688), "display": (1280, 720), "tacho": (960, 432), "kachel": (768, 600), "lnc": (1280, 696),
           "uebersicht": (1600, 670)}


def reihe(bilder, pfad, sofort=False):
    """Bilder einer Reihe: gleiche Hoehe, Ober- und Unterkante buendig (flex-grow = Seitenverhaeltnis), allein zentriert."""
    teile = []
    for n, a, alt in bilder:
        w, h = GROESSE[a]
        kl = ("hoch" if a == "handy" else "breit") + (" allein" if len(bilder) == 1 else "")
        stil = "flex:%.4f 1 0;aspect-ratio:%d/%d" % (w / h, w, h) if len(bilder) > 1 else "aspect-ratio:%d/%d;width:100%%" % (w, h)
        teile.append(bild(n, a, alt, pfad, klasse=kl, sofort=sofort, stil=stil))
    return '<div class="reihe">%s</div>' % "".join(teile)


def bild(name, art, alt, pfad, klasse="", sofort=False, stil=""):
    """<picture>: hell im hellen Modus (wenn es die Fassung gibt), sonst dunkel."""
    b = pfad + "bilder/" + name + "-" + art
    w, h = GROESSE[art]
    hell = os.path.exists(os.path.join(QUELLE, name + "-" + art + "-hell.webp"))
    def v(datei):                          # Inhalts-Kennung: neues Bild -> neue Adresse (Bilder sind 24 h im Cache)
        import hashlib
        return "?v=" + hashlib.sha256(open(os.path.join(QUELLE, datei), "rb").read()).hexdigest()[:8]
    dunkel = b + "-dunkel.webp" + v(name + "-" + art + "-dunkel.webp")
    quelle = ('<source media="(prefers-color-scheme: light)" srcset="%s-hell.webp%s">' % (b, v(name + "-" + art + "-hell.webp"))) if hell else ""
    return ('<a href="%s" target="_blank" rel="noopener"%s%s><picture>%s'
            '<img src="%s" alt="%s" width="%d" height="%d"%s></picture></a>'
            % (dunkel, (' class="%s"' % klasse) if klasse else "", (' style="%s"' % stil) if stil else "", quelle, dunkel, html.escape(alt), w, h,
               ' loading="eager" fetchpriority="high"' if sofort else ' loading="lazy" decoding="async"'))


def diagramm(s):
    e = html.escape
    # Knoten: (x, y, w, h, titel, zeile2, gestrichelt)
    k = {"auto": (355, 220, 200, 110, s["auto"], s["auto2"], False),
         "cockpit": (40, 40, 200, 90, s["cockpit"], s["cockpit2"], False),
         "planer": (670, 40, 210, 90, s["planer"], s["planer2"], False),
         "karte": (40, 410, 210, 90, s["karte"], s["karte2"], False),
         "tg": (690, 230, 190, 90, s["tg"], s["tg2"], False),
         "ha": (670, 410, 210, 90, s["ha"], s["ha2"], False),
         "wb": (40, 230, 190, 90, s["wb"], s["wb2"], False)}
    mitte = lambda n: (k[n][0] + k[n][2] / 2, k[n][1] + k[n][3] / 2)
    kanten = [("auto", "cockpit", "1", s["t1"], False), ("auto", "planer", "2", s["t2"], False),
              ("auto", "karte", "3", s["t3"], False), ("auto", "tg", "4", s["t4"], False),
              ("auto", "wb", "5", s["t5"], False), ("auto", "ha", "6", s["t6"], False), ("cockpit", "planer", "7", s["t7"], True)]
    o = ['<svg viewBox="0 0 910 520" role="img" aria-label="%s" xmlns="http://www.w3.org/2000/svg">' % e(s["aria"]),
         '<style>.kn{fill:var(--node);stroke:var(--line);stroke-width:1.5}.kn.haupt{stroke:var(--grn);stroke-width:2.5}'
         '.kn.bald{stroke-dasharray:6 5}.t1{fill:var(--txt);font:700 17px system-ui,sans-serif}.t2{fill:var(--mut);font:13px system-ui,sans-serif}'
         '.li{stroke:var(--grn);stroke-width:2.2;fill:none}.li.bald{stroke:var(--mut);stroke-dasharray:6 5}'
         '.lb{fill:var(--mut);font:600 12.5px system-ui,sans-serif}.lbbg{fill:var(--bg)}.nk{fill:var(--grn)}.nt{fill:#04110a;font:800 12px system-ui,sans-serif}</style>']
    for a, b, nr, txt, bald in kanten:
        (x1, y1), (x2, y2) = mitte(a), mitte(b)
        o.append('<line class="li%s" x1="%d" y1="%d" x2="%d" y2="%d"/>' % (" bald" if bald else "", x1, y1, x2, y2))
    for n, (x, y, w, h, t1, t2, bald) in k.items():
        o.append('<rect class="kn%s%s" x="%d" y="%d" width="%d" height="%d" rx="16"/>'
                 % (" haupt" if n == "auto" else "", " bald" if bald else "", x, y, w, h))
        o.append('<text class="t1" x="%d" y="%d" text-anchor="middle">%s</text>' % (x + w / 2, y + h / 2 - 3, e(t1)))
        o.append('<text class="t2" x="%d" y="%d" text-anchor="middle">%s</text>' % (x + w / 2, y + h / 2 + 18, e(t2)))
    for a, b, nr, txt, bald in kanten:
        (x1, y1), (x2, y2) = mitte(a), mitte(b)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        breite = 9 + len(txt) * 6.6
        o.append('<rect class="lbbg" x="%d" y="%d" width="%d" height="22" rx="11"/>' % (mx - breite / 2 - 12, my - 11, breite + 24))
        o.append('<circle class="nk" cx="%d" cy="%d" r="10"/><text class="nt" x="%d" y="%d" text-anchor="middle">%s</text>'
                 % (mx - breite / 2 - 2, my, mx - breite / 2 - 2, my + 4, nr))
        o.append('<text class="lb" x="%d" y="%d" text-anchor="middle">%s</text>' % (mx + 8, my + 4, e(txt)))
    o.append("</svg>")
    return "\n".join(o)


def diagramm_schmal(s):
    """Hochkant fuer Handys: Panoptes oben, darunter die Verbindungen 1-5 als Zweige eines Stamms."""
    e = html.escape
    knoten = [("1", s["cockpit"], s["cockpit2"], s["t1"], False), ("2", s["planer"], s["planer2"], s["t2"], False),
              ("3", s["karte"], s["karte2"], s["t3"], False), ("4", s["tg"], s["tg2"], s["t4"], False),
              ("5", s["wb"], s["wb2"], s["t5"], False), ("6", s["ha"], s["ha2"], s["t6"], False)]
    h = 130 + len(knoten) * 96
    o = ['<svg viewBox="0 0 400 %d" role="img" aria-label="%s" xmlns="http://www.w3.org/2000/svg">' % (h, e(s["aria"])),
         '<style>.kn{fill:var(--node);stroke:var(--line);stroke-width:1.5}.kn.haupt{stroke:var(--grn);stroke-width:2.5}'
         '.kn.bald{stroke-dasharray:6 5}.t1{fill:var(--txt);font:700 18px system-ui,sans-serif}.t2{fill:var(--mut);font:14px system-ui,sans-serif}'
         '.t3{fill:var(--grn);font:600 14px system-ui,sans-serif}.li{stroke:var(--grn);stroke-width:2.4;fill:none}'
         '.li.bald{stroke:var(--mut);stroke-dasharray:6 5}.nk{fill:var(--grn)}.nt{fill:#04110a;font:800 13px system-ui,sans-serif}</style>']
    letzte = 130 + (len(knoten) - 1) * 96 + 38
    o.append('<line class="li" x1="34" y1="60" x2="34" y2="%d"/><line class="li" x1="34" y1="60" x2="80" y2="60"/>' % (letzte - 96))
    o.append('<line class="li" x1="34" y1="%d" x2="34" y2="%d"/>' % (letzte - 96, letzte))
    o.append('<rect class="kn haupt" x="80" y="16" width="290" height="88" rx="16"/>')
    o.append('<text class="t1" x="225" y="55" text-anchor="middle">%s</text><text class="t2" x="225" y="80" text-anchor="middle">%s</text>'
             % (e(s["auto"]), e(s["auto2"])))
    for i, (nr, t1, t2, lab, bald) in enumerate(knoten):
        y = 130 + i * 96
        cy = y + 38
        o.append('<line class="li%s" x1="34" y1="%d" x2="80" y2="%d"/>' % (" bald" if bald else "", cy, cy))
        o.append('<rect class="kn%s" x="80" y="%d" width="290" height="76" rx="14"/>' % (" bald" if bald else "", y))
        o.append('<text class="t1" x="98" y="%d">%s</text><text class="t2" x="98" y="%d">%s</text><text class="t3" x="352" y="%d" text-anchor="end">%s</text>'
                 % (y + 30, e(t1), y + 55, e(t2), y + 30, e(lab if len(lab) < 18 else lab.split(",")[0])))
        o.append('<circle class="nk" cx="34" cy="%d" r="12"/><text class="nt" x="34" y="%d" text-anchor="middle">%s</text>' % (cy, cy + 4.5, nr))
    o.append("</svg>")
    return "\n".join(o)


# ---- Gemeinsames Aussehen (byd-design.css), gleiches Menü und gleicher Fuß wie alle Seiten von byd.serveone.at ----
# Vorlage: F:\byd-community\werkzeuge\bau_seiten.py (Homepage-Sitzung, 27.10.2026). Menü/Fuß hier gleich halten.
CSS_V = "11"     # gleich wie die BYD-Startseite (Panoptes-Farbschema, B-6 08.12.2026)
JS_V = "3"
UMAMI = ('<script defer src="https://analytics.serveone.at/script.js" data-website-id="a7e62dac-cb0b-4ff5-a0cd-4a9b0778cf3b" '
         'data-domains="byd.serveone.at" data-do-not-track="true" data-exclude-search="true"></script>')
FAVICON = ("<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='8' fill='%23071A2B'/%3E%3Cpath d='M18 4 8 18h6l-2 10 12-16h-7z' fill='%235FD6E6'/%3E%3C/svg%3E\">")
WA = "https://chat.whatsapp.com/BzFXEFK2hj05vxX4nVTFPv?mode=gi_t"
MENUE = {
    "de": {"start": "/", "eintraege": [("/#karte", "Karte"), ("/ev/", "Routenplaner"), ("/panoptes/", "Panoptes"), ("/launcher/", "Launcher"),
                                       ("/ev-cockpit/", "EV-Cockpit"), ("/app/", "Handy-App"), ("/guide", "Anleitungen")],
           "menue": "Menü", "o": "en", "o_kurz": "EN", "o_lang": "English",
           "fuss": [("/neu", "Was ist neu"), ("/impressum", "Impressum"), ("/datenschutz", "Datenschutz"), ("/nutzungsbedingungen", "Nutzungsbedingungen"),
                    ("/guide", "Anleitungen"), ("/community/", "Panoptes-Community"), (WA, "WhatsApp-Gruppe")],
           "klein": "Privates Freizeitprojekt, kostenlos und ohne Gewähr. Nicht verbunden mit BYD Auto Co., Ltd. "
                    "„BYD“ und Modellnamen sind Marken ihrer jeweiligen Inhaber."},
    "en": {"start": "/en/", "eintraege": [("/en/#karte", "Map"), ("/ev/", "Route planner"), ("/panoptes/en/", "Panoptes"), ("/launcher/en/", "Launcher"),
                                          ("/ev-cockpit/en/", "EV Cockpit"), ("/app/en/", "Phone app"), ("/en/guide", "Guides")],
           "menue": "Menu", "o": "de", "o_kurz": "DE", "o_lang": "Deutsch",
           "fuss": [("/en/neu", "What’s new"), ("/en/impressum", "Imprint"), ("/en/datenschutz", "Privacy"), ("/en/nutzungsbedingungen", "Terms of use"),
                    ("/en/guide", "Guides"), ("/community/", "Panoptes community"), (WA, "WhatsApp group")],
           "klein": "Private hobby project, free and without warranty. Not affiliated with BYD Auto Co., Ltd. "
                    "“BYD” and model names are trademarks of their respective owners."},
}

# Menü (B-6, 08.12.2026): dieselbe Liste wie die BYD-Seite, aus /assets/menue.json (byd-community, werkzeuge/bau_seiten.py).
# Lokal über BYD_MENUE, sonst live gelesen; ohne Netz bleibt MENUE oben als Rückfall.
MENUE_LOKAL = os.environ.get("BYD_MENUE", r"F:\byd-community\public\assets\menue.json")


def menue_laden():
    import json
    try:
        if os.path.exists(MENUE_LOKAL):
            d = json.load(open(MENUE_LOKAL, encoding="utf-8"))
        else:
            import urllib.request
            with urllib.request.urlopen("https://byd.serveone.at/assets/menue.json", timeout=10) as r:
                d = json.loads(r.read().decode("utf-8"))
        for lang in ("de", "en"):
            e = [(x["href"], x["name"]) for x in d["sprachen"][lang]]
            if e:
                MENUE[lang]["eintraege"] = e
        return "menue.json"
    except Exception as x:          # Rückfall: eingebaute Liste
        print("Hinweis: menue.json nicht gelesen (%s), eingebaute Liste" % x)
        return "eingebaut"


MENUE_QUELLE = menue_laden()

# Versionen: EINZIGE Stelle ist byd-community/public/versionen.json (live: https://byd.serveone.at/versionen.json).
# Die Seite liest sie beim Laden neu (byd-seite.js); hier wird sie nur als Rückfall eingebacken.
VERSIONEN_LOKAL = os.environ.get("BYD_VERSIONEN", r"F:\byd-community\public\versionen.json")


def versionen_laden():
    import json
    if os.path.exists(VERSIONEN_LOKAL):
        return json.load(open(VERSIONEN_LOKAL, encoding="utf-8"))["panoptes"]
    import urllib.request
    with urllib.request.urlopen("https://byd.serveone.at/versionen.json", timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))["panoptes"]


PV = versionen_laden()
VERSION = PV["version"]
DL_APK = PV["apk_url"]
DL_RELEASE = PV["release_url"]
DL_QUELLE = "https://github.com/samuelvoltarius/panoptes"
DL_SHA = PV["sha256"]
DL_CERT = PV["zertifikat"]


def sp(feld, wert):
    """Wert mit Markierung, damit byd-seite.js ihn aus versionen.json auffrischen kann."""
    return '<span data-ver="panoptes.%s">%s</span>' % (feld, html.escape(str(wert)))


def kopf(t, titel, desc, alt_de, alt_en, kanon, aktiv_pfad, andere_url, zaehler=True):
    m = MENUE[t["lang"]]
    links = []
    for href, name in m["eintraege"]:
        links.append('    <a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if href == aktiv_pfad else "", name))
    links.append('    <a class="bd-nav-dl" href="%s#%s" data-umami-event="download-weiter" data-umami-event-quelle="kopf">%s</a>'
                 % (aktiv_pfad, t["dl_anker"], t["kopf_dl"]))
    links.append('    <a class="bd-sprache" href="%s" hreflang="%s" lang="%s" data-sprache="%s">%s</a>'
                 % (andere_url, m["o"], m["o"], m["o"], m["o_kurz"]))
    return """<!doctype html>
<html lang="%s" class="bd-auto">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark light">%s
<title>%s</title>
<meta name="description" content="%s">
%s
<link rel="canonical" href="%s">
<link rel="alternate" hreflang="de" href="%s">
<link rel="alternate" hreflang="en" href="%s">
<link rel="alternate" hreflang="x-default" href="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<link rel="stylesheet" href="/assets/byd-design.css?v=%s">
<style>%s</style>
%s
</head>
<body class="bd">
<header class="bd-kopf">
  <a class="bd-marke" href="%s">⚡ BYD&nbsp;EU&nbsp;<span>Community</span></a>
  <button class="bd-burger" type="button" aria-label="%s" aria-expanded="false" aria-controls="haupt-nav">☰</button>
  <nav class="bd-menue" id="haupt-nav">
%s
  </nav>
</header>
<div class="wrap">
""" % (t["lang"], VORSCHAU, html.escape(titel), html.escape(desc), FAVICON, kanon, alt_de, alt_en, alt_de,
       html.escape(titel), html.escape(desc), CSS_V, CSS, UMAMI if zaehler else "", m["start"], m["menue"], "\n".join(links))


# Herkunft der 3D-Autos (eigene Modelle seit 0.1.43.60); die Datei liegt neben den Modellen auf dem Server
LIZENZ_LINK = {"de": ' (<a href="/tiles/models/MODELLE_LIZENZEN.md">Lizenzen</a>)',
               "en": ' (<a href="/tiles/models/MODELLE_LIZENZEN.md">licences, in German</a>)'}


def fuss(t, andere_url):
    m = MENUE[t["lang"]]
    links = '<a href="%shinweise.html">%s</a>' % ("/panoptes/" if t["lang"] == "de" else "/panoptes/en/", t["f_hinweise"])
    links += "".join('<a href="%s"%s>%s</a>' % (h, ' target="_blank" rel="noopener"' if h.startswith("http") else "", n)
                     for h, n in m["fuss"])
    links += '<a href="%s" hreflang="%s" lang="%s" data-sprache="%s">%s</a>' % (andere_url, m["o"], m["o"], m["o"], m["o_lang"])
    return """</div>
<script>document.addEventListener('click',function(e){var a=e.target.closest('a');var i=a&&a.querySelector('picture img');
  if(i&&i.currentSrc){e.preventDefault();window.open(i.currentSrc,'_blank','noopener');}});</script>
<footer class="bd-fuss">
  <nav>%s</nav>
  <p class="bd-klein">%s<br>%s</p>
</footer>
<script src="/assets/byd-seite.js?v=%s" defer></script>
</body>
</html>
""" % (links, html.escape(t["footer"]), html.escape(t["lizenz"]) + LIZENZ_LINK[t["lang"]] + ".", JS_V)


BASIS = "https://byd.serveone.at/panoptes/"
WHATSAPP = "https://chat.whatsapp.com/IQRtn9JViH4FhypAQsS3yK"
# Community-Abschnitt mit QR (04.11.2026), QR lokal erzeugt (Python qrcode), kein fremder QR-Dienst
WA_BLOCK = {'de': '  <style>.wa-box{display:flex;gap:28px;align-items:center;flex-wrap:wrap;margin:14px 0}.wa-box .wa-qr-fig{display:none;margin:0;text-align:center}.wa-box .wa-qr{display:block;width:180px;height:180px;border-radius:12px;padding:0;background:#fff}.wa-box figcaption{font-size:.9rem;opacity:.8;margin-top:6px;max-width:200px}@media(min-width:720px){.wa-box .wa-qr-fig{display:block}}</style>\n  <h2 id="whatsapp">Community</h2>\n  <p>Was es gibt: Ankündigungen, Treffpunkt, Hilfe bei der Installation, Beta-Test und Tacho, Fehler und Wünsche, Wächter und Dashcam, Laden und Wallbox.</p>\n  <div class="wa-box"><div class="bd-knoepfe"><a class="bd-knopf gross leer" href="https://chat.whatsapp.com/IQRtn9JViH4FhypAQsS3yK" target="_blank" rel="noopener">💬 WhatsApp-Gruppe beitreten</a></div><figure class="wa-qr-fig"><svg class="wa-qr" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 41 41" width="200" height="200" role="img" aria-label="QR-Code: WhatsApp-Gruppe beitreten" shape-rendering="crispEdges"><rect width="41" height="41" fill="#fff"/><path fill="#000" d="M4 4h1v1h-1zM5 4h1v1h-1zM6 4h1v1h-1zM7 4h1v1h-1zM8 4h1v1h-1zM9 4h1v1h-1zM10 4h1v1h-1zM14 4h1v1h-1zM15 4h1v1h-1zM16 4h1v1h-1zM22 4h1v1h-1zM24 4h1v1h-1zM25 4h1v1h-1zM30 4h1v1h-1zM31 4h1v1h-1zM32 4h1v1h-1zM33 4h1v1h-1zM34 4h1v1h-1zM35 4h1v1h-1zM36 4h1v1h-1zM4 5h1v1h-1zM10 5h1v1h-1zM12 5h1v1h-1zM13 5h1v1h-1zM14 5h1v1h-1zM17 5h1v1h-1zM18 5h1v1h-1zM21 5h1v1h-1zM25 5h1v1h-1zM28 5h1v1h-1zM30 5h1v1h-1zM36 5h1v1h-1zM4 6h1v1h-1zM6 6h1v1h-1zM7 6h1v1h-1zM8 6h1v1h-1zM10 6h1v1h-1zM12 6h1v1h-1zM13 6h1v1h-1zM14 6h1v1h-1zM16 6h1v1h-1zM17 6h1v1h-1zM21 6h1v1h-1zM22 6h1v1h-1zM25 6h1v1h-1zM26 6h1v1h-1zM27 6h1v1h-1zM30 6h1v1h-1zM32 6h1v1h-1zM33 6h1v1h-1zM34 6h1v1h-1zM36 6h1v1h-1zM4 7h1v1h-1zM6 7h1v1h-1zM7 7h1v1h-1zM8 7h1v1h-1zM10 7h1v1h-1zM12 7h1v1h-1zM13 7h1v1h-1zM25 7h1v1h-1zM26 7h1v1h-1zM27 7h1v1h-1zM30 7h1v1h-1zM32 7h1v1h-1zM33 7h1v1h-1zM34 7h1v1h-1zM36 7h1v1h-1zM4 8h1v1h-1zM6 8h1v1h-1zM7 8h1v1h-1zM8 8h1v1h-1zM10 8h1v1h-1zM19 8h1v1h-1zM21 8h1v1h-1zM22 8h1v1h-1zM25 8h1v1h-1zM26 8h1v1h-1zM30 8h1v1h-1zM32 8h1v1h-1zM33 8h1v1h-1zM34 8h1v1h-1zM36 8h1v1h-1zM4 9h1v1h-1zM10 9h1v1h-1zM16 9h1v1h-1zM18 9h1v1h-1zM20 9h1v1h-1zM21 9h1v1h-1zM24 9h1v1h-1zM25 9h1v1h-1zM26 9h1v1h-1zM30 9h1v1h-1zM36 9h1v1h-1zM4 10h1v1h-1zM5 10h1v1h-1zM6 10h1v1h-1zM7 10h1v1h-1zM8 10h1v1h-1zM9 10h1v1h-1zM10 10h1v1h-1zM12 10h1v1h-1zM14 10h1v1h-1zM16 10h1v1h-1zM18 10h1v1h-1zM20 10h1v1h-1zM22 10h1v1h-1zM24 10h1v1h-1zM26 10h1v1h-1zM28 10h1v1h-1zM30 10h1v1h-1zM31 10h1v1h-1zM32 10h1v1h-1zM33 10h1v1h-1zM34 10h1v1h-1zM35 10h1v1h-1zM36 10h1v1h-1zM12 11h1v1h-1zM13 11h1v1h-1zM14 11h1v1h-1zM16 11h1v1h-1zM22 11h1v1h-1zM26 11h1v1h-1zM27 11h1v1h-1zM28 11h1v1h-1zM4 12h1v1h-1zM10 12h1v1h-1zM12 12h1v1h-1zM17 12h1v1h-1zM18 12h1v1h-1zM19 12h1v1h-1zM20 12h1v1h-1zM21 12h1v1h-1zM24 12h1v1h-1zM26 12h1v1h-1zM28 12h1v1h-1zM29 12h1v1h-1zM30 12h1v1h-1zM33 12h1v1h-1zM34 12h1v1h-1zM35 12h1v1h-1zM5 13h1v1h-1zM6 13h1v1h-1zM7 13h1v1h-1zM8 13h1v1h-1zM9 13h1v1h-1zM11 13h1v1h-1zM16 13h1v1h-1zM18 13h1v1h-1zM22 13h1v1h-1zM23 13h1v1h-1zM26 13h1v1h-1zM27 13h1v1h-1zM28 13h1v1h-1zM32 13h1v1h-1zM33 13h1v1h-1zM34 13h1v1h-1zM35 13h1v1h-1zM36 13h1v1h-1zM4 14h1v1h-1zM10 14h1v1h-1zM11 14h1v1h-1zM12 14h1v1h-1zM13 14h1v1h-1zM15 14h1v1h-1zM16 14h1v1h-1zM19 14h1v1h-1zM20 14h1v1h-1zM22 14h1v1h-1zM28 14h1v1h-1zM30 14h1v1h-1zM32 14h1v1h-1zM34 14h1v1h-1zM35 14h1v1h-1zM5 15h1v1h-1zM7 15h1v1h-1zM8 15h1v1h-1zM9 15h1v1h-1zM14 15h1v1h-1zM15 15h1v1h-1zM18 15h1v1h-1zM26 15h1v1h-1zM31 15h1v1h-1zM32 15h1v1h-1zM33 15h1v1h-1zM34 15h1v1h-1zM36 15h1v1h-1zM4 16h1v1h-1zM9 16h1v1h-1zM10 16h1v1h-1zM17 16h1v1h-1zM18 16h1v1h-1zM19 16h1v1h-1zM20 16h1v1h-1zM21 16h1v1h-1zM22 16h1v1h-1zM23 16h1v1h-1zM24 16h1v1h-1zM27 16h1v1h-1zM30 16h1v1h-1zM31 16h1v1h-1zM35 16h1v1h-1zM4 17h1v1h-1zM6 17h1v1h-1zM7 17h1v1h-1zM8 17h1v1h-1zM11 17h1v1h-1zM12 17h1v1h-1zM14 17h1v1h-1zM15 17h1v1h-1zM17 17h1v1h-1zM18 17h1v1h-1zM20 17h1v1h-1zM24 17h1v1h-1zM25 17h1v1h-1zM26 17h1v1h-1zM27 17h1v1h-1zM29 17h1v1h-1zM30 17h1v1h-1zM31 17h1v1h-1zM33 17h1v1h-1zM34 17h1v1h-1zM35 17h1v1h-1zM36 17h1v1h-1zM7 18h1v1h-1zM8 18h1v1h-1zM9 18h1v1h-1zM10 18h1v1h-1zM11 18h1v1h-1zM13 18h1v1h-1zM14 18h1v1h-1zM17 18h1v1h-1zM18 18h1v1h-1zM21 18h1v1h-1zM22 18h1v1h-1zM23 18h1v1h-1zM25 18h1v1h-1zM29 18h1v1h-1zM30 18h1v1h-1zM31 18h1v1h-1zM32 18h1v1h-1zM35 18h1v1h-1zM4 19h1v1h-1zM5 19h1v1h-1zM7 19h1v1h-1zM8 19h1v1h-1zM11 19h1v1h-1zM12 19h1v1h-1zM13 19h1v1h-1zM14 19h1v1h-1zM15 19h1v1h-1zM16 19h1v1h-1zM17 19h1v1h-1zM18 19h1v1h-1zM19 19h1v1h-1zM23 19h1v1h-1zM26 19h1v1h-1zM28 19h1v1h-1zM29 19h1v1h-1zM31 19h1v1h-1zM32 19h1v1h-1zM33 19h1v1h-1zM34 19h1v1h-1zM36 19h1v1h-1zM5 20h1v1h-1zM6 20h1v1h-1zM7 20h1v1h-1zM8 20h1v1h-1zM10 20h1v1h-1zM12 20h1v1h-1zM14 20h1v1h-1zM20 20h1v1h-1zM21 20h1v1h-1zM23 20h1v1h-1zM24 20h1v1h-1zM26 20h1v1h-1zM29 20h1v1h-1zM31 20h1v1h-1zM32 20h1v1h-1zM36 20h1v1h-1zM4 21h1v1h-1zM6 21h1v1h-1zM9 21h1v1h-1zM11 21h1v1h-1zM15 21h1v1h-1zM17 21h1v1h-1zM20 21h1v1h-1zM21 21h1v1h-1zM22 21h1v1h-1zM23 21h1v1h-1zM24 21h1v1h-1zM25 21h1v1h-1zM27 21h1v1h-1zM30 21h1v1h-1zM33 21h1v1h-1zM34 21h1v1h-1zM4 22h1v1h-1zM5 22h1v1h-1zM6 22h1v1h-1zM10 22h1v1h-1zM12 22h1v1h-1zM13 22h1v1h-1zM14 22h1v1h-1zM19 22h1v1h-1zM23 22h1v1h-1zM25 22h1v1h-1zM26 22h1v1h-1zM27 22h1v1h-1zM29 22h1v1h-1zM31 22h1v1h-1zM33 22h1v1h-1zM34 22h1v1h-1zM36 22h1v1h-1zM4 23h1v1h-1zM5 23h1v1h-1zM7 23h1v1h-1zM8 23h1v1h-1zM11 23h1v1h-1zM12 23h1v1h-1zM14 23h1v1h-1zM15 23h1v1h-1zM16 23h1v1h-1zM18 23h1v1h-1zM21 23h1v1h-1zM22 23h1v1h-1zM26 23h1v1h-1zM28 23h1v1h-1zM29 23h1v1h-1zM32 23h1v1h-1zM33 23h1v1h-1zM34 23h1v1h-1zM35 23h1v1h-1zM5 24h1v1h-1zM7 24h1v1h-1zM8 24h1v1h-1zM9 24h1v1h-1zM10 24h1v1h-1zM12 24h1v1h-1zM13 24h1v1h-1zM15 24h1v1h-1zM20 24h1v1h-1zM24 24h1v1h-1zM25 24h1v1h-1zM26 24h1v1h-1zM29 24h1v1h-1zM31 24h1v1h-1zM33 24h1v1h-1zM36 24h1v1h-1zM4 25h1v1h-1zM12 25h1v1h-1zM14 25h1v1h-1zM16 25h1v1h-1zM20 25h1v1h-1zM21 25h1v1h-1zM22 25h1v1h-1zM24 25h1v1h-1zM26 25h1v1h-1zM29 25h1v1h-1zM31 25h1v1h-1zM32 25h1v1h-1zM4 26h1v1h-1zM6 26h1v1h-1zM10 26h1v1h-1zM14 26h1v1h-1zM15 26h1v1h-1zM18 26h1v1h-1zM19 26h1v1h-1zM20 26h1v1h-1zM21 26h1v1h-1zM24 26h1v1h-1zM25 26h1v1h-1zM31 26h1v1h-1zM33 26h1v1h-1zM34 26h1v1h-1zM35 26h1v1h-1zM4 27h1v1h-1zM9 27h1v1h-1zM11 27h1v1h-1zM12 27h1v1h-1zM14 27h1v1h-1zM18 27h1v1h-1zM26 27h1v1h-1zM28 27h1v1h-1zM29 27h1v1h-1zM30 27h1v1h-1zM31 27h1v1h-1zM33 27h1v1h-1zM34 27h1v1h-1zM4 28h1v1h-1zM5 28h1v1h-1zM6 28h1v1h-1zM7 28h1v1h-1zM10 28h1v1h-1zM12 28h1v1h-1zM15 28h1v1h-1zM19 28h1v1h-1zM20 28h1v1h-1zM23 28h1v1h-1zM24 28h1v1h-1zM27 28h1v1h-1zM28 28h1v1h-1zM29 28h1v1h-1zM30 28h1v1h-1zM31 28h1v1h-1zM32 28h1v1h-1zM33 28h1v1h-1zM34 28h1v1h-1zM35 28h1v1h-1zM36 28h1v1h-1zM12 29h1v1h-1zM13 29h1v1h-1zM16 29h1v1h-1zM18 29h1v1h-1zM20 29h1v1h-1zM22 29h1v1h-1zM23 29h1v1h-1zM24 29h1v1h-1zM25 29h1v1h-1zM26 29h1v1h-1zM28 29h1v1h-1zM32 29h1v1h-1zM34 29h1v1h-1zM35 29h1v1h-1zM36 29h1v1h-1zM4 30h1v1h-1zM5 30h1v1h-1zM6 30h1v1h-1zM7 30h1v1h-1zM8 30h1v1h-1zM9 30h1v1h-1zM10 30h1v1h-1zM15 30h1v1h-1zM17 30h1v1h-1zM18 30h1v1h-1zM19 30h1v1h-1zM20 30h1v1h-1zM22 30h1v1h-1zM24 30h1v1h-1zM27 30h1v1h-1zM28 30h1v1h-1zM30 30h1v1h-1zM32 30h1v1h-1zM34 30h1v1h-1zM4 31h1v1h-1zM10 31h1v1h-1zM13 31h1v1h-1zM17 31h1v1h-1zM18 31h1v1h-1zM19 31h1v1h-1zM23 31h1v1h-1zM24 31h1v1h-1zM27 31h1v1h-1zM28 31h1v1h-1zM32 31h1v1h-1zM33 31h1v1h-1zM34 31h1v1h-1zM4 32h1v1h-1zM6 32h1v1h-1zM7 32h1v1h-1zM8 32h1v1h-1zM10 32h1v1h-1zM13 32h1v1h-1zM15 32h1v1h-1zM17 32h1v1h-1zM18 32h1v1h-1zM22 32h1v1h-1zM25 32h1v1h-1zM28 32h1v1h-1zM29 32h1v1h-1zM30 32h1v1h-1zM31 32h1v1h-1zM32 32h1v1h-1zM33 32h1v1h-1zM35 32h1v1h-1zM36 32h1v1h-1zM4 33h1v1h-1zM6 33h1v1h-1zM7 33h1v1h-1zM8 33h1v1h-1zM10 33h1v1h-1zM15 33h1v1h-1zM17 33h1v1h-1zM20 33h1v1h-1zM21 33h1v1h-1zM24 33h1v1h-1zM28 33h1v1h-1zM29 33h1v1h-1zM31 33h1v1h-1zM32 33h1v1h-1zM35 33h1v1h-1zM36 33h1v1h-1zM4 34h1v1h-1zM6 34h1v1h-1zM7 34h1v1h-1zM8 34h1v1h-1zM10 34h1v1h-1zM13 34h1v1h-1zM14 34h1v1h-1zM16 34h1v1h-1zM17 34h1v1h-1zM18 34h1v1h-1zM20 34h1v1h-1zM21 34h1v1h-1zM24 34h1v1h-1zM25 34h1v1h-1zM27 34h1v1h-1zM29 34h1v1h-1zM31 34h1v1h-1zM32 34h1v1h-1zM33 34h1v1h-1zM34 34h1v1h-1zM35 34h1v1h-1zM36 34h1v1h-1zM4 35h1v1h-1zM10 35h1v1h-1zM13 35h1v1h-1zM14 35h1v1h-1zM16 35h1v1h-1zM17 35h1v1h-1zM18 35h1v1h-1zM19 35h1v1h-1zM20 35h1v1h-1zM23 35h1v1h-1zM24 35h1v1h-1zM28 35h1v1h-1zM31 35h1v1h-1zM32 35h1v1h-1zM34 35h1v1h-1zM4 36h1v1h-1zM5 36h1v1h-1zM6 36h1v1h-1zM7 36h1v1h-1zM8 36h1v1h-1zM9 36h1v1h-1zM10 36h1v1h-1zM12 36h1v1h-1zM16 36h1v1h-1zM17 36h1v1h-1zM18 36h1v1h-1zM21 36h1v1h-1zM22 36h1v1h-1zM23 36h1v1h-1zM24 36h1v1h-1zM26 36h1v1h-1zM27 36h1v1h-1zM28 36h1v1h-1zM31 36h1v1h-1zM33 36h1v1h-1zM35 36h1v1h-1z"/></svg><figcaption>Am PC: mit dem Handy scannen.</figcaption></figure></div>\n  <div class="bd-hinweis"><p>WhatsApp ist ein fremder Dienst (Meta). Deine Telefonnummer ist für die Gruppe sichtbar.</p><p>Privates Projekt, nicht von BYD. Mehr dazu im <a href="/datenschutz#whatsapp">Datenschutz</a>.</p></div>', 'en': '  <style>.wa-box{display:flex;gap:28px;align-items:center;flex-wrap:wrap;margin:14px 0}.wa-box .wa-qr-fig{display:none;margin:0;text-align:center}.wa-box .wa-qr{display:block;width:180px;height:180px;border-radius:12px;padding:0;background:#fff}.wa-box figcaption{font-size:.9rem;opacity:.8;margin-top:6px;max-width:200px}@media(min-width:720px){.wa-box .wa-qr-fig{display:block}}</style>\n  <h2 id="whatsapp">Community</h2>\n  <p>What you get: announcements, a meeting place, help with installing, beta test and cluster, bugs and wishes, guard and dashcam, charging and wallbox.</p>\n  <div class="wa-box"><div class="bd-knoepfe"><a class="bd-knopf gross leer" href="https://chat.whatsapp.com/IQRtn9JViH4FhypAQsS3yK" target="_blank" rel="noopener">💬 Join the WhatsApp group</a></div><figure class="wa-qr-fig"><svg class="wa-qr" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 41 41" width="200" height="200" role="img" aria-label="QR code: join the WhatsApp group" shape-rendering="crispEdges"><rect width="41" height="41" fill="#fff"/><path fill="#000" d="M4 4h1v1h-1zM5 4h1v1h-1zM6 4h1v1h-1zM7 4h1v1h-1zM8 4h1v1h-1zM9 4h1v1h-1zM10 4h1v1h-1zM14 4h1v1h-1zM15 4h1v1h-1zM16 4h1v1h-1zM22 4h1v1h-1zM24 4h1v1h-1zM25 4h1v1h-1zM30 4h1v1h-1zM31 4h1v1h-1zM32 4h1v1h-1zM33 4h1v1h-1zM34 4h1v1h-1zM35 4h1v1h-1zM36 4h1v1h-1zM4 5h1v1h-1zM10 5h1v1h-1zM12 5h1v1h-1zM13 5h1v1h-1zM14 5h1v1h-1zM17 5h1v1h-1zM18 5h1v1h-1zM21 5h1v1h-1zM25 5h1v1h-1zM28 5h1v1h-1zM30 5h1v1h-1zM36 5h1v1h-1zM4 6h1v1h-1zM6 6h1v1h-1zM7 6h1v1h-1zM8 6h1v1h-1zM10 6h1v1h-1zM12 6h1v1h-1zM13 6h1v1h-1zM14 6h1v1h-1zM16 6h1v1h-1zM17 6h1v1h-1zM21 6h1v1h-1zM22 6h1v1h-1zM25 6h1v1h-1zM26 6h1v1h-1zM27 6h1v1h-1zM30 6h1v1h-1zM32 6h1v1h-1zM33 6h1v1h-1zM34 6h1v1h-1zM36 6h1v1h-1zM4 7h1v1h-1zM6 7h1v1h-1zM7 7h1v1h-1zM8 7h1v1h-1zM10 7h1v1h-1zM12 7h1v1h-1zM13 7h1v1h-1zM25 7h1v1h-1zM26 7h1v1h-1zM27 7h1v1h-1zM30 7h1v1h-1zM32 7h1v1h-1zM33 7h1v1h-1zM34 7h1v1h-1zM36 7h1v1h-1zM4 8h1v1h-1zM6 8h1v1h-1zM7 8h1v1h-1zM8 8h1v1h-1zM10 8h1v1h-1zM19 8h1v1h-1zM21 8h1v1h-1zM22 8h1v1h-1zM25 8h1v1h-1zM26 8h1v1h-1zM30 8h1v1h-1zM32 8h1v1h-1zM33 8h1v1h-1zM34 8h1v1h-1zM36 8h1v1h-1zM4 9h1v1h-1zM10 9h1v1h-1zM16 9h1v1h-1zM18 9h1v1h-1zM20 9h1v1h-1zM21 9h1v1h-1zM24 9h1v1h-1zM25 9h1v1h-1zM26 9h1v1h-1zM30 9h1v1h-1zM36 9h1v1h-1zM4 10h1v1h-1zM5 10h1v1h-1zM6 10h1v1h-1zM7 10h1v1h-1zM8 10h1v1h-1zM9 10h1v1h-1zM10 10h1v1h-1zM12 10h1v1h-1zM14 10h1v1h-1zM16 10h1v1h-1zM18 10h1v1h-1zM20 10h1v1h-1zM22 10h1v1h-1zM24 10h1v1h-1zM26 10h1v1h-1zM28 10h1v1h-1zM30 10h1v1h-1zM31 10h1v1h-1zM32 10h1v1h-1zM33 10h1v1h-1zM34 10h1v1h-1zM35 10h1v1h-1zM36 10h1v1h-1zM12 11h1v1h-1zM13 11h1v1h-1zM14 11h1v1h-1zM16 11h1v1h-1zM22 11h1v1h-1zM26 11h1v1h-1zM27 11h1v1h-1zM28 11h1v1h-1zM4 12h1v1h-1zM10 12h1v1h-1zM12 12h1v1h-1zM17 12h1v1h-1zM18 12h1v1h-1zM19 12h1v1h-1zM20 12h1v1h-1zM21 12h1v1h-1zM24 12h1v1h-1zM26 12h1v1h-1zM28 12h1v1h-1zM29 12h1v1h-1zM30 12h1v1h-1zM33 12h1v1h-1zM34 12h1v1h-1zM35 12h1v1h-1zM5 13h1v1h-1zM6 13h1v1h-1zM7 13h1v1h-1zM8 13h1v1h-1zM9 13h1v1h-1zM11 13h1v1h-1zM16 13h1v1h-1zM18 13h1v1h-1zM22 13h1v1h-1zM23 13h1v1h-1zM26 13h1v1h-1zM27 13h1v1h-1zM28 13h1v1h-1zM32 13h1v1h-1zM33 13h1v1h-1zM34 13h1v1h-1zM35 13h1v1h-1zM36 13h1v1h-1zM4 14h1v1h-1zM10 14h1v1h-1zM11 14h1v1h-1zM12 14h1v1h-1zM13 14h1v1h-1zM15 14h1v1h-1zM16 14h1v1h-1zM19 14h1v1h-1zM20 14h1v1h-1zM22 14h1v1h-1zM28 14h1v1h-1zM30 14h1v1h-1zM32 14h1v1h-1zM34 14h1v1h-1zM35 14h1v1h-1zM5 15h1v1h-1zM7 15h1v1h-1zM8 15h1v1h-1zM9 15h1v1h-1zM14 15h1v1h-1zM15 15h1v1h-1zM18 15h1v1h-1zM26 15h1v1h-1zM31 15h1v1h-1zM32 15h1v1h-1zM33 15h1v1h-1zM34 15h1v1h-1zM36 15h1v1h-1zM4 16h1v1h-1zM9 16h1v1h-1zM10 16h1v1h-1zM17 16h1v1h-1zM18 16h1v1h-1zM19 16h1v1h-1zM20 16h1v1h-1zM21 16h1v1h-1zM22 16h1v1h-1zM23 16h1v1h-1zM24 16h1v1h-1zM27 16h1v1h-1zM30 16h1v1h-1zM31 16h1v1h-1zM35 16h1v1h-1zM4 17h1v1h-1zM6 17h1v1h-1zM7 17h1v1h-1zM8 17h1v1h-1zM11 17h1v1h-1zM12 17h1v1h-1zM14 17h1v1h-1zM15 17h1v1h-1zM17 17h1v1h-1zM18 17h1v1h-1zM20 17h1v1h-1zM24 17h1v1h-1zM25 17h1v1h-1zM26 17h1v1h-1zM27 17h1v1h-1zM29 17h1v1h-1zM30 17h1v1h-1zM31 17h1v1h-1zM33 17h1v1h-1zM34 17h1v1h-1zM35 17h1v1h-1zM36 17h1v1h-1zM7 18h1v1h-1zM8 18h1v1h-1zM9 18h1v1h-1zM10 18h1v1h-1zM11 18h1v1h-1zM13 18h1v1h-1zM14 18h1v1h-1zM17 18h1v1h-1zM18 18h1v1h-1zM21 18h1v1h-1zM22 18h1v1h-1zM23 18h1v1h-1zM25 18h1v1h-1zM29 18h1v1h-1zM30 18h1v1h-1zM31 18h1v1h-1zM32 18h1v1h-1zM35 18h1v1h-1zM4 19h1v1h-1zM5 19h1v1h-1zM7 19h1v1h-1zM8 19h1v1h-1zM11 19h1v1h-1zM12 19h1v1h-1zM13 19h1v1h-1zM14 19h1v1h-1zM15 19h1v1h-1zM16 19h1v1h-1zM17 19h1v1h-1zM18 19h1v1h-1zM19 19h1v1h-1zM23 19h1v1h-1zM26 19h1v1h-1zM28 19h1v1h-1zM29 19h1v1h-1zM31 19h1v1h-1zM32 19h1v1h-1zM33 19h1v1h-1zM34 19h1v1h-1zM36 19h1v1h-1zM5 20h1v1h-1zM6 20h1v1h-1zM7 20h1v1h-1zM8 20h1v1h-1zM10 20h1v1h-1zM12 20h1v1h-1zM14 20h1v1h-1zM20 20h1v1h-1zM21 20h1v1h-1zM23 20h1v1h-1zM24 20h1v1h-1zM26 20h1v1h-1zM29 20h1v1h-1zM31 20h1v1h-1zM32 20h1v1h-1zM36 20h1v1h-1zM4 21h1v1h-1zM6 21h1v1h-1zM9 21h1v1h-1zM11 21h1v1h-1zM15 21h1v1h-1zM17 21h1v1h-1zM20 21h1v1h-1zM21 21h1v1h-1zM22 21h1v1h-1zM23 21h1v1h-1zM24 21h1v1h-1zM25 21h1v1h-1zM27 21h1v1h-1zM30 21h1v1h-1zM33 21h1v1h-1zM34 21h1v1h-1zM4 22h1v1h-1zM5 22h1v1h-1zM6 22h1v1h-1zM10 22h1v1h-1zM12 22h1v1h-1zM13 22h1v1h-1zM14 22h1v1h-1zM19 22h1v1h-1zM23 22h1v1h-1zM25 22h1v1h-1zM26 22h1v1h-1zM27 22h1v1h-1zM29 22h1v1h-1zM31 22h1v1h-1zM33 22h1v1h-1zM34 22h1v1h-1zM36 22h1v1h-1zM4 23h1v1h-1zM5 23h1v1h-1zM7 23h1v1h-1zM8 23h1v1h-1zM11 23h1v1h-1zM12 23h1v1h-1zM14 23h1v1h-1zM15 23h1v1h-1zM16 23h1v1h-1zM18 23h1v1h-1zM21 23h1v1h-1zM22 23h1v1h-1zM26 23h1v1h-1zM28 23h1v1h-1zM29 23h1v1h-1zM32 23h1v1h-1zM33 23h1v1h-1zM34 23h1v1h-1zM35 23h1v1h-1zM5 24h1v1h-1zM7 24h1v1h-1zM8 24h1v1h-1zM9 24h1v1h-1zM10 24h1v1h-1zM12 24h1v1h-1zM13 24h1v1h-1zM15 24h1v1h-1zM20 24h1v1h-1zM24 24h1v1h-1zM25 24h1v1h-1zM26 24h1v1h-1zM29 24h1v1h-1zM31 24h1v1h-1zM33 24h1v1h-1zM36 24h1v1h-1zM4 25h1v1h-1zM12 25h1v1h-1zM14 25h1v1h-1zM16 25h1v1h-1zM20 25h1v1h-1zM21 25h1v1h-1zM22 25h1v1h-1zM24 25h1v1h-1zM26 25h1v1h-1zM29 25h1v1h-1zM31 25h1v1h-1zM32 25h1v1h-1zM4 26h1v1h-1zM6 26h1v1h-1zM10 26h1v1h-1zM14 26h1v1h-1zM15 26h1v1h-1zM18 26h1v1h-1zM19 26h1v1h-1zM20 26h1v1h-1zM21 26h1v1h-1zM24 26h1v1h-1zM25 26h1v1h-1zM31 26h1v1h-1zM33 26h1v1h-1zM34 26h1v1h-1zM35 26h1v1h-1zM4 27h1v1h-1zM9 27h1v1h-1zM11 27h1v1h-1zM12 27h1v1h-1zM14 27h1v1h-1zM18 27h1v1h-1zM26 27h1v1h-1zM28 27h1v1h-1zM29 27h1v1h-1zM30 27h1v1h-1zM31 27h1v1h-1zM33 27h1v1h-1zM34 27h1v1h-1zM4 28h1v1h-1zM5 28h1v1h-1zM6 28h1v1h-1zM7 28h1v1h-1zM10 28h1v1h-1zM12 28h1v1h-1zM15 28h1v1h-1zM19 28h1v1h-1zM20 28h1v1h-1zM23 28h1v1h-1zM24 28h1v1h-1zM27 28h1v1h-1zM28 28h1v1h-1zM29 28h1v1h-1zM30 28h1v1h-1zM31 28h1v1h-1zM32 28h1v1h-1zM33 28h1v1h-1zM34 28h1v1h-1zM35 28h1v1h-1zM36 28h1v1h-1zM12 29h1v1h-1zM13 29h1v1h-1zM16 29h1v1h-1zM18 29h1v1h-1zM20 29h1v1h-1zM22 29h1v1h-1zM23 29h1v1h-1zM24 29h1v1h-1zM25 29h1v1h-1zM26 29h1v1h-1zM28 29h1v1h-1zM32 29h1v1h-1zM34 29h1v1h-1zM35 29h1v1h-1zM36 29h1v1h-1zM4 30h1v1h-1zM5 30h1v1h-1zM6 30h1v1h-1zM7 30h1v1h-1zM8 30h1v1h-1zM9 30h1v1h-1zM10 30h1v1h-1zM15 30h1v1h-1zM17 30h1v1h-1zM18 30h1v1h-1zM19 30h1v1h-1zM20 30h1v1h-1zM22 30h1v1h-1zM24 30h1v1h-1zM27 30h1v1h-1zM28 30h1v1h-1zM30 30h1v1h-1zM32 30h1v1h-1zM34 30h1v1h-1zM4 31h1v1h-1zM10 31h1v1h-1zM13 31h1v1h-1zM17 31h1v1h-1zM18 31h1v1h-1zM19 31h1v1h-1zM23 31h1v1h-1zM24 31h1v1h-1zM27 31h1v1h-1zM28 31h1v1h-1zM32 31h1v1h-1zM33 31h1v1h-1zM34 31h1v1h-1zM4 32h1v1h-1zM6 32h1v1h-1zM7 32h1v1h-1zM8 32h1v1h-1zM10 32h1v1h-1zM13 32h1v1h-1zM15 32h1v1h-1zM17 32h1v1h-1zM18 32h1v1h-1zM22 32h1v1h-1zM25 32h1v1h-1zM28 32h1v1h-1zM29 32h1v1h-1zM30 32h1v1h-1zM31 32h1v1h-1zM32 32h1v1h-1zM33 32h1v1h-1zM35 32h1v1h-1zM36 32h1v1h-1zM4 33h1v1h-1zM6 33h1v1h-1zM7 33h1v1h-1zM8 33h1v1h-1zM10 33h1v1h-1zM15 33h1v1h-1zM17 33h1v1h-1zM20 33h1v1h-1zM21 33h1v1h-1zM24 33h1v1h-1zM28 33h1v1h-1zM29 33h1v1h-1zM31 33h1v1h-1zM32 33h1v1h-1zM35 33h1v1h-1zM36 33h1v1h-1zM4 34h1v1h-1zM6 34h1v1h-1zM7 34h1v1h-1zM8 34h1v1h-1zM10 34h1v1h-1zM13 34h1v1h-1zM14 34h1v1h-1zM16 34h1v1h-1zM17 34h1v1h-1zM18 34h1v1h-1zM20 34h1v1h-1zM21 34h1v1h-1zM24 34h1v1h-1zM25 34h1v1h-1zM27 34h1v1h-1zM29 34h1v1h-1zM31 34h1v1h-1zM32 34h1v1h-1zM33 34h1v1h-1zM34 34h1v1h-1zM35 34h1v1h-1zM36 34h1v1h-1zM4 35h1v1h-1zM10 35h1v1h-1zM13 35h1v1h-1zM14 35h1v1h-1zM16 35h1v1h-1zM17 35h1v1h-1zM18 35h1v1h-1zM19 35h1v1h-1zM20 35h1v1h-1zM23 35h1v1h-1zM24 35h1v1h-1zM28 35h1v1h-1zM31 35h1v1h-1zM32 35h1v1h-1zM34 35h1v1h-1zM4 36h1v1h-1zM5 36h1v1h-1zM6 36h1v1h-1zM7 36h1v1h-1zM8 36h1v1h-1zM9 36h1v1h-1zM10 36h1v1h-1zM12 36h1v1h-1zM16 36h1v1h-1zM17 36h1v1h-1zM18 36h1v1h-1zM21 36h1v1h-1zM22 36h1v1h-1zM23 36h1v1h-1zM24 36h1v1h-1zM26 36h1v1h-1zM27 36h1v1h-1zM28 36h1v1h-1zM31 36h1v1h-1zM33 36h1v1h-1zM35 36h1v1h-1z"/></svg><figcaption>On a PC: scan with your phone.</figcaption></figure></div>\n  <div class="bd-hinweis"><p>WhatsApp is a third-party service (Meta). Your phone number is visible to the group.</p><p>Private project, not made by BYD. More in the <a href="/en/datenschutz#whatsapp">privacy policy</a>.</p></div>'}
OBEN = ("🛡️", "📹", "📒", "🗺️", "💬", "🏠", "🏕️")      # diese 7 Funktionen sichtbar, der Rest aufklappbar


# ---------------------------------------------------------------------------
# Neuer Kopf (Entwurf 2, von Alfred am 13.11.2026 freigegeben). Mit 0.1.43.4 live geschaltet
# (Freigabe Koordination 14.11.2026). Ab Werk AN; BYD_NEUER_KOPF=0 baut den alten Kopf. Vorschau: BYD_NEUER_KOPF=1 BYD_PANOPTES_ZIEL=<anderer Ordner> python -I bau_panoptes.py <bilder>
# Nur eigene Bildschirmfotos mit Musterdaten, keine KI-Bilder, keine Emojis.
# BILD-NEU = Stelle für frische Bildschirmfotos von 0.1.43.4 (neues Launcher-Design, Fahrzeugmodelle).
# VIDEO-NEU = Stelle für das stumme 10-s-Bildschirmvideo mit Poster (ersetzt den Foto-Rundgang).
# ---------------------------------------------------------------------------
NEUER_KOPF = os.environ.get("BYD_NEUER_KOPF", "1") == "1"   # seit 0.1.43.4 live (14.11.2026); BYD_NEUER_KOPF=0 baut den alten Kopf
KB = "/panoptes/bilder/"
AB = "/app/bilder/"
# Rundgang im Kopf: (Bild, Reiter-Name je Sprache, Alt-Text je Sprache). BILD-NEU / VIDEO-NEU
RUNDGANG = [
    (KB + "launcher60-start-display-dunkel.webp", ("Startbildschirm", "Home screen"),
     ("Panoptes Launcher 0.1.43.60 mit Musterdaten, Design Dunkel: Dolphin Surf als eigenes 3D-Modell, Reifendruck, Gang P, 0 km/h, 86 Prozent, Musik, unten Klima 21 Grad",
      "Panoptes Launcher 0.1.43.60 with sample data, dark design: Dolphin Surf as our own 3D model, tyre pressure, gear P, 0 km/h, 86 percent, music, climate 21 degrees at the bottom (shown in German)")),
    (KB + "launcher60-hell-display-dunkel.webp", ("Hell", "Light"),
     ("Panoptes Launcher 0.1.43.60 im Design Hell, gleiche Ansicht",
      "Panoptes Launcher 0.1.43.60 in the light design, same view (shown in German)")),
    (KB + "start4310-zu-display-dunkel.webp", ("Übersicht", "Overview"),
     ("Panoptes Übersicht mit Musterdaten: 86 Prozent, 236 km, geparkt und abgeschlossen, Schnellknöpfe Zusperren und Vorklimatisieren",
      "Panoptes overview with sample data: 86 percent, 236 km, parked and locked, quick buttons lock and pre-climatise (shown in German)")),
    (KB + "waechter39-zu-display-dunkel.webp", ("Wächter", "Guard"),
     ("Panoptes Wächter mit Musterdaten: Ereignis gesichert, Behalten oder Nein danke, Wächter passt auf",
      "Panoptes Guard with sample data: event saved, Keep or No thanks, Guard is watching")),
    (KB + "laden39-zu-display-dunkel.webp", ("Laden", "Charging"),
     ("Panoptes Laden mit Musterdaten: 6 Ladungen, 149,1 kWh, etwa 61,43 Euro in 7 Tagen",
      "Panoptes charging with sample data: 6 sessions, 149.1 kWh, about 61.43 euros in 7 days")),
]
RUNDGANG_START = 0    # neuer Launcher zuerst (seit 0.1.43.4)
SYM = {   # Linien-Symbole (eigene SVG, keine Emojis)
    "frei": '<path d="M20 12v8H4v-8"/><path d="M2 7h20v5H2z"/><path d="M12 20V7"/><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"/><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/>',
    "auto": '<path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><path d="M9 17h6"/><circle cx="17" cy="17" r="2"/>',
    "zurueck": '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>',
    "schloss": '<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
}
KOPF2 = {
    "de": {
        "marke": "Panoptes · kostenlos · für BYD",
        "h1": "Dein BYD kann <em>mehr.</em>",
        "lead": '<b style="color:var(--text)">Panoptes holt es auf den Bildschirm im Auto:</b> ein Wächter, der aufpasst. Ladekosten, die stimmen. Ein Startbildschirm nach deinem Geschmack. Und dein Auto auch am Handy.',
        "k1": "In 3 Schritten starten", "k2": "Was es kann",
        "version": "Version %s · für DiLink 3, 4 und 5 · nicht von BYD",
        "reiter_label": "Bildschirm im Auto",
        "bildnote": "Echte Bildschirmfotos aus dem Emulator, teils mit Musterdaten, kein echtes Auto. Am Handy: die Panoptes-App 0.6.8.",
        "vertrauen_label": "Darauf kannst du dich verlassen",
        "vertrauen": [("frei", "Kostenlos", "Ohne Abo, ohne Werbung, Quellcode offen."),
                      ("auto", "Jeden Tag im Einsatz", "Panoptes läuft täglich in einem BYD Dolphin Surf."),
                      ("zurueck", "Alles zurück auf BYD", "Ein Tipp, und der BYD-Bildschirm ist wieder da."),
                      ("schloss", "Du entscheidest", "Jede Verbindung schaltest du selbst ein und wieder aus.")],
        "nutzen_h": "Vier Dinge, die du nicht mehr hergeben willst.",
        "nutzen_lead": "Alles läuft direkt am großen Bildschirm in deinem Auto. Du schaltest nur ein, was du brauchst.",
        "gut": "Gut zu wissen:",
        "bloecke": [
            ("WÄCHTER", "Dein Auto passt auf sich auf.",
             "Steht dein Auto, achten die Kameras auf das Umfeld. Rüttelt jemand daran, sichert Panoptes einen Clip.",
             ["Nur bei Erschütterung oder mit KI-Erkennung, du wählst", "Auf Wunsch eine Meldung über Telegram", "Du entscheidest, welche Clips du behältst"],
             "Damit die 12-V-Batterie geschont wird, legt sich der Wächter rechtzeitig schlafen.",
             (KB + "waechter39-zu-display-dunkel.webp", "Wächter mit Musterdaten: Ereignis um 07:04 gesichert, Knöpfe Behalten und Nein danke"),
             (KB + "waechter39-zu-handy-dunkel.webp", "Wächter am Handy mit Musterdaten: Behalten oder Nein danke, Wächter passt auf", 390, 795)),
            ("LADEN UND KOSTEN", "Du weißt, was dein Strom kostet.",
             "Jede Ladung wird mitgeschrieben: zu Hause, an der Wallbox und unterwegs. Am Monatsende siehst du den Betrag in Euro.",
             ["Kosten je Ladung und Monat, mit geschätztem Ladeverlust", "Wallbox und „Zu Hause laden“ mit Zeitfenster", "Reichweite passend zur Außentemperatur"],
             "Die Kosten sind so genau wie dein eingetragener Strompreis.",
             (KB + "laden39-zu-display-dunkel.webp", "Laden mit Musterdaten: 6 Ladungen, 149,1 kWh, etwa 61,43 Euro"),
             (KB + "laden39-zu-handy-dunkel.webp", "Laden am Handy mit Musterdaten: Wallbox, 6 Ladungen, 149,1 kWh", 390, 795)),
            ("LAUNCHER", "Dein Startbildschirm. So wie du ihn willst.",
             "Der Panoptes Launcher zeigt dein Auto, deine Musik und deine Apps auf einen Blick. Mit großer Bedienung, wenn du es lieber deutlich magst.",
             ["Dein Auto als 3D-Bild, Fenster per Tipp nur im Stand", "Ruhige Hinweise zu Gurt, Kofferraum und Reifendruck", "Kamera-Kachel, Aufnahmen und jede Kachel frei verschieben"],
             'Der Launcher ist freiwillig und läuft ab 0.1.43.4 auch ohne Panoptes. <a href="/launcher/">Alles zum Launcher</a>',
             (KB + "launcher60-plaketten-display-dunkel.webp", "Panoptes Launcher 0.1.43.60 in Fahrt mit Musterdaten: Dolphin Surf als 3D-Bild, Plaketten Fahrer nicht angeschnallt und Kofferraum offen, Reifen hinten links 1,6 bar in Gelb"), None),
            ("HANDY-APP", "Dein Auto in der Hosentasche.",
             "Akku sehen, vorheizen, zusperren. Mit der Panoptes-App am Handy, auch unterwegs und verschlüsselt.",
             ["Neu in 0.5.1: Nach „Ins Auto installieren“ ist das Handy gleich mit dem Auto verbunden, ohne QR-Code", "Mit dem QR-Code am Auto geht es weiterhin", "Android-App und Web-App fürs iPhone", "Aufsperren mit Fingerabdruck oder Gesicht, auf Wunsch auch beim Annähern"],
             'Die Handy-App ist noch Beta. Das direkte Verbinden braucht Panoptes ab 0.1.43.8 im Auto. Geprüft ist es im Emulator, am echten Auto noch nicht. <a href="/app/">Zur Handy-App</a>',
             None,
             [(KB + "h051-start-app-dunkel.webp", "1. Ins Auto installieren", "Panoptes-App 0.5.1 am Handy: Panoptes ist noch nicht im Auto? Knopf Ins Auto installieren"),
              (KB + "h051-verbinden-app-dunkel.webp", "2. Mit diesem Handy verbinden", "Fertig: Panoptes und Launcher 0.1.43.9 sind im Auto, darunter Mit diesem Handy verbinden und der Knopf Verbinden"),
              (KB + "app60-start-app-dunkel.webp", "3. Verbunden", "Mein Auto mit Musterdaten: Reichweite, Akku und Dolphin Surf als eigenes 3D-Modell")]),
        ],
        "bildquelle": 'Alle Bilder: echte Bildschirmfotos aus dem Emulator, teils mit Musterdaten. Automodell: eigenes Modell von Panoptes, an Fotos von Wikimedia Commons vermessen (<a href="/tiles/models/MODELLE_LIZENZEN.md">Lizenzen</a>).',
        "netz_h": "Probieren ohne Risiko.",
        "netz": "Gefällt dir der Launcher nicht, tippst du auf „Alles zurück auf BYD“. Dann ist der BYD-Startbildschirm wieder da. Und jede Verbindung von Panoptes nach außen schaltest du selbst ein und jederzeit wieder aus.",
        "start_h": "In 3 Schritten im Auto.",
        "start_lead": "Die Einrichtung machst du einmal. Danach kommen Updates direkt im Auto.",
        "schritte": [("Herunterladen", "Lade Panoptes auf deinen PC oder Laptop. Die Datei ist geprüft und signiert."),
                     ("Einmal aufs Auto bringen", "Am Auto die Entwickler-Freigabe einschalten und die App mit dem PC übertragen. Das geht einmalig."),
                     ("Öffnen und loslegen", "Die Einrichtungshilfe führt dich durch das Nötigste. Alles Weitere schaltest du später ein.")],
        "ehrlich": 'Ehrlich gesagt: Schritt 2 braucht etwas Geduld. Wie du in das Entwicklermenü kommst, hängt vom Modell ab. Die <a href="#schritte">ausführliche Anleitung</a> weiter unten erklärt jeden Handgriff, und in der Community hilft man dir.',
        "schluss_h": "Mach mehr aus deinem BYD.",
        "schluss": "Kostenlos, von Fahrern für Fahrer. Fragen beantwortet die Community in der WhatsApp-Gruppe.",
        "s1": "Panoptes herunterladen", "s2": "Zur Community",
        "klein": 'Privates Freizeitprojekt, kostenlos und ohne Gewähr, nicht mit BYD verbunden. Nutzung auf eigenes Risiko, bitte die <a href="/panoptes/hinweise.html">Hinweise</a> lesen. Am besten geprüft auf dem BYD Dolphin Surf (DiLink 3); DiLink 4 und 5 kennen wir aus Rückmeldungen der Community.',
        "detail_h": "Alles im Detail",
        "detail_lead": "Hier unten steht alles zum Nachschlagen: jede Funktion, die Anleitung Schritt für Schritt, Datenschutz und was wo läuft.",
    },
    "en": {
        "marke": "Panoptes · free · for BYD",
        "h1": "Your BYD can do <em>more.</em>",
        "lead": '<b style="color:var(--text)">Panoptes brings it to the screen in your car:</b> a guard that keeps watch. Charging costs that add up. A home screen the way you like it. And your car on your phone, too.',
        "k1": "Get started in 3 steps", "k2": "What it does",
        "version": "Version %s · for DiLink 3, 4 and 5 · not made by BYD",
        "reiter_label": "Screen in the car",
        "bildnote": "Real screenshots from the emulator, partly with sample data, not a real car. On the phone: the Panoptes app 0.6.8.",
        "vertrauen_label": "What you can rely on",
        "vertrauen": [("frei", "Free", "No subscription, no ads, open source code."),
                      ("auto", "In use every day", "Panoptes runs every day in a BYD Dolphin Surf."),
                      ("zurueck", "Everything back to BYD", "One tap and the BYD screen is back."),
                      ("schloss", "You decide", "You switch every connection on and off yourself.")],
        "nutzen_h": "Four things you will not want to give up.",
        "nutzen_lead": "Everything runs right on the large screen in your car. You only switch on what you need.",
        "gut": "Good to know:",
        "bloecke": [
            ("GUARD", "Your car looks after itself.",
             "When your car is parked, the cameras watch the surroundings. If someone shakes it, Panoptes saves a clip.",
             ["Only on a jolt or with AI detection, you choose", "A message via Telegram if you want", "You decide which clips to keep"],
             "To protect the 12 V battery, the Guard goes to sleep in good time.",
             (KB + "waechter39-display-dunkel.webp", "Guard with sample data: event at 07:04 saved, buttons Keep and No thanks"), None),
            ("CHARGING AND COSTS", "You know what your electricity costs.",
             "Every charge is logged: at home, at the wallbox and on the road. At the end of the month you see the amount in euros.",
             ["Costs per charge and month, with estimated charging loss", "Wallbox and “Charge at home” with a time window", "Range that matches the outside temperature"],
             "The costs are as accurate as the electricity price you enter.",
             (KB + "laden39-display-dunkel.webp", "Charging with sample data: 6 sessions, 149.1 kWh, about 61.43 euros"), None),
            ("LAUNCHER", "Your home screen. The way you want it.",
             "The Panoptes Launcher shows your car, your music and your apps at a glance. With large controls, if you prefer things big and clear.",
             ["Your car as a 3D picture, windows with a tap only when parked", "Calm hints for seat belt, boot and tyre pressure", "Camera tile, recordings and every tile moved freely"],
             'The launcher is optional and from 0.1.43.4 also runs without Panoptes. <a href="/launcher/en/">All about the launcher</a>',
             (KB + "launcher60-plaketten-display-dunkel.webp", "Panoptes Launcher 0.1.43.60 while driving with sample data: Dolphin Surf as a 3D picture, badges driver not buckled up and boot open, rear left tyre 1.6 bar in yellow (shown in German)"), None),
            ("PHONE APP", "Your car in your pocket.",
             "See the battery, pre-heat, lock. With the Panoptes app on your phone, also on the road and encrypted.",
             ["New in 0.5.1: after “Install in the car” the phone is connected to the car straight away, without a QR code", "The QR code in the car still works", "Android app and web app for the iPhone", "Unlocking with your fingerprint or face, and as you approach if you like"],
             'The phone app is still beta. Connecting directly needs Panoptes 0.1.43.8 or newer in the car. It is checked in the emulator, not yet in a real car. <a href="/app/en/">To the phone app</a>',
             None,
             [(KB + "h051-start-app-dunkel.webp", "1. Install in the car", "Panoptes app 0.5.1 on a phone: Panoptes not in the car yet? Button Install in the car (shown in German)"),
              (KB + "h051-verbinden-app-dunkel.webp", "2. Connect this phone", "Done: Panoptes and launcher 0.1.43.9 are in the car, below Connect this phone and the button Connect (shown in German)"),
              (KB + "app60-start-app-dunkel.webp", "3. Connected", "My car with sample data: range, battery and Dolphin Surf as our own 3D model (shown in German)")]),
        ],
        "bildquelle": 'All pictures: real screenshots from the emulator, partly with sample data. Car model: our own Panoptes model, measured from photos on Wikimedia Commons (<a href="/tiles/models/MODELLE_LIZENZEN.md">licences, in German</a>).',
        "netz_h": "Try it without risk.",
        "netz": "If you do not like the launcher, tap “Everything back to BYD”. The BYD home screen is back. And you switch every outside connection of Panoptes on yourself and off again at any time.",
        "start_h": "In your car in 3 steps.",
        "start_lead": "You set it up once. After that, updates come straight to the car.",
        "schritte": [("Download", "Download Panoptes to your PC or laptop. The file is checked and signed."),
                     ("Get it into the car once", "Switch on developer access in the car and transfer the app from your PC. You only do this once."),
                     ("Open and get going", "The setup assistant takes you through the essentials. Everything else you switch on later.")],
        "ehrlich": 'To be honest: step 2 takes a little patience. How you get into the developer menu depends on the model. The <a href="#schritte">detailed guide</a> further down explains every step, and the community will help you.',
        "schluss_h": "Get more out of your BYD.",
        "schluss": "Free, by drivers for drivers. The community answers questions in the WhatsApp group.",
        "s1": "Download Panoptes", "s2": "Join the community",
        "klein": 'Private hobby project, free and without warranty, not affiliated with BYD. Use at your own risk, please read the <a href="/panoptes/en/hinweise.html">notes</a>. Best checked on the BYD Dolphin Surf (DiLink 3); DiLink 4 and 5 we know from community reports.',
        "detail_h": "Everything in detail",
        "detail_lead": "Down here you can look everything up: every feature, the step-by-step guide, privacy and what runs where.",
    },
}
KOPF2_CSS = """
.p2{--rand:clamp(1rem,4vw,2rem);--w:1180px;color:var(--text)}
.p2 *{box-sizing:border-box}
.p2 .huelle{max-width:var(--w);margin:0 auto;padding:0 var(--rand)}
.p2 h1,.p2 h2,.p2 h3{font-family:var(--font-display);letter-spacing:-.02em;line-height:1.08;margin:0}
.p2 p{line-height:1.6}
.p2 .knopf{display:inline-flex;align-items:center;justify-content:center;gap:.5rem;min-height:56px;padding:0 1.5rem;border-radius:999px;font-weight:700;font-size:1.05rem;text-decoration:none;transition:transform .15s ease,background-color .15s ease}
.p2 .knopf:hover{text-decoration:none}
.p2 .knopf.haupt{background:var(--accent-2);color:var(--on-grad)}
.p2 .knopf.haupt:hover{transform:translateY(-1px)}
.p2 .knopf.leer{border:1px solid var(--line-2);color:var(--text)}
.p2 .knopf.leer:hover{background:rgba(127,127,127,.1)}
.p2 .knopf:focus-visible{outline:none;box-shadow:var(--ring)}
.p2 .kopfbild{position:relative;overflow:hidden;padding:clamp(2.5rem,7vw,5.5rem) 0 clamp(3rem,7vw,5rem);background:radial-gradient(1200px 520px at 78% 18%,rgba(56,189,248,.16),transparent 62%),radial-gradient(800px 420px at 8% 92%,rgba(34,197,94,.10),transparent 60%)}
.p2 .kopf-raster{display:grid;gap:clamp(2rem,5vw,3.5rem);align-items:center}
@media(min-width:980px){.p2 .kopf-raster{grid-template-columns:minmax(0,1fr) minmax(0,1.1fr)}}
.p2 .marke-klein{display:inline-flex;gap:.6rem;align-items:center;font-size:.85rem;font-weight:600;color:var(--muted);letter-spacing:.06em;text-transform:uppercase}
.p2 .marke-klein i{width:8px;height:8px;border-radius:50%;background:var(--accent-2);box-shadow:0 0 0 4px rgba(34,197,94,.18)}
.p2 h1{font-size:clamp(2.8rem,7vw,5.2rem);margin:1rem 0 1.1rem}
.p2 h1 em{font-style:normal;color:var(--accent)}
.p2 .lead2{font-size:clamp(1.08rem,1.9vw,1.25rem);color:var(--muted);max-width:40ch;margin:0 0 1.8rem}
.p2 .knoepfe{display:flex;flex-wrap:wrap;gap:.75rem}
.p2 .knoepfe .knopf{flex:1 1 220px}
@media(min-width:600px){.p2 .knoepfe .knopf{flex:0 0 auto}}
.p2 .version{margin-top:1rem;font-size:.92rem;color:var(--faint)}
.p2 .buehne{position:relative}
.p2 .bildschirm{position:relative;border-radius:22px;padding:10px;background:linear-gradient(160deg,#1b2735,#0b1119);box-shadow:0 40px 80px -30px rgba(0,0,0,.8),inset 0 0 0 1px rgba(255,255,255,.06)}
.p2 .bildschirm .flaeche{position:relative;aspect-ratio:16/9;border-radius:14px;overflow:hidden;background:#09101a}
.p2 .bildschirm img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .7s ease}
.p2 .bildschirm img.an{opacity:1}
.p2 .reiter{display:flex;flex-wrap:wrap;gap:.4rem;margin-top:1rem}
.p2 .reiter button{min-height:44px;padding:0 1rem;border-radius:999px;border:1px solid var(--line-2);background:transparent;color:var(--muted);font:600 .92rem/1 var(--font-body);cursor:pointer;transition:background-color .15s ease,color .15s ease}
.p2 .reiter button[aria-selected="true"]{background:var(--panel);color:var(--text);border-color:var(--accent)}
.p2 .reiter button:focus-visible{outline:none;box-shadow:var(--ring)}
.p2 .handy{position:absolute;right:-6px;bottom:-34px;width:17%;max-width:150px;min-width:90px;border-radius:20px;padding:5px;background:#0b1119;box-shadow:0 24px 50px -16px rgba(0,0,0,.85),inset 0 0 0 1px rgba(255,255,255,.08)}
.p2 .handy img{display:block;width:100%;height:auto;max-width:100%;border-radius:15px}
@media(max-width:599px){.p2 .handy{display:none}}
.p2 .bildnote{font-size:.82rem;color:var(--faint);margin-top:.7rem}
@media(min-width:600px){.p2 .bildnote{padding-right:19%}}
.p2 .vertrauen{border-top:1px solid var(--line);border-bottom:1px solid var(--line);background:var(--bg-2)}
.p2 .vertrauen ul{list-style:none;margin:0;padding:1.4rem 0;display:grid;gap:1.1rem 2rem;grid-template-columns:1fr}
@media(min-width:700px){.p2 .vertrauen ul{grid-template-columns:repeat(2,1fr)}}
@media(min-width:1050px){.p2 .vertrauen ul{grid-template-columns:repeat(4,1fr)}}
.p2 .vertrauen li{display:flex;gap:.8rem;align-items:flex-start}
.p2 .vertrauen svg{flex:none;width:26px;height:26px;color:var(--accent-2);margin-top:2px}
.p2 .vertrauen b{display:block;font-family:var(--font-display);font-size:1.05rem}
.p2 .vertrauen span{color:var(--muted);font-size:.95rem}
.p2 .nutzen{padding:clamp(3.5rem,8vw,6.5rem) 0}
.p2 .abschnitt-kopf{max-width:52ch;margin-bottom:clamp(2rem,5vw,3.5rem)}
.p2 .abschnitt-kopf h2{font-size:clamp(1.9rem,4.4vw,3rem)}
.p2 .abschnitt-kopf p{color:var(--muted);font-size:1.1rem;margin:.8rem 0 0}
.p2 .block{display:grid;gap:clamp(1.4rem,4vw,3.5rem);align-items:center;padding:clamp(1.6rem,4vw,2.6rem) 0;border-top:1px solid var(--line)}
@media(min-width:900px){.p2 .block{grid-template-columns:minmax(0,.85fr) minmax(0,1.15fr)}.p2 .block.rechts{grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr)}.p2 .block.rechts .text{order:2}}
.p2 .block .etikett{font-family:var(--font-display);font-size:.9rem;font-weight:600;color:var(--accent);letter-spacing:.06em}
.p2 .block h3{font-size:clamp(1.6rem,3.4vw,2.3rem);margin:.5rem 0 .8rem}
.p2 .block .versprechen{font-size:1.12rem;color:var(--text);margin:0 0 1rem}
.p2 .block ul{margin:0;padding:0;list-style:none;display:grid;gap:.55rem}
.p2 .block li{position:relative;padding-left:1.5rem;color:var(--muted)}
.p2 .block li::before{content:"";position:absolute;left:0;top:.62em;width:.6rem;height:.6rem;border-radius:3px;background:var(--accent-2)}
.p2 .block .grenze{margin:1rem 0 0;font-size:.9rem;color:var(--faint)}
.p2 .block .grenze b{color:var(--muted);font-weight:600}
.p2 .block figure{margin:0}
.p2 .rahmen{border-radius:16px;overflow:hidden;border:1px solid var(--line-2);box-shadow:0 30px 60px -30px rgba(0,0,0,.8);background:#09101a}
.p2 .rahmen img{display:block;width:100%;height:auto}
.p2 .doppel{position:relative;padding-right:clamp(0px,14%,120px)}
.p2 .doppel .handy-bild{position:absolute;right:0;bottom:-18px;width:28%;max-width:200px;min-width:96px;border-radius:22px;padding:5px;background:#0b1119;box-shadow:0 24px 50px -16px rgba(0,0,0,.85),inset 0 0 0 1px rgba(255,255,255,.08)}
.p2 .doppel .handy-bild img{display:block;width:100%;height:auto;border-radius:17px}
.p2 .handys{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(.6rem,2vw,1.4rem);align-items:start}
.p2 .handy-schritt{display:flex;flex-direction:column;align-items:center;gap:.6rem;text-align:center}
.p2 .handys .handy-bild{width:100%;max-width:230px;border-radius:24px;padding:6px;background:#0b1119;box-shadow:0 24px 50px -16px rgba(0,0,0,.85),inset 0 0 0 1px rgba(255,255,255,.08)}
.p2 .handys .handy-bild img{display:block;width:100%;height:auto;border-radius:18px}
.p2 .handy-schritt span{font-family:var(--font-display);font-weight:600;font-size:.98rem;color:var(--text)}
@media(max-width:520px){.p2 .handy-schritt span{font-size:.85rem}}
.p2 .netz{padding:clamp(3rem,7vw,5rem) 0;background:var(--bg-2);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.p2 .netz .karte{display:grid;gap:1.5rem;align-items:center;max-width:980px}
@media(min-width:800px){.p2 .netz .karte{grid-template-columns:auto 1fr}}
.p2 .netz .zeichen{width:84px;height:84px;border-radius:24px;display:grid;place-items:center;background:rgba(34,197,94,.12);color:var(--accent-2)}
.p2 .netz h2{font-size:clamp(1.6rem,3.6vw,2.4rem)}
.p2 .netz p{color:var(--muted);font-size:1.08rem;margin:.6rem 0 0;max-width:62ch}
.p2 .start{padding:clamp(3.5rem,8vw,6rem) 0}
.p2 .schritte{list-style:none;margin:0;padding:0;display:grid;gap:1rem;counter-reset:s}
@media(min-width:900px){.p2 .schritte{grid-template-columns:repeat(3,1fr);gap:1.4rem}}
.p2 .schritte li{counter-increment:s;background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:1.5rem 1.4rem 1.4rem}
.p2 .schritte li::before{content:counter(s);display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--grad);color:var(--on-grad);font:700 1.15rem/1 var(--font-display);margin-bottom:1rem}
.p2 .schritte h3{font-size:1.25rem;margin-bottom:.5rem}
.p2 .schritte p{margin:0;color:var(--muted)}
.p2 .ehrlich{margin:1.4rem 0 0;color:var(--muted);max-width:70ch}
.p2 .schluss{padding:clamp(3.5rem,9vw,7rem) 0;background:radial-gradient(900px 400px at 15% 100%,rgba(56,189,248,.14),transparent 65%)}
.p2 .schluss h2{font-size:clamp(2.1rem,5.4vw,3.6rem);max-width:18ch}
.p2 .schluss p{color:var(--muted);font-size:1.12rem;max-width:52ch;margin:1rem 0 1.8rem}
.p2 .kleingedruckt{font-size:.85rem;color:var(--faint);margin-top:2.2rem;max-width:80ch}
.p2-detail{border-top:1px solid var(--line);margin-top:0;padding-top:2.4rem}
@media (prefers-reduced-motion:reduce){.p2 .bildschirm img{transition:none}.p2 .knopf{transition:none}}
"""
KOPF2_JS = """<script>
(function(){
  var bilder=[].slice.call(document.querySelectorAll('#rundgang img')), knoepfe=[].slice.call(document.querySelectorAll('.p2 .reiter button'));
  if(!bilder.length) return;
  var i=%d, uhr=null, ruhig=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function zeige(n){ i=n; bilder.forEach(function(b,k){b.classList.toggle('an',k===n)}); knoepfe.forEach(function(k,j){k.setAttribute('aria-selected',j===n?'true':'false')}); }
  knoepfe.forEach(function(k){ k.addEventListener('click',function(){ zeige(+k.dataset.zeige); clearInterval(uhr); }); });
  if(!ruhig) uhr=setInterval(function(){ zeige((i+1)%%bilder.length); },4500);
})();
</script>"""


DESIGNER_BAND = {
    "de": {"h": "Tacho-Designer: deinen Tacho im Browser gestalten",
           "text": "Neu: Am PC oder Handy einen eigenen Tacho bauen, mit Beispielfahrt durch Graz. 30 Vorlagen zum Anpassen, jedes Teil frei verschieben, "
                   "dann per QR-Code oder Link an Panoptes schicken. Ohne Konto, ohne Server: Das Design steckt im Link selbst.",
           "k1": "Tacho-Designer öffnen", "k2": "Neu im Tacho",
           "alt": "Die 12 Tacho-Vorlagen im Format 3 mit Beispieldaten: Klassisch, Sprint, Mitternacht, Effizienz, Kartenblick, Reise, Retro-LCD, Familie, Deutlich, Winter, Laden, Lotse",
           "note": "Beispieldaten: 12 der Vorlagen, gezeichnet vom Tacho-Programm aus Panoptes 0.1.43.30 am PC, nicht in einem Auto aufgenommen.",
           "ehrlich": "Das Design aus dem Designer lädt Panoptes ab 0.1.43.30 (Vorlagen im Format 2 auch ältere Versionen). Beim Dolphin Surf erscheint ein eigenes "
                      "Tacho-Design auf dem Bildschirm in der Mitte und als Vorschau, nicht auf dem Fahrerdisplay."},
    "en": {"h": "Cluster designer: design your cluster in the browser",
           "text": "New: build your own cluster on a PC or phone, with a sample drive through Graz. 30 templates to adapt, move every part freely, "
                   "then send it to Panoptes by QR code or link. No account, no server: the design is inside the link itself.",
           "k1": "Open the cluster designer", "k2": "New in the cluster",
           "alt": "The 12 cluster templates in format 3 with sample data: Classic, Sprint, Midnight, Efficiency, Map view, Road trip, Retro LCD, Family, Bold & clear, Winter, Charging, Navigator",
           "note": "Sample data: 12 of the templates, drawn by the cluster code of Panoptes 0.1.43.30 on a PC, not taken in a car.",
           "ehrlich": "Panoptes loads designs from the designer from 0.1.43.30 (format 2 templates also on older versions). On the Dolphin Surf your own "
                      "cluster design shows on the centre screen and as a preview, not on the driver display."},
}


# Kurzfassung und Inhalt oben (B-6, 08.12.2026): was, für wen, 3 Schritte, Herunterladen; Sprungmarken auf alle Abschnitte.
KURZ = {
    "de": {"h": "Kurz gesagt",
           "was_h": "Was ist das?",
           "was": "Eine kostenlose App für den großen Bildschirm in deinem BYD. Sie passt auf dein geparktes Auto auf, schreibt Fahrten und Ladekosten mit und bringt dein Auto aufs Handy.",
           "wer_h": "Für wen?",
           "wer": "Für alle mit einem BYD mit DiLink 3, 4 oder 5. Am besten geprüft ist der Dolphin Surf. Du brauchst einmal etwas Geduld für die Einrichtung.",
           "schritte_h": "So kommst du hin",
           "schritte": [("Herunterladen", "die Datei auf PC oder Laptop laden."),
                        ("Einmal aufs Auto bringen", "Entwickler-Freigabe am Auto einschalten, App übertragen. Mit einem Android-Handy geht es auch ohne PC (Beta)."),
                        ("Öffnen und loslegen", "die Einrichtungshilfe führt dich durch.")],
           "dl": "⬇️ Herunterladen", "neu": "Neu in %s", "hilfe": "Anleitung Schritt für Schritt",
           "inhalt": "Inhalt",
           "toc": [("nutzen", "Was es kann"), ("start", "In 3 Schritten"), ("neu", "Neu in dieser Version"), ("fuer-mich", "Ist das was für mich?"),
                   ("alle-funktionen", "Alle Funktionen"), ("tacho", "Tacho"), ("home-assistant", "Home Assistant"), ("wunschliste", "Wunschliste"),
                   ("bilder", "Bilder"), ("einfach-installieren", "Ohne PC installieren"), ("installieren", "Herunterladen"), ("schritte", "Anleitung"),
                   ("datenschutz", "Datenschutz"), ("zusammen", "Wie alles zusammenhängt"), ("hinweise", "Hinweise"), ("whatsapp", "Community")]},
    "en": {"h": "In short",
           "was_h": "What is it?",
           "was": "A free app for the large screen in your BYD. It watches your parked car, records trips and charging costs and brings your car to your phone.",
           "wer_h": "Who is it for?",
           "wer": "For anyone with a BYD with DiLink 3, 4 or 5. Best checked is the Dolphin Surf. Setting it up once takes a little patience.",
           "schritte_h": "How to get it",
           "schritte": [("Download", "the file to your PC or laptop."),
                        ("Bring it to the car once", "switch on developer access in the car and transfer the app. With an Android phone it also works without a PC (beta)."),
                        ("Open it and go", "the setup guide walks you through.")],
           "dl": "⬇️ Download", "neu": "New in %s", "hilfe": "Step-by-step guide",
           "inhalt": "Contents",
           "toc": [("nutzen", "What it does"), ("start", "In 3 steps"), ("neu", "New in this version"), ("fuer-mich", "Is this for me?"),
                   ("alle-funktionen", "All features"), ("tacho", "Cluster"), ("home-assistant", "Home Assistant"), ("wunschliste", "Wish list"),
                   ("bilder", "Pictures"), ("einfach-installieren", "Install without a PC"), ("installieren", "Download"), ("schritte", "Guide"),
                   ("datenschutz", "Privacy"), ("zusammen", "How it fits together"), ("hinweise", "Notes"), ("whatsapp", "Community")]},
}
KURZ_CSS = (".kurz{padding:8px 0 28px}.kurz .karte-kurz{display:grid;grid-template-columns:1.25fr 1fr;gap:28px;align-items:start;"
            "border:1px solid var(--line,rgba(127,127,127,.3));border-radius:18px;padding:22px 24px;background:var(--panel,rgba(127,127,127,.06))}"
            ".kurz h2{margin:0 0 12px;font-size:1.5rem}.kurz h3{margin:14px 0 4px;font-size:1.05rem}.kurz p{margin:0}"
            ".kurz ol{margin:6px 0 0;padding-left:1.3em}.kurz ol li{margin:0 0 6px}.kurz .knoepfe{margin-top:16px}"
            ".kurz .inhalt h3{margin-top:0}.kurz .inhalt ul{list-style:none;padding:0;margin:6px 0 0;display:grid;grid-template-columns:1fr 1fr;gap:6px 14px}"
            ".kurz .inhalt a{display:block;padding:6px 0;border-bottom:1px solid var(--line,rgba(127,127,127,.25));text-decoration:none}"
            "@media (max-width:820px){.kurz .karte-kurz{grid-template-columns:1fr;gap:18px;padding:18px}}"
            "@media (max-width:420px){.kurz .inhalt ul{gap:2px 12px}.kurz .inhalt a{font-size:15px}}")


def kurz_bereich(t):
    k = KURZ[t["lang"]]
    o = ['<style>%s</style>' % KURZ_CSS, '  <section class="kurz" id="kurz"><div class="huelle"><div class="karte-kurz"><div>']
    o.append('    <h2>%s</h2><h3>%s</h3><p>%s</p><h3>%s</h3><p>%s</p>' % (k["h"], k["was_h"], k["was"], k["wer_h"], k["wer"]))
    o.append('    <h3>%s</h3><ol>%s</ol>' % (k["schritte_h"], "".join("<li><b>%s:</b> %s</li>" % x for x in k["schritte"])))
    o.append('    <div class="knoepfe"><a class="knopf haupt" href="#%s" data-umami-event="download-weiter" data-umami-event-quelle="kurz">%s</a>'
             '<a class="knopf leer" href="#neu">%s</a><a class="knopf leer" href="#schritte">%s</a></div></div>'
             % (t["dl_anker"], k["dl"], k["neu"] % sp("version", VERSION), k["hilfe"]))
    o.append('    <nav class="inhalt" aria-label="%s"><h3>%s</h3><ul>%s</ul></nav>'
             % (k["inhalt"], k["inhalt"], "".join('<li><a href="#%s">%s</a></li>' % (a, n) for a, n in k["toc"])))
    o.append('  </div></div></section>')
    return o


FILM = {
    "de": dict(h="Panoptes in 25 Sekunden", p="Navigation im Auto, Ladestand am Handy und eine Meldung, wenn jemand dein geparktes Auto anstößt.",
               a="Film mit Ton, 25 Sekunden: Navigation am Bildschirm im Auto, Ladestand am Handy, Wächter-Meldung nach einem Stoß mit einem Einkaufswagen",
               n="Der Film ist am Computer in 3D gebaut. Die Bildschirme zeigen Beispieldaten.", l="Zum Speichern und Teilen:", q="Querformat", k="Hochformat", s="Bild- und Kartenquellen",
               c="Umgebung: „Hansaplatz“ von Greg Zaal und „Asphalt 02“, beide Poly Haven, CC0, bearbeitet. Karte im Film: © OpenStreetMap-Mitwirkende, Protomaps. Automodelle, Musik und Ton: selbst gemacht."),
    "en": dict(h="Panoptes in 25 seconds", p="Navigation in the car, battery level on your phone and a message when someone bumps into your parked car.",
               a="Film with sound, 25 seconds, text in German: navigation on the car screen, battery level on the phone, guard message after a bump by a shopping trolley",
               n="The film was made on a computer in 3D. The screens show sample data, and the text in the film is German.", l="To save and share:", q="Landscape", k="Portrait", s="Picture and map sources",
               c="Surroundings: “Hansaplatz” by Greg Zaal and “Asphalt 02”, both Poly Haven, CC0, edited. Map in the film: © OpenStreetMap contributors, Protomaps. Car models, music and sound: made by us."),
}


def film_bereich(lang):
    """Film (27.12.2026, Alfred: „film ja“): am PC quer, am Handy hoch; lädt erst beim Abspielen."""
    f = FILM[lang]
    v = "".join('<video class="film-%s" controls playsinline preload="none" poster="/panoptes/bilder/film/panoptes-film-%s.webp" width="%d" height="%d" aria-label="%s">'
                '<source src="/panoptes/bilder/film/panoptes-film-%s-web.mp4" type="video/mp4"></video>' % (x, x, w, h, html.escape(f["a"]), x)
                for x, w, h in (("quer", 1280, 720), ("hoch", 720, 1280)))
    return ('  <style>.film{padding:36px 0 8px}.film video{display:block;width:100%%;height:auto;border-radius:18px;background:#05080c}.film .film-hoch{display:none;max-width:420px;margin:0 auto}'
            '.film .fussnote{font-size:.9rem;margin:.8rem 0 0}.film details{font-size:.9rem;margin-top:.4rem}@media(max-width:640px){.film .film-quer{display:none}.film .film-hoch{display:block}}</style>\n'
            '  <section class="film" id="film"><div class="huelle"><div class="abschnitt-kopf"><h2>%s</h2><p>%s</p></div>%s'
            '<p class="fussnote">%s %s <a href="/panoptes/bilder/film/panoptes-film-quer.mp4" download>%s</a> (19 MB) · <a href="/panoptes/bilder/film/panoptes-film-hoch.mp4" download>%s</a> (18 MB)</p>'
            '<details><summary>%s</summary><p>%s</p></details></div></section>\n'
            % (f["h"], f["p"], v, f["n"], f["l"], f["q"], f["k"], f["s"], f["c"]))


def kopf2(t):
    """Neuer Kopf der Produktseite (Entwurf 2). Läuft über die volle Breite und öffnet danach das .wrap für die bisherige Seite."""
    de = t["lang"] == "de"
    k = KOPF2[t["lang"]]
    j = 0 if de else 1
    svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
    o = ['<style>%s</style>' % KOPF2_CSS, '<main class="p2">']
    # 1 Einstieg
    o.append('  <section class="kopfbild"><div class="huelle kopf-raster"><div>')
    o.append('    <span class="marke-klein"><i></i>%s</span><h1>%s</h1><p class="lead2">%s</p>' % (k["marke"], k["h1"], k["lead"]))
    o.append('    <div class="knoepfe"><a class="knopf haupt" href="#start">%s</a><a class="knopf leer" href="#nutzen">%s</a></div>' % (k["k1"], k["k2"]))
    o.append('    <p class="version">%s</p></div>' % (k["version"] % sp("version", VERSION)))
    # VIDEO-NEU: hier später das stumme 10-s-Bildschirmvideo (mit poster=) statt des Foto-Rundgangs.
    o.append('    <div class="buehne"><div class="bildschirm"><div class="flaeche" id="rundgang" aria-live="polite">')
    for n, (src, namen, alts) in enumerate(RUNDGANG):
        o.append('      <img%s src="%s" alt="%s" width="1280" height="720"%s data-reiter="%d">'
                 % (' class="an"' if n == RUNDGANG_START else "", src, html.escape(alts[j]), "" if n == RUNDGANG_START else ' loading="lazy"', n))
    o.append('    </div></div>')
    o.append('    <div class="handy" aria-hidden="true"><img src="%sapp60-start-app-dunkel.webp" alt="" width="540" height="1028" loading="lazy"></div>' % KB)
    o.append('    <div class="reiter" role="tablist" aria-label="%s">%s</div>' % (k["reiter_label"], "".join(
        '<button type="button" role="tab" aria-selected="%s" data-zeige="%d">%s</button>' % ("true" if n == RUNDGANG_START else "false", n, namen[j])
        for n, (src, namen, alts) in enumerate(RUNDGANG))))
    o.append('    <p class="bildnote">%s</p></div>' % k["bildnote"])
    o.append('  </div></section>')
    o.extend(kurz_bereich(t))          # B-6: Kurzfassung + Inhalt
    # 2 Vertrauen
    o.append('  <section class="vertrauen" aria-label="%s"><div class="huelle"><ul>' % k["vertrauen_label"])
    for sym, b, s in k["vertrauen"]:
        o.append('    <li>%s<div><b>%s</b><span>%s</span></div></li>' % (svg % SYM[sym], b, s))
    o.append('  </ul></div></section>')
    o.append(film_bereich(t["lang"]))
    # 3 Nutzen
    o.append('  <section class="nutzen" id="nutzen"><div class="huelle">')
    o.append('    <div class="abschnitt-kopf"><h2>%s</h2><p>%s</p></div>' % (k["nutzen_h"], k["nutzen_lead"]))
    for n, q in enumerate(BLOCK_FOLGE):
        nr, h, vers, punkte, grenze, gross, handy = k["bloecke"][q]
        o.append('    <article class="block%s" id="%s"><div class="text"><span class="etikett">%s</span><h3>%s</h3><p class="versprechen">%s</p><ul>%s</ul>'
                 '<p class="grenze"><b>%s</b> %s</p></div>' % (" rechts" if n % 2 else "", BLOCK_IDS[n], nr, h, vers, "".join("<li>%s</li>" % x for x in punkte), k["gut"], grenze))
        if gross is None:                  # nur Handys nebeneinander (Ablauf mit Beschriftung)
            o.append('      <figure class="handys">%s</figure></article>' % "".join(
                '<div class="handy-schritt"><div class="handy-bild"><img src="%s" alt="%s" width="540" height="1028" loading="lazy"></div><span>%s</span></div>'
                % (src, html.escape(alt), schritt) for src, schritt, alt in handy))
            continue
        bild_g = '<div class="rahmen"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></div>' % (
            gross[0], html.escape(gross[1]), 1180 if "-zu-" in gross[0] else 1280, 664 if "-zu-" in gross[0] else 720)
        if handy:
            hb, hh = (handy[2], handy[3]) if len(handy) > 2 else (540, 1170)
            o.append('      <figure class="doppel">%s<div class="handy-bild"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></div></figure></article>'
                     % (bild_g, handy[0], html.escape(handy[1]), hb, hh))
        else:
            o.append('      <figure>%s</figure></article>' % bild_g)
    o.append('    <p class="kleingedruckt">%s</p>' % k["bildquelle"])
    o.append('  </div></section>')
    # 3b Tacho-Designer (05.12.2026, Panoptes 0.1.43.30): sichtbar oben, Link auf /panoptes/designer/ bzw. /panoptes/en/designer/
    dz = DESIGNER_BAND[t["lang"]]
    o.append('  <style>.dz-band{margin:18px 0 6px}.dz-band a{display:block}.dz-band img{display:block;width:100%;height:auto;border-radius:14px}</style>')
    o.append('  <section class="nutzen" id="tacho-designer"><div class="huelle">')
    o.append('    <div class="abschnitt-kopf"><h2>%s</h2><p>%s</p></div>' % (dz["h"], dz["text"]))
    o.append('    <div class="knoepfe"><a class="knopf haupt" href="%s">%s</a><a class="knopf leer" href="#tacho-neu">%s</a></div>'
             % ("/panoptes/designer/" if de else "/panoptes/en/designer/", dz["k1"], dz["k2"]))
    o.append('    <figure class="dz-band">%s<figcaption class="kleingedruckt">%s</figcaption></figure>'
             % (bild("t30-vorlagen-" + t["lang"], "uebersicht", dz["alt"], "/panoptes/"), dz["note"]))
    o.append('    <p class="kleingedruckt">%s</p>' % dz["ehrlich"])
    o.append('  </div></section>')
    # 4 Sicherheitsnetz
    o.append('  <section class="netz"><div class="huelle"><div class="karte"><div class="zeichen" aria-hidden="true">'
             '<svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>'
             '</div><div><h2>%s</h2><p>%s</p></div></div></div></section>' % (k["netz_h"], k["netz"]))
    # 5 Installation
    o.append('  <section class="start" id="start"><div class="huelle">')
    o.append('    <div class="abschnitt-kopf"><h2>%s</h2><p>%s</p></div>' % (k["start_h"], k["start_lead"]))
    o.append('    <ol class="schritte">%s</ol>' % "".join("<li><h3>%s</h3><p>%s</p></li>" % x for x in k["schritte"]))
    o.append('    <p class="ehrlich">%s</p>' % k["ehrlich"])
    o.append('    <p class="ehrlich">%s</p>' % EINFACH[t["lang"]]["hinweis_dl"])
    o.append('  </div></section>')
    # 6 Schluss
    o.append('  <section class="schluss"><div class="huelle"><h2>%s</h2><p>%s</p>' % (k["schluss_h"], k["schluss"]))
    o.append('    <div class="knoepfe"><a class="knopf haupt" href="#%s" data-umami-event="download-weiter" data-umami-event-quelle="kopf2-schluss">%s</a>'
             '<a class="knopf leer" href="%s" target="_blank" rel="noopener">%s</a></div>' % (t["dl_anker"], k["s1"], WHATSAPP, k["s2"]))
    o.append('    <p class="kleingedruckt">%s</p></div></section>' % k["klein"])
    o.append('</main>')
    o.append(KOPF2_JS % RUNDGANG_START)
    # Danach die bisherige Seite als Nachschlagewerk
    o.append('<div class="wrap p2-detail">')
    o.append('  <h2 id="details" style="margin-top:0">%s</h2><p class="lead">%s</p>' % (k["detail_h"], k["detail_lead"]))
    return "\n".join(o)


# ---------------------------------------------------------------- Tacho-Bereich und Sprungmarken (15.11.2026)
# 20 Designs: Bilder vom echten Renderer (surfmate v0.1.43.7, web/shared/tacho-designs.js + tacho-galerie.js),
# Musterwerte 101 km/h, 34 kW, 64 %, 287 km, D, 14 °C, 14:30, in 350 m rechts. Dateien tg20-<name>-tacho-dunkel.webp.
TG20 = [("klar", "Klar", "Clear"), ("sport", "Sport", "Sport"), ("nacht", "Nacht", "Night"), ("horizont", "Horizont", "Horizon"),
        ("route", "Route", "Route"), ("analog", "Analog", "Analog"), ("retro", "Retro", "Retro"), ("minimal", "Minimal", "Minimal"),
        ("futur", "Futur", "Future"), ("rennen", "Rennen", "Racing"), ("eco", "Eco", "Eco"), ("gross", "Groß & klar", "Big & clear"),
        ("sonne", "Sonne", "Sunlight"), ("karte", "Karte", "Map"), ("abbiegen", "Abbiegen", "Turn"), ("bogen", "Bogen", "Arc"),
        ("saeulen", "Säulen", "Columns"), ("chrono", "Chrono", "Chrono"), ("kacheln", "Kacheln", "Tiles"), ("tunnel", "Tunnel", "Tunnel")]

TACHO2 = {
    "de": {
        "h": "Tacho: 22 Designs, eigener Tacho mit Karte, Kamera beim Blinken",
        "lead": "Panoptes kann im Tacho hinter dem Lenkrad eine eigene Anzeige zeigen. Das geht nur bei Autos, deren Tacho das erlaubt. "
                "Bei allen anderen, auch beim Dolphin Surf, siehst du die Designs nur als Vorschau in Panoptes.",
        "d_h": "20 Designs als Bild",
        "d_text": "Du wählst in Panoptes unter <b>Apps &amp; Display</b> → <b>Display</b> → <b>Was zeigt der Tacho?</b> ein Bild aus. "
                  "„Normal“ holt den BYD-Tacho zurück. Nichts im Tacho blinkt oder pulsiert. Seit 0.1.43.9 gibt es dazu „Kombi“ und „Kasten“ mit Karte, <a href=\"#tacho-karte\">siehe unten</a>.",
        "d_note": "Diese Bilder hat Panoptes selbst gezeichnet, mit Musterwerten am PC: 101 km/h, 64 % Akku, 287 km, in 350 m rechts. Sie sind nicht im Auto aufgenommen. Antippen zeigt ein Bild groß.",
        "alt": "Tacho-Design %s mit Musterwerten: 101 km/h, 34 kW, 64 Prozent Akku, 287 km",
        "g_h": "Deinen eigenen Tacho gestalten",
        "g_text": "Unter <b>Apps &amp; Display</b> → <b>Display</b> → <b>Tacho</b> → <b>Erweitert</b> → <b>Tacho gestalten</b> baust du dir deinen eigenen Tacho.",
        "g": ["<b>Frei platzieren:</b> Du schiebst jedes Teil mit dem Finger dorthin, wo du es willst. An der grünen Ecke ziehst du es größer.",
              "<b>Teile zur Auswahl:</b> ein Rundinstrument (Tempo, Leistung oder Akku), eine große Zahl, ein Balken, dazu Gang, Navi-Pfeil und Uhr. Seit 0.1.43.9 auch „Karte“ und „App-Fenster“.",
              "<b>Farben und Hintergrund:</b> Farbe für jedes Teil, als Hintergrund eine Farbe, ein Verlauf oder ein kleines eigenes Bild.",
              "<b>Start:</b> leer oder mit einem der 20 Designs als Vorlage.",
              "<b>Als Datei sichern:</b> Du speicherst deinen Tacho als Datei und lädst ihn später wieder, auch auf einem anderen Auto.",
              "<b>Sicher:</b> Die Geschwindigkeit ist immer drauf. Zu blasse Farben macht Panoptes selbst kräftiger. Bearbeiten geht nur im Stand."],
        "g_ehrlich": "<b>Ehrlich:</b> Am Auto noch nicht geprüft sind die Lesbarkeit der Schrift im Tacho und das Sichern als Datei im Browser des Autos.",
        "g_designer": "<b>Neu: <a href=\"designer/\">Tacho-Designer im Browser</a>.</b> Am PC oder Handy gestalten, mit Beispielfahrt durch Graz, dann per QR-Code oder Link an Panoptes schicken oder als Datei sichern. Ohne Konto, ohne Server. In Panoptes geht es auch umgekehrt: <b>Design teilen</b> zeigt einen QR-Code, am anderen Auto lädst du ihn unter <b>Design aus Galerie laden</b>.",
        "teilen_alt": "Panoptes, Tacho gestalten, Design teilen: QR-Code und Link mit dem Design, Knopf Link kopieren. Aufnahme aus dem Emulator",
        "teilen_cap": "„Design teilen“ in Panoptes 0.1.43.30: Das Design steckt im Link, es wird nichts hochgeladen. Aufnahme aus dem Emulator, nicht aus einem Auto.",
        "n30_h": "Navi, Blitzer und Wächter im Tacho <span class=\"bald\">neu in 0.1.43.30</span>",
        "n30_text": "Drei neue Teile für den Tacho. Du findest sie in den Galerie-Designs und baust sie im Editor oder im Tacho-Designer selbst ein.",
        "n30": ["<b>Navi aus Google Maps und Waze:</b> Abbiegepfeil, Entfernung und Straßenname im Panoptes-Tacho, am Fahrerdisplay und am Bildschirm in der Mitte. Ein Tempolimit kommt nur mit, wenn Maps oder Waze es selbst meldet. Die eigene Panoptes-Navigation hat Vorrang. Ab Werk aus: <b>Display</b> → <b>Tacho</b> → <b>Navi im Tacho</b>.",
                "<b>Blitzer im Tacho:</b> nur während einer Blitzer-Warnung und nur, wenn die Blitzer-Warnung selbst eingeschaltet ist. Es gelten dieselben Regeln: nur in Österreich, Daten von OpenStreetMap. Ab Werk aus.",
                "<b>Wächter-Meldung:</b> Nach dem Parken zeigt der Tacho in P „2 Aufnahmen – während du weg warst“, auf Wunsch mit „Abschreckung lief“.",
                "<b>Beschriftungen in deiner Sprache:</b> Die Wörter im Tacho-Bild folgen der eingestellten Sprache."],
        "n30_bilder": [("t30-navi", "tacho", "Galerie-Design Navi mit Beispieldaten: in 200 m rechts in die Grazer Straße, Limit 50, Blitzer in 350 m"),
                       ("t30-waechter", "tacho", "Eigenes Design mit Kamera-Feld und Wächter-Meldung, Beispieldaten: 2 Aufnahmen während du weg warst, Abschreckung lief, Gang P"),
                       ("t30-einstellungen", "display", "Display, Tacho: Schalter Navi im Tacho (Google Maps, Waze) und Blitzer im Tacho, ab Werk aus")],
        "n30_note": "Beispieldaten: Die Tacho-Bilder hat das Tacho-Programm von Panoptes 0.1.43.30 am PC gezeichnet, das Einstellungsbild stammt aus dem Emulator. Nichts davon ist in einem Auto aufgenommen.",
        "m_h": "Karte und App-Fenster im Tacho <span class=\"bald\">neu in 0.1.43.9</span>",
        "m_text": "Im eigenen Tacho gibt es zwei neue Teile. Du baust sie im freien Editor selbst ein, oder du nimmst die Designs „Kombi“ und „Kasten“.",
        "m": ["<b>Karte:</b> Der Kasten zeigt eine echte Straßenkarte mit der Route der Panoptes-Navigation, wahlweise in Fahrtrichtung oder mit Norden oben.",
              "<b>Kartenquelle:</b> Du wählst sie in Panoptes selbst. Ohne gewählte Quelle geht nichts ins Netz, dann bleibt der Kasten ohne Straßenkarte.",
              "<b>Datenmenge:</b> Wir rechnen beim Fahren mit etwa 5 bis 15 MB pro Stunde, auf bekannten Wegen mit weniger.",
              "<b>App-Fenster:</b> Eine App, zum Beispiel Google Maps, läuft im Kasten, dein Design bleibt drumherum. Während der Fahrt gehen nur Navi-Apps.",
              "<b>Kann mein Tacho das?</b> Ob dein Tacho App-Fenster zulässt, zeigt der erste Start, oder du prüfst es mit „Was kann mein Tacho?“. Kann er es nicht, bleibt der Kasten leer."],
        "m_bilder": [("tk-osm", "Eigenes Design mit Karte in 0.1.43.10: 48 km/h, Gang D, 286 km, 72 %, alles Musterwerte. Kartendaten © OpenStreetMap."),
                     ("tk-kombi", "Design „Kombi“ mit Karte in Fahrtrichtung, Musterwerte 48 km/h, 72 % Akku, 286 km. Kartendaten © OpenStreetMap."),
                     ("tk-eigenes", "Eigenes Design mit Karte, Norden oben, Musterwerte. Kartendaten © OpenStreetMap.")],
        "m_note": "Echte Bildschirmfotos aus dem Emulator, teils mit Musterdaten, nicht aus einem Auto.",
        "m_ehrlich": "<b>Ehrlich:</b> Karte und App-Fenster sind noch an keinem echten Tacho gelaufen. Ob BYD das App-Fenster zulässt und ob jede App im Tacho startet, zeigt erst dein Auto. Beim Dolphin Surf gibt es eigene Tacho-Designs nur als Vorschau.",
        "k_h": "Kamera im Tacho beim Blinken",
        "k_text": "Wenn du blinkst, kann der Tacho das Bild der Seitenkamera zeigen, links oder rechts. Kurz nach dem Blinken ist es wieder weg. "
                  "Ab Werk ist das aus. Du schaltest es unter <b>Display</b> → <b>Tacho</b> → <b>Kamera &amp; Video im Tacho</b> ein, im Stand.",
        "k": ["Beim Warnblinker und im Rückwärtsgang kommt kein Seitenbild.",
              "Beim Rückwärtsfahren zeigt der Tacho das Heckbild nur, wenn du vorher bestätigst, dass dein Tacho dabei kein eigenes BYD-Bild zeigt.",
              "Rundumsicht nur in P. Ein Video nur in P bei 0 km/h, ohne Ton.",
              "Das alles geht nur bei Autos, deren Tacho Panoptes-Anzeigen erlaubt."],
        "k_surf": "<b>Dolphin Surf:</b> Hier gibt es den Seitenblick beim Blinken auf dem Bildschirm in der Mitte. Du schaltest ihn im Launcher ein.",
        "k_ehrlich": "<b>Ehrlich:</b> Wo genau das Kamerabild im Tacho sitzt, haben wir am Auto noch nicht angesehen.",
        "n_h": "Navi und Apps auf dem Tacho",
        "b_h": "Launcher und Bildschirm sperren",
        "kopieren": "Link zu diesem Abschnitt kopieren", "kopiert": "Link kopiert",
    },
    "en": {
        "h": "Cluster: 22 designs, your own cluster with a map, camera when indicating",
        "lead": "Panoptes can show its own display in the instrument cluster behind the steering wheel. This only works on cars whose cluster allows it. "
                "On all other cars, including the Dolphin Surf, you only see the designs as a preview in Panoptes.",
        "d_h": "20 designs as pictures",
        "d_text": "In Panoptes, go to <b>Apps &amp; display</b> → <b>Display</b> → <b>What does the cluster show?</b> and pick a picture. "
                  "“Normal” brings back the BYD cluster. Nothing in the cluster flashes or pulses. Since 0.1.43.9 there are also “Kombi” and “Kasten” with a map, <a href=\"#tacho-karte\">see below</a>.",
        "d_note": "Panoptes drew these pictures itself, with sample values on a PC: 101 km/h, 64 % battery, 287 km, turn right in 350 m. They were not taken in a car. Tap a picture to see it large.",
        "alt": "Cluster design %s with sample values: 101 km/h, 34 kW, 64 percent battery, 287 km",
        "g_h": "Design your own cluster",
        "g_text": "Under <b>Apps &amp; display</b> → <b>Display</b> → <b>Cluster</b> → <b>Advanced</b> → <b>Design cluster</b> you build your own cluster.",
        "g": ["<b>Place freely:</b> drag each part with your finger to where you want it. Pull the green corner to make it bigger.",
              "<b>Parts to choose from:</b> a round gauge (speed, power or battery), a large number, a bar, plus gear, navigation arrow and clock. Since 0.1.43.9 also “Map” and “App window”.",
              "<b>Colours and background:</b> a colour for each part, and as background a colour, a gradient or a small picture of your own.",
              "<b>Start:</b> empty or with one of the 20 designs as a template.",
              "<b>Save as a file:</b> save your cluster as a file and load it again later, also on another car.",
              "<b>Safe:</b> the speed is always shown. Colours that are too pale are made stronger by Panoptes. Editing only works when parked."],
        "g_ehrlich": "<b>Honestly:</b> not yet checked in the car are how readable the text is in the cluster and saving as a file in the car's browser.",
        "g_designer": "<b>New: <a href=\"designer/\">cluster designer in your browser</a>.</b> Design on a PC or phone, with a sample drive through Graz, then send it to Panoptes by QR code or link, or save it as a file. No account, no server. Panoptes also works the other way round: <b>Share design</b> shows a QR code, and on the other car you load it under <b>Load design from gallery</b>.",
        "teilen_alt": "Panoptes, design cluster, share design: QR code and link with the design, button Copy link. Taken in the emulator",
        "teilen_cap": "“Share design” in Panoptes 0.1.43.30: the design is inside the link, nothing is uploaded. Taken in the emulator, not in a car.",
        "n30_h": "Navigation, speed cameras and guard in the cluster <span class=\"bald\">new in 0.1.43.30</span>",
        "n30_text": "Three new parts for the cluster. You find them in the gallery designs and can add them yourself in the editor or in the cluster designer.",
        "n30": ["<b>Navigation from Google Maps and Waze:</b> turn arrow, distance and street name in the Panoptes cluster, on the driver display and on the centre screen. A speed limit only comes along if Maps or Waze report it themselves. Panoptes' own navigation takes priority. Off by default: <b>Display</b> → <b>Cluster</b> → <b>Navigation in the instrument view</b>.",
                "<b>Speed cameras in the cluster:</b> only during a speed camera warning and only if the speed camera warning itself is switched on. The same rules apply: Austria only, data from OpenStreetMap. Off by default.",
                "<b>Guard message:</b> after parking, the cluster shows in P “2 recordings – while you were away”, optionally with “Deterrent ran”.",
                "<b>Labels in your language:</b> the words in the cluster picture follow the language you have set."],
        "n30_bilder": [("t30-navi", "tacho", "Gallery design Navigation with sample data: turn right into Grazer Straße in 250 m, limit 50, speed camera in 350 m"),
                       ("t30-waechter", "tacho", "Own design with camera field and guard message, sample data: 2 recordings while you were away, deterrent ran, gear P"),
                       ("t30-einstellungen", "display", "Display, cluster: switches Navigation in the instrument view (Google Maps, Waze) and Show speed cameras, off by default")],
        "n30_note": "Sample data: the cluster pictures were drawn by the cluster code of Panoptes 0.1.43.30 on a PC, the settings picture comes from the emulator. None of it was taken in a car.",
        "m_h": "Map and app window in the cluster <span class=\"bald\">new in 0.1.43.9</span>",
        "m_text": "Your own cluster has two new parts. You add them yourself in the free editor, or you take the designs “Kombi” and “Kasten”.",
        "m": ["<b>Map:</b> the box shows a real street map with the route of the Panoptes navigation, in driving direction or with north up.",
              "<b>Map source:</b> you choose it yourself in Panoptes. Without a chosen source nothing goes to the internet, and the box stays without a street map.",
              "<b>Data:</b> while driving we expect about 5 to 15 MB per hour, less on known roads.",
              "<b>App window:</b> an app, for example Google Maps, runs in the box, your design stays around it. While driving only navigation apps work.",
              "<b>Can my cluster do it?</b> Whether your cluster allows app windows shows at the first start, or check it with “What can my cluster do?”. If it cannot, the box stays empty."],
        "m_bilder": [("tk-osm", "Own design with the map in 0.1.43.10: 48 km/h, gear D, 286 km, 72 %, all sample values. Map data © OpenStreetMap."),
                     ("tk-kombi", "Design “Kombi” with the map in driving direction, sample values 48 km/h, 72 % battery, 286 km. Map data © OpenStreetMap."),
                     ("tk-eigenes", "Own design with the map, north up, sample values. Map data © OpenStreetMap.")],
        "m_note": "Real screenshots from the emulator, partly with sample data, not from a car.",
        "m_ehrlich": "<b>Honestly:</b> map and app window have not yet run on a real cluster. Whether BYD allows the app window and whether every app starts in the cluster, only your car will show. On the Dolphin Surf your own cluster designs are only a preview.",
        "k_h": "Camera in the cluster when indicating",
        "k_text": "When you indicate, the cluster can show the picture of the side camera, left or right. Shortly after indicating it is gone again. "
                  "By default this is off. Switch it on under <b>Display</b> → <b>Cluster</b> → <b>Camera &amp; video in the cluster</b>, when parked.",
        "k": ["With the hazard lights and in reverse there is no side picture.",
              "When reversing, the cluster only shows the rear picture if you have confirmed that your cluster does not show its own BYD picture then.",
              "Surround view only in P. A video only in P at 0 km/h, without sound.",
              "All of this only works on cars whose cluster allows Panoptes displays."],
        "k_surf": "<b>Dolphin Surf:</b> here you get the side view when indicating on the centre screen. You switch it on in the launcher.",
        "k_ehrlich": "<b>Honestly:</b> we have not yet looked in the car at where exactly the camera picture sits in the cluster.",
        "n_h": "Navigation and apps in the cluster",
        "b_h": "Launcher and screen lock",
        "kopieren": "Copy link to this section", "kopiert": "Link copied",
    },
}

# Sprungmarken: kurze deutsche Namen auf beiden Sprachen; alte Marken leiten weiter.
MARKEN_ALIAS = {"tacho-launcher": "tacho", "tacho-test": "navi", "community": "whatsapp", "fernzugang": "handy",
                "hilfe": "fragen", "anleitung": "schritte", "kamera": "kameras", "designs": "tacho-designs", "karte": "tacho-karte", "app-fenster": "tacho-karte", "einfach": "einfach-installieren", "ohne-pc": "einfach-installieren"}
MARKEN_KNOPF = ["neu", "einfach-installieren", "nur-launcher", "einfach-hakt", "details", "fuer-mich", "whatsapp", "funktionen", "alle-funktionen", "camping", "tacho", "tacho-designs", "home-assistant", "wunschliste",
                "tacho-gestalten", "tacho-karte", "tacho-kamera", "navi", "bildschirm", "bilder", "brauchst", "installieren", "install",
                "schritte", "fragen", "datenschutz", "zusammenhang", "stand", "hinweise", "nutzen", "start",
                "waechter", "laden", "launcher", "handy", "funktionen-start", "steuerung", "kameras", "fahrten", "regeln",
                "apps-display", "einstellungen"]
BLOCK_IDS = ["launcher", "handy", "waechter", "laden"]
BLOCK_FOLGE = [2, 3, 0, 1]     # Index in k["bloecke"] (dort steht Wächter, Laden, Launcher, Handy)
GRUPPEN_IDS = ["funktionen-start", "steuerung", "kameras", "fahrten", "regeln", "apps-display", "einstellungen"]

MARKEN_CSS = ("<style>[id]{scroll-margin-top:96px}"
              ".mk-knopf{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;margin-left:6px;padding:0;"
              "border:0;border-radius:8px;background:transparent;color:var(--mut,#8a99a8);cursor:pointer;vertical-align:middle;opacity:.7}"
              ".mk-knopf:hover,.mk-knopf:focus-visible{opacity:1;background:var(--panel-2,rgba(127,127,127,.15))}"
              ".mk-knopf svg{width:18px;height:18px}.mk-ok{font-size:14px;font-weight:600;color:var(--accent-2,#7fe3c4);margin-left:4px;vertical-align:middle}"
              ".tg20{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px;margin:12px 0}"
              ".tg20 figure{margin:0}.tg20 a{display:block}.tg20 img{display:block;width:100%;height:auto;border-radius:10px}"
              ".tg20 figcaption{font-size:15px;font-weight:600;margin-top:5px}"
              "</style>")

MARKEN_JS = """<script>(function(){
var A=%s, T=%s;
var I='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>';
function oeffne(e){for(var d=e;d;d=d.parentElement){if(d.tagName==='DETAILS')d.open=true;}}
function geh(){var h=location.hash.slice(1);if(!h)return;try{h=decodeURIComponent(h);}catch(x){}
  var id=A[h]||h,e=document.getElementById(id);if(!e)return;oeffne(e);
  if(id!==h&&history.replaceState)history.replaceState(null,'','#'+id);
  setTimeout(function(){e.scrollIntoView();},0);}
function kopiere(t,ok,nein){if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,nein);return;}
  var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();
  var g=false;try{g=document.execCommand('copy');}catch(x){}document.body.removeChild(a);g?ok():nein();}
[].forEach.call(document.querySelectorAll('[data-mk]'),function(e){
  var z=/^H[23]$/.test(e.tagName)?e:e.querySelector('summary,h2,h3');if(!z)return;
  var b=document.createElement('button');b.type='button';b.className='mk-knopf';b.title=T.k;b.setAttribute('aria-label',T.k);b.innerHTML=I;
  b.addEventListener('click',function(v){v.preventDefault();v.stopPropagation();
    var url=location.origin+location.pathname+'#'+e.id;
    kopiere(url,function(){var s=document.createElement('span');s.className='mk-ok';s.setAttribute('role','status');s.textContent=T.ok;b.after(s);setTimeout(function(){s.remove();},2200);},
      function(){location.hash=e.id;});});
  z.appendChild(b);});
window.addEventListener('hashchange',geh);
if(location.hash)geh();
})();</script>"""


# ---------------------------------------------------------------- Einfache Installation mit der Handy-App (15.11.2026, Handy 0.5.0)
# Bilder: Emulator-Aufnahmen aus installer-bilder/ (ei*-handy = Handy, eil4..eil9-display = Autobildschirm im Emulator).
EINFACH = {
    "de": {
        "h": "Einfache Installation, ohne PC <span class=\"bald\">Beta</span>",
        "lead": "Mit einem Android-Handy bringst du Panoptes und den Launcher ins Auto, ganz ohne PC. Das macht die Handy-App ab 0.5.0 mit „Ins Auto installieren“.",
        "warn": "<b>Ganz neu:</b> Am echten Auto haben wir das mit dem Handy noch nicht ausprobiert. Nur am eigenen Auto, auf eigenes Risiko. "
                "Hast du es probiert? Sag uns über die <a href=\"/#wunsch\">Wunsch-Box</a> oder die <a href=\"%s\" target=\"_blank\" rel=\"noopener\">WhatsApp-Gruppe</a>, "
                "ob es geklappt hat und welches Auto du hast.",
        "iphone": "<b>Nur mit Android-Handy.</b> Mit dem iPhone geht das nicht. Dort bleibt der Weg mit dem PC, weiter unten bei „Herunterladen und installieren“.",
        "brauch_h": "Das brauchst du",
        "brauch": ["Ein Android-Handy mit der <a href=\"/app/\">Panoptes-App</a> ab 0.5.0.",
                   "Etwa 15 Minuten im stehenden Auto, der Bildschirm im Auto ist an.",
                   "Mobile Daten am Handy. Die Apps sind zusammen etwa 90 MB groß."],
        "start": ("Los geht's", "Öffne die Panoptes-App am Handy und tippe auf „Ins Auto installieren“. Später findest du das unter Einstellungen.",
                  [("ei01", "handy", "Handy-App: Knopf Ins Auto installieren")]),
        "schritte": [
            ("Entwickler-Freigabe am Auto", "Schalte am Auto im Entwickler-Menü „Wireless ADB“ ein. Wie du dorthin kommst, steht für dein Modell in der <a href=\"/guide\">Anleitung</a>.",
             [("ei02", "handy", "Schritt 1 von 6: Entwickler-Freigabe am Auto einschalten")]),
            ("Handy und Auto ins selbe WLAN", "Verbinde das Handy mit dem WLAN des Autos, oder das Auto mit dem Hotspot deines Handys. Dann tippst du auf „Weiter“.",
             [("ei03", "handy", "Schritt 2 von 6: Handy und Auto ins selbe WLAN")]),
            ("Auto finden und am Auto bestätigen", "Die App sucht dein Auto von selbst. Beim ersten Mal fragt das Auto „USB-Debugging zulassen?“. "
             "Setze am Bildschirm im Auto den Haken bei „Immer von diesem Computer zulassen“ und tippe auf „Zulassen“.",
             [("ei04", "handy", "Schritt 3 von 6: Die App sucht das Auto im WLAN"), ("ei05", "handy", "Schritt 3 von 6: Jetzt am Auto bestätigen")]),
            ("Auswählen", "Wähle „Panoptes und Launcher“ (empfohlen), „Nur Launcher“ oder „Nur Panoptes“ und tippe auf „Laden und installieren“.",
             [("ei06", "handy", "Schritt 4 von 6: Was soll aufs Auto? Panoptes und Launcher, nur Launcher oder nur Panoptes")]),
            ("Laden, prüfen, installieren", "Die App lädt die Apps, prüft, dass sie echt sind, und bringt sie ins Auto. Ist eine Datei nicht echt, installiert sie nichts. "
             "Lass das Auto an und das Handy in der Nähe.",
             [("ei07a", "handy", "Schritt 5 von 6: Panoptes wird geladen"), ("ei07b", "handy", "Schritt 5 von 6: Panoptes wird ins Auto übertragen, der Launcher ist echt"),
              ("ei07c", "handy", "Schritt 5 von 6: Panoptes ist im Auto, der Launcher wird übertragen")]),
            ("Fertig: am Auto einrichten", "Öffne Panoptes am Bildschirm im Auto. Kurze Schritte führen dich durch das Nötigste. "
             "Wenn Panoptes fragt, erlaubst du am Auto die Anzeige über anderen Apps und den Autostart. Fragt Android wieder „USB-Debugging zulassen?“, "
             "setze den Haken bei „Immer zulassen“: Diesmal ist Panoptes selbst der „Computer“. Zum Schluss den Launcher als Startbildschirm: "
             "im Launcher „Einstellungen“ → „Als Startbildschirm einrichten“ → „Einschalten“.",
             [("ei08o", "handy", "Schritt 6 von 6: Fertig, Panoptes und Launcher sind im Auto"), ("ei08u", "handy", "Schritt 6 von 6: Launcher als Startbildschirm einrichten"),
              ("eil5", "display", "Autobildschirm im Emulator: Launcher-Einstellungen mit Als Startbildschirm einrichten"),
              ("eil7", "display", "Autobildschirm im Emulator: Panoptes Launcher als Startbildschirm einschalten")]),
        ],
        "danach": "Updates kommen danach von selbst. Zurück zu BYD geht es jederzeit mit „Alles zurück auf BYD“.",
        "l_h": "Nur den Launcher installieren",
        "l_lead": "Der Launcher läuft auch ohne Panoptes und hält sich selbst aktuell. Mach zuerst die Schritte 1 bis 3 wie oben.",
        "l": [("Wähle „Nur Launcher“ und tippe auf „Laden und installieren“.", [("eil1", "handy", "Nur Launcher ausgewählt")]),
              ("Die App lädt den Launcher, prüft ihn und bringt ihn ins Auto. Das dauert nur kurz.",
               [("eil2a", "handy", "Der Launcher wird geladen"), ("eil2b", "handy", "Der Launcher wird ins Auto übertragen")]),
              ("Bei „Fertig“ öffnest du den Panoptes Launcher am Bildschirm im Auto.",
               [("eil3", "handy", "Fertig: Panoptes Launcher ist im Auto"), ("eil4", "display", "Autobildschirm im Emulator: Panoptes Launcher ist offen")]),
              ("Tippe dort auf „Einstellungen“ und ganz oben auf „Als Startbildschirm einrichten“. Ohne Panoptes fragt der Launcher „Stehst du?“: Tippe im Stand auf „Ja, ich stehe“.",
               [("eil5", "display", "Autobildschirm im Emulator: Launcher-Einstellungen"), ("eil6", "display", "Autobildschirm im Emulator: Frage Stehst du?")]),
              ("Tippe auf „Einschalten“ und im Hinweis auf „OK“. Android zeigt dann die Auswahl der Start-App: Tippe auf „Panoptes Launcher“.",
               [("eil7", "display", "Autobildschirm im Emulator: Einschalten"), ("eil8", "display", "Autobildschirm im Emulator: Hinweis mit OK"),
                ("eil9", "display", "Autobildschirm im Emulator: Auswahl der Start-App mit Panoptes Launcher")]),
              ("Den Musiktitel erlaubst du bei Bedarf am Auto mit „Zugriff erlauben“.", [])],
        "f_h": "Wenn etwas hakt",
        "f": ["<b>„Auto nicht gefunden“:</b> Ist „Wireless ADB“ am Auto an? Sind Handy und Auto im selben WLAN? Sonst tippst du die Adresse des Autos in der App selbst ein. Du siehst sie am Auto in den WLAN-Einstellungen oder am Handy in der Liste der Hotspot-Geräte.",
              "<b>„Am Auto nicht bestätigt“:</b> Tippe am Bildschirm im Auto auf „Zulassen“. Kam keine Frage, schalte „Wireless ADB“ aus und wieder ein.",
              "<b>„Kein Internet am Handy“:</b> Schalte die mobilen Daten ein. Schon geladene Apps bleiben am Handy und müssen nicht neu geladen werden.",
              "<b>„Die Datei ist nicht echt“:</b> Zu deiner Sicherheit wird dann nichts installiert. Versuche es einfach später noch einmal."],
        "f_bild": [("ei90", "handy", "Auto nicht gefunden: Adresse selbst eingeben")],
        "note": "Die Bilder kommen aus dem Emulator, nicht aus einem echten Auto. Das Bild „Jetzt am Auto bestätigen“ ist nachgestellt. "
                "Bei der Auswahl der Start-App steht im Auto statt „Pixel Launcher“ der BYD-Startbildschirm.",
        "auf": "Was du brauchst und alle Schritte mit Bildern",
        "hinweis_dl": "<b>Neu, ohne PC:</b> Mit einem Android-Handy geht es jetzt einfacher, siehe <a href=\"#einfach-installieren\">Einfache Installation (Beta)</a>. "
                      "Der Weg mit dem PC steht hier darunter und bleibt.",
        "schritt": "Schritt %d von 6",
    },
    "en": {
        "h": "Easy installation, without a PC <span class=\"bald\">beta</span>",
        "lead": "With an Android phone you bring Panoptes and the launcher into the car, without a PC. The phone app does this from 0.5.0 with “Install in the car”.",
        "warn": "<b>Brand new:</b> we have not yet tried this with a phone on a real car. Only on your own car, at your own risk. "
                "Have you tried it? Tell us through the <a href=\"/en/#wunsch\">wish box</a> or the <a href=\"%s\" target=\"_blank\" rel=\"noopener\">WhatsApp group</a> "
                "whether it worked and which car you have.",
        "iphone": "<b>Android phones only.</b> This does not work with an iPhone. There the way with a PC stays, further down under “Download and install”.",
        "brauch_h": "What you need",
        "brauch": ["An Android phone with the <a href=\"/app/en/\">Panoptes app</a> 0.5.0 or newer.",
                   "About 15 minutes in the parked car, with the car screen switched on.",
                   "Mobile data on the phone. The apps are about 90 MB together."],
        "start": ("Let's go", "Open the Panoptes app on your phone and tap “Install in the car”. Later you find this under Settings.",
                  [("ei01", "handy", "Phone app: Install in the car button (in German)")]),
        "schritte": [
            ("Developer access in the car", "In the car, switch on “Wireless ADB” in the developer menu. How to get there for your model is in the <a href=\"/en/guide.html\">guide</a>.",
             [("ei02", "handy", "Step 1 of 6: switch on developer access in the car (in German)")]),
            ("Phone and car on the same Wi-Fi", "Connect the phone to the car's Wi-Fi, or the car to your phone's hotspot. Then tap “Next”.",
             [("ei03", "handy", "Step 2 of 6: phone and car in the same Wi-Fi (in German)")]),
            ("Find the car and confirm in the car", "The app looks for your car by itself. The first time, the car asks “Allow USB debugging?”. "
             "On the car screen, tick “Always allow from this computer” and tap “Allow”.",
             [("ei04", "handy", "Step 3 of 6: the app looks for the car in the Wi-Fi (in German)"), ("ei05", "handy", "Step 3 of 6: now confirm in the car (in German)")]),
            ("Choose", "Choose “Panoptes and launcher” (recommended), “Launcher only” or “Panoptes only” and tap “Download and install”.",
             [("ei06", "handy", "Step 4 of 6: what goes into the car? (in German)")]),
            ("Download, check, install", "The app downloads the apps, checks that they are genuine and brings them into the car. If a file is not genuine, nothing is installed. "
             "Keep the car on and the phone close by.",
             [("ei07a", "handy", "Step 5 of 6: Panoptes is downloading (in German)"), ("ei07b", "handy", "Step 5 of 6: Panoptes is being transferred to the car (in German)"),
              ("ei07c", "handy", "Step 5 of 6: Panoptes is in the car (in German)")]),
            ("Done: set up in the car", "Open Panoptes on the car screen. Short steps guide you through what is needed. "
             "When Panoptes asks, allow display over other apps and autostart in the car. If Android asks “Allow USB debugging?” again, "
             "tick “Always allow”: this time Panoptes itself is the “computer”. Finally the launcher as home screen: "
             "in the launcher “Settings” → “Set up as home screen” → “Switch on”.",
             [("ei08o", "handy", "Step 6 of 6: done, Panoptes and launcher are in the car (in German)"), ("ei08u", "handy", "Step 6 of 6: set up the launcher as home screen (in German)"),
              ("eil5", "display", "Car screen in the emulator: launcher settings (in German)"),
              ("eil7", "display", "Car screen in the emulator: switch on the Panoptes launcher as home screen (in German)")]),
        ],
        "danach": "Updates then come by themselves. You can go back to BYD at any time with “Everything back to BYD”.",
        "l_h": "Install the launcher only",
        "l_lead": "The launcher also runs without Panoptes and keeps itself up to date. First do steps 1 to 3 as above.",
        "l": [("Choose “Launcher only” and tap “Download and install”.", [("eil1", "handy", "Launcher only selected (in German)")]),
              ("The app downloads the launcher, checks it and brings it into the car. This only takes a moment.",
               [("eil2a", "handy", "The launcher is downloading (in German)"), ("eil2b", "handy", "The launcher is being transferred (in German)")]),
              ("At “Done”, open the Panoptes launcher on the car screen.",
               [("eil3", "handy", "Done: the Panoptes launcher is in the car (in German)"), ("eil4", "display", "Car screen in the emulator: the launcher is open (in German)")]),
              ("Tap “Settings” there and at the top “Set up as home screen”. Without Panoptes the launcher first asks “Are you parked?”: confirm it while parked.",
               [("eil5", "display", "Car screen in the emulator: launcher settings (in German)"), ("eil6", "display", "Car screen in the emulator: question Are you parked? (in German)")]),
              ("Tap “Switch on” and “OK” in the notice. Android then shows the choice of home app: tap “Panoptes Launcher”.",
               [("eil7", "display", "Car screen in the emulator: switch on (in German)"), ("eil8", "display", "Car screen in the emulator: notice with OK (in German)"),
                ("eil9", "display", "Car screen in the emulator: choice of home app with Panoptes Launcher (in German)")]),
              ("If you want the music title, allow it in the car with “Allow access”.", [])],
        "f_h": "If something goes wrong",
        "f": ["<b>“Car not found”:</b> is “Wireless ADB” on in the car? Are phone and car in the same Wi-Fi? Otherwise type the car's address into the app yourself. You see it in the car's Wi-Fi settings or on the phone in the list of hotspot devices.",
              "<b>“Not confirmed in the car”:</b> tap “Allow” on the car screen. If no question came, switch “Wireless ADB” off and on again.",
              "<b>“No internet on the phone”:</b> switch on mobile data. Apps already downloaded stay on the phone and need not be downloaded again.",
              "<b>“The file is not genuine”:</b> for your safety nothing is installed then. Simply try again later."],
        "f_bild": [("ei90", "handy", "Car not found: enter the address yourself (in German)")],
        "note": "The pictures come from the emulator, not from a real car, with the app in German. The picture “Now confirm in the car” is re-created. "
                "In the car, the choice of home app shows the BYD home screen instead of “Pixel Launcher”.",
        "auf": "What you need and all steps with pictures",
        "hinweis_dl": "<b>New, without a PC:</b> with an Android phone it is now easier, see <a href=\"#einfach-installieren\">Easy installation (beta)</a>. "
                      "The way with a PC is below and stays.",
        "schritt": "Step %d of 6",
    },
}

EINFACH_CSS = ("<style>.ei-schritte{list-style:none;padding:0;margin:14px 0}.ei-schritte>li{margin:0 0 22px}"
               ".ei-schritte h3{margin:0 0 4px}.ei-bilder{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0 0;align-items:flex-start}"
               ".ei-bilder a{display:block}.ei-bilder img{display:block;height:auto;border-radius:10px}"
               ".ei-bilder .hoch img{width:170px}.ei-bilder .breit img{width:min(100%,420px)}"
               "@media (max-width:560px){.ei-bilder .hoch img{width:calc((100vw - 52px)/2)}.ei-bilder .breit img{width:100%}}"
               "</style>")


def einfach_bilder(bilder, p):
    if not bilder:
        return ""
    return '<div class="ei-bilder">%s</div>' % "".join(
        bild(n, a, alt, p, klasse="hoch" if a == "handy" else "breit") for n, a, alt in bilder)


def einfach_bereich(t, p):
    g = EINFACH[t["lang"]]
    o = [EINFACH_CSS, '  <h2 id="einfach-installieren">%s</h2><p class="lead">%s</p>' % (g["h"], g["lead"])]
    o.append('  <div class="bd-hinweis warn"><p>%s</p></div>' % (g["warn"] % WHATSAPP))
    o.append('  <div class="bd-hinweis"><p>%s</p></div>' % g["iphone"])
    o.append('  <details class="bd-auf" id="einfach-schritte"><summary>%s</summary>' % g["auf"])
    o.append('  <h3>%s</h3><ul class="liste">%s</ul>' % (g["brauch_h"], "".join("<li>%s</li>" % x for x in g["brauch"])))
    o.append('  <ol class="ei-schritte">')
    h, txt, b = g["start"]
    o.append('    <li><h3>%s</h3><p>%s</p>%s</li>' % (h, txt, einfach_bilder(b, p)))
    for i, (h, txt, b) in enumerate(g["schritte"], 1):
        o.append('    <li><h3>%s: %s</h3><p>%s</p>%s</li>' % (g["schritt"] % i, h, txt, einfach_bilder(b, p)))
    o.append('  </ol><p>%s</p></details>' % g["danach"])
    o.append('  <details class="bd-auf" id="nur-launcher"><summary>%s</summary><p>%s</p><ol class="ei-schritte">%s</ol></details>'
             % (g["l_h"], g["l_lead"], "".join('<li><p>%s</p>%s</li>' % (txt, einfach_bilder(b, p)) for txt, b in g["l"])))
    o.append('  <details class="bd-auf" id="einfach-hakt"><summary>%s</summary><ul class="liste">%s</ul>%s</details>'
             % (g["f_h"], "".join("<li>%s</li>" % x for x in g["f"]), einfach_bilder(g["f_bild"], p)))
    o.append('  <p class="bd-muted" style="font-size:15px">%s</p>' % g["note"])
    return o


# Abschnitt „Panoptes in Home Assistant“ (03.12.2026, Alfred): Ladekosten/Ersparnis/Wochenverbrauch ab HA 0.4.1, Vorheizen+Entfrosten ab App 0.1.43.28; Fahrzeugbild erst mit HA 0.4.2
HACS_LINK = "https://my.home-assistant.io/redirect/hacs_repository/?owner=samuelvoltarius&repository=panoptes-homeassistant&category=integration"
HA_ABSCHNITT = {
    "de": {
        "h": "Panoptes in Home Assistant",
        "lead": "Mit der Home-Assistant-Integration siehst du dein Auto in deinem Smart Home: Ladestand, Reichweite, Kilometerstand, Reifendruck, Türen, Fenster und Schloss, Laden, die 12-V-Batterie, den Wächter und die Meldungen des Autos. Dazu kommen Ladekosten für Monat und Jahr, die geschätzte Ersparnis gegenüber Benzin oder Diesel und dein Wochenverbrauch im Vergleich mit dem gleichen Modell. Alles lässt sich in Automationen nutzen, etwa „Licht an, wenn das Auto ankommt“.",
        "darf": "Home Assistant kann den Wächter ein- und ausschalten, Telegram-Meldungen stummschalten und deine Panoptes-Regeln starten. Nur Vorheizen + Entfrosten, wenn du Home Assistant am Auto das Recht <i>Klima</i> gibst; Schloss oder Hupe gibt es aus Home Assistant bewusst nicht.",
        "inst_h": "Installation",
        "inst": "Installiere „Panoptes“ über HACS (ab Version 0.4.1) und starte Home Assistant neu. Was sich je Version geändert hat, steht unter <a href='/neu#home-assistant'>Was ist neu</a>.",
        "knopf": "In HACS öffnen",
        "kop_h": "Koppeln",
        "kop": ["Öffne in Panoptes <i>System → Home Assistant</i> und tippe auf „Mit Home Assistant verbinden“.",
                "Home Assistant fragt nach der Panoptes-Adresse, die dort angezeigt wird. Beide müssen sich erreichen, also im gleichen WLAN oder über den Panoptes-Fernzugang.",
                "Home Assistant zeigt eine Prüfzahl. Panoptes meldet die Anfrage. Vergleiche die Zahl und tippe auf <i>Erlauben</i>."],
        "rechte_h": "Rechte",
        "rechte": "Zum Anzeigen reicht die Kopplung. Unter <i>Gekoppelte Geräte</i> entscheidest du, was Home Assistant zusätzlich darf: <i>Einstellungen</i> ändern, seine Geräte an Panoptes melden oder mit dem Recht <i>Klima</i> vorheizen und entfrosten. Alles ist zuerst aus. Die Position teilt Panoptes nur, wenn du es in Panoptes <b>und</b> in Home Assistant einschaltest. Die Kopplung kannst du jederzeit in Panoptes widerrufen.",
    },
    "en": {
        "h": "Panoptes in Home Assistant",
        "lead": "With the Home Assistant integration you see your car in your smart home: charge level, range, odometer, tyre pressure, doors, windows and lock, charging, the 12 V battery, the guard and the car’s messages. On top come charging costs per month and year, the estimated savings compared with petrol or diesel and your weekly consumption compared with the same model. You can use all of it in automations, for example “lights on when the car arrives”.",
        "darf": "Home Assistant can switch the guard on and off, mute Telegram messages and start your Panoptes rules. Only preheat + defrost, if you give Home Assistant the <i>Climate</i> permission in the car; lock or horn are deliberately not available from Home Assistant.",
        "inst_h": "Installation",
        "inst": "Install “Panoptes” via HACS (version 0.4.1 or later) and restart Home Assistant. What changed in each version is listed under <a href='/en/neu#home-assistant'>What’s new</a>.",
        "knopf": "Open in HACS",
        "kop_h": "Pairing",
        "kop": ["In Panoptes, open <i>System → Home Assistant</i> and tap “Connect to Home Assistant”.",
                "Home Assistant asks for the Panoptes address shown there. Both must be able to reach each other, so on the same Wi-Fi or via Panoptes remote access.",
                "Home Assistant shows a check number. Panoptes reports the request. Compare the number and tap <i>Allow</i>."],
        "rechte_h": "Permissions",
        "rechte": "Pairing is enough for viewing. Under <i>Paired devices</i> you decide what else Home Assistant may do: change <i>settings</i>, report its devices to Panoptes or preheat and defrost with the <i>Climate</i> permission. Everything starts switched off. Panoptes only shares the position if you switch it on in Panoptes <b>and</b> in Home Assistant. You can revoke the pairing in Panoptes at any time.",
    },
}


# Abschnitt „Wunschliste Launcher“ (04.12.2026, Alfred: „Wunschliste aber auf die Webseite“, Umfang „Nur Launcher“). Nur Belegtes, kein Datum, kein Versprechen.
# Status-Schlüssel: neu, arbeit, geplant, pruefen, offen, nein, bewusst
WUNSCH = {
    "de": {
        "h": "Wunschliste Launcher",
        "lead": "Was sich die Community für den Panoptes Launcher wünscht und wie es darum steht. Ehrlich und ohne Datum: Ein Wunsch auf dieser Liste ist kein Versprechen.",
        "auf": "Alle Wünsche und ihr Stand",
        "status": {"fertig": "Neu in 0.1.43.60", "neu": "Neu in 0.1.43.29 (am Auto noch nicht ausprobiert)", "arbeit": "In Arbeit", "geplant": "Geplant", "pruefen": "Wird geprüft", "offen": "Offen",
                   "nein": "Geht nicht", "bewusst": "Bewusst nicht"},
        "liste": [
            ("neu", "Fenster auf und zu im Launcher", "Mit dem Knopf „Alle“ bei den Fenstern gehen alle Seitenfenster auf, zu oder einen Spalt auf zum Lüften, nur im Stand und nach einer Rückfrage."),
            ("fertig", "3D-Modell auch für weitere Modelle", "Ab 0.1.43.60 zeigt der Launcher alle 31 Autos von BYD und Denza mit einem eigenen 3D-Modell, nicht mehr als Foto."),
            ("offen", "3D-Modell mit Live-Zustand", "Das 3D-Modell zeigt live, was am Auto los ist: Türen, Fenster, Licht und Laden."),
        ],
        "einreichen": "<b>Dein Wunsch fehlt?</b> Schreib ihn in die <a href=\"/#wunsch\">Wunsch-Box</a>, ganz ohne Name und E-Mail, oder in die <a href=\"%s\" target=\"_blank\" rel=\"noopener\">WhatsApp-Gruppe</a>. Wir lesen jeden Wunsch und tragen ihn hier ein, wenn wir wissen, wie es darum steht.",
    },
    "en": {
        "h": "Launcher wish list",
        "lead": "What the community wishes for in the Panoptes launcher and where it stands. Honest and without dates: a wish on this list is not a promise.",
        "auf": "All wishes and their status",
        "status": {"fertig": "New in 0.1.43.60", "neu": "New in 0.1.43.29 (not yet tried in a car)", "arbeit": "In progress", "geplant": "Planned", "pruefen": "Being checked", "offen": "Open",
                   "nein": "Not possible", "bewusst": "Deliberately not"},
        "liste": [
            ("neu", "Open and close windows in the launcher", "With the “All” button for the windows, all side windows open, close or open a small gap to vent, only while parked and after a confirmation."),
            ("fertig", "3D model for more models", "From 0.1.43.60 the launcher shows all 31 cars by BYD and Denza with our own 3D model, no longer as a photo."),
            ("offen", "3D model with live status", "The 3D model shows live what is going on with the car: doors, windows, lights and charging."),
        ],
        "einreichen": "<b>Your wish is missing?</b> Write it in the <a href=\"/#wunsch\">wish box</a>, without name or e-mail, or in the <a href=\"%s\" target=\"_blank\" rel=\"noopener\">WhatsApp group</a>. We read every wish and add it here once we know where it stands.",
    },
}
WUNSCH_CSS = ('<style>.wl{display:grid;gap:10px;margin:14px 0}.wl .wk{border:1px solid var(--line,rgba(127,127,127,.3));border-radius:12px;padding:12px 14px}'
              '.wl .wk h3{margin:0 0 4px;font-size:1.02rem;display:flex;gap:10px;align-items:center;flex-wrap:wrap}'
              '.wl .wk p{margin:0}.wl .st{font-size:.78rem;font-weight:700;border-radius:999px;padding:2px 9px;border:1px solid currentColor;opacity:.9}'
              '.wl .st-neu,.wl .st-fertig{color:#c6f24e}.wl .st-arbeit{color:#c6f24e}.wl .st-geplant{color:#7cc4ff}.wl .st-pruefen{color:#ffd166}.wl .st-offen{color:#b9c1cf}'
              '.wl .st-nein{color:#ff8a8a}.wl .st-bewusst{color:#ff8a8a}</style>')


def wunsch_bereich(t):
    """Abschnitt „Wunschliste“ (04.12.2026)."""
    w = WUNSCH[t["lang"]]
    o = [WUNSCH_CSS, '  <h2 id="wunschliste">%s</h2><p class="lead">%s</p>' % (w["h"], w["lead"]),
         '  <details class="bd-auf" id="wuensche"><summary>%s (%d)</summary><div class="wl">' % (w["auf"], len(w["liste"]))]
    for st, titel, text in w["liste"]:
        o.append('    <div class="wk"><h3>%s <span class="st st-%s">%s</span></h3><p>%s</p></div>' % (html.escape(titel), st, w["status"][st], text))
    o.append('  </div></details>')
    o.append('  <div class="bd-hinweis"><p>%s</p></div>' % (w["einreichen"] % WHATSAPP))
    return o


def ha_bereich(t):
    """Abschnitt „Panoptes in Home Assistant“ (03.12.2026)."""
    h = HA_ABSCHNITT[t["lang"]]
    o = ['  <h2 id="home-assistant">%s</h2><p class="lead">%s</p>' % (h["h"], h["lead"])]
    o.append('  <p>%s</p>' % h["darf"])
    o.append('  <div class="card"><h3>%s</h3><p>%s</p><div class="bd-knoepfe"><a class="bd-knopf leer" href="%s" target="_blank" rel="noopener" data-umami-event="ha-hacs">%s</a></div>'
             % (h["inst_h"], h["inst"], HACS_LINK, h["knopf"]))
    o.append('  <details class="bd-auf" id="ha-koppeln"><summary>%s</summary><ol class="liste">%s</ol></details>' % (h["kop_h"], "".join("<li>%s</li>" % x for x in h["kop"])))
    o.append('  <details class="bd-auf" id="ha-rechte"><summary>%s</summary><p>%s</p></details></div>' % (h["rechte_h"], h["rechte"]))
    return o


def tacho_bereich(t, p):
    """Tacho-Abschnitt (15.11.2026): 20 Designs, Editor, Kamera beim Blinken, Navi/Apps, Launcher-Bilder."""
    g = TACHO2[t["lang"]]
    de = t["lang"] == "de"
    o = ['  <h2 id="tacho">%s</h2><p class="lead">%s</p>' % (g["h"], g["lead"])]
    o.append('  <details class="bd-auf" id="tacho-designs"><summary>%s</summary><p>%s</p>' % (g["d_h"], g["d_text"]))
    o.append('  <div class="tg20">')
    for n, nde, nen in TG20:
        name = nde if de else nen
        o.append('    <figure>%s<figcaption>%s</figcaption></figure>' % (bild("tg20-" + n, "tacho", g["alt"] % name, p), html.escape(name)))
    o.append('  </div><p class="bd-muted" style="font-size:15px">%s</p>' % g["d_note"])
    if t.get("tl"):
        aus = [x for x in t["tl"]["bilder"] if x[1][0][0] == "tacho-auswahl"]
        if aus:
            cap, bilder = aus[0]
            o.append('  <div class="galerie"><figure>%s<figcaption><b>%s</b></figcaption></figure></div>' % (reihe(bilder, p), html.escape(cap)))
    o.append('  </details>')
    o.append('  <details class="bd-auf" id="tacho-gestalten"><summary>%s</summary><p>%s</p><ul class="liste">%s</ul><p>%s</p>'
             % (g["g_h"], g["g_text"], "".join("<li>%s</li>" % x for x in g["g"]), g["g_ehrlich"]))
    o.append('  <p>%s</p>' % g["g_designer"])
    o.append('  <div class="galerie"><figure>%s<figcaption>%s</figcaption></figure></div>'
             % (bild("t30-teilen-" + t["lang"], "display", g["teilen_alt"], p), g["teilen_cap"]))
    o.append('  </details>')
    o.append('  <details class="bd-auf" id="tacho-neu"><summary>%s</summary><p>%s</p><ul class="liste">%s</ul>' % (g["n30_h"], g["n30_text"], "".join("<li>%s</li>" % x for x in g["n30"])))
    o.append('  <div class="galerie">%s</div><p class="bd-muted" style="font-size:15px">%s</p>'
             % ("".join('<figure>%s<figcaption>%s</figcaption></figure>' % (bild(n + "-" + t["lang"], art, cap, p), html.escape(cap))
                        for n, art, cap in g["n30_bilder"]), g["n30_note"]))
    o.append('  </details>')
    o.append('  <details class="bd-auf" id="tacho-karte"><summary>%s</summary><p>%s</p><ul class="liste">%s</ul>' % (g["m_h"], g["m_text"], "".join("<li>%s</li>" % x for x in g["m"])))
    o.append('  <div class="galerie">%s</div><p class="bd-muted" style="font-size:15px">%s</p><p>%s</p>'
             % ("".join('<figure>%s<figcaption>%s</figcaption></figure>' % (bild(n, "tacho", cap, p), html.escape(cap)) for n, cap in g["m_bilder"]),
                g["m_note"], g["m_ehrlich"]))
    o.append('  </details>')
    o.append('  <details class="bd-auf" id="tacho-kamera"><summary>%s</summary><p>%s</p><ul class="liste">%s</ul><p>%s</p><p>%s</p></details>'
             % (g["k_h"], g["k_text"], "".join("<li>%s</li>" % x for x in g["k"]), g["k_surf"], g["k_ehrlich"]))
    if t.get("tacho"):
        tc = t["tacho"]
        o.append('  <details class="bd-auf" id="navi"><summary>%s</summary>' % g["n_h"])
        o.append('  <div class="card">%s<h3>%s</h3><ol class="liste">%s</ol><p>%s</p><h3>%s</h3><ul class="liste">%s</ul></div>'
                 % ("".join("<p>%s</p>" % x for x in tc["intro"]), tc["h_schritte"], "".join("<li>%s</li>" % x for x in tc["schritte"]),
                    tc["bekommen"], tc["h_gut"], "".join("<li>%s</li>" % x for x in tc["gut"])))
        o.append('  </details>')
    if t.get("tl"):
        rest = [x for x in t["tl"]["bilder"] if x[1][0][0] in ("launcher60-start", "sperre30-de", "sperre30-en")]
        if rest:
            o.append('  <details class="bd-auf" id="bildschirm"><summary>%s</summary><p><a href="launcher.html">%s</a></p>\n  <div class="galerie">'
                     % (g["b_h"], "Alles zum Panoptes Launcher" if de else "All about the Panoptes launcher"))
            for cap, bilder in rest:
                o.append('    <figure>%s<figcaption><b>%s</b></figcaption></figure>' % (reihe(bilder, p), html.escape(cap)))
            o.append("  </div></details>")
    return o


def marken_fertig(seite_html, t):
    """data-mk an die Ziel-Elemente, alte interne Links auf neue Marken, CSS und JS anhängen."""
    import re as _re, json
    for m in MARKEN_KNOPF:
        seite_html = _re.sub(r'(<(?:h2|h3|details|article|section)\b[^>]*\sid="%s")' % _re.escape(m), r'\1 data-mk', seite_html, count=1)
    seite_html = seite_html.replace('href="#tacho-launcher"', 'href="#tacho"').replace('href="#tacho-test"', 'href="#navi"')
    g = TACHO2[t["lang"]]
    alias = dict(MARKEN_ALIAS)
    if t["dl_anker"] != "installieren":
        alias["installieren"] = t["dl_anker"]
    else:
        alias["install"] = "installieren"
    js = MARKEN_JS % (json.dumps(alias, ensure_ascii=False), json.dumps({"k": g["kopieren"], "ok": g["kopiert"]}, ensure_ascii=False))
    i = seite_html.rindex('<footer class="bd-fuss">')
    return seite_html[:i] + MARKEN_CSS + "\n" + js + "\n" + seite_html[i:]


BILDER_OFFEN = 1    # B-6: ein Bild sichtbar, der Rest aufklappbar (vorher 3)


def seite(t):
    p = t["pfad"]
    de = t["lang"] == "de"
    kanon = BASIS + ("" if de else "en/")
    hier = "/panoptes/" if de else "/panoptes/en/"
    andere = "/panoptes/en/" if de else "/panoptes/"
    o = [kopf(t, t["title"], t["desc"], BASIS, BASIS + "en/", kanon, hier, andere)]
    if NEUER_KOPF:          # Entwurf 2 (geht mit 0.1.43.4 live, bis dahin aus)
        o[0] = o[0].replace('<div class="wrap">\n', "")   # neuer Kopf läuft über die volle Breite
        o.append(kopf2(t))
    else:                   # Kopf: 3 Sätze + große Knöpfe
        o.append('  <header class="kopfbereich"><span class="bd-eyebrow">%s</span><h1>%s – <span class="bd-grad-text">%s</span></h1>'
                 % (t["eyebrow"], t["h1a"], t["h1b"]))
        o.append('  <div class="drei">%s</div>' % "".join("<p><b>%s</b> %s</p>" % x for x in t["drei"]))
        o.append('  <div class="bd-knoepfe"><a class="bd-knopf gross haupt" href="#%s" data-umami-event="download-weiter" data-umami-event-quelle="hero">%s</a>'
                 '<a class="bd-knopf gross leer" href="#schritte">%s</a></div></header>' % (t["dl_anker"], t["hero_dl"], t["hero_anl"]))
        o.append("  " + reihe([("startd39", "display", t["hero_alt_pc"]), ("startd39", "handy", t["hero_alt_handy"])], p, sofort=True))
    o.append('  <div class="bd-hinweis"><p>%s</p></div>' % t["wichtig"])
    # Ist das was für mich?
    o.append('  <h2 id="fuer-mich">%s</h2>\n  <div class="bd-kacheln">' % t["h_fuer_mich"])
    for ic, h, txt in t["fuer_mich"]:
        o.append('    <div class="bd-kachel"><span class="bd-symbol">%s</span><h3>%s</h3><p>%s</p></div>' % (ic, h, txt))
    o.append("  </div>")
    # Funktionen: 6 oben, Rest aufklappbar
    o.append('  <p>%s</p>' % t["handy_link"])
    # WhatsApp-Community (Alfred, 30.10.2026): Link sichtbar im HTML, ohne Zaehlung
    o.append(WA_BLOCK[t["lang"]])
    o.append('  <h2 id="funktionen">%s</h2>\n  <div class="raster">' % t["h_kann"])
    oben = [x for x in t["kann"] if x[0] in OBEN]
    rest = [x for x in t["kann"] if x[0] not in OBEN]
    for ic, h, txt in oben:
        o.append('    <div class="feat"><div class="ic">%s</div><h3>%s</h3><p>%s</p></div>' % (ic, h, txt))
    o.append('  </div>\n  <details class="bd-auf"><summary>%s (%d)</summary>\n  <div class="raster">' % (t["alle_funktionen"], len(rest)))
    for ic, h, txt in rest:
        o.append('    <div class="feat"><div class="ic">%s</div><h3>%s</h3><p>%s</p></div>' % (ic, h, txt))
    o.append("  </div></details>")
    # Alle Funktionen nach Bereichen, je Bereich aufklappbar (ab 0.1.37)
    if t.get("alle"):
        al = t["alle"]
        o.append('  <h2 id="alle-funktionen">%s</h2><p class="lead">%s</p>' % (al["h"], al["lead"]))
        assert len(al["gruppen"]) == len(GRUPPEN_IDS)
        for gi, (titel, punkte) in enumerate(al["gruppen"]):
            zeilen = "".join("<li>%s%s</li>" % (html.escape(x), (' <span class="bald">%s</span>' % al["chips"][c]) if c else "") for x, c in punkte)
            o.append('  <details class="bd-auf" id="%s"><summary>%s (%d)</summary><ul class="liste">%s</ul></details>' % (GRUPPEN_IDS[gi], html.escape(titel), len(punkte), zeilen))
    # Camping: ganz, aber aufklappbar (Anker #camping bleibt)
    o.append('  <details class="bd-auf" id="camping"><summary>%s</summary><p class="lead">%s</p>\n  <div class="verb">'
             % (t["camp_detail"], t["camp_lead"]))
    for h, txt in t["camp"]:
        o.append('    <div class="card"><h3>%s</h3>%s</div>' % (h, txt))
    o.append("  </div>")
    o.append('  <p class="lead">%s</p>\n  <div class="galerie">' % t["camp_bilder_lead"])
    for cap, bilder in t["camp_bilder"]:
        teile = reihe([x for x in bilder if x[1] != "handy"] + [x for x in bilder if x[1] == "handy"], p)
        o.append('    <figure>%s<figcaption><b>%s</b></figcaption></figure>' % (teile, html.escape(cap)))
    o.append("  </div></details>")
    # Tacho (15.11.2026): 20 Designs, Editor, Kamera beim Blinken, Navi/Apps, Launcher-Bilder
    o.extend(tacho_bereich(t, p))
    # Home Assistant (03.12.2026)
    o.extend(ha_bereich(t))
    # Wunschliste (04.12.2026)
    o.extend(wunsch_bereich(t))
    # Bilder: 3 sichtbar, Rest aufklappbar
    o.append('  <h2 id="bilder">%s</h2><p class="lead">%s</p>\n  <div class="galerie">' % (t["h_bilder"], t["bilder_lead"]))
    for i, (cap, bilder) in enumerate(t["bilder"]):
        if i == BILDER_OFFEN:
            o.append('  </div>\n  <details class="bd-auf" id="mehr-bilder"><summary>%s (%d)</summary>\n  <div class="galerie">'
                     % (t["mehr_bilder"], len(t["bilder"]) - BILDER_OFFEN))
        teile = reihe([x for x in bilder if x[1] != "handy"] + [x for x in bilder if x[1] == "handy"], p)
        o.append('    <figure>%s<figcaption><b>%s</b></figcaption></figure>' % (teile, html.escape(cap)))
    o.append("  </div>" + ("</details>" if len(t["bilder"]) > BILDER_OFFEN else ""))
    # Was du brauchst
    o.append('  <h2 id="brauchst">%s</h2>\n  <div class="card"><ul class="liste">%s</ul></div>'
             % (t["h_brauch"], "".join("<li>%s</li>" % x for x in t["brauch"])))
    # Einfache Installation (Handy 0.5.0)
    o.extend(einfach_bereich(t, p))
    # Download
    # Neu in dieser Version (B-6): eigener Abschnitt, frühere Versionen eingeklappt
    if t.get("neu") and t.get("neu_version") == VERSION:
        o.append('  <h2 id="neu">%s</h2><ul class="liste">%s</ul>' % (t["neu_titel"], "".join("<li>%s</li>" % x for x in t["neu"])))
    else:
        o.append('  <span id="neu"></span>')
    if t.get("neu_frueher"):
        o.append('  <details class="bd-auf" id="frueher"><summary>%s (%d)</summary><ul class="liste">%s</ul></details>'
                 % (t["neu_frueher_titel"], len(t["neu_frueher"]), "".join("<li>%s</li>" % x for x in t["neu_frueher"])))
    o.append('  <span id="download"></span><h2 id="%s">%s<span class="bald">%s</span></h2>' % (t["dl_anker"], t["h_dl"], t["dl_bald"]))
    o.append('  <div class="card"><div class="bd-hinweis" style="margin-top:0"><p>%s</p></div><p>%s</p>' % (EINFACH[t["lang"]]["hinweis_dl"], t["dl_text"]))
    if t.get("bekannt"):
        o.append('    <div class="bd-hinweis warn" id="bekannter-fehler"><p>%s</p></div>' % t["bekannt"])
    o.append('    <div class="bd-knoepfe"><a class="bd-knopf gross haupt" href="%s" data-ver-href="panoptes.apk_url" data-umami-event="download" data-umami-event-quelle="apk">%s</a>'
             '<a class="bd-knopf leer" href="%s" data-ver-href="panoptes.release_url">%s</a><a class="bd-knopf leer" href="%s">%s</a></div>'
             % (DL_APK, t["dl_knopf"], DL_RELEASE, t["dl_release"], DL_QUELLE, t["dl_quelle"]))
    o.append('    <details class="bd-auf"><summary>%s</summary><p class="hash">%s: <code>%s</code><br>%s: <code>%s</code></p><p>%s</p></details>'
             % (t["echtheit"], t["dl_pruef"], sp("sha256", DL_SHA), t["dl_zert"], sp("zertifikat", DL_CERT), t["echtheit_text"]))
    o.append('    <details class="bd-auf"><summary>%s</summary><p>%s</p></details></div>' % (t["aelter"], t["dl_update"]))
    # Schritte: 5 kurze, ausführlich aufklappbar
    o.append('  <h2 id="schritte">%s</h2>\n  <ol class="bd-schritte">' % t["h_kurz"])
    for h, txt in t["kurz"]:
        o.append("    <li><b>%s</b>%s</li>" % (h, txt))
    o.append("  </ol>")
    o.append('  <details class="bd-auf"><summary>%s</summary><ol class="anl">' % t["ausfuehrlich"])
    for h, txt in t["anl"]:
        o.append("    <li><b>%s</b> %s</li>" % (h, txt))
    o.append("  </ol></details>")
    o.append('  <details class="bd-auf" id="fragen"><summary>%s</summary><ul class="liste">%s</ul></details>'
             % (t["h_stolper"], "".join("<li>%s</li>" % x for x in t["stolper"])))
    o.append('  <div class="card"><p style="margin-top:0">%s</p><p style="margin-bottom:0">%s</p></div>' % (t["dl_code"], t["dl_ds"]))
    # Daten: Kurzfassung sichtbar, Einzelheiten aufklappbar
    o.append('  <h2 id="datenschutz">%s</h2><p class="lead">%s</p>' % (t["h_ds"], t["ds_lead"]))
    o.append('  <details class="bd-auf"><summary>%s</summary><div class="tab"><table><tr><th>%s</th><th>%s</th><th>%s</th></tr>'
             % ((t["ds_detail"],) + t["ds_kopf"]))
    zeilen = list(t["ds"])
    if tuple(int(x) for x in VERSION.split(".")[:3]) >= (0, 1, 20):   # Zeilen ab 0.1.20 vor „Weitere Dienste“
        zeilen[-1:-1] = t.get("ds_ab_0120", [])
    if tuple(int(x) for x in VERSION.split(".")[:3]) >= (0, 1, 21):
        zeilen[-1:-1] = t.get("ds_ab_0121", [])
    if tuple(int(x) for x in VERSION.split(".")[:3]) >= (0, 1, 22):
        zeilen[-1:-1] = t.get("ds_ab_0122", [])
    for wo, was, wann in zeilen:
        o.append("    <tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % (html.escape(wo), html.escape(was), wann))
    o.append("  </table></div></details>")
    o.append('  <div class="card" id="bruecke"><h3 style="margin-top:0">%s</h3><p style="margin-bottom:0">%s</p></div>' % (t["bruecke_h"], t["bruecke"]))
    if t.get("zus_block"):                  # „So gehört alles zusammen“ (04.11.2026)
        zb = t["zus_block"]                 # B-6: Überschrift und Einleitung sichtbar, die fünf Teile aufklappbar
        if zb.count('<div class="znetz">') == 1 and zb.rstrip().endswith("</ul></div>"):
            zb = zb.replace('<div class="znetz">', '<details class="bd-auf" id="zusammen-teile"><summary>%s</summary><div class="znetz">'
                            % ("Panoptes, Handy-App, EV-Cockpit, Routenplaner und Launcher im Überblick" if t["lang"] == "de"
                               else "Panoptes, phone app, EV Cockpit, route planner and launcher at a glance"), 1)
            zb = zb.rstrip()[:-len("</div>")] + "</details></div>"
        o.append("  " + zb)
    o.append('  <details class="bd-auf" id="zusammenhang"><summary>%s</summary><p class="lead">%s</p>' % (t["zus_detail"], t["zus_lead"]))
    o.append('  <div class="diagramm"><div class="breit">%s</div><div class="schmal">%s</div></div>\n  <div class="verb">'
             % (diagramm(t["svg"]), diagramm_schmal(t["svg"])))
    for nr, h, was, nicht in t["verb"]:
        o.append('    <div class="card"><h3><span class="nr">%s</span>%s</h3><p>%s</p><p class="nicht"><b>%s:</b> %s</p></div>'
                 % (nr, html.escape(h), was if "<a " in was else html.escape(was), t["nicht"], html.escape(nicht.split(": ", 1)[1] if ": " in nicht[:20] else nicht)))
    o.append("  </div></details>")
    o.append('  <details class="bd-auf" id="stand"><summary>%s</summary><p class="lead">%s</p>' % (t["h_stand"], t["stand_lead"]))
    o.append('  <div class="tab"><table class="stand"><tr><th>%s</th><th>%s</th></tr>' % t["stand_kopf"])
    for was, wie in t["stand"]:
        o.append("    <tr><td>%s</td><td>%s</td></tr>" % (html.escape(was), html.escape(wie)))
    o.append("  </table></div></details>")
    # Hinweise
    o.append('  <h2 id="hinweise">%s</h2>\n  <div class="card"><p style="margin-top:0">%s</p><p style="margin-bottom:0"><a href="hinweise.html">%s →</a></p></div>'
             % (t["h_hinweise"], html.escape(t["hinweise_kurz"]), t["alle_hinweise"]))
    o.append(fuss(t, andere))
    return marken_fertig("\n".join(o), t)


# Unterseite „Telegram verbinden“ (04.11.2026). Fakten nur aus dem Code rel-0.1.38.5 (Belege: TELEGRAM_FAKTEN.md im Notizordner).
TG = {
    "de": {
        "title": "Telegram verbinden – Panoptes",
        "desc": "Was Panoptes über Telegram kann und wie du deinen eigenen Bot in wenigen Minuten verbindest.",
        "zurueck": "← Zurück zu Panoptes",
        "h1": "Telegram verbinden",
        "lead": "Panoptes meldet sich über deinen <b>eigenen</b> Telegram-Bot. Den legst du einmal selbst an, kostenlos und ohne Programmieren. Dann koppelst du ihn mit einer PIN. Fertig.",
        "kann_h": "Was kann Telegram?",
        "kann": [
            ("Meldungen", "Wächter-Alarm, Laden fertig oder Ladefehler, schwache Starterbatterie, Reifendruck, neue Updates, ein kurzer Bericht nach dem Abstellen. Jede Art schaltest du einzeln ein oder aus. Für die Nacht gibt es eine Ruhezeit."),
            ("Menü mit großen Knöpfen", "Schreib dem Bot irgendetwas, zum Beispiel „Hallo“. Dann kommt ein Menü. Du tippst nur noch auf Knöpfe."),
            ("Nachsehen", "Wie geht’s dem Auto? Wo steht es? Wie voll ist der Akku? Dazu ein Kamerabild und deine Aufnahmen, wenn du danach fragst."),
            ("Wächter und Camping", "Den Wächter wecken oder schlafen legen. Camping ein- oder ausschalten, nur im Stand."),
            ("Update-Meldungen", "Bei „Nur melden“ schreibt der Bot „Panoptes … ist da“ mit dem Knopf „Jetzt installieren“ und fragt vorher noch einmal nach. Bei „Kleine Updates von selbst, große melden“ (Standard) kommen kleine Updates still, wenn das Auto mindestens 10 Minuten aus ist. Große meldet Panoptes vorher mit einer Zusammenfassung, du entscheidest. Nie während der Fahrt."),
            ("Bilder und Videos", "Ab 0.1.38.11 schickt der Wächter seine Bilder ab Werk mit. Wer das ausgeschaltet hatte, behält das. Abschalten mit <code>/bilder aus</code> oder in Panoptes unter „Bilder und Videos an Telegram senden“."),
        ],
        "nicht_h": "Was bewusst nicht geht",
        "nicht": "Über Telegram kannst du das Auto <b>nicht</b> aufsperren oder zusperren. Auch Klima, Hupe, Licht, Fenster und Laden starten oder stoppen gehen nicht. Den Tiermodus kannst du ansehen, aber nicht ein- oder ausschalten.",
        "menue_h": "So sieht das Menü aus",
        "menue_lead": "Skizze, kein echter Chat. Knöpfe zu Befehlen, die du ausgeschaltet hast, siehst du gar nicht.",
        "menue": ["Wie geht’s dem Auto?", "Wächter", "Wo steht es?", "Kamerabild", "Aufnahmen", "Akku", "Updates", "Mehr"],
        "menue_mehr": "Unter „Mehr“: Camping, Tier im Auto, Link zu Panoptes, Dienste, Einstellungen sichern, Hilfe.",
        "schritte_h": "So verbindest du es",
        "vorher": "Du brauchst Telegram am Handy und Panoptes im Auto. Den Schlüssel trägst du in der Panoptes-Oberfläche ein, am Bildschirm im Auto oder am PC. Mit einer Anmeldung per Telegram am Handy geht das Einrichten nicht.",
        "schritte": [
            ("Seite öffnen.", "In Panoptes: <b>Regeln → Meldungen → Telegram-Meldungen</b>. Dort steht „Noch nicht eingerichtet“ und drei Schritte."),
            ("Bot anlegen.", "Öffne in Telegram den Chat mit <b>@BotFather</b>. Das ist das offizielle Telegram-Konto mit blauem Haken. Schick ihm <code>/newbot</code>. Gib einen Namen ein, zum Beispiel <code>Mein Auto</code>. Dann einen Benutzernamen, der auf <code>bot</code> endet."),
            ("Schlüssel einfügen.", "BotFather antwortet mit einem langen Schlüssel. Er sieht so aus: <code>123456789:AAH…</code>. Kopiere ihn, füge ihn in Panoptes ein und tippe auf <b>„Prüfen und speichern“</b>."),
            ("PIN holen.", "Tippe auf <b>„Kopplung starten“</b>. Panoptes zeigt eine PIN mit 6 Ziffern."),
            ("Koppeln.", "Am Handy auf <b>„In Telegram öffnen und „Start“ tippen“</b> tippen. Geht der Link nicht, schick dem Bot die Nachricht <code>/koppeln</code> und deine PIN, zum Beispiel <code>/koppeln 123456</code>."),
            ("Fertig.", "Der Bot antwortet „Gekoppelt!“. Panoptes merkt das von selbst. Mit <b>„Testnachricht schicken“</b> prüfst du, ob alles ankommt."),
        ],
        "tipp": "<b>Gut zu wissen:</b> Der Bot ist ab Werk auch bei abgestelltem Auto erreichbar (ab 0.1.38.12). Das kostet etwas Strom aus der Starterbatterie; wird sie schwach, schläft er von selbst. Abschalten mit <code>/erreichbar aus</code>.",
        "bilder": [("telegram39", "display", "Panoptes mit Musterdaten: Telegram-Meldungen, noch nicht eingerichtet, drei Schritte"), ("telegram39", "handy", "Telegram einrichten am Handy, Musterdaten")],
        "bilder_cap": "Die Seite Telegram-Meldungen in Panoptes (Musterdaten).",
        "sicher_h": "Ist das sicher?",
        "sicher": [
            ("Nur du.", "Es ist dein eigener Bot. Genau ein Telegram-Konto kann gekoppelt sein. Nachrichten von anderen beachtet der Bot nicht."),
            ("PIN.", "Die PIN gilt 10 Minuten und nur einmal. Danach holst du dir eine neue."),
            ("Schlüssel.", "Der Schlüssel bleibt verschlüsselt im Auto. Wer ihn hat, kann deinen Bot steuern. Gib ihn niemandem weiter."),
            ("Du entscheidest.", "Unter „Fernbefehle“ schaltest du einzelne Befehle aus: Wächter, Kamera, Standort, Akku, Dienste, Sicherung. Schickst du einen ausgeschalteten Befehl, sagt der Bot nur, dass er ausgeschaltet ist."),
            ("Updates.", "Nie während der Fahrt. Ab 0.1.38.8 kommen kleine Updates von selbst, wenn das Auto 10 Minuten steht. Alles andere nur so, wie du es unter Einstellungen → Alle Einstellungen → App-Updates einstellst."),
            ("Bilder.", "Bilder und Videos liegen auf den Servern von Telegram. Darauf sind oft fremde Menschen zu sehen. Abschalten mit <code>/bilder aus</code>."),
            ("Notaus.", "Ab 0.1.38.8 schaltet <code>/aktionen aus</code> alle Fahrzeug-Aktionen (Hupe, Licht, Aufsperren) sofort ab. Einschalten geht nur am Auto."),
            ("Abkoppeln.", "Nur in Panoptes, unter „Bot wechseln oder entfernen“: „Anderes Telegram koppeln“ löst nur dein Konto, „Bot entfernen“ löscht auch den Schlüssel. Über Telegram selbst geht das nicht."),
        ],
    },
    "en": {
        "title": "Connect Telegram – Panoptes",
        "desc": "What Panoptes can do through Telegram and how to connect your own bot in a few minutes.",
        "zurueck": "← Back to Panoptes",
        "h1": "Connect Telegram",
        "lead": "Panoptes talks to you through your <b>own</b> Telegram bot. You create it once yourself, free and without coding. Then you pair it with a PIN. Done.",
        "kann_h": "What can Telegram do?",
        "kann": [
            ("Alerts", "Guard alarm, charging finished or a charging error, weak starter battery, tyre pressure, new updates, a short report after you park. You switch each kind on or off on its own. There are quiet hours for the night."),
            ("Menu with big buttons", "Write anything to the bot, for example “Hello”. A menu appears. From then on you just tap buttons."),
            ("Check on the car", "How is the car? Where is it? How full is the battery? Plus a camera picture and your recordings when you ask for them."),
            ("Guard and camping", "Wake the guard or let it sleep. Switch camping on or off, only while parked."),
            ("Update messages", "With “Only notify”, the bot writes “Panoptes … is here” with an “Install now” button and asks once more first. With “Small updates on their own, report big ones” (default), small updates arrive quietly once the car has been off for at least 10 minutes. Panoptes announces big ones first with a summary, and you decide. Never while driving."),
            ("Pictures and videos", "From 0.1.38.11 the guard sends its pictures along by default. If you had turned this off, it stays off. Turn off with <code>/bilder aus</code> or in Panoptes under “Send pictures and videos to Telegram”."),
        ],
        "nicht_h": "What deliberately does not work",
        "nicht": "Through Telegram you <b>cannot</b> unlock or lock the car. Climate, horn, lights, windows and starting or stopping charging do not work either. You can look at pet mode, but not switch it on or off.",
        "menue_h": "What the menu looks like",
        "menue_lead": "A sketch, not a real chat. Buttons for commands you switched off are not shown at all.",
        "menue": ["How is the car?", "Guard", "Where is it?", "Camera picture", "Recordings", "Battery", "Updates", "More"],
        "menue_mehr": "Under “More”: camping, pet in the car, link to Panoptes, services, back up settings, help.",
        "schritte_h": "How to connect it",
        "vorher": "You need Telegram on your phone and Panoptes in the car. You enter the key in the Panoptes interface, on the car screen or on a PC. Setting up does not work if you signed in on your phone via Telegram.",
        "schritte": [
            ("Open the page.", "In Panoptes: <b>Rules → Alerts → Telegram alerts</b>. It says “Not set up yet” and shows three steps."),
            ("Create a bot.", "In Telegram, open the chat with <b>@BotFather</b>, Telegram’s official account with the blue tick. Send it <code>/newbot</code>. Enter a name, for example <code>My car</code>. Then a username ending in <code>bot</code>."),
            ("Paste the key.", "BotFather replies with a long key that looks like <code>123456789:AAH…</code>. Copy it, paste it into Panoptes and tap <b>“Check and save”</b>."),
            ("Get the PIN.", "Tap <b>“Start pairing”</b>. Panoptes shows a 6-digit PIN."),
            ("Pair.", "On your phone, tap <b>“Open in Telegram and tap ‘Start’”</b>. If the link does not work, send the bot <code>/pair</code> and your PIN, for example <code>/pair 123456</code>."),
            ("Done.", "The bot replies “Paired!”. Panoptes notices this by itself. Use <b>“Send a test message”</b> to check that everything arrives."),
        ],
        "tipp": "<b>Good to know:</b> by default the bot is also reachable while the car is off (from 0.1.38.12). This uses a little power from the starter battery; if it gets weak, the bot goes to sleep by itself. Turn off with <code>/erreichbar aus</code>.",
        "bilder": [("telegram39", "display", "Panoptes with sample data: Telegram alerts, not set up yet, three steps"), ("telegram39", "handy", "Setting up Telegram on a phone, sample data")],
        "bilder_cap": "The Telegram alerts page in Panoptes (sample data, shown in German).",
        "sicher_h": "Is it safe?",
        "sicher": [
            ("Only you.", "It is your own bot. Exactly one Telegram account can be paired. The bot ignores messages from anyone else."),
            ("PIN.", "The PIN is valid for 10 minutes and only once. After that you get a new one."),
            ("Key.", "The key stays encrypted in the car. Anyone who has it can control your bot. Never share it."),
            ("You decide.", "Under “Remote commands” you switch off single commands: guard, camera, location, battery, services, backup. If you send a switched-off command, the bot only tells you it is switched off."),
            ("Updates.", "Never while driving. From 0.1.38.8 small updates install by themselves once the car has been parked for 10 minutes. Everything else only the way you set it under Settings → All settings → App updates."),
            ("Pictures.", "Pictures and videos are stored on Telegram’s servers. They often show other people. Turn off with <code>/bilder aus</code>."),
            ("Emergency off.", "From 0.1.38.8, <code>/aktionen aus</code> turns off all vehicle actions (horn, lights, unlocking) at once. Switching them on only works in the car."),
            ("Unpair.", "Only in Panoptes, under “Change or remove the bot”: “Pair a different Telegram” only unlinks your account, “Remove bot” also deletes the key. You cannot do this from Telegram itself."),
        ],
    },
}

TG_CSS = """<style>
.tgk{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:14px 0}
.tgk .card{margin:0}.tgk h3{margin:0 0 6px;font-size:19px}.tgk p{margin:0}
ol.tgs{list-style:none;counter-reset:s;padding:0;margin:14px 0}
ol.tgs li{counter-increment:s;position:relative;padding:4px 0 14px 58px;margin:0;font-size:18px;line-height:1.55}
ol.tgs li::before{content:counter(s);position:absolute;left:0;top:0;width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:20px;background:var(--accent-2,#c6f24e);color:#0b1620}
.tgm{max-width:420px;border:1px solid var(--line);border-radius:18px;padding:14px;background:var(--card)}
.tgm .tgq{margin:0 0 10px;color:var(--muted)}
.tgm .tgb{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.tgm span{display:block;text-align:center;padding:12px 8px;border-radius:12px;border:1px solid var(--line);background:var(--card2);font-weight:600}
ul.tgsi{list-style:none;padding:0;margin:14px 0}ul.tgsi li{padding:10px 0;border-bottom:1px solid var(--line);font-size:18px;line-height:1.5}
.tgnicht{border-left:4px solid var(--accent-2,#c6f24e)}
</style>"""


def telegram_seite(t):
    de = t["lang"] == "de"
    g = TG[t["lang"]]
    kanon = BASIS + ("" if de else "en/") + "telegram.html"
    andere = "/panoptes/en/telegram.html" if de else "/panoptes/telegram.html"
    o = [kopf(t, g["title"], g["desc"], BASIS + "telegram.html", BASIS + "en/telegram.html", kanon,
              "/panoptes/" if de else "/panoptes/en/", andere)]
    o.append(TG_CSS)
    o.append('  <p style="margin:18px 0 0"><a href="./">%s</a></p>' % g["zurueck"])
    o.append('  <h1 style="font-size:clamp(30px,5vw,44px)">%s</h1><p class="lead">%s</p>' % (g["h1"], g["lead"]))
    o.append('  <h2 id="kann">%s</h2>\n  <div class="tgk">' % g["kann_h"])
    for h, txt in g["kann"]:
        o.append('    <div class="card"><h3>%s</h3><p>%s</p></div>' % (h, txt))
    o.append('  </div>\n  <div class="card tgnicht"><h3 style="margin:0 0 6px">%s</h3><p style="margin:0">%s</p></div>' % (g["nicht_h"], g["nicht"]))
    o.append('  <h2 id="menue">%s</h2><p>%s</p>\n  <div class="tgm" role="img" aria-label="%s"><p class="tgq">%s</p><div class="tgb">%s</div></div><p>%s</p>'
             % (g["menue_h"], g["menue_lead"], html.escape(g["menue_h"]), "Was möchtest du tun?" if de else "What would you like to do?",
                "".join("<span>%s</span>" % html.escape(b) for b in g["menue"]), g["menue_mehr"]))
    o.append('  <h2 id="verbinden">%s</h2><p>%s</p>\n  <ol class="tgs">' % (g["schritte_h"], g["vorher"]))
    for h, txt in g["schritte"]:
        o.append("    <li><b>%s</b> %s</li>" % (h, txt))
    o.append('  </ol>\n  <div class="card">%s</div>' % g["tipp"])
    o.append('  <figure style="margin:18px 0">%s<figcaption>%s</figcaption></figure>' % (reihe(g["bilder"], t["pfad"]), g["bilder_cap"]))
    o.append('  <h2 id="sicher">%s</h2>\n  <ul class="tgsi">' % g["sicher_h"])
    for h, txt in g["sicher"]:
        o.append("    <li><b>%s</b> %s</li>" % (h, txt))
    o.append("  </ul>")
    o.append(fuss(t, andere))
    return "\n".join(o)


# Unterseite „Panoptes Launcher“ (04.11.2026). Fakten nur aus Code v0.1.38.6 und Release-Notizen (Belege: LAUNCHER_FAKTEN.md).
LNC = {
    "de": {
        "title": "Panoptes Launcher – Panoptes",
        "desc": "Der Panoptes Launcher: eigener Startbildschirm im Auto mit Klima, Komfort und Apps. Was er kann, wie du ihn installierst und wie du zurückkommst.",
        "h1": "Panoptes Launcher",
        "lead": "Ein eigener Startbildschirm für den Bildschirm in deinem Auto, im Panoptes-Stil. Er läuft als eigene App neben dem BYD-Startbildschirm, auf Wunsch auch als Startbildschirm. Er ist freiwillig. Mit Panoptes zeigt er alles, ab 0.1.43.4 läuft er auch ohne Panoptes.",
        "kann_h": "Was kann der Launcher?",
        "kann": [
            ("Seiten mit Kacheln", "Akku und Reichweite, Navigation, Musik, Wächter, Uhr und deine Apps auf einen Blick. Kacheln kannst du verschieben und vergrößern."),
            ("Leiste unten", "Haus-Knopf, Panoptes, deine Lieblings-Apps, Klima, alle Apps und Einstellungen. Immer am gleichen Platz."),
            ("Klima in der Leiste", "Temperatur und Gebläse mit Plus und Minus, dazu An und Aus. Bei manchen Autos zeigt er Stufen wie „Heizen 2“, „Neutral“ oder „Kühlen 1“."),
            ("Komfort", "Tipp auf „Komfort: Sitze, Lenkrad, Entfrosten“: Sitzheizung und Sitzlüftung für Fahrer und Beifahrer, Lenkradheizung, Umluft oder Frischluft, Front- und Heckscheibe entfrosten. Nur, soweit dein Auto das meldet. Kann Panoptes einen Wert nicht lesen, wird nichts geraten."),
            ("Apps nebeneinander", "Spotify und andere Medien-Apps öffnen neben dem Launcher. Geht nebeneinander nicht, öffnet die App im Vollbild."),
            ("Reiter „Karte“", "Ab 0.1.39: deine Navi-App neben einer Statusspalte mit Akku, Reichweite, Wächter, Musik und Kamera. „Start“ führt zurück zum vollen Launcher, die Navi läuft weiter. Lässt sich die App nicht teilen, liegt oben eine schmale Statusleiste."),
            ("Selbst gestalten", "Ab 0.1.40 unter Einstellungen → Erweitert: Design Dunkel, Hell, Kontrast oder Nacht, eine Akzentfarbe, ein eigenes Hintergrundbild mit Abdunkelung (Automatisch, Schwach oder Stark), Kachelgröße und Kachelabstand. Die Statusspalte bei „Karte“ stellst du dir selbst zusammen."),
            ("Vorlagen", "Ab 0.1.41: „Einfach“, „Standard“ oder „Cockpit“, beim Einrichten und unter Einstellungen → Erweitert. Dazu „Tag/Nacht automatisch“: Das Design richtet sich nach dem Sonnenstand am Auto, ohne GPS nach der Uhrzeit."),
            ("Neue Kacheln", "Ab 0.1.40: Schloss, Laden und Live-Kamera. Ab 0.1.41: CarPlay / Android Auto, Reifen, Letzte Fahrt, Tempo und Android-Widgets. Die Musik-Kachel steuert auch CarPlay. Ist eine Seite voll, kommt eine neue Kachel auf eine neue Seite."),
            ("Leiste über allen Apps", "Ab 0.1.41, auf Wunsch: eine kleine Leiste mit Startbildschirm und Lautstärke, auch über anderen Apps. Dazu „Musik beim Start weiterspielen“. Beides ist ab Werk aus."),
            ("Automatisch umschalten", "Ab 0.1.42, ab Werk aus: In D zeigt der Launcher die Karte, in P die Startseite, auch aus der geteilten Ansicht. Beim Laden kommt die Lade-Kachel nach vorn."),
            ("Motive und Stand-Uhr", "Ab 0.1.42: 10 gezeichnete Motive als Hintergrund. Die „Stand-Uhr“ erscheint in P groß, wenn du eine Weile nichts bedienst."),
            ("Vorlage „Fahrzeug“", "Ab 0.1.43: ein großes Auto, wo vorhanden dein echtes Modell, dazu Status- und Musik-Karte, Fenster-Knöpfe (nur im Stand) und 4 neue Szenen."),
            ("Frei gestalten", "Ab 0.1.43 verschiebst und ziehst du alles selbst, nur im Stand."),
            ("Leiste und Bedienung", "Ab 0.1.43: „Zurück“ und „Letzte App“ in der Leiste, der Schalter „Große Bedienung“, eine geführte Einrichtung mit Selbsttest und „Alles zurück auf BYD“."),
            ("Haus, Profile, Tempo", "Ab 0.1.43: Haus-Kachel (Home Assistant, nur ansehen), zwei Fahrerprofile und ein Tempolimit-Schild in der Tempo-Kachel, wenn die aktive Panoptes-Route ein Limit liefert."),
            ("Sprechen und Live-Umgebung", "Ab 0.1.43, ab Werk aus: die Kachel „Sprechen“ für Sprachbefehle ohne Internet und eine Skizze erkannter Autos und Personen um dein Auto, ohne Kamerabild."),
            ("Musiktitel", "Ab 0.1.43.1 kommt der Titel auch ohne Benachrichtigungszugriff, Panoptes liest ihn selbst. Ab 0.1.43.2 erkennt er die BYD-Musik-Apps zuverlässiger. Am BYD öffnet der Knopf keine gesperrte Android-Seite mehr."),
            ("Einfacher Start", "Ab 0.1.43.2: keine Layout-Frage mehr beim ersten Start. Einmal kommt das Angebot „Als Startbildschirm einrichten?“, nur im Stand und mit „Später“. In den Einstellungen stehen oben fünf Zeilen, der Rest unter „Mehr“. Neue Kacheln wählst du zuerst aus einer Grundauswahl, der Rest steht unter „Weitere Kacheln …“."),
            ("Dock und Leiste", "Ab 0.1.43.3: Unter jedem Dock-Symbol steht sein Name, die Symbole haben einen einheitlichen Stil. In der festen Leiste neben dem Klima gibt es Sitzheizung (Fahrer) und Umluft, wenn das Auto die Werte liefert und Platz ist."),
            ("Assistent", "Ab 0.1.43.3, wenn die Sprachbefehle eingeschaltet sind: ein Assistent-Knopf und die Seite „Was kann ich sagen?“. Dort kannst du einen Satz auch antippen."),
            ("Neues Design und Fahrzeugbild", "Ab 0.1.43.4: ruhige Plaketten für Schloss, Fenster und Laden. Ab 0.1.43.60 sind alle 31 Autos eigene 3D-Modelle. Ein Fenster antippen öffnet die Rückfrage, nur im Stand. Türen, Kofferraum und Haube zeigen nur ihren Zustand. Warnplaketten für Gurt, Kofferraum, Haube und Reifendruck."),
            ("Kamera und Aufnahmen", "Ab 0.1.43.4: eine Kamera-Kachel mit Vorwahl der Kamera und die Liste „Aufnahmen“. Eine Aufnahme lädst du per QR aufs Handy, eine Datei vom Handy schickst du per QR ins Auto. Beides nur im selben WLAN."),
            ("Ohne Panoptes", "Ab 0.1.43.4 startet der Launcher auch allein. Kacheln, die Panoptes brauchen, zeigen einen ruhigen Hinweis. Updates kommen dann aus dem Panoptes-Release, du bestätigst jedes im Android-Installer. Dafür fragt er nach „Unbekannte Apps installieren“, nach dem Standort nur, wenn du es erlaubst."),
            ("Mehr Sprachen", "Ab 0.1.43.4 auch auf Spanisch, Portugiesisch und Türkisch."),
            ("Größe", "Der Launcher passt sich automatisch dem Bildschirm an. Wirkt trotzdem alles zu groß oder zu klein, wählst du in den Einstellungen unter „Größe“ Kleiner oder Größer. Ab 0.1.40 geht das wieder. Seltenes steht unter „Erweitert“."),
            ("Bequem einrichten", "Am Auto im Stand, in der Panoptes-Oberfläche unter „Launcher einrichten“ oder am PC im EV-Cockpit ab 1.23."),
        ],
        "bilder": [("launcher60-stand", "display", "Panoptes Launcher 0.1.43.60 im Stand: Dolphin Surf als 3D-Bild, Plakette Zugesperrt, Fenster-Knöpfe, unten die Leiste"),
                   ("launcher60-plaketten", "display", "Panoptes Launcher 0.1.43.60 in Fahrt: Plaketten Fahrer nicht angeschnallt und Kofferraum offen, Reifen hinten links 1,6 bar in Gelb")],
        "bilder_cap": "Der Launcher 0.1.43.60 im Emulator mit Musterdaten, Vorlage „Fahrzeug“: links im Stand, rechts in Fahrt mit Warnplaketten. Kein echtes Auto. 3D-Modell: eigenes Modell von Panoptes, an Fotos von Wikimedia Commons vermessen (<a href=\"/tiles/models/MODELLE_LIZENZEN.md\">Lizenzen</a>).",
        "mehr": [([[("design40-dunkel", "display", "Design Dunkel"), ("design40-hell", "display", "Design Hell")],
                   [("design40-kontrast", "display", "Design Kontrast, schwarz mit gelben Akzenten"), ("design40-nacht", "display", "Design Nacht, dunkel mit orangen Akzenten")]],
                  "Die vier Designs ab 0.1.40: Dunkel, Hell, Kontrast und Nacht (Emulator, ohne Fahrzeugdaten)."),
                 ([[("launcher40-erweitert", "display", "Launcher Erweitert: Design, Akzentfarbe, eigenes Hintergrundbild, Kachelabstand, Statusspalte bei Karte, Statusleiste"),
                    ("launcher60-groesse", "display", "Größe: Automatisch passend zum Bildschirm, Kleiner, Größer")]],
                  "Links Einstellungen → Erweitert, rechts die Größenwahl (Emulator)."),
                 ],
        "inst_h": "So installierst du ihn",
        "inst_vorher": "Mit Panoptes im Auto holst du den Launcher direkt aus Panoptes, du musst nichts herunterladen. Ohne Panoptes (ab 0.1.43.4) liegt die Launcher-Datei beim <a href=\"https://github.com/samuelvoltarius/panoptes/releases/latest\" target=\"_blank\" rel=\"noopener\">Panoptes-Release</a>; du bringst sie so ins Auto wie Panoptes, siehe <a href=\"./#installieren\">Anleitung</a>.",
        "inst": [
            ("Panoptes öffnen.", "Am Bildschirm im Auto: <b>Apps &amp; Display → Display</b>."),
            ("Installieren.", "In der Karte <b>„Panoptes Launcher“</b> auf <b>„Installieren und aktivieren“</b> tippen. Ohne WLAN fragt Panoptes vorher, ob es über mobile Daten laden darf."),
            ("Öffnen.", "Danach steht dort <b>„Öffnen“</b>. Der Launcher startet."),
            ("Updates.", "Gibt es eine neue Version, steht in der Karte <b>„Aktualisieren“</b>. Das geht auch über Telegram, das Handy oder das EV-Cockpit, nur wenn du es erlaubst. Ab 0.1.43.3 kommt der Launcher beim Panoptes-Update zuverlässig mit. Wird er übersprungen, steht der Grund dabei."),
        ],
        "inst_nb": "Installieren und Entfernen gehen nur am Auto, nicht aus der Ferne, und nie während der Fahrt.",
        "zur_h": "Zurück zum BYD-Bildschirm",
        "zur": [
            ("Haus-Knopf.", "Das Haus ganz links in der Leiste führt immer zurück zum BYD-Startbildschirm. Es lässt sich nicht entfernen."),
            ("Als Startbildschirm.", "Ab 0.1.38.7 gibt es dafür einen Schalter, ab Werk aus. Ab 0.1.43.2 bietet der Launcher das einmal selbst an („Als Startbildschirm einrichten?“), nur im Stand und mit „Später“. Schaltest du ihn ein, fragt der Launcher „Panoptes Launcher als Startbildschirm?“. Mit „Ja, behalten“ öffnet die Home-Taste den Launcher, mit „Nein, zurück zu BYD“ bleibt alles, wie es war. Von selbst stellt Panoptes nichts um."),
            ("Entfernen.", "In Panoptes unter Apps &amp; Display → Display in der Karte „Panoptes Launcher“ auf „Entfernen“ tippen. Dein Launcher-Layout geht dabei verloren."),
        ],
        "nicht_h": "Was noch nicht geht",
        "nicht": [
                        "Die Temperatur ist nicht bei jedem Modell bestätigt. Dann gehen Gebläse und An und Aus trotzdem.",
            "Nebeneinander klappt nicht mit jeder App; dann öffnet sie im Vollbild.",
            "Fehlt ein Wert, zeigt er einen Strich. Er rät nichts.",
            "Die schmale Statusleiste über der Karte erscheint nur, wenn du dem Launcher die Anzeige über anderen Apps erlaubst. Bei hoher Bildschirmdichte ist „Kamera“ darin leicht abgeschnitten.",
            "Der Reiter „Karte“ (ab 0.1.39) läuft im Auto, ist aber noch nicht während der Fahrt erprobt. Wie sich der geteilte Bildschirm beim Rückwärtsgang verhält, ist noch offen.",
            "0.1.41 ist im Auto installiert und läuft. Die neuen Launcher-Funktionen (Musik-Kachel mit CarPlay, Leiste, Widgets, Vorlagen) sind dort noch nicht alle erprobt. Offen sind vor allem die Musik-Kachel mit CarPlay, die Leiste über allen Apps mit ihren Lautstärkeknöpfen und ob das Auto Android-Widgets hinzufügen lässt.",
            "0.1.42 ist im Auto installiert und läuft. Die neuen Funktionen (Kamera &amp; Video im Tacho, Automatisch umschalten, Motive und Stand-Uhr) sind dort noch nicht alle erprobt. „Automatisch umschalten“ (Gang und Laden) ist bisher nur im Emulator mit nachgestellten Fahrzeugdaten geprüft.",
            "0.1.43 ist im Auto installiert und läuft. Die neuen Funktionen (Fahrzeug-Startseite mit Fenster-Knöpfen, Launcher und Tacho frei gestalten, Haus-Kachel, Fahrerprofile, Live-Umgebung, Sprachbefehle) sind dort noch nicht alle erprobt. Offen sind dort vor allem die Fahrzeug-Startseite mit den Fenster-Knöpfen, der freie Editor, Haus-Kachel und Fahrerprofile, die Live-Umgebung und die Sprachbefehle.",
            "0.1.43.1 ist im Auto installiert und läuft (App und Launcher). Den Musiktitel mit CarPlay konnten wir dort noch nicht prüfen, weil dafür der Panoptes Launcher als Startbildschirm laufen muss.",
            "0.1.43.2 ist im Auto installiert und läuft (App und Launcher).",
            "0.1.43.3 ist im Auto installiert und läuft (App und Launcher).",
            "0.1.43.4 ist im Auto installiert und läuft (App und Launcher). Einzeln am Auto geprüft sind die Neuerungen noch nicht: neues Design, Fahrzeugbild und Tippzonen, Kamera-Kachel und Aufnahmen, Datei per QR und der Launcher ohne Panoptes.",
            "Das Tempolimit-Schild erscheint nur mit aktiver Panoptes-Route und nur, wenn die Route ein Limit liefert. Sonst bleibt es leer.",
            "Sprachbefehle: Das Sprachmodell ist nicht in der App. Ab 0.1.43.2 lädst du es per Tipp unter Einstellungen → Alle Einstellungen → Datenfreigaben (Deutsch ca. 46 MB, Englisch ca. 41 MB). Von selbst lädt Panoptes nichts. Fehlt es, sagt Panoptes das.",
            "Ob „Musik beim Start weiterspielen“ bei jeder Fahrt greift, ist noch offen. Es wirkt, wenn der Launcher neu startet.",
            "Eigenes Hintergrundbild: Ob die Dateiauswahl im Auto einen USB-Stick anzeigt, ist noch nicht geprüft. Gibt es keine Dateiauswahl, sagt der Launcher das.",
        ],
        "sicher": "<b>Beim Fahren:</b> Bearbeiten geht nur im Stand (Gang P). Video-Apps startet er nur in P, außer du hast in Panoptes den Hinweis „Verstanden, ich entscheide selbst“ bestätigt.",
        "erprobt": "Erprobt vor allem auf einem BYD Dolphin Surf (DiLink 3). Auf anderen Modellen kann manches fehlen oder anders sein.",
    },
    "en": {
        "title": "Panoptes Launcher – Panoptes",
        "desc": "The Panoptes Launcher: your own home screen in the car with climate, comfort and apps. What it does, how to install it and how to get back.",
        "h1": "Panoptes Launcher",
        "lead": "Your own home screen for the screen in your car, in the Panoptes style. It runs as a separate app next to the BYD home screen, or as your home screen if you want. It is optional. With Panoptes it shows everything, from 0.1.43.4 it also runs without Panoptes.",
        "kann_h": "What can the launcher do?",
        "kann": [
            ("Pages with tiles", "Battery and range, navigation, music, guard, clock and your apps at a glance. You can move and resize tiles."),
            ("Bar at the bottom", "Home button, Panoptes, your favourite apps, climate, all apps and settings. Always in the same place."),
            ("Climate in the bar", "Temperature and fan with plus and minus, plus on and off. On some cars it shows heating and cooling levels instead of degrees."),
            ("Comfort", "Tap “Comfort: seats, steering wheel, defrost”: seat heating and seat ventilation for driver and passenger, steering wheel heating, recirculation or fresh air, defrost front and rear window. Only as far as your car reports it. If Panoptes cannot read a value, it does not guess."),
            ("Apps side by side", "Spotify and other media apps open next to the launcher. If side by side is not possible, the app opens full screen."),
            ("\u201cMap\u201d tab", "From 0.1.39: your navigation app next to a status column with battery, range, guard, music and camera. \u201cStart\u201d takes you back to the full launcher while navigation keeps running. If the app cannot be split, a slim status bar sits at the top."),
            ("Design it yourself", "From 0.1.40 under Settings → Advanced: theme Dark, Light, High contrast or Night, an accent colour, your own background picture with dimming (Automatic, Light or Strong), tile size and tile spacing. You put together the status column next to the \u201cMap\u201d yourself."),
            ("Templates", "From 0.1.41: \u201cSimple\u201d, \u201cStandard\u201d or \u201cCockpit\u201d, when setting up and under Settings → Advanced. Plus \u201cDay/night automatic\u201d: the theme follows the position of the sun at the car, without GPS the time of day."),
            ("New tiles", "From 0.1.40: Lock, Charging and Live camera. From 0.1.41: CarPlay / Android Auto, Tyres, Last trip, Speed and Android widgets. The Music tile also controls CarPlay. If a page is full, a new tile goes on a new page."),
            ("Bar over all apps", "From 0.1.41, if you want: a small bar with home screen and volume, also over other apps. Plus \u201cResume music at start\u201d. Both are off by default."),
            ("Switch automatically", "From 0.1.42, off by default: in D the launcher shows the map, in P the home page, also from the split view. When charging, the charging tile comes to the front."),
            ("Patterns and parked clock", "From 0.1.42: 10 drawn patterns as background. The \u201cParked clock\u201d appears large in P when you have not used anything for a while."),
            ("Template \u201cVehicle\u201d", "From 0.1.43: a large car, your actual model where available, plus status and music card, window buttons (only when parked) and 4 new scenes."),
            ("Design freely", "From 0.1.43 you move and drag everything yourself, only when parked."),
            ("Bar and controls", "From 0.1.43: \u201cBack\u201d and \u201cRecent apps\u201d in the bar, a \u201cLarge controls\u201d switch, guided setup with self-test and \u201cEverything back to BYD\u201d."),
            ("Home, profiles, speed", "From 0.1.43: Home tile (Home Assistant, view only), two driver profiles and a speed limit sign in the Speed tile, when the active Panoptes route provides a limit."),
            ("Voice and live surroundings", "From 0.1.43, off by default: the \u201cSpeak\u201d tile for voice commands without internet and a sketch of detected cars and people around your car, without a camera image."),
            ("Music title", "From 0.1.43.1 the title also comes without notification access, Panoptes reads it itself. From 0.1.43.2 it detects the BYD music apps more reliably. On the BYD the button no longer opens a blocked Android page."),
            ("Simpler start", "From 0.1.43.2: no layout question on first start any more. You are offered \u201cSet up as home screen?\u201d once, only when parked and with \u201cLater\u201d. Settings show five rows at the top, the rest under \u201cMore\u201d. New tiles come from a basic selection first, the rest is under \u201cMore tiles …\u201d."),
            ("Dock and bar", "From 0.1.43.3: every dock icon has its name underneath, the icons share one style. The fixed bar next to the climate control has seat heating (driver) and recirculation, if the car provides the values and there is room."),
            ("Assistant", "From 0.1.43.3, if voice commands are switched on: an assistant button and the page \u201cWhat can I say?\u201d. You can also tap a sentence there."),
            ("New design and vehicle picture", "From 0.1.43.4: calm badges for lock, windows and charging. From 0.1.43.60 all 31 cars are our own 3D models. Tapping a window opens the confirmation, only when parked. Doors, boot and bonnet only show their state. Warning badges for seat belt, boot, bonnet and tyre pressure."),
            ("Camera and recordings", "From 0.1.43.4: a camera tile with camera preselection and the list \u201cRecordings\u201d. You load a recording onto your phone via QR and send a file from your phone to the car via QR. Both only on the same Wi-Fi."),
            ("Without Panoptes", "From 0.1.43.4 the launcher also starts on its own. Tiles that need Panoptes show a calm hint. Updates then come from the Panoptes release and you confirm each one in the Android installer. For this it asks for \u201cInstall unknown apps\u201d, and for location only if you allow it."),
            ("More languages", "From 0.1.43.4 also in Spanish, Portuguese and Turkish."),
            ("Size", "The launcher adapts to your screen automatically. If everything still looks too big or too small, choose Smaller or Larger under \u201cSize\u201d in the settings. This works again from 0.1.40. Rarely used settings are under \u201cAdvanced\u201d."),
            ("Easy to set up", "In the car while parked, in the Panoptes interface under “Set up launcher”, or on your PC in the EV Cockpit from 1.23."),
        ],
        "bilder": [("launcher60-stand", "display", "Panoptes Launcher 0.1.43.60 when parked: Dolphin Surf as a 3D picture, badge Locked, window buttons, bar at the bottom"),
                   ("launcher60-plaketten", "display", "Panoptes Launcher 0.1.43.60 while driving: badges driver not buckled up and boot open, rear left tyre 1.6 bar in yellow")],
        "bilder_cap": "The launcher 0.1.43.60 in the emulator with sample data, \u201cVehicle\u201d template, shown in German: left when parked, right while driving with warning badges. Not a real car. 3D model: our own Panoptes model, measured from photos on Wikimedia Commons (<a href=\"/tiles/models/MODELLE_LIZENZEN.md\">licences, in German</a>).",
        "mehr": [([[("design40-dunkel", "display", "Theme Dark"), ("design40-hell", "display", "Theme Light")],
                   [("design40-kontrast", "display", "Theme High contrast, black with yellow accents"), ("design40-nacht", "display", "Theme Night, dark with orange accents")]],
                  "The four themes from 0.1.40: Dark, Light, High contrast and Night (emulator, no vehicle data, shown in German)."),
                 ([[("launcher40-erweitert", "display", "Launcher advanced: theme, accent colour, own background picture, tile spacing, status column next to the map, status bar"),
                    ("launcher60-groesse", "display", "Size: automatic to fit the screen, smaller, larger")]],
                  "Left Settings → Advanced, right the size choice (emulator, shown in German)."),
                 ],
        "inst_h": "How to install it",
        "inst_vorher": "With Panoptes in the car you get the launcher straight from Panoptes, there is nothing to download yourself. Without Panoptes (from 0.1.43.4) the launcher file is in the <a href=\"https://github.com/samuelvoltarius/panoptes/releases/latest\" target=\"_blank\" rel=\"noopener\">Panoptes release</a>; you get it into the car the same way as Panoptes, see the <a href=\"./#install\">guide</a>.",
        "inst": [
            ("Open Panoptes.", "On the car screen: <b>Apps &amp; display → Display</b>."),
            ("Install.", "In the <b>“Panoptes Launcher”</b> card, tap <b>“Install and activate”</b>. Without Wi-Fi, Panoptes asks first whether it may use mobile data."),
            ("Open.", "Afterwards the card shows <b>“Open”</b>. The launcher starts."),
            ("Updates.", "When there is a new version, the card shows <b>“Update”</b>. This also works via Telegram, your phone or the EV Cockpit, only if you allow it. From 0.1.43.3 the launcher reliably comes along with the Panoptes update. If it is skipped, the reason is shown."),
        ],
        "inst_nb": "Installing and removing only work in the car, not remotely, and never while driving.",
        "zur_h": "Back to the BYD screen",
        "zur": [
            ("Home button.", "The house icon on the far left of the bar always leads back to the BYD home screen. It cannot be removed."),
            ("As home screen.", "From 0.1.38.7 there is a switch for this, off by default. From 0.1.43.2 the launcher offers this once by itself (“Set up as home screen?”), only when parked and with “Later”. If you switch it on, the launcher asks “Use Panoptes Launcher as home screen?”. With “Yes, keep” the Home key opens the launcher, with “No, back to BYD” everything stays as it was. Panoptes never switches anything by itself."),
            ("Remove.", "In Panoptes under Apps &amp; display → Display, tap “Remove” in the “Panoptes Launcher” card. Your launcher layout is lost."),
        ],
        "nicht_h": "What does not work yet",
        "nicht": [
                        "Temperature control is not confirmed for every model. Fan and on/off still work.",
            "Side by side does not work with every app; it then opens full screen.",
            "If a value is missing, it shows a dash. It does not guess.",
            "The slim status bar above the map only appears if you allow the launcher to display over other apps. At high screen density \u201cCamera\u201d in it is slightly cut off.",
            "The \u201cMap\u201d tab (from 0.1.39) runs in the car but has not yet been tested while driving. How the split screen behaves in reverse gear is still open.",
            "0.1.41 is installed and running in the car. Not all of the new launcher features (Music tile with CarPlay, bar, widgets, templates) have been tried there yet. Still open are mainly the Music tile with CarPlay, the bar over all apps with its volume buttons and whether the car lets you add Android widgets.",
            "0.1.42 is installed and running in the car. Not all of the new features (camera &amp; video in the cluster, switch automatically, patterns and parked clock) have been tried there yet. \u201cSwitch automatically\u201d (gear and charging) has so far only been checked in the emulator with simulated vehicle data.",
            "0.1.43 is installed and running in the car. The new features (vehicle home page with window buttons, free launcher and cluster editors, Home tile, driver profiles, live surroundings, voice commands) have not all been tried there yet. Still open there are mainly the vehicle home page with the window buttons, the free editor, Home tile and driver profiles, live surroundings and voice commands.",
            "0.1.43.1 is installed and running in the car (app and launcher). The music title with CarPlay could not be checked there yet, because that needs the Panoptes Launcher as the home screen.",
            "0.1.43.2 is installed and running in the car (app and launcher).",
            "0.1.43.3 is installed and running in the car (app and launcher).",
            "0.1.43.4 is installed and running in the car (app and launcher). The new features have not yet been checked one by one in the car: new design, vehicle picture and tap zones, camera tile and recordings, file via QR and the launcher without Panoptes.",
            "The speed limit sign only appears with an active Panoptes route and only when the route provides a limit. Otherwise it stays empty.",
            "Voice commands: the voice model is not in the app. From 0.1.43.2 you download it with a tap under Settings → All settings → Data sharing (German about 46 MB, English about 41 MB). Panoptes never downloads it by itself. If it is missing, Panoptes says so.",
            "Whether \u201cResume music at start\u201d works on every drive is still open. It takes effect when the launcher restarts.",
            "Own background picture: whether the file picker in the car shows a USB stick has not been checked yet. If there is no file picker, the launcher says so.",
        ],
        "sicher": "<b>While driving:</b> editing only works while parked (gear P). Video apps only start in P, unless you confirmed the notice “Verstanden, ich entscheide selbst” (I understand, I decide myself) in Panoptes.",
        "erprobt": "Tested mainly on a BYD Dolphin Surf (DiLink 3). On other models some things may be missing or different.",
    },
}


def launcher_seite(t):
    de = t["lang"] == "de"
    g = LNC[t["lang"]]
    kanon = BASIS + ("" if de else "en/") + "launcher.html"
    andere = "/panoptes/en/launcher.html" if de else "/panoptes/launcher.html"
    o = [kopf(t, g["title"], g["desc"], BASIS + "launcher.html", BASIS + "en/launcher.html", kanon,
              "/panoptes/" if de else "/panoptes/en/", andere)]
    o.append(TG_CSS)
    o.append('  <p style="margin:18px 0 0"><a href="./">%s</a></p>' % TG[t["lang"]]["zurueck"])
    o.append('  <h1 style="font-size:clamp(30px,5vw,44px)">%s</h1><p class="lead">%s</p>' % (g["h1"], g["lead"]))
    o.append('  <figure style="margin:18px 0">%s<figcaption>%s</figcaption></figure>' % (reihe(g["bilder"], t["pfad"], sofort=True), g["bilder_cap"]))
    for reihen, cap in g.get("mehr", []):
        o.append('  <figure style="margin:18px 0">%s<figcaption>%s</figcaption></figure>' % ("".join(reihe(r, t["pfad"]) for r in reihen), cap))
    o.append('  <h2 id="kann">%s</h2>\n  <div class="tgk">' % g["kann_h"])
    for h, txt in g["kann"]:
        o.append('    <div class="card"><h3>%s</h3><p>%s</p></div>' % (h, txt))
    o.append("  </div>")
    o.append('  <h2 id="installieren">%s</h2><p>%s</p>\n  <ol class="tgs">' % (g["inst_h"], g["inst_vorher"]))
    for h, txt in g["inst"]:
        o.append("    <li><b>%s</b> %s</li>" % (h, txt))
    o.append('  </ol>\n  <div class="card">%s</div>' % g["inst_nb"])
    o.append('  <h2 id="zurueck">%s</h2>\n  <ul class="tgsi">' % g["zur_h"])
    for h, txt in g["zur"]:
        o.append("    <li><b>%s</b> %s</li>" % (h, txt))
    o.append("  </ul>")
    o.append('  <h2 id="noch-nicht">%s</h2>\n  <ul class="tgsi">%s</ul>' % (g["nicht_h"], "".join("<li>%s</li>" % x for x in g["nicht"])))
    o.append('  <div class="card tgnicht">%s</div><p>%s</p>' % (g["sicher"], g["erprobt"]))
    o.append(fuss(t, andere))
    return "\n".join(o)


# ---------------------------------------------------------------------------
# Tacho-Designer-Kit (05.12.2026): Editor im Browser, Format panoptes-tacho-design v2/v3 wie die App (0.1.43.30).
# Rein statisch: kein Zählskript (zaehler=False), keine fremden Quellen, kein Konto. Dateien in panoptes/designer/.
# ---------------------------------------------------------------------------
DESIGNER_ORDNER = os.path.join(HIER, "panoptes", "designer")
DESIGNER_BEISPIELE = ("graz-klassik", "stadt-hell", "nacht-ruhig", "karte-kombi", "sport-kacheln", "kamera-reifen")
DZ = {
    "de": {
        "title": "Tacho-Designer – Panoptes",
        "desc": "Gestalte deinen eigenen Panoptes-Tacho im Browser: Elemente ziehen, Farben wählen, Beispielfahrt ansehen, als Datei sichern und in Panoptes laden. Ohne Konto, ohne Server.",
        "zurueck": "← Zurück zu Panoptes",
        "h1": "Tacho-Designer",
        "lead": "Gestalte deinen eigenen Panoptes-Tacho direkt hier im Browser, am PC oder am Handy. Ziehen, Farben wählen, als Datei sichern und in Panoptes laden. Ohne Konto und ohne Server: alles bleibt in deinem Browser.",
        "ehrlich": "<p><b>Wo du deinen Tacho siehst:</b> Beim <b>Dolphin Surf</b> zeigt Panoptes eigene Tacho-Designs auf dem Bildschirm in der Mitte und als Vorschau, nicht auf dem Fahrerdisplay. Das Fahrerdisplay des Surf lässt keine Anzeige von Panoptes zu. Auf das Fahrerdisplay kommt dein Design nur bei Modellen mit Tacho-Projektion, also bei Autos, deren Tacho Panoptes-Anzeigen erlaubt.</p>"
                   "<p>Die Vorschau hier zeichnet derselbe Programmteil wie Panoptes 0.1.43.30. Am Auto noch nicht angesehen ist, wie gut die Schriften auf einem echten Fahrerdisplay zu lesen sind.</p>",
        "noscript": "Der Tacho-Designer braucht JavaScript. Ohne JavaScript kannst du unten die Beispiel-Designs herunterladen.",
        "ins_auto_h": "So kommt dein Design in Panoptes",
        "ins_auto": ["Hier gestalten und auf <b>Als Datei sichern</b> tippen. Du bekommst <code>panoptes-tacho-design.json</code>.",
                     "In Panoptes öffnen: <b>Apps &amp; Display</b> → <b>Display</b> → <b>Tacho</b> → <b>Erweitert</b> → <b>Tacho gestalten</b>.",
                     "Dort <b>Datei laden</b> wählen und die Datei aussuchen. Panoptes prüft sie mit denselben Regeln wie dieser Designer.",
                     "Auf <b>Speichern</b> tippen. Das geht nur im Stand. Am Handy braucht die Panoptes-Oberfläche dafür die volle Anmeldung."],
        "ins_auto_nb": "Ob das Aussuchen einer Datei im Browser des Autos klappt, ist noch nicht geprüft. Am einfachsten geht es über die Panoptes-Oberfläche am Handy oder PC.",
        "kann_h": "Was du einstellen kannst",
        "kann": ["<b>Elemente:</b> Tempo (rund oder als Zahl), Akku, Reichweite, Leistung, Verbrauch, Reifendruck aller 4 Räder, Tempolimit, Medien (Titel und Interpret), Karte, Navi-Pfeil, Uhr, Gang, Außentemperatur, km-Stand, App-Fenster, dazu Flächen, Verläufe, Ringe und Linien.",
                 "<b>Ziehen und Größe:</b> mit Maus oder Finger verschieben, an der grünen Ecke größer ziehen. Raster und Hilfslinien helfen beim Ausrichten. Genaue Werte stehen in den Feldern.",
                 "<b>Aussehen:</b> Farbe und Akzentfarbe je Element, Schrift schmal, normal oder breit, Ausrichtung, Zeigerform, Skala.",
                 "<b>Hintergrund:</b> Farbe, Verlauf, einer von 20 fertigen Hintergründen (Carbon, Metall, Holz, Sternenhimmel, Polarlicht, Retro-Raster …) oder ein eigenes Bild. Das eigene Bild schneidest du zu, verschiebst und zoomst es mit Maus oder Finger, stellst die Helligkeit ein und siehst die Größe; es bleibt auf deinem Gerät, bis du die Datei sicherst. Ein Tipp auf <b>Hell</b> oder <b>Dunkel</b> stellt alle Farben passend um.",
                 "<b>Beispielfahrt:</b> eine erfundene Runde durch Graz mit 30er-Zone, Ampel, 50 km/h und einem Stück Stadtautobahn. <b>Warnungen zeigen</b> zeigt, wie Reifendruck und Tempo über dem Limit aussehen.",
                 "<b>Sichern:</b> als Datei für Panoptes oder als Bild (PNG) zum Herzeigen. Eine Datei lädst du hier wieder, um weiterzumachen.",
                 "<b>An mein Auto senden:</b> ein Knopf zeigt einen QR-Code und einen Link. Das Design steckt im Link selbst, nichts geht an einen Server. In Panoptes fügst du den Link unter <b>Design aus Galerie laden</b> ein.",
                 "<b>Neu (Format 3):</b> Segment-Balken, LED-Reihe, Symbole, kurze Beschriftungen, Fahrmodus, Akku-Temperatur, Kamera-Feld, Kacheln mit Rahmen, Tacho mit Skalenzahlen und Farbzone, dazu fertige Bausteine. Dazu Stil: Leuchten, Metall-Lünette mit feinen Strichen, Sportschrift, Kombi-Umriss als Hintergrund, schräge Kacheln und das Auto von oben beim Reifendruck. Diese Designs lädt Panoptes ab der Version, die Format 3 kann."],
        "regeln_h": "Dieselben Regeln wie in Panoptes",
        "regeln": ["Die Geschwindigkeit ist Pflicht, genau einmal und mindestens 150 × 90 groß.",
                   "Jeder Wert braucht mindestens 4,5 : 1 Kontrast zur Fläche dahinter. Sonst macht Panoptes ihn weiß oder schwarz.",
                   "Höchstens 40 Elemente, eine Karte und ein App-Fenster. Das App-Fenster darf die Geschwindigkeit nicht verdecken.",
                   "Nichts blinkt und nichts pulsiert. Die Datei kennt keine Zeiten und keine Bewegung.",
                   "Unter der Vorschau steht immer, was die Prüfung von Panoptes beim Laden ändern würde."],
        "karte_nb": "Die Karte zeigt hier nur ein Kartenzeichen. Im Auto zeigt sie die Straßenkarte aus der Kartenquelle, die du in Panoptes gewählt hast. Ohne gewählte Quelle bleibt es auch dort beim Zeichen.",
        "beispiele_h": "Beispiel-Designs zum Herunterladen",
        "gruppe_eigen": "Beispiele", "gruppe_f2": "Vorlagen (Format 2, auch für ältere Panoptes)", "gruppe_f3": "Vorlagen mit neuen Elementen (Format 3, ab Panoptes 0.1.43.30)",
        "vorlagen_nb": "Die Vorlagen-Sammlung ist eigene Gestaltung für Panoptes. Jede Vorlage gibt es zweimal: einmal im Format 2, das auch ältere Panoptes laden, und einmal mit den neuen Elementen (Format 3), die Panoptes ab 0.1.43.30 lädt.",
        "beispiele": {"graz-klassik": ("Graz klassisch", "Dunkel, Leistung links, Tempo rechts, Navi und Reichweite in der Mitte."),
                      "stadt-hell": ("Stadt hell", "Hell für Sonne: großes Tempo mit Limit, Verbrauch, Reifen und Medien."),
                      "nacht-ruhig": ("Nacht ruhig", "Schwarz mit gedämpftem Bernstein, nur das Nötigste."),
                      "karte-kombi": ("Karte Kombi", "Rundinstrument links, Karte rechts, Navi-Pfeil und Limit darüber."),
                      "sport-kacheln": ("Sport mit Kacheln (Format 3)", "Großer Tacho mit Skala und roter Zone, LED-Säule, Segment-Leiste und Kacheln mit Symbol und Beschriftung."),
                      "kamera-reifen": ("Kamera und Reifen (Format 3)", "Kamera-Feld links, Tacho mit Skala in der Mitte, Reifendruck aller 4 Räder rechts.")},
        "format_h": "Das Dateiformat",
        "format": "Eine Datei <code>panoptes-tacho-design</code> in Version 2, genau so, wie Panoptes sie beim Import annimmt. Höchstens 40 000 Zeichen. Die Fläche hat 1000 × 450 Einheiten. Es gibt keine Orte, keine Pfade und keine Zugangsdaten in der Datei.",
        "privat_h": "Privat",
        "privat": "Kein Konto, kein Server, kein Zählen von Besuchen auf dieser Seite und nichts von fremden Servern. Dein letzter Entwurf bleibt nur im Speicher dieses Browsers, damit er beim nächsten Besuch noch da ist. Löschst du die Website-Daten im Browser, ist er weg.",
        "laden": "Herunterladen",
    },
    "en": {
        "title": "Cluster designer – Panoptes",
        "desc": "Design your own Panoptes cluster in the browser: drag elements, pick colours, watch a sample drive, save as a file and load it in Panoptes. No account, no server.",
        "zurueck": "← Back to Panoptes",
        "h1": "Cluster designer",
        "lead": "Design your own Panoptes cluster right here in your browser, on a PC or phone. Drag, pick colours, save as a file and load it in Panoptes. No account and no server: everything stays in your browser.",
        "ehrlich": "<p><b>Where you see your cluster:</b> on the <b>Dolphin Surf</b>, Panoptes shows its own cluster designs on the centre screen and as a preview, not on the driver display. The Surf's driver display does not allow any Panoptes display. Your design only reaches the driver display on models with cluster projection, i.e. cars whose cluster allows Panoptes displays.</p>"
                   "<p>The preview here is drawn by the same code as Panoptes 0.1.43.30. Not yet looked at in a car: how readable the fonts are on a real driver display.</p>",
        "noscript": "The cluster designer needs JavaScript. Without it you can still download the sample designs below.",
        "ins_auto_h": "How your design gets into Panoptes",
        "ins_auto": ["Design here and tap <b>Save as file</b>. You get <code>panoptes-tacho-design.json</code>.",
                     "Open in Panoptes: <b>Apps &amp; display</b> → <b>Display</b> → <b>Cluster</b> → <b>Advanced</b> → <b>Design cluster</b>.",
                     "Choose <b>Load file</b> there and pick the file. Panoptes checks it with the same rules as this designer.",
                     "Tap <b>Save</b>. This only works when parked. On a phone the Panoptes interface needs the full sign-in for this."],
        "ins_auto_nb": "Whether picking a file in the car's browser works has not been checked yet. The easiest way is the Panoptes interface on your phone or PC.",
        "kann_h": "What you can set",
        "kann": ["<b>Elements:</b> speed (round or as a number), battery, range, power, consumption, tyre pressure of all 4 wheels, speed limit, media (title and artist), map, navigation arrow, clock, gear, outside temperature, odometer, app window, plus panels, gradients, rings and lines.",
                 "<b>Drag and size:</b> move with mouse or finger, pull the green corner to make it bigger. Grid and guide lines help with alignment. Exact values are in the fields.",
                 "<b>Look:</b> colour and accent colour per element, narrow, normal or wide font, alignment, needle shape, scale.",
                 "<b>Background:</b> colour, gradient, one of 20 ready-made backgrounds (carbon, metal, wood, starry sky, aurora, retro grid …) or a picture of your own. You crop your own picture, move and zoom it with mouse or finger, set the brightness and see its size; it stays on your device until you save the file. One tap on <b>Light</b> or <b>Dark</b> switches all colours to match.",
                 "<b>Sample drive:</b> a made-up loop through Graz with a 30 zone, traffic lights, 50 km/h and a stretch of urban motorway. <b>Show warnings</b> shows how low tyre pressure and speeding look.",
                 "<b>Save:</b> as a file for Panoptes or as a picture (PNG) to share. Load a file here again to continue working on it.",
                 "<b>Send to my car:</b> one button shows a QR code and a link. The design is inside the link itself, nothing goes to a server. In Panoptes you paste the link under <b>Load design from gallery</b>.",
                 "<b>New (format 3):</b> segment bars, LED row, symbols, short labels, drive mode, battery temperature, camera field, tiles with borders, gauges with scale numbers and colour zone, plus ready-made building blocks. Plus style: glow, metal bezel with fine ticks, sport font, cluster outline as background, slanted tiles and the car from above for tyre pressure. Panoptes loads these designs from the version that supports format 3."],
        "regeln_h": "The same rules as in Panoptes",
        "regeln": ["Speed is required, exactly once and at least 150 × 90 in size.",
                   "Every value needs a contrast of at least 4.5 : 1 to the area behind it. Otherwise Panoptes makes it white or black.",
                   "At most 40 elements, one map and one app window. The app window must not cover the speed.",
                   "Nothing flashes and nothing pulses. The file has no timings and no motion.",
                   "Below the preview you always see what the Panoptes check would change when loading."],
        "karte_nb": "Here the map only shows a map symbol. In the car it shows the street map from the map source you chose in Panoptes. Without a chosen source it stays a symbol there too.",
        "beispiele_h": "Sample designs to download",
        "gruppe_eigen": "Samples", "gruppe_f2": "Templates (format 2, also for older Panoptes)", "gruppe_f3": "Templates with new elements (format 3, from Panoptes 0.1.43.30)",
        "vorlagen_nb": "The template collection is designed for Panoptes. Each template comes twice: once in format 2, which older Panoptes versions load too, and once with the new elements (format 3), which Panoptes loads from 0.1.43.30.",
        "beispiele": {"graz-klassik": ("Graz classic", "Dark, power on the left, speed on the right, navigation and range in the middle."),
                      "stadt-hell": ("City light", "Light for sunshine: large speed with limit, consumption, tyres and media."),
                      "nacht-ruhig": ("Calm night", "Black with muted amber, only the essentials."),
                      "karte-kombi": ("Map combo", "Round gauge on the left, map on the right, navigation arrow and limit on top."),
                      "sport-kacheln": ("Sport with tiles (format 3)", "Large gauge with scale and red zone, LED column, segment strip and tiles with symbol and label."),
                      "kamera-reifen": ("Camera and tyres (format 3)", "Camera field on the left, gauge with scale in the middle, tyre pressure of all 4 wheels on the right.")},
        "format_h": "The file format",
        "format": "A <code>panoptes-tacho-design</code> file in version 2, exactly as Panoptes accepts it on import. At most 40,000 characters. The area is 1000 × 450 units. The file contains no places, no paths and no credentials.",
        "privat_h": "Private",
        "privat": "No account, no server, no visitor counting on this page and nothing from other servers. Your last draft stays only in this browser's storage so it is still there next time. If you clear the site data in your browser, it is gone.",
        "laden": "Download",
    },
}


def designer_vorlagen(t):
    """Alle Vorlagen: eigene Beispiele, dann die Sammlung der Vorlagen-Sitzung (designer_test/vorlagen.json). (name, titel, text, gruppe)"""
    import json
    g = DZ[t["lang"]]
    o = [(n, g["beispiele"][n][0], g["beispiele"][n][1], g["gruppe_eigen"]) for n in DESIGNER_BEISPIELE]
    datei = os.path.join(HIER, "designer_test", "vorlagen.json")
    if os.path.exists(datei):
        de = t["lang"] == "de"
        for v in json.load(open(datei, encoding="utf-8")):
            o.append((v["name"], v["de"] if de else v["en"], v["text_de"] if de else v["text_en"],
                      g["gruppe_f3"] if v["format"] == 3 else g["gruppe_f2"]))
    return o


def designer_v(datei):
    """Inhalts-Kennung fuer Skripte und Stil des Designers (neue Datei -> neue Adresse)."""
    import hashlib
    return hashlib.sha256(open(os.path.join(DESIGNER_ORDNER, datei), "rb").read()).hexdigest()[:8]


def designer_seite(t):
    de = t["lang"] == "de"
    g = DZ[t["lang"]]
    kanon = BASIS + ("" if de else "en/") + "designer/"
    andere = "/panoptes/en/designer/" if de else "/panoptes/designer/"
    o = [kopf(t, g["title"], g["desc"], BASIS + "designer/", BASIS + "en/designer/", kanon,
              "/panoptes/" if de else "/panoptes/en/", andere, zaehler=False)]
    o.append('<link rel="stylesheet" href="/panoptes/designer/designer.css?v=%s">' % designer_v("designer.css"))
    o.append('  <p style="margin:18px 0 0"><a href="../">%s</a></p>' % g["zurueck"])
    o.append('  <h1 style="font-size:clamp(30px,5vw,44px)">%s</h1><p class="lead">%s</p>' % (g["h1"], g["lead"]))
    o.append('  <div class="bd-hinweis">%s</div>' % g["ehrlich"])
    o.append('  <div id="designer" class="dz"><noscript><p class="dz-noscript">%s</p></noscript></div>' % g["noscript"])
    o.append('  <p class="dz-klein">%s</p>' % g["karte_nb"])
    o.append('  <h2 id="ins-auto">%s</h2>\n  <ol class="liste">%s</ol>\n  <p>%s</p>'
             % (g["ins_auto_h"], "".join("<li>%s</li>" % x for x in g["ins_auto"]), g["ins_auto_nb"]))
    o.append('  <h2 id="kann">%s</h2>\n  <ul class="liste">%s</ul>' % (g["kann_h"], "".join("<li>%s</li>" % x for x in g["kann"])))
    o.append('  <h2 id="regeln">%s</h2>\n  <ul class="liste">%s</ul>' % (g["regeln_h"], "".join("<li>%s</li>" % x for x in g["regeln"])))
    o.append('  <h2 id="beispiele">%s</h2>' % g["beispiele_h"])
    alle = designer_vorlagen(t)
    for gruppe in (g["gruppe_eigen"], g["gruppe_f2"], g["gruppe_f3"]):
        teil = [x for x in alle if x[3] == gruppe]
        if not teil:
            continue
        o.append('  <h3>%s</h3>\n  <ul class="dz-beispiele">' % html.escape(gruppe))
        for n, titel, text, _ in teil:
            o.append('    <li><b>%s</b><br><span class="dz-klein">%s</span><br><a href="/panoptes/designer/beispiele/%s.json" download="%s.json">%s (.json)</a></li>'
                     % (html.escape(titel), html.escape(text), n, n, g["laden"]))
        o.append('  </ul>')
    o.append('  <p class="dz-klein">%s</p>' % g["vorlagen_nb"])
    o.append('  <h2 id="format">%s</h2>\n  <p>%s</p>' % (g["format_h"], g["format"]))
    o.append('  <pre class="dz-code">{\n "format": "panoptes-tacho-design",\n "version": 2,\n "basis": "klar",\n'
             ' "hintergrund": { "art": "farbe", "farbe": "#0E1620", "farbe2": "#05090D", "richtung": "senkrecht" },\n'
             ' "elemente": [\n  { "typ": "zahl", "wert": "tempo", "x": 370, "y": 150, "b": 260, "h": 150,\n'
             '    "farbe": "#FFFFFF", "schrift": "schmal", "ausrichtung": "mitte" }\n ]\n}</pre>')
    o.append('  <h2 id="privat">%s</h2>\n  <p>%s</p>' % (g["privat_h"], g["privat"]))
    for n, titel, _, gruppe in alle:
        text = open(os.path.join(DESIGNER_ORDNER, "beispiele", n + ".json"), encoding="utf-8").read().strip()
        o.append('<script type="application/json" data-beispiel="%s" data-name="%s" data-gruppe="%s">%s</script>'
                 % (n, html.escape(titel), html.escape(gruppe), text.replace("</", "<\\/")))
    for js in ("tacho-designs.js", "tacho-worte.js", "designer-kern.js", "tacho-teilen.js", "qr.js", "tacho-hintergruende.js", "designer.js"):
        o.append('<script src="/panoptes/designer/%s?v=%s"></script>' % (js, designer_v(js)))
    o.append(fuss(t, andere))
    import re
    return re.sub(r' data-umami-event(-[a-z]+)?="[^"]*"', "", "\n".join(o))   # hier wird nichts gezählt


DZE = {
    "de": {"title": "Tacho-Design empfangen – Panoptes", "desc": "Ein geteiltes Panoptes-Tacho-Design ansehen und in Panoptes übernehmen.",
           "h1": "Tacho-Design empfangen", "lead": "Jemand hat dir ein Tacho-Design geschickt. Das Design steckt im Link selbst; es geht an keinen Server.",
           "noscript": "Diese Seite braucht JavaScript, um das Design aus dem Link zu lesen.",
           "schritte_h": "So kommt es in Panoptes",
           "schritte": ["Link kopieren (Knopf oben).",
                        "In Panoptes: <b>Apps &amp; Display</b> → <b>Display</b> → <b>Tacho</b> → <b>Erweitert</b> → <b>Tacho gestalten</b> → <b>Design aus Galerie laden</b>.",
                        "Link einfügen, <b>Laden</b> tippen. Die Vorschau erscheint direkt darunter.",
                        "<b>Übernehmen und am Tacho zeigen</b> tippen. Das geht nur im Stand; Panoptes prüft das Design noch einmal."],
           "ehrlich": "Am einfachsten geht das Einfügen in der Panoptes-Oberfläche am Handy. Beim Dolphin Surf erscheint ein eigenes Tacho-Design auf dem Bildschirm in der Mitte und als Vorschau, nicht auf dem Fahrerdisplay.",
           "designer": "Selbst gestalten: <a href=\"../\">Tacho-Designer</a>"},
    "en": {"title": "Receive a cluster design – Panoptes", "desc": "View a shared Panoptes cluster design and apply it in Panoptes.",
           "h1": "Receive a cluster design", "lead": "Someone sent you a cluster design. The design is inside the link itself; it does not go to any server.",
           "noscript": "This page needs JavaScript to read the design from the link.",
           "schritte_h": "How it gets into Panoptes",
           "schritte": ["Copy the link (button above).",
                        "In Panoptes: <b>Apps &amp; display</b> → <b>Display</b> → <b>Cluster</b> → <b>Advanced</b> → <b>Design cluster</b> → <b>Load design from gallery</b>.",
                        "Paste the link, tap <b>Load</b>. The preview appears right below.",
                        "Tap <b>Apply and show in cluster</b>. This only works when parked; Panoptes checks the design again."],
           "ehrlich": "Pasting is easiest in the Panoptes interface on your phone. On the Dolphin Surf your own cluster design shows on the centre screen and as a preview, not on the driver display.",
           "designer": "Design your own: <a href=\"../\">cluster designer</a>"},
}


def empfang_seite(t):
    import re
    de = t["lang"] == "de"
    g = DZE[t["lang"]]
    kanon = BASIS + ("" if de else "en/") + "designer/empfang/"
    andere = "/panoptes/en/designer/empfang/" if de else "/panoptes/designer/empfang/"
    o = [kopf(t, g["title"], g["desc"], BASIS + "designer/empfang/", BASIS + "en/designer/empfang/", kanon,
              "/panoptes/" if de else "/panoptes/en/", andere, zaehler=False)]
    o[0] = o[0].replace('<meta name="color-scheme"', '<meta name="robots" content="noindex">\n<meta name="color-scheme"', 1)
    o.append('<link rel="stylesheet" href="/panoptes/designer/designer.css?v=%s">' % designer_v("designer.css"))
    o.append('  <h1 style="font-size:clamp(28px,5vw,40px);margin-top:18px">%s</h1><p class="lead">%s</p>' % (g["h1"], g["lead"]))
    o.append('  <div id="empfang" class="dz"><noscript><p class="dz-noscript">%s</p></noscript></div>' % g["noscript"])
    o.append('  <h2 id="schritte">%s</h2>\n  <ol class="liste">%s</ol>\n  <p>%s</p>\n  <p>%s</p>'
             % (g["schritte_h"], "".join("<li>%s</li>" % x for x in g["schritte"]), g["ehrlich"], g["designer"]))
    for js in ("tacho-designs.js", "tacho-worte.js", "designer-kern.js", "tacho-teilen.js", "tacho-hintergruende.js", "empfang.js"):
        o.append('<script src="/panoptes/designer/%s?v=%s"></script>' % (js, designer_v(js)))
    o.append(fuss(t, andere))
    return re.sub(r' data-umami-event(-[a-z]+)?="[^"]*"', "", "\n".join(o))


def designer_schreiben(t, unter):
    ordner = os.path.join(ZIEL, unter, "designer")
    os.makedirs(os.path.join(ordner, "empfang"), exist_ok=True)
    with open(os.path.join(ordner, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(designer_seite(t))
    with open(os.path.join(ordner, "empfang", "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(empfang_seite(t))


def hinweise(t):
    de = t["lang"] == "de"
    kanon = BASIS + ("" if de else "en/") + "hinweise.html"
    andere = "/panoptes/en/hinweise.html" if de else "/panoptes/hinweise.html"
    o = [kopf(t, t["hw_title"], t["hw_stand"], BASIS + "hinweise.html", BASIS + "en/hinweise.html", kanon,
              "/panoptes/" if de else "/panoptes/en/", andere)]
    o.append('  <p style="margin:18px 0 0"><a href="./">%s</a></p>' % t["hw_zurueck"])
    o.append('  <h1 style="font-size:clamp(28px,5vw,40px)">%s</h1><p class="lead">%s</p>\n  <div class="card"><ol class="hw">'
             % (t["hw_h1"], t["hw_stand"]))
    for h, txt in t["hw"]:
        o.append("    <li><b>%s</b> %s</li>" % (html.escape(h), html.escape(txt.replace("{name}", NAME))))
    o.append("  </ol></div>")
    o.append(fuss(t, andere))
    return "\n".join(o)


def version_einsetzen(x, schluessel=""):
    """{V} = Version, {APK} = Dateiname. In sichtbarem HTML mit Markierung (wird live aus versionen.json aufgefrischt)."""
    if isinstance(x, str):
        if schluessel in ("title", "desc", "hw_title", "hw_stand"):
            return x.replace("{V}", VERSION).replace("{APK}", PV["apk_datei"]).replace("{MB}", str(PV["groesse_mb"]))
        return x.replace("{V}", sp("version", VERSION)).replace("{APK}", sp("apk_datei", PV["apk_datei"])).replace("{MB}", sp("groesse_mb", PV["groesse_mb"]))
    if isinstance(x, list):
        return [version_einsetzen(i, schluessel) for i in x]
    if isinstance(x, tuple):
        return tuple(version_einsetzen(i, schluessel) for i in x)
    if isinstance(x, dict):
        return {k: version_einsetzen(v, k) for k, v in x.items()}
    return x


def main(bilder_quelle):
    global QUELLE, T
    for lang in T:
        T[lang].update(NEU[lang])
    T = version_einsetzen(T)
    QUELLE = bilder_quelle
    alt = os.path.join(ZIEL, "bilder")
    if os.path.isdir(alt):
        shutil.rmtree(alt)                 # alte Bilder (0.1.7) nicht mitschleppen
    os.makedirs(os.path.join(ZIEL, "en"), exist_ok=True)
    os.makedirs(os.path.join(ZIEL, "bilder"), exist_ok=True)
    n = 0
    for f in sorted(os.listdir(bilder_quelle)):
        if f.endswith(".webp"):
            shutil.copyfile(os.path.join(bilder_quelle, f), os.path.join(ZIEL, "bilder", f))
            n += 1
    for lang, unter in (("de", ""), ("en", "en")):
        t = T[lang]
        for name, inhalt in (("index.html", seite(t)), ("hinweise.html", hinweise(t)), ("telegram.html", telegram_seite(t)), ("launcher.html", launcher_seite(t))):
            with open(os.path.join(ZIEL, unter, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(inhalt)
        designer_schreiben(t, unter)
    print("ok:", n, "Bilder, 10 Seiten in", ZIEL)


if __name__ == "__main__":
    if "--vorschau" in sys.argv:
        VORSCHAU = '\n<meta name="robots" content="noindex, nofollow">'
    main(sys.argv[1])
