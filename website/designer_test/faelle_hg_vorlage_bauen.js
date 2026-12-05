/**
 * Erzeugt die Vertragsfälle für hintergrund.vorlage (Vorschlag für Panoptes 0.1.43.31) aus dem Designer-Kern:
 *   designer_test/tacho-hg-vorlage-faelle.json
 * Je Fall: ein (Dateitext bzw. Link-Inhalt als Objekt), bild_aus_sammlung (Name, dessen Bild die App ab 0.1.43.31
 * selbst einsetzt, sonst null), aus_031 / warnungen_031 (erwartet ab 0.1.43.31), aus_030 (so lädt es 0.1.43.30 heute).
 * Bilder stehen in aus_* als "sha256:<hex>" (die echten data-URLs wären zu lang zum Vergleichen).
 * Aufruf: node website/designer_test/faelle_hg_vorlage_bauen.js
 */
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { lade, DESIGNER } = require('./lade');
const { T, K } = lade();
const HG = require(path.join(DESIGNER, 'tacho-hintergruende.js'));

const daten = (id) => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(DESIGNER, 'hintergruende', id + '.jpg')).toString('base64');
const kurz = (o) => { o = JSON.parse(JSON.stringify(o)); if (o.bild) o.bild = 'sha256:' + crypto.createHash('sha256').update(o.bild).digest('hex'); return o; };
const tempo = { typ: 'zahl', wert: 'tempo', x: 370, y: 150, b: 260, h: 150, farbe: '#FFFFFF' };
const uhr = { typ: 'uhr', x: 20, y: 20, b: 200, h: 60, farbe: '#FFFFFF' };
function d(hg, bild) {
    const o = { format: 'panoptes-tacho-design', version: 2, basis: 'klar', hintergrund: hg };
    if (bild) o.bild = bild;
    o.elemente = [tempo, uhr];
    return o;
}
const DUNKEL = '#040A18';

const FAELLE = [
    ['datei_bild_und_vorlage', d({ art: 'farbe', farbe: DUNKEL, vorlage: 'dunkelblau' }, daten('dunkelblau')), null],
    ['link_nur_vorlage', d({ art: 'farbe', farbe: DUNKEL, vorlage: 'dunkelblau' }), 'dunkelblau'],
    ['link_vorlage_verlauf', d({ art: 'verlauf', farbe: '#07090C', farbe2: '#020304', richtung: 'senkrecht', vorlage: 'carbon' }), 'carbon'],
    ['vorlage_unbekannt', d({ art: 'farbe', farbe: DUNKEL, vorlage: 'regenbogen' }), null],
    ['vorlage_grossbuchstaben', d({ art: 'farbe', farbe: DUNKEL, vorlage: 'Carbon' }), null],
    ['vorlage_pfad', d({ art: 'farbe', farbe: DUNKEL, vorlage: '../carbon' }), null],
    ['vorlage_keine_zeichenkette', d({ art: 'farbe', farbe: DUNKEL, vorlage: 5 }), null],
    ['eigenes_bild_gewinnt', d({ art: 'farbe', farbe: DUNKEL, vorlage: 'carbon' }, daten('dunkelblau')), null],
    ['bild_kontrast_nimmt_vorlage_mit', d({ art: 'farbe', farbe: '#777777', vorlage: 'carbon' }, daten('carbon')), null],
    ['link_vorlage_kontrast', d({ art: 'farbe', farbe: '#777777', vorlage: 'carbon' }), 'carbon']
];

const aus = [];
for (const [name, ein, sammlung] of FAELLE) {
    const g = K.dateiPruefen(JSON.stringify(ein), sammlung ? daten(sammlung) : undefined);
    const alt = T.pruefeFrei(JSON.parse(JSON.stringify(ein)));
    aus.push({ name, ein, bild_aus_sammlung: sammlung, aus_031: kurz(g.eigen), warnungen_031: JSON.parse(JSON.stringify(g.warnungen)), aus_030: kurz(alt.eigen) });
}
const vorlagen = HG.LISTE.map((h) => ({ id: h.id, datei: h.datei, sha256: h.sha256, schleier: h.schleier, ziffern: h.ziffern }));
fs.writeFileSync(path.join(__dirname, 'tacho-hg-vorlage-faelle.json'),
    JSON.stringify({ hinweis: 'Vorschlag hintergrund.vorlage, Satz 1 (Designer-Kit). Erzeugt von faelle_hg_vorlage_bauen.js.', satz: 1, vorlagen, faelle: aus }, null, 1) + '\n', 'utf8');
console.log('ok', aus.length, 'Fälle,', vorlagen.length, 'Vorlagen');
