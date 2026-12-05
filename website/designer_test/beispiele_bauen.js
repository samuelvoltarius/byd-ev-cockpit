/**
 * Baut die Beispiel-Designs des Designer-Kits nach website/panoptes/designer/beispiele/.
 * Jedes läuft durch PanoptesTacho.pruefeFrei; Warnungen brechen ab (Beispiele müssen sauber sein).
 * Aufruf: node website/designer_test/beispiele_bauen.js
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { lade, DESIGNER } = require('./lade');
const { T, K } = lade();

const F = 'panoptes-tacho-design';
function d(hintergrund, elemente) { return { format: F, version: 2, basis: 'klar', hintergrund, elemente }; }

const BEISPIELE = {
    // Klassisch dunkel: Leistung links, Tempo rechts, Navi und Reichweite in der Mitte
    'graz-klassik': d({ art: 'verlauf', farbe: '#0E1620', farbe2: '#05090D', richtung: 'senkrecht' }, [
        { typ: 'linie', x: 40, y: 64, b: 920, h: 8, dicke: 2, farbe: '#2A3846' },
        { typ: 'uhr', x: 30, y: 10, b: 160, h: 50, farbe: '#EEF4F8', ausrichtung: 'links' },
        { typ: 'gang', x: 455, y: 8, b: 90, h: 54, farbe: '#EEF4F8' },
        { typ: 'zahl', wert: 'aussen', x: 810, y: 10, b: 160, h: 50, farbe: '#EEF4F8', ausrichtung: 'rechts' },
        { typ: 'rund', wert: 'leistung', form: 'nadel', x: 30, y: 85, b: 290, h: 290, farbe: '#EEF4F8', akzent: '#3DD6C6' },
        { typ: 'rund', wert: 'tempo', form: 'ring', x: 680, y: 85, b: 290, h: 290, farbe: '#FFFFFF', akzent: '#B5F23D', max: 160 },
        { typ: 'navi', x: 400, y: 90, b: 200, h: 180, farbe: '#FFFFFF' },
        { typ: 'zahl', wert: 'reichweite', x: 380, y: 285, b: 240, h: 70, farbe: '#EEF4F8' },
        { typ: 'balken', wert: 'akku', richtung: 'waagrecht', x: 40, y: 400, b: 360, h: 18, farbe: '#EEF4F8', akzent: '#B5F23D' },
        { typ: 'zahl', wert: 'akku', x: 410, y: 388, b: 120, h: 44, farbe: '#EEF4F8', ausrichtung: 'links' },
        { typ: 'zahl', wert: 'kmstand', x: 740, y: 390, b: 230, h: 40, farbe: '#EEF4F8', ausrichtung: 'rechts' }
    ]),
    // Hell für Sonne: großes Tempo mit Limit, Verbrauch links, Reifen rechts, Medien unten
    'stadt-hell': d({ art: 'verlauf', farbe: '#F2F5F8', farbe2: '#D9E1E8', richtung: 'senkrecht' }, [
        { typ: 'flaeche', x: 20, y: 70, b: 270, h: 280, farbe: '#FFFFFF', ecken: 14 },
        { typ: 'flaeche', x: 710, y: 70, b: 270, h: 280, farbe: '#FFFFFF', ecken: 14 },
        { typ: 'uhr', x: 30, y: 8, b: 150, h: 52, farbe: '#0B1117', ausrichtung: 'links' },
        { typ: 'zahl', wert: 'akku', x: 820, y: 8, b: 150, h: 52, farbe: '#0B1117', ausrichtung: 'rechts' },
        { typ: 'verbrauch', art: 'beide', x: 35, y: 120, b: 240, h: 170, farbe: '#0B1117' },
        { typ: 'zahl', wert: 'tempo', x: 330, y: 80, b: 340, h: 200, farbe: '#0B1117', schrift: 'breit' },
        { typ: 'limit', x: 450, y: 285, b: 100, h: 100, farbe: '#0B1117' },
        { typ: 'reifen', x: 730, y: 90, b: 230, h: 240, farbe: '#0B1117' },
        { typ: 'gang', x: 330, y: 290, b: 90, h: 90, farbe: '#0B1117' },
        { typ: 'zahl', wert: 'reichweite', x: 570, y: 300, b: 110, h: 60, farbe: '#0B1117' },
        { typ: 'medien', x: 220, y: 380, b: 560, h: 64, farbe: '#1F2A33' }
    ]),
    // Nacht: schwarz, gedämpftes Bernstein, nur das Nötigste
    'nacht-ruhig': d({ art: 'farbe', farbe: '#000000', farbe2: '#000000', richtung: 'senkrecht' }, [
        { typ: 'zahl', wert: 'tempo', x: 350, y: 110, b: 300, h: 180, farbe: '#C9A27A', schrift: 'schmal' },
        { typ: 'gang', x: 470, y: 300, b: 60, h: 60, farbe: '#A88A6A' },
        { typ: 'zahl', wert: 'akku', x: 60, y: 190, b: 180, h: 70, farbe: '#A88A6A', ausrichtung: 'links' },
        { typ: 'zahl', wert: 'reichweite', x: 760, y: 190, b: 180, h: 70, farbe: '#A88A6A', ausrichtung: 'rechts' },
        { typ: 'uhr', x: 425, y: 30, b: 150, h: 46, farbe: '#8C7660' },
        { typ: 'limit', x: 870, y: 360, b: 70, h: 70, farbe: '#A88A6A' }
    ]),
    // Kombi: Rundinstrument links, Karte rechts, Navi-Pfeil über der Karte
    'karte-kombi': d({ art: 'farbe', farbe: '#0A1218', farbe2: '#030507', richtung: 'senkrecht' }, [
        { typ: 'flaeche', x: 10, y: 10, b: 400, h: 430, farbe: '#111C24', ecken: 8 },
        { typ: 'rund', wert: 'tempo', form: 'balken', x: 40, y: 30, b: 340, h: 300, farbe: '#FFFFFF', akzent: '#4FD1FF', max: 160 },
        { typ: 'zahl', wert: 'akku', x: 40, y: 340, b: 160, h: 60, farbe: '#EAF1F6', ausrichtung: 'links' },
        { typ: 'zahl', wert: 'reichweite', x: 210, y: 340, b: 170, h: 60, farbe: '#EAF1F6', ausrichtung: 'rechts' },
        { typ: 'karte', blick: 'fahrt', rahmen: 4, x: 430, y: 10, b: 560, h: 340, farbe: '#FFFFFF', akzent: '#35D0E6' },
        { typ: 'navi', x: 450, y: 30, b: 130, h: 130, farbe: '#FFFFFF' },
        { typ: 'limit', x: 880, y: 30, b: 90, h: 90, farbe: '#FFFFFF' },
        { typ: 'medien', x: 440, y: 360, b: 400, h: 76, farbe: '#EAF1F6', ausrichtung: 'links' },
        { typ: 'uhr', x: 850, y: 372, b: 130, h: 52, farbe: '#EAF1F6', ausrichtung: 'rechts' }
    ])
};

let fehler = 0;
for (const [name, roh] of Object.entries(BEISPIELE)) {
    const ex = K.exportieren(roh);
    if (ex.warnungen.length) { console.error('WARNUNG', name, ex.warnungen.join(', ')); fehler++; }
    fs.writeFileSync(path.join(DESIGNER, 'beispiele', name + '.json'), ex.text + '\n', 'utf8');
    console.log('ok', name, ex.text.length, 'Zeichen,', ex.eigen.elemente.length, 'Elemente');
}
process.exit(fehler ? 1 : 0);
