/**
 * Erzeugt die gemeinsamen Vertragsfälle für Format Version 3 (tacho-v3-faelle.json) aus der JS-Umsetzung.
 * Die App (Java TachoFrei) muss für jeden Fall genau `aus` und `warnungen` liefern (wie app-faelle/tacho-frei-faelle.json).
 * Aufruf: node website/designer_test/faelle_v3_bauen.js
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { lade } = require('./lade');
const { T } = lade();

const F = 'panoptes-tacho-design';
const tempo = { typ: 'zahl', wert: 'tempo', x: 370, y: 150, b: 260, h: 150, farbe: '#FFFFFF' };
const hg = { art: 'farbe', farbe: '#0E1620' };
function d(el, extra) { return Object.assign({ format: F, version: 3, basis: 'klar', hintergrund: hg, elemente: [tempo].concat(el) }, extra || {}); }

const FAELLE = {
    v3_ohne_neues_wird_v2: d([]),
    segmente_standard: d([{ typ: 'segmente', wert: 'leistung', x: 20, y: 20, b: 300, h: 30 }]),
    segmente_alles: d([{ typ: 'segmente', wert: 'akku', x: 20, y: 20, b: 300, h: 30, anzahl: 99, luecke: -5, richtung: 'senkrecht',
        farbe: '#334455', akzent: '#ff3b1f', akzent2: '#FFB020', min: 0, max: 100 }]),
    segmente_akzent2_blass: d([{ typ: 'segmente', wert: 'akku', x: 20, y: 20, b: 300, h: 30, akzent: '#B5F23D', akzent2: '#111A22' }]),
    segmente_wert_falsch: d([{ typ: 'segmente', wert: 'kmstand', x: 20, y: 20, b: 300, h: 30 }]),
    leds_standard: d([{ typ: 'leds', wert: 'leistung', x: 20, y: 60, b: 40, h: 300 }]),
    leds_anzahl_klemmen: d([{ typ: 'leds', wert: 'tempo', x: 20, y: 60, b: 300, h: 40, anzahl: 1, richtung: 'waagrecht' }]),
    symbol_kachel: d([{ typ: 'symbol', zeichen: 'blitz', form: 'kachel', rahmen: 3, x: 700, y: 300, b: 80, h: 80, farbe: '#FFD54A', akzent: '#FFD54A' }]),
    symbol_unbekannt: d([{ typ: 'symbol', zeichen: 'totenkopf', form: 'stern', x: 700, y: 300, b: 80, h: 80 }]),
    symbol_dunkel_auf_dunkel: d([{ typ: 'symbol', zeichen: 'akku', x: 700, y: 300, b: 80, h: 80, farbe: '#101820' }]),
    text_ok: d([{ typ: 'text', wort: 'akku', x: 700, y: 20, b: 200, h: 30, farbe: '#FF4B3E' }]),
    text_freitext_faellt_weg: d([{ typ: 'text', wort: 'Hallo <b>', x: 700, y: 20, b: 200, h: 30 }, { typ: 'text', text: 'frei', x: 700, y: 60, b: 200, h: 30 }]),
    text_zu_viele: d(Array.from({ length: 22 }, (_, i) => ({ typ: 'text', wort: 'reichweite', x: 10, y: (i % 10) * 40, b: 100, h: 20 }))),
    modus: d([{ typ: 'modus', x: 450, y: 320, b: 100, h: 40, farbe: '#3DD66B', ausrichtung: 'rechts' }]),
    kamera_ok: d([{ typ: 'kamera', x: 680, y: 20, b: 300, h: 180 }]),
    kamera_klein: d([{ typ: 'kamera', x: 700, y: 20, b: 100, h: 60 }]),
    kamera_ueber_tempo: d([{ typ: 'kamera', x: 400, y: 160, b: 300, h: 180 }]),
    kamera_zweimal: d([{ typ: 'kamera', x: 680, y: 20, b: 300, h: 180 }, { typ: 'kamera', x: 680, y: 250, b: 300, h: 180 }]),
    rund_skala_zone_verlauf: d([{ typ: 'rund', wert: 'leistung', form: 'ring', x: 20, y: 60, b: 300, h: 300, zahlen: true, zone: 120,
        zonenfarbe: '#ff4b3e', akzent: '#7C4DFF', akzent2: '#FF9100' }]),
    rund_zone_ausserhalb: d([{ typ: 'rund', wert: 'akku', x: 20, y: 60, b: 300, h: 300, zone: 500, zahlen: 'ja', akzent2: 'rot' }]),
    rund_ohne_v3_felder_bleibt_v2: d([{ typ: 'rund', wert: 'akku', x: 20, y: 60, b: 300, h: 300, zahlen: false }]),
    flaeche_rand: d([{ typ: 'flaeche', x: 660, y: 10, b: 330, h: 430, farbe: '#111C24', ecken: 8, rand: 2, randfarbe: '#35d0e6' }]),
    flaeche_rand_null_bleibt_v2: d([{ typ: 'flaeche', x: 660, y: 10, b: 330, h: 430, farbe: '#111C24', rand: 0 }]),
    akkutemp_zahl_balken_rund: d([{ typ: 'zahl', wert: 'akkutemp', x: 20, y: 20, b: 150, h: 60 },
        { typ: 'balken', wert: 'akkutemp', x: 20, y: 100, b: 200, h: 20 }, { typ: 'rund', wert: 'akkutemp', x: 700, y: 100, b: 250, h: 250 }]),
    v2_datei_mit_neuen_typen: Object.assign(d([{ typ: 'leds', wert: 'akku', x: 20, y: 60, b: 40, h: 300 }]), { version: 2 })
};

const STIL = {
    stil_alles: d([{ typ: 'rund', wert: 'leistung', x: 20, y: 60, b: 300, h: 300, stil: 'metall', striche: 'fein', leuchten: 2, schrift: 'sport' },
        { typ: 'flaeche', x: 660, y: 10, b: 330, h: 200, farbe: '#111C24', schraeg: 12 },
        { typ: 'reifen', x: 700, y: 220, b: 260, h: 220, form: 'auto', leuchten: 1 }]),
    stil_standard_bleibt_v2: d([{ typ: 'rund', wert: 'akku', x: 20, y: 60, b: 300, h: 300, stil: 'flach', striche: 'normal', leuchten: 0 },
        { typ: 'flaeche', x: 660, y: 10, b: 330, h: 200, farbe: '#111C24', schraeg: 0 }, { typ: 'reifen', x: 700, y: 220, b: 260, h: 220, form: 'zahlen' }]),
    stil_klemmen: d([{ typ: 'zahl', wert: 'akku', x: 20, y: 20, b: 200, h: 60, leuchten: 9 }, { typ: 'flaeche', x: 660, y: 10, b: 330, h: 200, farbe: '#111C24', schraeg: -99 }]),
    stil_unbekannt: d([{ typ: 'rund', wert: 'akku', x: 20, y: 60, b: 300, h: 300, stil: 'chrom', striche: 'dick', schrift: 'comic' }, { typ: 'karte', x: 600, y: 20, b: 300, h: 200, leuchten: 2 }]),
    stil_nur_schrift_sport: d([{ typ: 'uhr', x: 20, y: 20, b: 200, h: 60, schrift: 'sport' }]),
    kombi_form: Object.assign(d([{ typ: 'zahl', wert: 'akku', x: 0, y: 0, b: 160, h: 50, farbe: '#000000' }]), { hintergrund: { art: 'farbe', farbe: '#FFFFFF', form: 'kombi' } }),
    kombi_unbekannt: Object.assign(d([]), { hintergrund: { art: 'farbe', farbe: '#0E1620', form: 'stern' } })
};
const stil = [];
for (const [name, ein] of Object.entries(STIL)) {
    const g = JSON.parse(JSON.stringify(T.pruefeFrei(JSON.parse(JSON.stringify(ein)))));
    stil.push({ name, ein, aus: g.eigen, warnungen: g.warnungen });
}
fs.writeFileSync(path.join(__dirname, 'tacho-stil-faelle.json'), JSON.stringify(stil, null, 1) + '\n', 'utf8');

const aus = [];
for (const [name, ein] of Object.entries(FAELLE)) {
    const g = JSON.parse(JSON.stringify(T.pruefeFrei(JSON.parse(JSON.stringify(ein)))));
    aus.push({ name, ein, aus: g.eigen, warnungen: g.warnungen });
}
fs.writeFileSync(path.join(__dirname, 'tacho-v3-faelle.json'), JSON.stringify(aus, null, 1) + '\n', 'utf8');
console.log('ok', aus.length, 'Fälle');
