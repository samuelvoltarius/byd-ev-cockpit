/**
 * Übernimmt den Tacho-Stand der App (Panoptes-Repo) 1:1 ins Designer-Kit:
 *   - app/src/main/assets/web/shared/tacho-designs.js  -> panoptes/designer/tacho-designs.js (unverändert)
 *   - app/src/main/assets/web/i18n/{de,en}.json, Abschnitt "tacho_bild" -> panoptes/designer/tacho-worte.js
 *     (seit 0.1.43.30 hat der Renderer keine festen Texte mehr; der Designer übergibt die Wörter mit PanoptesTacho.sprache)
 *   - app/src/test/resources/tacho-*-faelle.json (Vertragsfälle für pruefeFrei) -> designer_test/app-faelle/
 *   - app_stand.json: Repo-Stand, aus dem übernommen wurde (der Test vergleicht dagegen, wenn das Repo da ist)
 * Aufruf: node website/designer_test/app_uebernehmen.js [repo=F:/surfmate] [stand=integ-014330]
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { DESIGNER } = require('./lade');

const repo = process.argv[2] || 'F:/surfmate';
const ref = process.argv[3] || 'integ-014330';
const git = (...a) => execFileSync('git', ['-C', repo, ...a], { maxBuffer: 64 << 20 });
const stand = git('rev-parse', ref).toString().trim();
const zeig = (p) => git('show', stand + ':' + p).toString('utf8').replace(/\r\n/g, '\n');

fs.writeFileSync(path.join(DESIGNER, 'tacho-designs.js'), zeig('app/src/main/assets/web/shared/tacho-designs.js'), 'utf8');

const SPRACHEN = ['de', 'en'];
const worte = {};
for (const l of SPRACHEN) {
    const t = JSON.parse(zeig('app/src/main/assets/web/i18n/' + l + '.json')).tacho_bild;
    if (!t || typeof t !== 'object') throw new Error('tacho_bild fehlt in ' + l + '.json');
    worte[l] = t;
}
fs.writeFileSync(path.join(DESIGNER, 'tacho-worte.js'),
    '/* Wörter im Tacho-Bild (Panoptes ' + stand.slice(0, 9) + ', web/i18n/<sprache>.json, Abschnitt "tacho_bild").\n' +
    '   Erzeugt von website/designer_test/app_uebernehmen.js, nicht von Hand ändern. */\n' +
    'window.PanoptesTachoWorte = ' + JSON.stringify(worte, null, 1) + ';\n', 'utf8');

const ziel = path.join(__dirname, 'app-faelle');
fs.mkdirSync(ziel, { recursive: true });
const liste = git('ls-tree', '--name-only', stand, 'app/src/test/resources/').toString().split('\n')
    .filter((p) => /\/tacho-[a-z0-9-]+-faelle(-kit)?\.json$/.test(p) && !/tacho-teilen-faelle/.test(p));   // Teilen prüft die App selbst (tacho-teilen.js ist gleich)
for (const p of liste) fs.writeFileSync(path.join(ziel, path.basename(p)), zeig(p), 'utf8');

fs.writeFileSync(path.join(__dirname, 'app_stand.json'), JSON.stringify({ repo: 'Panoptes', ref, stand }, null, 1) + '\n', 'utf8');
console.log('ok', stand.slice(0, 9), 'Renderer, Wörter', SPRACHEN.join('/'), liste.length, 'Fall-Dateien');
