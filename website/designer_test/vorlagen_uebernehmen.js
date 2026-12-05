/**
 * Übernimmt die Tacho-Vorlagen der Sitzung „tacho-designs-vorlagen“ (Panoptes-Repo docs/tacho-vorlagen/, v2 und v3/)
 * ins Designer-Kit. Jede Datei geht durch dieselbe Prüfung wie der Datei-Import der App; Warnungen brechen ab.
 * `basis` wird dabei zu „klar“ (die Vorlagennamen sind im Kit keine eingebauten Designs; ohne Wirkung auf das Bild).
 * Ergebnis: panoptes/designer/beispiele/<name>.json (Format 2), <name>-f3.json (Format 3) und vorlagen.json (Namen).
 * Aufruf: node website/designer_test/vorlagen_uebernehmen.js <ordner docs/tacho-vorlagen>
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { lade, DESIGNER } = require('./lade');
const { K } = lade();

const quelle = process.argv[2];
if (!quelle || !fs.existsSync(path.join(quelle, 'index.json'))) { console.error('Ordner mit index.json angeben'); process.exit(2); }
const index = JSON.parse(fs.readFileSync(path.join(quelle, 'index.json'), 'utf8'));
const liste = [];
let fehler = 0;
for (const v of index.vorlagen) {
    for (const [unter, endung, format] of [['', '', 2], ['v3', '-f3', 3]]) {
        const datei = path.join(quelle, unter, v.datei);
        if (!fs.existsSync(datei)) continue;
        const g = K.dateiPruefen(fs.readFileSync(datei, 'utf8'));
        if (!g || g.warnungen.length) { console.error('FEHLER', unter, v.datei, g ? g.warnungen.join(',') : 'abgelehnt'); fehler++; continue; }
        const ex = K.exportieren(g.eigen);
        if (ex.warnungen.length || ex.eigen.version !== format) { console.error('FEHLER Export', unter, v.datei); fehler++; continue; }
        const name = v.name + endung;
        if (!/^[a-z0-9-]{2,40}$/.test(name)) { console.error('FEHLER Name', name); fehler++; continue; }
        fs.writeFileSync(path.join(DESIGNER, 'beispiele', name + '.json'), ex.text + '\n', 'utf8');
        liste.push({ name, format, de: String(v.namen.de || v.name), en: String(v.namen.en || v.name),
            text_de: String((v.beschreibung || {}).de || ''), text_en: String((v.beschreibung || {}).en || '') });
        console.log('ok', name, 'v' + format, ex.text.length);
    }
}
fs.writeFileSync(path.join(__dirname, 'vorlagen.json'), JSON.stringify(liste, null, 1) + '\n', 'utf8');
console.log(liste.length, 'Vorlagen');
process.exit(fehler ? 1 : 0);
