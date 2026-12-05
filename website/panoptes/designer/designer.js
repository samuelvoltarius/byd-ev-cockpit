/**
 * Panoptes Tacho-Designer-Kit — Editor im Browser.
 * Zeichnen: PanoptesTacho (tacho-designs.js aus der App, unverändert; Wörter aus tacho-worte.js). Prüfen/Sichern: PanoptesDesigner (designer-kern.js).
 * Rein statisch: kein Konto, kein Server, kein Tracking. Der Entwurf bleibt nur im Speicher dieses Browsers.
 */
(function () {
    'use strict';
    var T = window.PanoptesTacho, K = window.PanoptesDesigner, R = K.REGELN;
    var wurzel = document.getElementById('designer');
    if (!T || !K || !wurzel) return;
    var LANG = (document.documentElement.lang || 'de').slice(0, 2) === 'en' ? 'en' : 'de';
    // Seit Panoptes 0.1.43.30 hat der Renderer keine festen Texte: Wörter der Seitensprache übergeben (tacho-worte.js)
    if (T.sprache && window.PanoptesTachoWorte) T.sprache(LANG, window.PanoptesTachoWorte[LANG]);
    var SPEICHER = 'panoptes-tacho-designer-entwurf';
    var TEILEN = window.PanoptesTachoTeilen, QR = window.PanoptesQr;
    // Kurzer Code (TG-XXXXXX) über den Galerie-Server: erst einschalten, wenn Alfred den Server freigegeben hat.
    var CODE_WEG = false;

    // ------------------------------------------------------------ Texte

    var TX = {
        de: {
            fahrt: 'Beispielfahrt', pause: 'Anhalten', weiter: 'Weiterfahren', warnungen: 'Warnungen zeigen', raster: 'Raster',
            hell: 'Hell', dunkel: 'Dunkel', rueck: 'Rückgängig', vor: 'Wiederholen',
            hinzu: 'Element hinzufügen', ebenen: 'Elemente (oben = vorne)', eigenschaften: 'Ausgewähltes Element',
            keins: 'Tippe ein Element in der Vorschau an oder wähle es in der Liste.',
            hintergrund: 'Hintergrund', art: 'Art', farbe: 'Farbe', farbe2: 'Zweite Farbe', richtung: 'Richtung',
            bild: 'Eigenes Bild', bildWaehlen: 'Eigenes Bild hochladen', bildWeg: 'Bild entfernen',
            hgSammlung: 'Fertige Hintergründe', hgSammlungInfo: 'Ein Tipp übernimmt Bild, Schleierfarbe und, wo nötig, lesbare Ziffernfarben. Alle Bilder sind für Panoptes mit Code gezeichnet.',
            hgUebernommen: 'Hintergrund übernommen: ', hgFarben: ' – {n} Farben für die Lesbarkeit angepasst.', hgFehler: 'Der Hintergrund ließ sich nicht laden.',
            hgKachel: 'Hintergrund {n} übernehmen', zH: 'Eigenes Bild zuschneiden', zZiehen: 'Ziehen zum Verschieben, Mausrad oder zwei Finger zum Zoomen. Tastatur: Pfeiltasten verschieben, Plus und Minus zoomen.',
            zZoom: 'Zoom', zHell: 'Helligkeit', zSchleier: 'Zusätzlich abdunkeln', zMit: 'So im Tacho zeigen (mit Schleier)',
            zSchleierInfo: 'Panoptes legt immer 70 % Schleier in der Hintergrundfarbe über das Bild, damit die Ziffern lesbar bleiben. Hier kannst du das Bild aufhellen oder zusätzlich abdunkeln.',
            zGroesse: 'Größe: {a} von {b} Zeichen · {w} × {h} Punkte · JPEG-Qualität {q} %', zZuGross: 'Das Bild passt nicht unter die Grenze. Bitte stärker zoomen oder ein anderes Bild nehmen.',
            zPrivat: 'Das Bild bleibt auf diesem Gerät und wird nirgends hochgeladen. Es steht nur im Entwurf dieses Browsers, bis du „Als Datei sichern“ tippst; mit der Datei kommt es ins Auto. Der Link von „An mein Auto senden“ trägt kein Bild.',
            zUebernehmen: 'Übernehmen', zAbbrechen: 'Abbrechen', zBild: 'Ausschnitt des Bildes', zFehler: 'Das Bild ließ sich nicht öffnen (JPEG, PNG oder WebP).',
            bildInfo: 'Wird auf höchstens 480 × 216 Punkte verkleinert und liegt unter einem Schleier der Hintergrundfarbe.',
            datei: 'Datei', vorlage: 'Vorlage', laden: 'Laden', leer: 'Leer (nur Geschwindigkeit)',
            sichern: 'Als Datei sichern (.json)', png: 'Als Bild sichern (.png)', dateiLaden: 'Datei laden',
            senden: 'An mein Auto senden', sendenH: 'An mein Auto senden', schliessen: 'Schließen', kopieren: 'Link kopieren', kopiert: 'Kopiert.',
            sendenSchritte: ['QR-Code mit dem Handy scannen. Die Seite zeigt das Design zur Kontrolle.',
                'In Panoptes: Tacho gestalten → „Design aus Galerie laden“ → Link einfügen → „Laden“.',
                '„Übernehmen und am Tacho zeigen“ tippen (nur im Stand). Panoptes prüft das Design noch einmal.'],
            sendenEhrlich: 'Am einfachsten geht das Einfügen in der Panoptes-Oberfläche am Handy. Ein kurzer Code zum Eintippen im Auto kommt, sobald die Tacho-Galerie online ist.',
            ohneBild: 'Das Hintergrundbild passt nicht in den Link; es bleibt nur in der Datei.',
            ohneBildVorlage: 'Der fertige Hintergrund „{n}“ geht nur als Name mit. Panoptes ab 0.1.43.31 zeigt ihn aus der eigenen Sammlung; ältere Versionen zeigen die Hintergrundfarbe. Die Datei enthält das Bild immer.',
            zuLang: 'Dieses Design ist zu groß für einen Link. Bitte als Datei sichern.',
            codeH: 'Kurzer Code', codeFehler: 'Der Code ließ sich gerade nicht holen. Der Link oben geht immer.',
            sichernInfo: 'Die Datei enthält nur Elemente, Farben und höchstens ein kleines Bild. Keine Orte, Pfade oder Zugangsdaten.',
            lage: 'Lage und Größe', wert: 'Wert', form: 'Form', schrift: 'Schrift', ausrichtung: 'Ausrichtung', akzent: 'Akzentfarbe',
            min: 'Skala von', max: 'Skala bis', drehung: 'Drehung (°)', blick: 'Blick', rahmen: 'Rahmen', dicke: 'Dicke', ecken: 'Ecken (%)',
            paket: 'App (Paketname)', paketInfo: 'z. B. com.google.android.apps.maps',
            vorne: 'Nach vorne', hinten: 'Nach hinten', doppeln: 'Verdoppeln', loeschen: 'Löschen',
            kontrast: 'Kontrast zur Fläche dahinter', kontrastOk: 'gut lesbar', kontrastSchlecht: 'zu blass, die App macht es weiß oder schwarz',
            beimSichern: 'Beim Sichern ändert die Prüfung der App:', alles_ok: 'Alles in Ordnung: die App übernimmt das Design so, wie du es siehst.',
            geladen: 'Geladen.', gesichert: 'Gesichert: ', kaputt: 'Diese Datei ist kein Panoptes-Tacho-Design.',
            pngOk: 'Bild gesichert: ', pngFehler: 'Das Bild ließ sich hier nicht sichern.', tempoDa: 'Die Geschwindigkeit ist schon drauf (genau einmal erlaubt). Sie ist jetzt ausgewählt.',
            einmal: 'Davon ist höchstens eins erlaubt. Das vorhandene ist jetzt ausgewählt.', voll: 'Mehr als 40 Elemente gehen nicht.',
            tempoBleibt: 'Die Geschwindigkeit muss bleiben.', entwurf: 'Dein letzter Entwurf aus diesem Browser ist geladen.',
            groesse: '960 × 432 Pixel wie der Mittelbereich des Fahrerdisplays (Fläche 1000 × 450 Einheiten)',
            tastatur: 'Tastatur: Pfeile verschieben (mit Umschalt in 25er-Schritten), Entf löscht, Strg+Z / Strg+Y.',
            sel: { links: 'links', mitte: 'mitte', rechts: 'rechts', waagrecht: 'waagrecht', senkrecht: 'senkrecht', farbe: 'Farbe', verlauf: 'Verlauf',
                schmal: 'schmal', normal: 'normal', breit: 'breit', nadel: 'Nadel', balken: 'Balken', ring: 'Ring', fahrt: 'in Fahrtrichtung', nord: 'Norden oben',
                beide: 'Fahrt und Ø 10 km', gleitend: 'Ø 10 km',
                tempo: 'Geschwindigkeit', leistung: 'Leistung (kW)', akku: 'Akku (%)', reichweite: 'Reichweite', aussen: 'Außentemperatur', kmstand: 'km-Stand',
                akkutemp: 'Akku-Temperatur', frei: 'frei', kachel: 'Kachel', kreis: 'Kreis',
                thermometer: 'Thermometer', blitz: 'Blitz', blatt: 'Blatt', stecker: 'Stecker', reifen: 'Reifen', tacho: 'Tacho', uhr: 'Uhr', navi: 'Navi',
                musik: 'Musik', auto: 'Auto', gang: 'Gang', limit: 'Limit', verbrauch: 'Verbrauch', reifendruck: 'Reifendruck', medien: 'Medien',
                laden: 'Laden', rekuperation: 'Rekuperation', fahrmodus: 'Fahrmodus',
                sport: 'Sport (kursiv, fett)', flach: 'flach', metall: 'Metall', fein: 'fein', rechteck: 'Rechteck', kombi: 'Kombi-Umriss', zahlen: 'nur Zahlen' },
            typ: { rund: 'Rundinstrument', zahl: 'Zahl', balken: 'Balken', gang: 'Gang', navi: 'Navi-Pfeil', uhr: 'Uhr', karte: 'Karte', app: 'App-Fenster',
                ring: 'Ring', linie: 'Linie', flaeche: 'Fläche', verlauf: 'Verlauf', reifen: 'Reifen (4 Räder)', verbrauch: 'Verbrauch', limit: 'Tempolimit', medien: 'Medien',
                naviinfo: 'Navi-Hinweis', blitzer: 'Blitzer', waechter: 'Wächter-Meldung',
                segmente: 'Segment-Balken', leds: 'LED-Reihe', symbol: 'Symbol', text: 'Beschriftung', modus: 'Fahrmodus', kamera: 'Kamera-Feld' },
            neu: {
                akkutemp: 'Akku-Temp.', segmente_leistung: 'Segmente Leistung', segmente_akku: 'Segmente Akku', leds: 'LED-Reihe', symbol: 'Symbol',
                text: 'Beschriftung', modus: 'Fahrmodus', kamera: 'Kamera-Feld', kachel: 'Kachel mit Rahmen',
                b_kachel_akku: 'Kachel Akku', b_kachel_reichweite: 'Kachel Reichweite', b_kachel_akkutemp: 'Kachel Akku-Temp.', b_kachel_leistung: 'Kachel Leistung',
                b_leiste_leistung: 'Leiste Leistung', b_leiste_akku: 'Leiste Akku', b_gang_box: 'Gang-Box', b_led_saeule: 'LED-Säule',
                b_tacho_sport: 'Sport-Tacho mit Skala', b_tacho_bogen: 'Bogen-Tacho mit Verlauf', b_odo_zeile: 'km-Stand-Zeile', tempo_rund: 'Tempo rund', tempo_zahl: 'Tempo Zahl', leistung_rund: 'Leistung rund', akku_rund: 'Akku rund', akku_balken: 'Akku Balken',
                leistung_balken: 'Leistung Balken', akku_zahl: 'Akku %', reichweite: 'Reichweite', leistung_zahl: 'kW Zahl', aussen: 'Außentemp.', kmstand: 'km-Stand',
                verbrauch: 'Verbrauch', reifen: 'Reifen', limit: 'Tempolimit', medien: 'Medien', karte: 'Karte', navi: 'Navi-Pfeil', uhr: 'Uhr', gang: 'Gang',
                naviinfo: 'Navi-Hinweis (Pfeil, Meter, Straße)', blitzer: 'Blitzer-Hinweis', waechter: 'Wächter-Meldung',
                app: 'App-Fenster', flaeche: 'Fläche', verlauf: 'Verlauf', ring: 'Ring', linie: 'Linie' },
            gruppen: [['Werte', ['tempo_rund', 'tempo_zahl', 'leistung_rund', 'akku_rund', 'akku_balken', 'leistung_balken', 'akku_zahl', 'reichweite', 'leistung_zahl', 'verbrauch', 'aussen', 'kmstand']],
                ['Fahrt', ['reifen', 'limit', 'navi', 'karte', 'medien', 'uhr', 'gang', 'app']], ['Formen', ['flaeche', 'verlauf', 'ring', 'linie']],
                ['Neu in Panoptes 0.1.43.30', ['naviinfo', 'blitzer', 'waechter']],
                ['Neu: Format 3', ['segmente_leistung', 'segmente_akku', 'leds', 'symbol', 'text', 'modus', 'akkutemp', 'kamera', 'kachel']],
                ['Bausteine (Format 3)', ['b_kachel_akku', 'b_kachel_reichweite', 'b_kachel_akkutemp', 'b_kachel_leistung', 'b_leiste_leistung', 'b_leiste_akku',
                    'b_gang_box', 'b_led_saeule', 'b_tacho_sport', 'b_tacho_bogen', 'b_odo_zeile']]],
            v3: 'Dieses Design nutzt neue Elemente (Format 3). Panoptes lädt es ab 0.1.43.30; ältere Versionen sagen „kein Panoptes-Tacho-Design“.',
            anzahl: 'Anzahl', luecke: 'Lücke (%)', zeichen: 'Zeichen', wort: 'Wort', zahlen: 'Zahlen an der Skala', zone: 'Farbzone ab', zonenfarbe: 'Zonenfarbe',
            verlauf2: 'Verlauf bis', rand: 'Rand', randfarbe: 'Randfarbe', mitVerlauf: 'mit Verlauf', mitZone: 'mit Farbzone',
            leuchten: 'Leuchten (0–3)', stilRund: 'Lünette', striche: 'Striche', schraeg: 'Schräg (−30 bis 30)', reifenForm: 'Darstellung', hgForm: 'Form',
            beispiele: { 'graz-klassik': 'Graz klassisch (dunkel)', 'stadt-hell': 'Stadt hell', 'nacht-ruhig': 'Nacht ruhig', 'karte-kombi': 'Karte Kombi', 'sport-kacheln': 'Sport mit Kacheln (Format 3)', 'kamera-reifen': 'Kamera und Reifen (Format 3)' }
        },
        en: {
            fahrt: 'Sample drive', pause: 'Stop', weiter: 'Drive on', warnungen: 'Show warnings', raster: 'Grid',
            hell: 'Light', dunkel: 'Dark', rueck: 'Undo', vor: 'Redo',
            hinzu: 'Add element', ebenen: 'Elements (top = front)', eigenschaften: 'Selected element',
            keins: 'Tap an element in the preview or pick it from the list.',
            hintergrund: 'Background', art: 'Type', farbe: 'Colour', farbe2: 'Second colour', richtung: 'Direction',
            bild: 'Your own picture', bildWaehlen: 'Upload your own picture', bildWeg: 'Remove picture',
            hgSammlung: 'Ready-made backgrounds', hgSammlungInfo: 'One tap applies the picture, the veil colour and, where needed, readable digit colours. All pictures were drawn in code for Panoptes.',
            hgUebernommen: 'Background applied: ', hgFarben: ' – {n} colours adjusted for readability.', hgFehler: 'The background could not be loaded.',
            hgKachel: 'Apply background {n}', zH: 'Crop your own picture', zZiehen: 'Drag to move, mouse wheel or two fingers to zoom. Keyboard: arrow keys move, plus and minus zoom.',
            zZoom: 'Zoom', zHell: 'Brightness', zSchleier: 'Extra darkening', zMit: 'Show as in the cluster (with veil)',
            zSchleierInfo: 'Panoptes always lays a 70 % veil in the background colour over the picture so the digits stay readable. Here you can brighten the picture or darken it further.',
            zGroesse: 'Size: {a} of {b} characters · {w} × {h} points · JPEG quality {q} %', zZuGross: 'The picture does not fit under the limit. Please zoom in more or take another picture.',
            zPrivat: 'The picture stays on this device and is not uploaded anywhere. It only sits in this browser\'s draft until you tap “Save as file”; the file takes it to the car. The link from “Send to my car” carries no picture.',
            zUebernehmen: 'Apply', zAbbrechen: 'Cancel', zBild: 'Picture crop', zFehler: 'The picture could not be opened (JPEG, PNG or WebP).',
            bildInfo: 'Scaled down to at most 480 × 216 points and placed under a veil of the background colour.',
            datei: 'File', vorlage: 'Template', laden: 'Load', leer: 'Empty (speed only)',
            sichern: 'Save as file (.json)', png: 'Save as picture (.png)', dateiLaden: 'Load file',
            senden: 'Send to my car', sendenH: 'Send to my car', schliessen: 'Close', kopieren: 'Copy link', kopiert: 'Copied.',
            sendenSchritte: ['Scan the QR code with your phone. The page shows the design so you can check it.',
                'In Panoptes: Design cluster → “Load design from gallery” → paste the link → “Load”.',
                'Tap “Apply and show in cluster” (only when parked). Panoptes checks the design again.'],
            sendenEhrlich: 'Pasting is easiest in the Panoptes interface on your phone. A short code to type in the car will come as soon as the cluster gallery is online.',
            ohneBild: 'The background picture does not fit into the link; it stays in the file only.',
            ohneBildVorlage: 'The ready-made background “{n}” only travels as a name. Panoptes from 0.1.43.31 shows it from its own collection; older versions show the background colour. The file always contains the picture.',
            zuLang: 'This design is too large for a link. Please save it as a file.',
            codeH: 'Short code', codeFehler: 'The code could not be fetched right now. The link above always works.',
            sichernInfo: 'The file only contains elements, colours and at most one small picture. No places, paths or credentials.',
            lage: 'Position and size', wert: 'Value', form: 'Shape', schrift: 'Font', ausrichtung: 'Alignment', akzent: 'Accent colour',
            min: 'Scale from', max: 'Scale to', drehung: 'Rotation (°)', blick: 'View', rahmen: 'Frame', dicke: 'Thickness', ecken: 'Corners (%)',
            paket: 'App (package name)', paketInfo: 'e.g. com.google.android.apps.maps',
            vorne: 'Bring forward', hinten: 'Send back', doppeln: 'Duplicate', loeschen: 'Delete',
            kontrast: 'Contrast to the area behind', kontrastOk: 'easy to read', kontrastSchlecht: 'too pale, the app makes it white or black',
            beimSichern: 'When saving, the app check changes:', alles_ok: 'All fine: the app takes the design exactly as you see it.',
            geladen: 'Loaded.', gesichert: 'Saved: ', kaputt: 'This file is not a Panoptes cluster design.',
            pngOk: 'Picture saved: ', pngFehler: 'The picture could not be saved here.', tempoDa: 'Speed is already there (allowed exactly once). It is now selected.',
            einmal: 'Only one of these is allowed. The existing one is now selected.', voll: 'More than 40 elements are not possible.',
            tempoBleibt: 'The speed has to stay.', entwurf: 'Your last draft from this browser has been loaded.',
            groesse: '960 × 432 pixels like the centre area of the driver display (area 1000 × 450 units)',
            tastatur: 'Keyboard: arrows move (with Shift in steps of 25), Del deletes, Ctrl+Z / Ctrl+Y.',
            sel: { links: 'left', mitte: 'centre', rechts: 'right', waagrecht: 'horizontal', senkrecht: 'vertical', farbe: 'Colour', verlauf: 'Gradient',
                schmal: 'narrow', normal: 'normal', breit: 'wide', nadel: 'Needle', balken: 'Bar', ring: 'Ring', fahrt: 'driving direction', nord: 'north up',
                beide: 'trip and Ø 10 km', gleitend: 'Ø 10 km',
                tempo: 'Speed', leistung: 'Power (kW)', akku: 'Battery (%)', reichweite: 'Range', aussen: 'Outside temperature', kmstand: 'Odometer',
                akkutemp: 'Battery temperature', frei: 'free', kachel: 'Tile', kreis: 'Circle',
                thermometer: 'Thermometer', blitz: 'Lightning', blatt: 'Leaf', stecker: 'Plug', reifen: 'Tyre', tacho: 'Gauge', uhr: 'Clock', navi: 'Navigation',
                musik: 'Music', auto: 'Car', gang: 'Gear', limit: 'Limit', verbrauch: 'Consumption', reifendruck: 'Tyre pressure', medien: 'Media',
                laden: 'Charging', rekuperation: 'Regen', fahrmodus: 'Drive mode',
                sport: 'Sport (italic, bold)', flach: 'flat', metall: 'Metal', fein: 'fine', rechteck: 'Rectangle', kombi: 'Cluster outline', zahlen: 'numbers only' },
            typ: { rund: 'Round gauge', zahl: 'Number', balken: 'Bar', gang: 'Gear', navi: 'Navigation arrow', uhr: 'Clock', karte: 'Map', app: 'App window',
                ring: 'Ring', linie: 'Line', flaeche: 'Panel', verlauf: 'Gradient', reifen: 'Tyres (4 wheels)', verbrauch: 'Consumption', limit: 'Speed limit', medien: 'Media',
                naviinfo: 'Nav instruction', blitzer: 'Speed camera', waechter: 'Guard message',
                segmente: 'Segment bar', leds: 'LED row', symbol: 'Symbol', text: 'Label', modus: 'Drive mode', kamera: 'Camera field' },
            neu: {
                akkutemp: 'Battery temp.', segmente_leistung: 'Segments power', segmente_akku: 'Segments battery', leds: 'LED row', symbol: 'Symbol',
                text: 'Label', modus: 'Drive mode', kamera: 'Camera field', kachel: 'Tile with border',
                b_kachel_akku: 'Tile battery', b_kachel_reichweite: 'Tile range', b_kachel_akkutemp: 'Tile battery temp.', b_kachel_leistung: 'Tile power',
                b_leiste_leistung: 'Strip power', b_leiste_akku: 'Strip battery', b_gang_box: 'Gear box', b_led_saeule: 'LED column',
                b_tacho_sport: 'Sport gauge with scale', b_tacho_bogen: 'Arc gauge with gradient', b_odo_zeile: 'Odometer line', tempo_rund: 'Speed round', tempo_zahl: 'Speed number', leistung_rund: 'Power round', akku_rund: 'Battery round', akku_balken: 'Battery bar',
                leistung_balken: 'Power bar', akku_zahl: 'Battery %', reichweite: 'Range', leistung_zahl: 'kW number', aussen: 'Outside temp.', kmstand: 'Odometer',
                verbrauch: 'Consumption', reifen: 'Tyres', limit: 'Speed limit', medien: 'Media', karte: 'Map', navi: 'Nav arrow', uhr: 'Clock', gang: 'Gear',
                naviinfo: 'Nav instruction (arrow, metres, street)', blitzer: 'Speed camera notice', waechter: 'Guard message',
                app: 'App window', flaeche: 'Panel', verlauf: 'Gradient', ring: 'Ring', linie: 'Line' },
            gruppen: [['Values', ['tempo_rund', 'tempo_zahl', 'leistung_rund', 'akku_rund', 'akku_balken', 'leistung_balken', 'akku_zahl', 'reichweite', 'leistung_zahl', 'verbrauch', 'aussen', 'kmstand']],
                ['Driving', ['reifen', 'limit', 'navi', 'karte', 'medien', 'uhr', 'gang', 'app']], ['Shapes', ['flaeche', 'verlauf', 'ring', 'linie']],
                ['New in Panoptes 0.1.43.30', ['naviinfo', 'blitzer', 'waechter']],
                ['New: format 3', ['segmente_leistung', 'segmente_akku', 'leds', 'symbol', 'text', 'modus', 'akkutemp', 'kamera', 'kachel']],
                ['Building blocks (format 3)', ['b_kachel_akku', 'b_kachel_reichweite', 'b_kachel_akkutemp', 'b_kachel_leistung', 'b_leiste_leistung', 'b_leiste_akku',
                    'b_gang_box', 'b_led_saeule', 'b_tacho_sport', 'b_tacho_bogen', 'b_odo_zeile']]],
            v3: 'This design uses new elements (format 3). Panoptes loads it from 0.1.43.30; older versions say “not a Panoptes cluster design”.',
            anzahl: 'Count', luecke: 'Gap (%)', zeichen: 'Symbol', wort: 'Word', zahlen: 'Numbers on the scale', zone: 'Colour zone from', zonenfarbe: 'Zone colour',
            verlauf2: 'Gradient to', rand: 'Border', randfarbe: 'Border colour', mitVerlauf: 'with gradient', mitZone: 'with colour zone',
            leuchten: 'Glow (0–3)', stilRund: 'Bezel', striche: 'Ticks', schraeg: 'Slant (−30 to 30)', reifenForm: 'Display', hgForm: 'Shape',
            beispiele: { 'graz-klassik': 'Graz classic (dark)', 'stadt-hell': 'City light', 'nacht-ruhig': 'Calm night', 'karte-kombi': 'Map combo', 'sport-kacheln': 'Sport with tiles (format 3)', 'kamera-reifen': 'Camera and tyres (format 3)' }
        }
    };
    var tx = TX[LANG];

    // ------------------------------------------------------------ Hilfen

    function el(tag, attr, kinder) {
        var e = document.createElement(tag), k;
        if (attr) for (k in attr) if (attr.hasOwnProperty(k)) {
            if (k === 'text') e.textContent = attr[k];
            else if (k === 'klasse') e.className = attr[k];
            else if (k.indexOf('on') === 0) e.addEventListener(k.slice(2), attr[k]);
            else e.setAttribute(k, attr[k]);
        }
        (kinder || []).forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
        return e;
    }
    function knopf(text, f, klasse, titel) {
        return el('button', { type: 'button', klasse: 'dz-k' + (klasse ? ' ' + klasse : ''), text: text, onclick: f, title: titel || text });
    }
    function klemme(v, a, b) { return v < a ? a : v > b ? b : v; }
    function feld(label, eingabe, info) {
        return el('label', { klasse: 'dz-feld' }, [el('span', { text: label }), eingabe, info ? el('small', { text: info }) : null]);
    }

    // ------------------------------------------------------------ Zustand

    var design = null, sel = -1, zurueck = [], vorwaerts = [];
    var raster = true, laeuft = true, warnZeigen = false, sek = 0, letzt = 0;

    function merken() {
        zurueck.push(JSON.stringify(design));
        if (zurueck.length > 60) zurueck.shift();
        vorwaerts = [];
    }
    function rueck() {
        if (!zurueck.length) return;
        vorwaerts.push(JSON.stringify(design));
        design = JSON.parse(zurueck.pop());
        sel = Math.min(sel, design.elemente.length - 1);
        alles();
    }
    function vor() {
        if (!vorwaerts.length) return;
        zurueck.push(JSON.stringify(design));
        design = JSON.parse(vorwaerts.pop());
        sel = Math.min(sel, design.elemente.length - 1);
        alles();
    }
    function speichernLokal() {
        try { localStorage.setItem(SPEICHER, JSON.stringify(design)); } catch (x) { /* privat: geht nicht, egal */ }
    }

    /** Mindestgrößen wie die Prüfung, damit Editor und App dasselbe zeigen. */
    function mindest(e) {
        if (e.wert === 'tempo' && (e.typ === 'rund' || e.typ === 'zahl')) return [R.TEMPO_MIN_BREITE, R.TEMPO_MIN_HOEHE];
        if (e.typ === 'kamera') return [R.KAMERA_MIN_BREITE, R.KAMERA_MIN_HOEHE];
        if (e.typ === 'karte') return [R.KARTE_MIN_BREITE, R.KARTE_MIN_HOEHE];
        if (e.typ === 'app') return [R.APP_MIN_BREITE, R.APP_MIN_HOEHE];
        return [R.MIN_GROESSE, R.MIN_GROESSE];
    }
    function einpassen(e) {
        var m = mindest(e);
        e.b = klemme(Math.round(e.b), m[0], R.BREITE);
        e.h = klemme(Math.round(e.h), m[1], R.HOEHE);
        e.x = klemme(Math.round(e.x), 0, R.BREITE - e.b);
        e.y = klemme(Math.round(e.y), 0, R.HOEHE - e.h);
    }

    // ------------------------------------------------------------ Aufbau

    wurzel.innerHTML = '';
    var leiste = el('div', { klasse: 'dz-leiste', role: 'toolbar' });
    var kFahrt = knopf('⏸ ' + tx.pause, function () { laeuft = !laeuft; kFahrt.textContent = laeuft ? '⏸ ' + tx.pause : '▶ ' + tx.weiter; });
    var cWarn = el('input', { type: 'checkbox', onchange: function () { warnZeigen = cWarn.checked; daten(); } });
    var cRaster = el('input', { type: 'checkbox', onchange: function () { raster = cRaster.checked; boxen(); } });
    cRaster.checked = true;
    var kRueck = knopf('↶ ' + tx.rueck, rueck), kVor = knopf('↷ ' + tx.vor, vor);
    leiste.appendChild(el('span', { klasse: 'dz-gruppe' }, [kFahrt, el('label', { klasse: 'dz-schalter' }, [cWarn, ' ' + tx.warnungen])]));
    leiste.appendChild(el('span', { klasse: 'dz-gruppe' }, [
        knopf('☾ ' + tx.dunkel, function () { merken(); design = K.farbschema(design, 'dunkel'); alles(); }),
        knopf('☀ ' + tx.hell, function () { merken(); design = K.farbschema(design, 'hell'); alles(); })]));
    leiste.appendChild(el('span', { klasse: 'dz-gruppe' }, [kRueck, kVor, el('label', { klasse: 'dz-schalter' }, [cRaster, ' ' + tx.raster])]));

    var buehne = el('div', { klasse: 'dz-buehne' });
    var canvas = el('canvas', { klasse: 'dz-canvas', 'aria-label': tx.groesse, role: 'img' });
    var ebene = el('div', { klasse: 'dz-ebene' });
    var hilfsX = el('div', { klasse: 'dz-hilfe dz-hx', hidden: '' }), hilfsY = el('div', { klasse: 'dz-hilfe dz-hy', hidden: '' });
    buehne.appendChild(canvas);
    buehne.appendChild(ebene);
    ebene.appendChild(hilfsX);
    ebene.appendChild(hilfsY);
    var vorschau = el('figure', { klasse: 'dz-vorschau' }, [buehne, el('figcaption', { text: tx.groesse })]);

    var meldung = el('p', { klasse: 'dz-meldung', role: 'status', 'aria-live': 'polite' });
    var pruefung = el('div', { klasse: 'dz-pruefung', 'aria-live': 'polite' });

    // Hinzufügen
    var hinzu = el('section', { klasse: 'dz-teil' }, [el('h3', { text: tx.hinzu })]);
    tx.gruppen.forEach(function (g) {
        var r = el('div', { klasse: 'dz-palette' });
        g[1].forEach(function (art) { r.appendChild(knopf('+ ' + tx.neu[art], function () { hinzufuegen(art); }, 'klein')); });
        hinzu.appendChild(el('h4', { text: g[0] }));
        hinzu.appendChild(r);
    });

    // Liste
    var liste = el('ol', { klasse: 'dz-liste' });
    var listeTeil = el('section', { klasse: 'dz-teil' }, [el('h3', { text: tx.ebenen }), liste]);

    // Eigenschaften
    var eig = el('div', { klasse: 'dz-eig' });
    var eigTeil = el('section', { klasse: 'dz-teil' }, [el('h3', { text: tx.eigenschaften }), eig]);

    // Hintergrund
    var hg = el('div', { klasse: 'dz-eig' });
    var hgTeil = el('section', { klasse: 'dz-teil' }, [el('h3', { text: tx.hintergrund }), hg]);
    var bildEingabe = el('input', { type: 'file', accept: 'image/png,image/jpeg,image/webp', hidden: '', onchange: function () { bildLaden(bildEingabe.files[0]); bildEingabe.value = ''; } });

    // Datei
    var vorlageWahl = el('select', { 'aria-label': tx.vorlage });
    vorlageWahl.appendChild(el('option', { value: '', text: tx.leer }));
    var BEISPIELE = {};
    Array.prototype.forEach.call(document.querySelectorAll('script[type="application/json"][data-beispiel]'), function (s) {
        var n = s.getAttribute('data-beispiel');
        BEISPIELE[n] = s.textContent;
        var gr = s.getAttribute('data-gruppe') || '', ziel = null;
        Array.prototype.forEach.call(vorlageWahl.querySelectorAll('optgroup'), function (o) { if (o.label === gr) ziel = o; });
        if (gr && !ziel) { ziel = el('optgroup', { label: gr }); vorlageWahl.appendChild(ziel); }
        (ziel || vorlageWahl).appendChild(el('option', { value: n, text: s.getAttribute('data-name') || tx.beispiele[n] || n }));
    });
    var dateiEingabe = el('input', { type: 'file', accept: '.json,application/json', hidden: '', onchange: function () { dateiLaden(dateiEingabe.files[0]); dateiEingabe.value = ''; } });
    var dateiTeil = el('section', { klasse: 'dz-teil dz-datei' }, [
        el('h3', { text: tx.datei }),
        el('div', { klasse: 'dz-reihe' }, [feld(tx.vorlage, vorlageWahl), knopf(tx.laden, vorlageLaden)]),
        el('div', { klasse: 'dz-reihe' }, [knopf('📲 ' + tx.senden, senden, 'haupt gross'), knopf('⤓ ' + tx.sichern, sichern), knopf('🖼 ' + tx.png, pngSichern),
            knopf('⤒ ' + tx.dateiLaden, function () { dateiEingabe.click(); })]),
        el('small', { text: tx.sichernInfo }), dateiEingabe, bildEingabe]);

    var links = el('div', { klasse: 'dz-spalte' }, [hinzu, hgTeil]);
    var rechts = el('div', { klasse: 'dz-spalte' }, [eigTeil, listeTeil]);
    wurzel.appendChild(leiste);
    wurzel.appendChild(vorschau);
    wurzel.appendChild(meldung);
    wurzel.appendChild(pruefung);
    wurzel.appendChild(dateiTeil);
    wurzel.appendChild(el('div', { klasse: 'dz-raster' }, [links, rechts]));
    wurzel.appendChild(el('p', { klasse: 'dz-klein', text: tx.tastatur }));

    var tacho = T.create(canvas, { design: T.EIGEN });

    function melden(text, schlecht) {
        meldung.textContent = text;
        meldung.className = 'dz-meldung' + (schlecht ? ' schlecht' : ' gut');
    }

    // ------------------------------------------------------------ Zeichnen der Oberfläche

    function name(e) {
        var n = tx.typ[e.typ] || e.typ;
        if (e.wert) n += ': ' + (tx.sel[e.wert] || e.wert);
        return n;
    }

    function alles() {
        tacho.eigen(K.kopie(design));
        boxen();
        listeZeigen();
        eigZeigen();
        hgZeigen();
        pruefen();
        kRueck.disabled = !zurueck.length;
        kVor.disabled = !vorwaerts.length;
        speichernLokal();
    }
    /** Nur Vorschau, Boxen und Prüfung (beim Ziehen, ohne die Felder neu zu bauen). */
    function leicht() {
        tacho.eigen(K.kopie(design));
        boxen();
        pruefen();
    }

    function pruefen() {
        var ex = K.exportieren(design);
        pruefung.innerHTML = '';
        if (!ex) return;
        var w = K.warnText(ex.warnungen, LANG);
        var v3 = T.istV3 && T.istV3(ex.eigen) ? el('p', { klasse: 'dz-klein', text: 'ℹ ' + tx.v3 }) : null;
        if (!w.length) { pruefung.appendChild(el('p', { klasse: 'gut', text: '✓ ' + tx.alles_ok })); if (v3) pruefung.appendChild(v3); pruefung.className = 'dz-pruefung gut'; return; }
        pruefung.className = 'dz-pruefung schlecht';
        pruefung.appendChild(el('p', { text: '⚠ ' + tx.beimSichern }));
        var ul = el('ul');
        w.forEach(function (s) { ul.appendChild(el('li', { text: s })); });
        pruefung.appendChild(ul);
        if (v3) pruefung.appendChild(v3);
    }

    function boxen() {
        Array.prototype.slice.call(ebene.querySelectorAll('.dz-box')).forEach(function (b) { b.parentNode.removeChild(b); });
        ebene.classList.toggle('mit-raster', raster);
        design.elemente.forEach(function (e, i) {
            var b = el('div', { klasse: 'dz-box' + (i === sel ? ' gewaehlt' : '') + (R.FORMEN.indexOf(e.typ) >= 0 ? ' form' : ''),
                'data-i': String(i), title: name(e), 'aria-label': name(e) });
            b.style.left = (e.x / R.BREITE * 100) + '%';
            b.style.top = (e.y / R.HOEHE * 100) + '%';
            b.style.width = (e.b / R.BREITE * 100) + '%';
            b.style.height = (e.h / R.HOEHE * 100) + '%';
            b.style.zIndex = String(i + 1);
            if (i === sel) b.appendChild(el('span', { klasse: 'dz-griff', 'data-griff': '1', title: '↘' }));
            b.addEventListener('pointerdown', ziehenStart);
            ebene.appendChild(b);
        });
    }

    function listeZeigen() {
        liste.innerHTML = '';
        for (var i = design.elemente.length - 1; i >= 0; i--) {
            (function (i) {
                var e = design.elemente[i];
                var li = el('li', { klasse: i === sel ? 'gewaehlt' : '' }, [
                    el('button', { type: 'button', klasse: 'dz-name', text: name(e), onclick: function () { waehlen(i); } }),
                    el('span', { klasse: 'dz-punkt', style: 'background:' + (e.typ === 'balken' ? e.akzent : e.farbe) })]);
                liste.appendChild(li);
            })(i);
        }
    }

    function waehlen(i) { sel = i; boxen(); listeZeigen(); eigZeigen(); }

    function farbwahl(wert, f) {
        var c = el('input', { type: 'color', value: wert.toLowerCase() });
        var t = el('input', { type: 'text', value: wert, maxlength: '7', size: '8', pattern: '#[0-9A-Fa-f]{6}', spellcheck: 'false' });
        c.addEventListener('input', function () { t.value = c.value.toUpperCase(); f(t.value, false); });
        c.addEventListener('change', function () { f(c.value.toUpperCase(), true); });
        t.addEventListener('change', function () { if (/^#[0-9A-Fa-f]{6}$/.test(t.value)) { c.value = t.value.toLowerCase(); f(t.value.toUpperCase(), true); } else t.value = wert; });
        return el('span', { klasse: 'dz-farbe' }, [c, t]);
    }
    function auswahl(wert, werte, f) {
        var s = el('select', { onchange: function () { f(s.value); } });
        werte.forEach(function (w) { var o = el('option', { value: w, text: tx.sel[w] || w }); if (w === wert) o.selected = true; s.appendChild(o); });
        return s;
    }
    function zahlFeld(wert, a, b, f) {
        var z = el('input', { type: 'number', value: String(wert), min: String(a), max: String(b), step: '1', inputmode: 'numeric' });
        z.addEventListener('change', function () { var v = parseInt(z.value, 10); if (isFinite(v)) f(klemme(v, a, b)); else z.value = wert; });
        return z;
    }

    /** Eine Eigenschaft ändern; schwer = ganze Oberfläche neu (z. B. andere Felder). */
    var farbMerk = false;
    function setze(k, v, schwer, ohneMerken) {
        if (!ohneMerken) merken();
        var e = design.elemente[sel];
        e[k] = v;
        if (k === 'wert' || k === 'b' || k === 'h' || k === 'x' || k === 'y') einpassen(e);
        if (k === 'min' || k === 'max') { if (e.max <= e.min) { e.max = e.min + 1; } }
        if (schwer) alles(); else { leicht(); listeZeigen(); kontrastZeigen(); speichernLokal(); kRueck.disabled = !zurueck.length; }
    }
    function farbeSetzen(k) {
        return function (v, fertig) {
            if (!farbMerk) { merken(); farbMerk = true; }
            if (fertig) farbMerk = false;
            setze(k, v, false, true);
        };
    }

    var kontrastZeile = null;
    function kontrastZeigen() {
        if (!kontrastZeile) return;
        var k = sel >= 0 ? T.kontrastElement(design, sel) : null;
        if (k === null) { kontrastZeile.textContent = ''; return; }
        var ok = k >= R.MIN_KONTRAST;
        kontrastZeile.textContent = tx.kontrast + ': ' + k.toFixed(1).replace('.', LANG === 'de' ? ',' : '.') + ' : 1 — ' + (ok ? '✓ ' + tx.kontrastOk : '⚠ ' + tx.kontrastSchlecht);
        kontrastZeile.className = 'dz-kontrast ' + (ok ? 'gut' : 'schlecht');
    }

    function eigZeigen() {
        eig.innerHTML = '';
        kontrastZeile = null;
        if (sel < 0 || !design.elemente[sel]) { eig.appendChild(el('p', { klasse: 'dz-klein', text: tx.keins })); return; }
        var e = design.elemente[sel], t = e.typ;
        eig.appendChild(el('p', { klasse: 'dz-titel', text: name(e) }));
        var m = mindest(e);
        eig.appendChild(el('div', { klasse: 'dz-vier' }, [
            feld('x', zahlFeld(e.x, 0, R.BREITE, function (v) { setze('x', v); boxen(); eigZeigen(); })),
            feld('y', zahlFeld(e.y, 0, R.HOEHE, function (v) { setze('y', v); eigZeigen(); })),
            feld(LANG === 'de' ? 'Breite' : 'Width', zahlFeld(e.b, m[0], R.BREITE, function (v) { setze('b', v); eigZeigen(); })),
            feld(LANG === 'de' ? 'Höhe' : 'Height', zahlFeld(e.h, m[1], R.HOEHE, function (v) { setze('h', v); eigZeigen(); }))]));
        if (t === 'rund' || t === 'zahl' || t === 'balken' || t === 'segmente' || t === 'leds') {
            var werte = t === 'rund' ? R.RUND_WERTE : t === 'zahl' ? R.ZAHL_WERTE : t === 'balken' ? R.BALKEN_WERTE : t === 'segmente' ? R.SEGMENT_WERTE : R.LED_WERTE;
            var pflicht = t === 'rund' || t === 'zahl';
            eig.appendChild(feld(tx.wert, auswahl(e.wert, werte, function (v) {
                var istT = function (x) { return x.wert === 'tempo' && (x.typ === 'rund' || x.typ === 'zahl'); };
                if (pflicht && v === 'tempo' && K.hat(design, istT) >= 0) { melden(tx.tempoDa, true); eigZeigen(); return; }
                if (pflicht && e.wert === 'tempo') { melden(tx.tempoBleibt, true); eigZeigen(); return; }
                merken(); e.wert = v;
                if (t !== 'zahl') { var s = v === 'leistung' ? [-50, 150] : v === 'tempo' ? [0, 200] : v === 'akkutemp' ? [-20, 60] : v === 'reichweite' ? [0, 500] : [0, 100]; e.min = s[0]; e.max = s[1]; }
                einpassen(e); alles();
            })));
        }
        eig.appendChild(feld(t === 'balken' ? tx.farbe + ' (' + (LANG === 'de' ? 'Spur' : 'track') + ')' : tx.farbe, farbwahl(e.farbe, farbeSetzen('farbe'))));
        if (e.akzent !== undefined) eig.appendChild(feld(tx.akzent, farbwahl(e.akzent, farbeSetzen('akzent'))));
        if (t === 'verlauf') eig.appendChild(feld(tx.farbe2, farbwahl(e.farbe2, farbeSetzen('farbe2'))));
        if (t === 'rund') eig.appendChild(feld(tx.form, auswahl(e.form, R.ZEIGERFORMEN, function (v) { setze('form', v); })));
        if (e.schrift !== undefined) eig.appendChild(feld(tx.schrift, auswahl(e.schrift, R.SCHRIFTEN_FREI || R.SCHRIFTEN, function (v) { setze('schrift', v); })));
        if (e.ausrichtung !== undefined) eig.appendChild(feld(tx.ausrichtung, auswahl(e.ausrichtung, R.AUSRICHTUNGEN, function (v) { setze('ausrichtung', v); })));
        if (e.richtung !== undefined) eig.appendChild(feld(tx.richtung, auswahl(e.richtung, R.RICHTUNGEN, function (v) { setze('richtung', v); })));
        if (t === 'verbrauch') eig.appendChild(feld(tx.art, auswahl(e.art, R.VERBRAUCH_ARTEN, function (v) { setze('art', v); })));
        if (t === 'symbol') {
            eig.appendChild(feld(tx.zeichen, auswahl(e.zeichen, R.SYMBOLE, function (v) { setze('zeichen', v); })));
            eig.appendChild(feld(tx.form, auswahl(e.form, R.SYMBOL_FORMEN, function (v) { setze('form', v); })));
        }
        if (t === 'text') eig.appendChild(feld(tx.wort, auswahl(e.wort, R.WOERTER, function (v) { setze('wort', v, true); })));
        if (t === 'segmente' || t === 'leds') {
            eig.appendChild(el('div', { klasse: 'dz-vier' }, [
                feld(tx.anzahl, zahlFeld(e.anzahl, t === 'segmente' ? 4 : 3, t === 'segmente' ? 40 : 12, function (v) { setze('anzahl', v); })),
                t === 'segmente' ? feld(tx.luecke, zahlFeld(e.luecke, 0, 60, function (v) { setze('luecke', v); })) : null]));
        }
        if (t === 'leds') eig.appendChild(feld(tx.verlauf2, farbwahl(e.akzent2, farbeSetzen('akzent2'))));
        if (t === 'segmente' || t === 'rund') {
            var cv = el('input', { type: 'checkbox' });
            cv.checked = !!e.akzent2;
            cv.addEventListener('change', function () { merken(); if (cv.checked) e.akzent2 = '#FFB020'; else delete e.akzent2; alles(); });
            eig.appendChild(el('label', { klasse: 'dz-schalter' }, [cv, ' ' + tx.mitVerlauf]));
            if (e.akzent2) eig.appendChild(feld(tx.verlauf2, farbwahl(e.akzent2, farbeSetzen('akzent2'))));
        }
        if (t === 'rund') {
            var cz = el('input', { type: 'checkbox' });
            cz.checked = !!e.zahlen;
            cz.addEventListener('change', function () { merken(); if (cz.checked) e.zahlen = true; else delete e.zahlen; alles(); });
            eig.appendChild(el('label', { klasse: 'dz-schalter' }, [cz, ' ' + tx.zahlen]));
            var co = el('input', { type: 'checkbox' });
            co.checked = e.zone !== undefined;
            co.addEventListener('change', function () {
                merken();
                if (co.checked) { e.zone = Math.round(e.min + (e.max - e.min) * 0.8); e.zonenfarbe = '#FF4B3E'; } else { delete e.zone; delete e.zonenfarbe; }
                alles();
            });
            eig.appendChild(el('label', { klasse: 'dz-schalter' }, [co, ' ' + tx.mitZone]));
            if (e.zone !== undefined) {
                eig.appendChild(el('div', { klasse: 'dz-vier' }, [feld(tx.zone, zahlFeld(e.zone, e.min, e.max, function (v) { setze('zone', v); }))]));
                eig.appendChild(feld(tx.zonenfarbe, farbwahl(e.zonenfarbe, farbeSetzen('zonenfarbe'))));
            }
        }
        if (t === 'flaeche') {
            eig.appendChild(feld(tx.rand, zahlFeld(e.rand || 0, 0, 12, function (v) {
                merken();
                if (v > 0) { e.rand = v; if (!e.randfarbe) e.randfarbe = '#35D0E6'; } else { delete e.rand; delete e.randfarbe; }
                alles();
            })));
            if (e.rand) eig.appendChild(feld(tx.randfarbe, farbwahl(e.randfarbe, farbeSetzen('randfarbe'))));
        }
        if (t === 'rund' || t === 'balken' || t === 'segmente' || t === 'leds') {
            eig.appendChild(el('div', { klasse: 'dz-vier' }, [
                feld(tx.min, zahlFeld(e.min, -1000, 1000, function (v) { setze('min', v); eigZeigen(); })),
                feld(tx.max, zahlFeld(e.max, -1000, 1000, function (v) { setze('max', v); eigZeigen(); })),
                t === 'rund' ? feld(tx.drehung, zahlFeld(e.drehung, -180, 180, function (v) { setze('drehung', v); })) : null]));
        }
        if (t === 'karte') eig.appendChild(feld(tx.blick, auswahl(e.blick, R.KARTE_BLICKE, function (v) { setze('blick', v); })));
        if (e.rahmen !== undefined) eig.appendChild(feld(tx.rahmen, zahlFeld(e.rahmen, 0, 12, function (v) { setze('rahmen', v); })));
        if (e.dicke !== undefined) eig.appendChild(feld(tx.dicke, zahlFeld(e.dicke, 1, 60, function (v) { setze('dicke', v); })));
        if (e.ecken !== undefined) eig.appendChild(feld(tx.ecken, zahlFeld(e.ecken, 0, 100, function (v) { setze('ecken', v); })));
        if (t === 'app') {
            var p = el('input', { type: 'text', value: e.paket || '', maxlength: '120', spellcheck: 'false', placeholder: tx.paketInfo });
            p.addEventListener('change', function () { setze('paket', T.elementPruefen({ typ: 'app', paket: p.value }, []).paket); p.value = design.elemente[sel].paket; });
            eig.appendChild(feld(tx.paket, p, tx.paketInfo));
        }
        // Stil-Paket (Format 3): nur gespeichert, wenn vom Standard abweichend
        function opt(k, v, std) { merken(); if (v === std) delete e[k]; else e[k] = v; alles(); }
        if (R.LEUCHT_TYPEN && R.LEUCHT_TYPEN.indexOf(t) >= 0) {
            eig.appendChild(feld(tx.leuchten, zahlFeld(e.leuchten || 0, 0, R.LEUCHTEN_MAX, function (v) { opt('leuchten', v, 0); })));
        }
        if (t === 'rund' && R.RUND_STILE) {
            eig.appendChild(el('div', { klasse: 'dz-vier' }, [
                feld(tx.stilRund, auswahl(e.stil || 'flach', R.RUND_STILE, function (v) { opt('stil', v, 'flach'); })),
                feld(tx.striche, auswahl(e.striche || 'normal', R.STRICHE, function (v) { opt('striche', v, 'normal'); }))]));
        }
        if (t === 'flaeche' && R.SCHRAEG_MAX) {
            eig.appendChild(feld(tx.schraeg, zahlFeld(e.schraeg || 0, -R.SCHRAEG_MAX, R.SCHRAEG_MAX, function (v) { opt('schraeg', v, 0); })));
        }
        if (t === 'reifen' && R.REIFEN_FORMEN) {
            eig.appendChild(feld(tx.reifenForm, auswahl(e.form || 'zahlen', R.REIFEN_FORMEN, function (v) { opt('form', v, 'zahlen'); })));
        }
        kontrastZeile = el('p', { klasse: 'dz-kontrast' });
        eig.appendChild(kontrastZeile);
        kontrastZeigen();
        eig.appendChild(el('div', { klasse: 'dz-reihe' }, [
            knopf('▲ ' + tx.vorne, function () { ebeneTauschen(1); }, 'klein'),
            knopf('▼ ' + tx.hinten, function () { ebeneTauschen(-1); }, 'klein'),
            knopf('⧉ ' + tx.doppeln, doppeln, 'klein'),
            knopf('✕ ' + tx.loeschen, loeschen, 'klein gefahr')]));
    }

    function hgZeigen() {
        hg.innerHTML = '';
        var h = design.hintergrund;
        hg.appendChild(feld(tx.art, auswahl(h.art, R.HG_ARTEN, function (v) { merken(); h.art = v; alles(); })));
        if (R.HG_FORMEN) hg.appendChild(feld(tx.hgForm, auswahl(h.form || 'rechteck', R.HG_FORMEN, function (v) {
            merken(); if (v === 'rechteck') delete h.form; else h.form = v; alles();
        })));
        hg.appendChild(feld(tx.farbe, farbwahl(h.farbe, function (v, fertig) { if (!farbMerk) { merken(); farbMerk = true; } if (fertig) farbMerk = false; h.farbe = v; leicht(); speichernLokal(); })));
        if (h.art === 'verlauf') {
            hg.appendChild(feld(tx.farbe2, farbwahl(h.farbe2, function (v, fertig) { if (!farbMerk) { merken(); farbMerk = true; } if (fertig) farbMerk = false; h.farbe2 = v; leicht(); speichernLokal(); })));
            hg.appendChild(feld(tx.richtung, auswahl(h.richtung, R.RICHTUNGEN, function (v) { merken(); h.richtung = v; alles(); })));
        }
        hg.appendChild(el('div', { klasse: 'dz-reihe' }, [knopf('⤒ ' + tx.bildWaehlen, function () { bildEingabe.click(); }, 'klein'),
            design.bild ? knopf(tx.bildWeg, function () { merken(); delete design.bild; delete design.hintergrund.vorlage; alles(); }, 'klein') : null]));
        hg.appendChild(el('small', { text: tx.bildInfo }));
        if (hgGalerie) {
            hg.appendChild(el('h4', { text: tx.hgSammlung }));
            hg.appendChild(el('small', { text: tx.hgSammlungInfo }));
            Array.prototype.forEach.call(hgGalerie.children, function (k) {
                k.setAttribute('aria-pressed', design.bild && design.hintergrund.vorlage === k.getAttribute('data-hg') ? 'true' : 'false');
            });
            hg.appendChild(hgGalerie);
        }
    }

    // ------------------------------------------------------------ Fertige Hintergründe (tacho-hintergruende.js)

    var HG = window.PanoptesTachoHintergruende;
    var hgBasis = (function () {
        var s = document.querySelector('script[src*="tacho-hintergruende.js"]');
        return s ? s.getAttribute('src').replace(/tacho-hintergruende\.js.*$/, '') : '';
    })();
    var hgGalerie = HG && HG.LISTE && HG.LISTE.length ? el('div', { klasse: 'dz-hg-galerie', role: 'group', 'aria-label': tx.hgSammlung }) : null;
    if (hgGalerie) HG.LISTE.forEach(function (h) {
        var name = LANG === 'en' ? h.en : h.de;
        var k = el('button', { type: 'button', klasse: 'dz-hgk', 'data-hg': h.id, 'aria-pressed': 'false', title: name,
            'aria-label': tx.hgKachel.replace('{n}', name), onclick: function () { hgWaehlen(h); } }, [
            el('img', { src: hgBasis + h.datei, alt: '', loading: 'lazy', width: '480', height: '216' }),
            el('span', { klasse: 'dz-hgk-schleier', style: 'background:' + h.schleier }),
            el('span', { klasse: 'dz-hgk-ziffer', style: 'color:' + h.ziffern, text: '88' }),
            el('span', { klasse: 'dz-hgk-name', text: name })]);
        hgGalerie.appendChild(k);
    });
    function hgWaehlen(h) {
        HG.laden(h.id, hgBasis, function (daten) {
            if (!daten || daten.length > R.MAX_BILD) { melden(tx.hgFehler, true); return; }
            merken();
            var n = K.hintergrundAnwenden(design, h, daten);
            alles();
            melden(tx.hgUebernommen + (LANG === 'en' ? h.en : h.de) + (n ? tx.hgFarben.replace('{n}', n) : '.'));
        });
    }

    // ------------------------------------------------------------ Bearbeiten

    function hinzufuegen(art) {
        if (art.indexOf('b_') === 0) {
            var teile = K.baustein(art.slice(2), design);
            if (!teile) { melden(tx.tempoDa, true); return; }
            if (design.elemente.length + teile.length > R.MAX_ELEMENTE) { melden(tx.voll, true); return; }
            merken();
            design.elemente = design.elemente.concat(teile);
            sel = design.elemente.length - 1;
            alles();
            melden('');
            return;
        }
        if (design.elemente.length >= R.MAX_ELEMENTE) { melden(tx.voll, true); return; }
        var n = K.neuesElement(art, design.hintergrund && T.kontrast('#FFFFFF', design.hintergrund.farbe) < 4.5 ? '#0B1117' : '#FFFFFF');
        var vorhanden = -1;
        if (n.wert === 'tempo') vorhanden = K.hat(design, function (x) { return x.wert === 'tempo'; });
        else if (n.typ === 'karte' || n.typ === 'app' || n.typ === 'kamera') vorhanden = K.hat(design, function (x) { return x.typ === n.typ; });
        if (vorhanden >= 0) { waehlen(vorhanden); melden(n.wert === 'tempo' ? tx.tempoDa : tx.einmal, true); return; }
        merken();
        if (R.FORMEN.indexOf(n.typ) >= 0) { design.elemente.unshift(n); sel = 0; }   // Formen nach hinten
        else { design.elemente.push(n); sel = design.elemente.length - 1; }
        alles();
        melden('');
    }
    function loeschen() {
        if (sel < 0) return;
        var weg = design.elemente[sel];
        if (weg.wert === 'tempo' && (weg.typ === 'rund' || weg.typ === 'zahl')) { melden(tx.tempoBleibt, true); return; }
        merken();
        design.elemente.splice(sel, 1);
        sel = -1;
        alles();
    }
    function doppeln() {
        if (sel < 0) return;
        var e = design.elemente[sel];
        if ((e.wert === 'tempo' && (e.typ === 'rund' || e.typ === 'zahl')) || e.typ === 'karte' || e.typ === 'app' || e.typ === 'kamera') { melden(e.wert === 'tempo' ? tx.tempoDa : tx.einmal, true); return; }
        if (design.elemente.length >= R.MAX_ELEMENTE) { melden(tx.voll, true); return; }
        merken();
        var k = K.kopie(e);
        k.x += 25; k.y += 25;
        einpassen(k);
        design.elemente.splice(sel + 1, 0, k);
        sel++;
        alles();
    }
    function ebeneTauschen(r) {
        var j = sel + r;
        if (sel < 0 || j < 0 || j >= design.elemente.length) return;
        merken();
        var a = design.elemente[sel];
        design.elemente[sel] = design.elemente[j];
        design.elemente[j] = a;
        sel = j;
        alles();
    }

    // Ziehen und Größe ändern (Maus, Finger, Stift)
    var zug = null;
    var FANG = 10;
    function einheiten(ev) {
        var r = ebene.getBoundingClientRect();
        return { x: (ev.clientX - r.left) / r.width * R.BREITE, y: (ev.clientY - r.top) / r.height * R.HOEHE };
    }
    function ziehenStart(ev) {
        var i = parseInt(this.getAttribute('data-i'), 10);
        if (ev.button !== undefined && ev.button !== 0) return;
        ev.preventDefault();
        if (i !== sel) waehlen(i);
        var e = design.elemente[i], p = einheiten(ev);
        zug = { i: i, griff: !!(ev.target && ev.target.getAttribute('data-griff')), p: p, x: e.x, y: e.y, b: e.b, h: e.h, vorher: JSON.stringify(design), bewegt: false };
        ebene.setPointerCapture(ev.pointerId);
    }
    /** Fangen an Raster, Bildmitte, Rändern und Kanten anderer Elemente; Hilfslinie zeigen. */
    function fangen(wert, laenge, achse, i) {
        var ziele = [0, (achse === 'x' ? R.BREITE : R.HOEHE) / 2, achse === 'x' ? R.BREITE : R.HOEHE];
        design.elemente.forEach(function (o, j) {
            if (j === i) return;
            var a = achse === 'x' ? o.x : o.y, l = achse === 'x' ? o.b : o.h;
            ziele.push(a, a + l / 2, a + l);
        });
        var best = null, linie = null;
        [[0, wert], [laenge / 2, wert + laenge / 2], [laenge, wert + laenge]].forEach(function (k) {
            ziele.forEach(function (z) {
                var d = Math.abs(k[1] - z);
                if (d <= FANG && (best === null || d < Math.abs(best.d))) best = { d: d, neu: z - k[0], linie: z };
            });
        });
        if (best) { linie = best.linie; return { v: best.neu, linie: linie }; }
        return { v: raster ? Math.round(wert / 25) * 25 : wert, linie: null };
    }
    function hilfe(div, wert, achse) {
        if (wert === null) { div.hidden = true; return; }
        div.hidden = false;
        if (achse === 'x') div.style.left = (wert / R.BREITE * 100) + '%'; else div.style.top = (wert / R.HOEHE * 100) + '%';
    }
    ebene.addEventListener('pointermove', function (ev) {
        if (!zug) return;
        var p = einheiten(ev), dx = p.x - zug.p.x, dy = p.y - zug.p.y, e = design.elemente[zug.i];
        if (!zug.bewegt && Math.abs(dx) < 2 && Math.abs(dy) < 2) return;
        zug.bewegt = true;
        if (zug.griff) {
            var m = mindest(e);
            var nb = zug.b + dx, nh = zug.h + dy;
            if (raster) { nb = Math.round((zug.x + nb) / 25) * 25 - zug.x; nh = Math.round((zug.y + nh) / 25) * 25 - zug.y; }
            e.b = klemme(Math.round(nb), m[0], R.BREITE - e.x);
            e.h = klemme(Math.round(nh), m[1], R.HOEHE - e.y);
            hilfe(hilfsX, null); hilfe(hilfsY, null);
        } else {
            var fx = fangen(zug.x + dx, e.b, 'x', zug.i), fy = fangen(zug.y + dy, e.h, 'y', zug.i);
            e.x = fx.v; e.y = fy.v;
            einpassen(e);
            hilfe(hilfsX, fx.linie, 'x'); hilfe(hilfsY, fy.linie, 'y');
        }
        leicht();
    });
    function ziehenEnde() {
        if (!zug) return;
        if (zug.bewegt) {
            zurueck.push(zug.vorher);
            if (zurueck.length > 60) zurueck.shift();
            vorwaerts = [];
            alles();
        }
        zug = null;
        hilfe(hilfsX, null); hilfe(hilfsY, null);
    }
    ebene.addEventListener('pointerup', ziehenEnde);
    ebene.addEventListener('pointercancel', ziehenEnde);
    ebene.addEventListener('pointerdown', function (ev) { if (ev.target === ebene) waehlen(-1); });

    document.addEventListener('keydown', function (ev) {
        var t = ev.target && ev.target.tagName;
        if (t === 'INPUT' || t === 'SELECT' || t === 'TEXTAREA') return;
        var strg = ev.ctrlKey || ev.metaKey;
        if (strg && (ev.key === 'z' || ev.key === 'Z') && !ev.shiftKey) { ev.preventDefault(); rueck(); return; }
        if (strg && (ev.key === 'y' || ((ev.key === 'z' || ev.key === 'Z') && ev.shiftKey))) { ev.preventDefault(); vor(); return; }
        if (sel < 0) return;
        if (!wurzel.contains(document.activeElement) && document.activeElement !== document.body) return;
        var s = ev.shiftKey ? 25 : 1, e = design.elemente[sel], d = null;
        if (ev.key === 'ArrowLeft') d = [-s, 0]; else if (ev.key === 'ArrowRight') d = [s, 0];
        else if (ev.key === 'ArrowUp') d = [0, -s]; else if (ev.key === 'ArrowDown') d = [0, s];
        if (d) { ev.preventDefault(); merken(); e.x += d[0]; e.y += d[1]; einpassen(e); alles(); return; }
        if (ev.key === 'Delete' || ev.key === 'Backspace') { ev.preventDefault(); loeschen(); return; }
        if (ev.key === 'Escape') waehlen(-1);
        if (strg && (ev.key === 'd' || ev.key === 'D')) { ev.preventDefault(); doppeln(); }
    });

    // ------------------------------------------------------------ Laden, Sichern

    function laden(neu, text) {
        merken();
        design = neu;
        sel = -1;
        alles();
        if (text) melden(text);
        vorlageAbgleichen();
    }
    /** Gehört das eingebettete Bild nicht zur genannten Hintergrund-Vorlage (Datei von Hand geändert), fällt der Name weg. */
    function vorlageAbgleichen() {
        var v = design.hintergrund && design.hintergrund.vorlage, bild = design.bild;
        if (!v || !bild || !HG) return;
        HG.laden(v, hgBasis, function (daten) {
            if (daten && daten !== bild && design.bild === bild && design.hintergrund.vorlage === v) { delete design.hintergrund.vorlage; alles(); }
        });
    }
    function vorlageLaden() {
        var n = vorlageWahl.value;
        if (!n) { laden(K.leer(), tx.geladen); return; }
        var g = K.dateiPruefen(BEISPIELE[n]);
        if (g) laden(g.eigen, tx.geladen + ' ' + (vorlageWahl.options[vorlageWahl.selectedIndex].text || n));
    }
    /** Dateitext prüfen; steht darin nur der Name eines fertigen Hintergrunds (Link), kommt das Bild aus der Sammlung. */
    function pruefenMitVorlage(text, fertig) {
        var v = K.vorlageImText(text);
        if (!v || !HG) { fertig(K.dateiPruefen(text)); return; }
        HG.laden(v, hgBasis, function (daten) { fertig(K.dateiPruefen(text, daten || undefined)); });
    }
    function dateiLaden(f) {
        if (!f) return;
        if (f.size > R.MAX_ZEICHEN * 4) { melden(tx.kaputt, true); return; }
        var r = new FileReader();
        r.onload = function () {
            pruefenMitVorlage(String(r.result || ''), function (g) {
                if (!g) { melden(tx.kaputt, true); return; }
                var w = K.warnText(g.warnungen, LANG);
                laden(g.eigen, tx.geladen + (w.length ? ' ' + w.join(' ') : ''));
            });
        };
        r.onerror = function () { melden(tx.kaputt, true); };
        r.readAsText(f);
    }
    function herunterladen(blob, dateiname) {
        var a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = dateiname;
        document.body.appendChild(a);
        a.click();
        setTimeout(function () { URL.revokeObjectURL(a.href); a.parentNode.removeChild(a); }, 1000);
    }
    function sichern() {
        var ex = K.exportieren(design);
        if (!ex || ex.zuGross) { melden(tx.kaputt, true); return; }
        // Was die App beim Laden ändern würde, übernimmt auch der Editor (Ansicht = Datei)
        if (ex.warnungen.length) { merken(); design = K.kopie(ex.eigen); sel = -1; alles(); }
        herunterladen(new Blob([ex.text], { type: 'application/json' }), K.DATEINAME);
        var w = K.warnText(ex.warnungen, LANG);
        melden(tx.gesichert + K.DATEINAME + (w.length ? ' — ' + w.join(' ') : ''), w.length > 0);
    }
    /** „An mein Auto senden“: QR-Code und Link im Format pt1 (Design im Anker, nichts wird hochgeladen). */
    var dialog = null;
    function senden() {
        var ex = K.exportieren(design);
        if (!ex || !TEILEN || !QR) return;
        if (ex.warnungen.length) { merken(); design = K.kopie(ex.eigen); sel = -1; alles(); }
        var t = TEILEN.teilLink(ex.eigen);
        if (!dialog) {
            dialog = el('dialog', { klasse: 'dz-dialog', 'aria-labelledby': 'dz-senden-h' });
            document.body.appendChild(dialog);
        }
        dialog.innerHTML = '';
        dialog.appendChild(el('h2', { id: 'dz-senden-h', text: tx.sendenH }));
        if (!t) {
            dialog.appendChild(el('p', { klasse: 'schlecht', text: tx.zuLang }));
        } else {
            var bild = el('div', { klasse: 'dz-qr', role: 'img', 'aria-label': 'QR' });
            bild.innerHTML = QR.svg(t.link, 4);
            dialog.appendChild(bild);
            var feldLink = el('input', { type: 'text', readonly: '', value: t.link, 'aria-label': 'Link', klasse: 'dz-link' });
            var meld = el('span', { klasse: 'dz-klein', 'aria-live': 'polite' });
            dialog.appendChild(el('div', { klasse: 'dz-reihe' }, [feldLink, knopf('⧉ ' + tx.kopieren, function () {
                feldLink.select();
                var ok = function () { meld.textContent = tx.kopiert; };
                if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t.link).then(ok, function () { document.execCommand('copy'); ok(); });
                else { document.execCommand('copy'); ok(); }
            }), meld]));
            var vo = ex.eigen.hintergrund && ex.eigen.hintergrund.vorlage, vh = vo && HG ? HG.LISTE.filter(function (x) { return x.id === vo; })[0] : null;
            if (t.ohneBild) dialog.appendChild(el('p', { klasse: 'dz-klein', text: vh ? tx.ohneBildVorlage.replace('{n}', LANG === 'en' ? vh.en : vh.de) : tx.ohneBild }));
            var ol = el('ol', { klasse: 'dz-schritte' });
            tx.sendenSchritte.forEach(function (x) { ol.appendChild(el('li', { text: x })); });
            dialog.appendChild(ol);
            if (CODE_WEG) codeHolen(ex.text);
            else dialog.appendChild(el('p', { klasse: 'dz-klein', text: tx.sendenEhrlich }));
        }
        dialog.appendChild(el('div', { klasse: 'dz-reihe' }, [knopf(tx.schliessen, function () { dialog.close(); })]));
        if (typeof dialog.showModal === 'function') dialog.showModal(); else dialog.setAttribute('open', '');
    }
    /** Nur mit CODE_WEG (Galerie-Server freigegeben): kurzer Code TG-XXXXXX, gilt 24 h, nicht gelistet. */
    function codeHolen(text) {
        var z = el('p', { klasse: 'dz-code-gross', 'aria-live': 'polite', text: '…' });
        dialog.appendChild(el('h3', { text: tx.codeH }));
        dialog.appendChild(z);
        fetch('/tacho-galerie/api/senden', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ design: text }) })
            .then(function (r) { return r.json(); })
            .then(function (j) { z.textContent = j && j.ok && /^TG-[A-Z0-9]{6}$/.test(j.code) ? j.code : tx.codeFehler; },
                function () { z.textContent = tx.codeFehler; });
    }

    function pngSichern() {
        var ex = K.exportieren(design);
        if (!ex) return;
        var dpr = Math.min(2, window.devicePixelRatio || 1);
        var c = el('canvas', { 'aria-hidden': 'true' });
        c.style.cssText = 'position:fixed;left:-99999px;top:0;width:' + (1920 / dpr) + 'px;height:' + (864 / dpr) + 'px';
        document.body.appendChild(c);
        try {
            var t = T.create(c, { design: T.EIGEN });
            t.stop();
            t.setze(K.fahrt(sek, warnZeigen));
            t.eigen(ex.eigen);
            t.jetztZeichnen();
            c.toBlob(function (b) {
                if (c.parentNode) c.parentNode.removeChild(c);
                if (!b) { melden(tx.pngFehler, true); return; }
                herunterladen(b, 'panoptes-tacho-design.png');
                melden(tx.pngOk + 'panoptes-tacho-design.png');
            }, 'image/png');
        } catch (x) {
            if (c.parentNode) c.parentNode.removeChild(c);
            melden(tx.pngFehler, true);
        }
    }
    function bildLaden(f) {
        if (!f || !/^image\/(png|jpeg|webp)$/.test(f.type)) { if (f) melden(tx.zFehler, true); return; }
        var r = new FileReader();   // liest nur lokal; nichts geht ins Netz
        r.onload = function () {
            var im = new Image();
            im.onload = function () { zuschneiden(im); };
            im.onerror = function () { melden(tx.zFehler, true); };
            im.src = String(r.result);
        };
        r.readAsDataURL(f);
    }

    /** Zuschneide-Dialog: Ausschnitt verschieben/zoomen (Maus, Finger, Tastatur), Helligkeit, zusätzlich abdunkeln, Größe live. */
    var zDialog = null;
    function zuschneiden(im) {
        var iw = im.naturalWidth, ih = im.naturalHeight, A = R.BREITE / R.HOEHE;
        var w0 = Math.min(iw, ih * A), h0 = w0 / A;
        var z = { zoom: 1, mx: iw / 2, my: ih / 2, hell: 0, dunkel: 0, mit: true }, ergebnis = null, uhr = 0;
        var arbeit = document.createElement('canvas'); arbeit.width = 480; arbeit.height = 216;
        var vor = el('canvas', { klasse: 'dz-z-canvas', width: '960', height: '432', tabindex: '0', role: 'img', 'aria-label': tx.zBild + '. ' + tx.zZiehen });
        var groesse = el('p', { klasse: 'dz-klein', 'aria-live': 'polite' });
        var zoomR = el('input', { type: 'range', min: '100', max: '400', step: '5', value: '100' });
        var hellR = el('input', { type: 'range', min: '-40', max: '60', step: '5', value: '0' });
        var dunkelR = el('input', { type: 'range', min: '0', max: '60', step: '5', value: '0' });
        var mitK = el('input', { type: 'checkbox', checked: '' });
        var ok = knopf(tx.zUebernehmen, function () {
            var e = K.bildKomprimieren(arbeit, document);
            if (!e) { groesse.textContent = tx.zZuGross; return; }
            merken(); design.bild = e.daten; delete design.hintergrund.vorlage; zDialog.close(); alles();
            melden(tx.zGroesse.replace('{a}', zahlText(e.zeichen)).replace('{b}', zahlText(R.MAX_BILD)).replace('{w}', e.breite).replace('{h}', e.hoehe).replace('{q}', e.qualitaet));
        }, 'haupt');
        if (!zDialog) { zDialog = el('dialog', { klasse: 'dz-dialog dz-z', 'aria-labelledby': 'dz-z-h' }); document.body.appendChild(zDialog); }
        zDialog.innerHTML = '';
        [el('h2', { id: 'dz-z-h', text: tx.zH }), el('p', { klasse: 'dz-klein', text: tx.zZiehen }), vor, groesse,
            el('div', { klasse: 'dz-z-regler' }, [feld(tx.zZoom, zoomR), feld(tx.zHell, hellR), feld(tx.zSchleier, dunkelR)]),
            el('label', { klasse: 'dz-schalter' }, [mitK, tx.zMit]), el('p', { klasse: 'dz-klein', text: tx.zSchleierInfo }),
            el('p', { klasse: 'dz-privat', text: '🔒 ' + tx.zPrivat }),
            el('div', { klasse: 'dz-reihe' }, [ok, knopf(tx.zAbbrechen, function () { zDialog.close(); })])].forEach(function (x) { zDialog.appendChild(x); });

        function hex(f) { return [parseInt(f.slice(1, 3), 16), parseInt(f.slice(3, 5), 16), parseInt(f.slice(5, 7), 16)]; }
        function grenzen() {
            z.zoom = klemme(z.zoom, 1, 4);
            var cw = w0 / z.zoom, ch = h0 / z.zoom;
            z.mx = klemme(z.mx, cw / 2, iw - cw / 2); z.my = klemme(z.my, ch / 2, ih - ch / 2);
            return { cw: cw, ch: ch };
        }
        function zeichnen() {
            var g = grenzen(), a = arbeit.getContext('2d');
            a.imageSmoothingQuality = 'high';
            a.drawImage(im, z.mx - g.cw / 2, z.my - g.ch / 2, g.cw, g.ch, 0, 0, 480, 216);
            if (z.hell || z.dunkel) {
                var px = a.getImageData(0, 0, 480, 216), d = px.data, f = 1 + z.hell / 100, t = z.dunkel / 100, s = hex(design.hintergrund.farbe);
                for (var i = 0; i < d.length; i += 4) for (var c = 0; c < 3; c++) d[i + c] = klemme(Math.round(d[i + c] * f * (1 - t) + s[c] * t), 0, 255);
                a.putImageData(px, 0, 0);
            }
            var v = vor.getContext('2d');
            v.drawImage(arbeit, 0, 0, 960, 432);
            if (z.mit) {
                var h = design.hintergrund;
                v.globalAlpha = R.SCHLEIER;
                if (h.art === 'verlauf') {
                    var gr = h.richtung === 'waagrecht' ? v.createLinearGradient(0, 0, 960, 0) : v.createLinearGradient(0, 0, 0, 432);
                    gr.addColorStop(0, h.farbe); gr.addColorStop(1, h.farbe2); v.fillStyle = gr;
                } else v.fillStyle = h.farbe;
                v.fillRect(0, 0, 960, 432);
                v.globalAlpha = 1;
            }
            clearTimeout(uhr);
            uhr = setTimeout(function () {
                ergebnis = K.bildKomprimieren(arbeit, document);
                groesse.textContent = ergebnis ? tx.zGroesse.replace('{a}', zahlText(ergebnis.zeichen)).replace('{b}', zahlText(R.MAX_BILD))
                    .replace('{w}', ergebnis.breite).replace('{h}', ergebnis.hoehe).replace('{q}', ergebnis.qualitaet) : tx.zZuGross;
                groesse.className = 'dz-klein ' + (ergebnis ? 'gut' : 'schlecht');
                ok.disabled = !ergebnis;
            }, 200);
        }
        function zoomSetzen(neu) { z.zoom = klemme(neu, 1, 4); zoomR.value = String(Math.round(z.zoom * 100)); zeichnen(); }
        zoomR.addEventListener('input', function () { z.zoom = parseInt(zoomR.value, 10) / 100; zeichnen(); });
        hellR.addEventListener('input', function () { z.hell = parseInt(hellR.value, 10); zeichnen(); });
        dunkelR.addEventListener('input', function () { z.dunkel = parseInt(dunkelR.value, 10); zeichnen(); });
        mitK.addEventListener('change', function () { z.mit = mitK.checked; zeichnen(); });
        // Maus und Finger: ein Zeiger verschiebt, zwei Zeiger zoomen
        var zeiger = {}, abstand = 0;
        function bildProPunkt() { return (w0 / z.zoom) / vor.getBoundingClientRect().width; }
        vor.addEventListener('pointerdown', function (ev) { zeiger[ev.pointerId] = { x: ev.clientX, y: ev.clientY }; vor.setPointerCapture(ev.pointerId); abstand = 0; });
        vor.addEventListener('pointermove', function (ev) {
            var p = zeiger[ev.pointerId]; if (!p) return;
            var ids = Object.keys(zeiger);
            if (ids.length === 1) {
                var k = bildProPunkt();
                z.mx -= (ev.clientX - p.x) * k; z.my -= (ev.clientY - p.y) * k;
                p.x = ev.clientX; p.y = ev.clientY; zeichnen();
            } else if (ids.length === 2) {
                p.x = ev.clientX; p.y = ev.clientY;
                var a = zeiger[ids[0]], b = zeiger[ids[1]], d = Math.sqrt(Math.pow(a.x - b.x, 2) + Math.pow(a.y - b.y, 2));
                if (abstand) zoomSetzen(z.zoom * d / abstand);
                abstand = d;
            }
        });
        function los(ev) { delete zeiger[ev.pointerId]; abstand = 0; }
        vor.addEventListener('pointerup', los); vor.addEventListener('pointercancel', los);
        vor.addEventListener('wheel', function (ev) { ev.preventDefault(); zoomSetzen(z.zoom * Math.exp(-ev.deltaY * 0.0015)); }, { passive: false });
        vor.addEventListener('keydown', function (ev) {
            var g = grenzen(), schritt = g.cw * 0.05, k = ev.key;
            if (k === 'ArrowLeft') z.mx -= schritt; else if (k === 'ArrowRight') z.mx += schritt;
            else if (k === 'ArrowUp') z.my -= schritt; else if (k === 'ArrowDown') z.my += schritt;
            else if (k === '+' || k === '=') { zoomSetzen(z.zoom * 1.1); ev.preventDefault(); return; }
            else if (k === '-') { zoomSetzen(z.zoom / 1.1); ev.preventDefault(); return; }
            else return;
            ev.preventDefault(); zeichnen();
        });
        if (typeof zDialog.showModal === 'function') zDialog.showModal(); else zDialog.setAttribute('open', '');
        zeichnen();
        vor.focus();
    }
    function zahlText(n) { return LANG === 'en' ? n.toLocaleString('en-GB') : String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }

    // ------------------------------------------------------------ Beispielfahrt

    function daten() { tacho.setze(K.fahrt(sek, warnZeigen)); }
    setInterval(function () {
        var jetzt = Date.now();
        if (laeuft && letzt) sek += (jetzt - letzt) / 1000;
        letzt = jetzt;
        if (laeuft) daten();
    }, 250);

    // ------------------------------------------------------------ Start

    /** pt1-Code lesen: erst ohne Netz (feste Huffman-Blöcke), sonst DecompressionStream. Ergebnis: Text oder null. */
    function pt1Text(code) {
        if (!/^[A-Za-z0-9_-]{1,3000}$/.test(code)) return Promise.resolve(null);
        var t = TEILEN ? TEILEN.ausPt1(code) : null;
        if (t) return Promise.resolve(t);
        if (typeof DecompressionStream !== 'function') return Promise.resolve(null);
        try {
            var b = atob(code.replace(/-/g, '+').replace(/_/g, '/')), u = new Uint8Array(b.length);
            for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
            return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text()
                .then(function (s) { return s.length <= R.MAX_ZEICHEN ? s : null; }, function () { return null; });
        } catch (x) { return Promise.resolve(null); }
    }
    window.addEventListener('hashchange', ausAnker);
    function ausAnker() {
        var h = String(location.hash || '');
        if (h.indexOf('#pt1.') !== 0) return;
        pt1Text(h.slice(5)).then(function (text) {
            if (!(text && TEILEN && TEILEN.pruefeGeteilt(text).ok)) { melden(tx.kaputt, true); return; }
            pruefenMitVorlage(text, function (ok) {
                if (!ok) { melden(tx.kaputt, true); return; }
                laden(ok.eigen, tx.geladen);
                try { history.replaceState(null, '', location.pathname); } catch (x) { /* egal */ }
            });
        });
    }

    (function start() {
        var g = null;
        try { var s = localStorage.getItem(SPEICHER); if (s) g = K.dateiPruefen(s); } catch (x) { g = null; }
        if (g) { design = g.eigen; melden(tx.entwurf); }
        else {
            var erst = BEISPIELE['graz-klassik'] ? K.dateiPruefen(BEISPIELE['graz-klassik']) : null;
            design = erst ? erst.eigen : K.leer();
            if (erst) vorlageWahl.value = 'graz-klassik';
        }
        daten();
        alles();
        ausAnker();
    })();
})();
