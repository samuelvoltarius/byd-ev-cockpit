/**
 * Test des Tacho-Designer-Kits: exportierte Designs gegen die Prüfregeln der App.
 * Aufruf: node website/designer_test/test_tacho_designer.js   (Exit 0 = alles gut)
 *
 * Geprüft wird mit tacho-designs.js aus Panoptes v0.1.43.29 (unverändert, Prüfsumme fest) und dem Weg, den
 * tacho-gestalten.js beim Datei-Import geht (lokal(): Länge, JSON, format, version, pruefeEigen → pruefeFrei).
 * Die gemeinsamen Vertragsfälle der App (tacho-frei-faelle.json, tacho-frei-app-faelle.json, dieselben wie im
 * Java-Test TachoFreiTest) belegen, dass die Kopie hier genauso prüft wie der Kern im Auto.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const assert = require('assert');
const { execFileSync } = require('child_process');
const { lade, DESIGNER } = require('./lade');
const { T, K } = lade();
const R = T.REGELN;

const SHA_V014329 = '43e609d1cfa23ace190afcb2e022498c11baf8848a2a05fbfbd0217c7ef1739b';
let n = 0, fehl = 0;
function test(name, f) {
    n++;
    try { f(); console.log('ok   ' + name); }
    catch (x) { fehl++; console.log('FEHL ' + name + '\n     ' + (x && x.message || x)); }
}
// Zeilenenden egal (git kann beim Auschecken CRLF daraus machen)
const lf = (b) => Buffer.from(b.toString('utf8').replace(/\r\n/g, '\n'), 'utf8');
const rein = (o) => JSON.parse(JSON.stringify(o));   // Objekte aus dem vm-Kontext vergleichbar machen
const beispiele = fs.readdirSync(path.join(DESIGNER, 'beispiele')).filter((f) => f.endsWith('.json')).sort();

// ---- Renderer = App

test('tacho-designs.js ist unverändert aus Panoptes v0.1.43.29', () => {
    const sha = crypto.createHash('sha256').update(lf(fs.readFileSync(path.join(DESIGNER, 'tacho-designs.js')))).digest('hex');
    assert.strictEqual(sha, SHA_V014329);
});

test('gleicher Stand wie im Panoptes-Repo (nur wenn F:/surfmate da ist)', () => {
    const repo = process.env.SURFMATE_REPO || 'F:/surfmate';
    if (!fs.existsSync(repo)) { console.log('     (übersprungen: kein Panoptes-Repo)'); return; }
    const app = execFileSync('git', ['-C', repo, 'show', 'v0.1.43.29:app/src/main/assets/web/shared/tacho-designs.js']);
    assert.ok(lf(app).equals(lf(fs.readFileSync(path.join(DESIGNER, 'tacho-designs.js')))), 'Datei weicht vom Tag ab');
});

for (const datei of ['tacho-frei-faelle.json', 'tacho-frei-app-faelle.json']) {
    const faelle = JSON.parse(fs.readFileSync(path.join(__dirname, datei), 'utf8'));
    test('Vertragsfälle der App ' + datei + ' (' + faelle.length + ')', () => {
        for (const f of faelle) {
            const g = rein(T.pruefeFrei(rein(f.ein)));
            assert.deepStrictEqual(g.eigen, f.aus, 'Fall ' + f.name + ': Ergebnis');
            assert.deepStrictEqual(g.warnungen, f.warnungen, 'Fall ' + f.name + ': Warnungen');
        }
    });
}

// ---- Datei-Prüfung wie tacho-gestalten.js lokal()

/** Genau die Prüfung der App beim Datei-Import (tacho-gestalten.js, Funktion lokal), hier nachgestellt. */
function appImport(text) {
    if (text.length > R.MAX_ZEICHEN) return null;
    const o = JSON.parse(text);
    if (!o || typeof o !== 'object' || o.format !== R.FORMAT || (o.version !== R.VERSION && o.version !== R.VERSION_FREI)) return null;
    return T.pruefeEigen(o);
}

function sauber(text, name) {
    assert.ok(text.length <= R.MAX_ZEICHEN, name + ': zu lang (' + text.length + ')');
    const roh = JSON.parse(text);
    assert.strictEqual(roh.format, 'panoptes-tacho-design', name + ': format');
    assert.strictEqual(roh.version, 2, name + ': version');
    const g = appImport(text);
    assert.ok(g, name + ': App nimmt die Datei nicht an');
    assert.deepStrictEqual(rein(g.warnungen), [], name + ': App ändert etwas: ' + g.warnungen.join(', '));
    assert.deepStrictEqual(rein(g.eigen), roh, name + ': App liest es anders, als es in der Datei steht');
    const tempo = roh.elemente.filter((e) => e.wert === 'tempo');
    assert.strictEqual(tempo.length, 1, name + ': genau eine Geschwindigkeit');
    assert.ok(tempo[0].b >= R.TEMPO_MIN_BREITE && tempo[0].h >= R.TEMPO_MIN_HOEHE, name + ': Tempo zu klein');
    for (let i = 0; i < roh.elemente.length; i++) {
        const k = T.kontrastElement(roh, i);
        if (k !== null) assert.ok(k >= R.MIN_KONTRAST, name + ': Element ' + i + ' Kontrast ' + k.toFixed(2));
        const e = roh.elemente[i];
        assert.ok(e.x >= 0 && e.y >= 0 && e.x + e.b <= R.BREITE && e.y + e.h <= R.HOEHE, name + ': Element ' + i + ' außerhalb');
    }
}

test('mindestens 3 Beispiel-Designs', () => assert.ok(beispiele.length >= 3, beispiele.join(', ')));

for (const b of beispiele) {
    test('Beispiel ' + b + ' geht unverändert durch die App-Prüfung', () => {
        const text = fs.readFileSync(path.join(DESIGNER, 'beispiele', b), 'utf8').replace(/\r\n/g, '\n');
        sauber(text, b);
        const imp = K.dateiPruefen(text);
        assert.ok(imp && imp.warnungen.length === 0, b + ': Designer-Import meldet etwas');
        const ex = K.exportieren(imp.eigen);
        assert.strictEqual(ex.text.trim(), text.trim(), b + ': Export nach Import nicht gleich');
    });
}

test('Export des Designers = App-Format (leer, alle Elementarten, hell und dunkel)', () => {
    sauber(K.exportieren(K.leer()).text, 'leer');
    let d = K.leer();
    const ohne = ['tempo_rund', 'tempo_zahl'];   // Tempo gibt es schon (Pflicht), App-Fenster einzeln unten
    for (const art of K.ARTEN) if (ohne.indexOf(art) < 0 && art !== 'app') d.elemente.push(K.neuesElement(art));
    for (const schema of ['dunkel', 'hell']) {
        const ex = K.exportieren(K.farbschema(d, schema));
        assert.deepStrictEqual(rein(ex.warnungen), [], schema + ': ' + ex.warnungen.join(', '));
        sauber(ex.text, 'alle Arten ' + schema);
    }
});

test('Export repariert Unsauberes und ist danach stabil (Zufallsdesigns)', () => {
    let saat = 4711;
    const zufall = () => (saat = (saat * 1103515245 + 12345) % 2147483648) / 2147483648;
    const farbe = () => '#' + Math.floor(zufall() * 0xFFFFFF).toString(16).padStart(6, '0').toUpperCase();
    for (let r = 0; r < 300; r++) {
        const el = [];
        const anz = Math.floor(zufall() * 46);
        for (let i = 0; i < anz; i++) {
            const e = K.neuesElement(K.ARTEN[Math.floor(zufall() * K.ARTEN.length)], farbe());
            e.x = Math.round(zufall() * 1200 - 100); e.y = Math.round(zufall() * 600 - 50);
            e.b = Math.round(zufall() * 600); e.h = Math.round(zufall() * 400);
            if (e.akzent) e.akzent = farbe();
            el.push(e);
        }
        const d = { format: R.FORMAT, version: 2, basis: 'klar', hintergrund: { art: zufall() < 0.5 ? 'farbe' : 'verlauf', farbe: farbe(), farbe2: farbe(), richtung: 'senkrecht' }, elemente: el };
        const ex = K.exportieren(d);
        assert.ok(!ex.zuGross, 'Runde ' + r + ': zu groß');
        sauber(ex.text, 'Zufall ' + r);
    }
});

test('Hintergrundbild: gültiges kleines PNG bleibt, Pfad oder fremdes Bild fällt weg', () => {
    // 1×1 PNG, mittelgrau
    const png = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGNgYGAAAAAEAAH2FzhVAAAAAElFTkSuQmCC';
    const d = K.leer(); d.bild = png;
    const ex = K.exportieren(d);
    assert.strictEqual(ex.eigen.bild, png);
    sauber(ex.text, 'mit Bild');
    for (const schlecht of ['file:///sdcard/bild.png', 'https://example.org/a.png', 'data:image/gif;base64,R0lGODlhAQABAAAAACw=']) {
        const x = K.leer(); x.bild = schlecht;
        const e2 = K.exportieren(x);
        assert.ok(!e2.eigen.bild, schlecht + ' darf nicht bleiben');
        assert.ok(e2.warnungen.indexOf('bild_ungueltig') >= 0);
    }
});

test('Import lehnt Fremdes ab wie die App', () => {
    const gut = K.exportieren(K.leer()).text;
    assert.ok(K.dateiPruefen(gut));
    for (const t of ['{"foo":1}', '[]', 'kein json', '', '{"format":"panoptes-tacho-design"}',
        '{"format":"panoptes-tacho-design","version":3,"elemente":[]}', '{"format":"anderes","version":2,"elemente":[]}',
        '{"format":"panoptes-tacho-design","version":"2","elemente":[]}', gut.replace('{', '{"x":"' + 'a'.repeat(R.MAX_ZEICHEN) + '",')]) {
        assert.strictEqual(K.dateiPruefen(t), null, 'angenommen: ' + t.slice(0, 60));
        let app = null;
        try { app = appImport(t); } catch (x) { app = null; }
        assert.strictEqual(app, null, 'App nähme an: ' + t.slice(0, 60));
    }
});

test('Version 1 (feste Plätze) wird beim Laden zu Version 2', () => {
    const v1 = JSON.stringify(T.vorlage('klar'));
    const imp = K.dateiPruefen(v1);
    assert.ok(imp, 'v1 nicht geladen');
    assert.strictEqual(imp.eigen.version, 2);
    sauber(K.exportieren(imp.eigen).text, 'aus v1');
});

test('Unbekannte Schlüssel und Elementtypen fallen still weg', () => {
    const d = K.leer();
    d.geheim = 'nicht exportieren'; d.elemente.push({ typ: 'video', x: 0, y: 0, b: 100, h: 100 });
    d.elemente[0].skript = 'alert(1)';
    const ex = K.exportieren(d);
    assert.ok(ex.text.indexOf('geheim') < 0 && ex.text.indexOf('skript') < 0 && ex.text.indexOf('video') < 0);
});

test('Beispielfahrt: Graz, plausible Werte, kein Salzburg', () => {
    for (let s = 0; s < K.DAUER * 2; s += 0.5) {
        for (const warn of [false, true]) {
            const d = K.fahrt(s, warn);
            for (const k of ['kmh', 'kw', 'soc', 'reichweiteKm', 'kmStand', 'limit']) assert.ok(Number.isFinite(d[k]), k + ' bei ' + s);
            assert.ok(d.kmh >= 0 && d.kmh <= 110, 'kmh ' + d.kmh);
            assert.ok(d.navi.distanzM > 0 && d.navi.skizze.length === 50);
            assert.ok(JSON.stringify(d).indexOf('Salzburg') < 0);
        }
    }
    assert.ok(JSON.stringify(K.fahrt(10)).indexOf('Graz') >= 0);
    assert.ok(K.fahrt(60, true).warn.tempo === false || K.fahrt(60, true).kmh > K.fahrt(60, true).limit + 5);
});

test('Seiten DE/EN laden nichts von außen und haben den ehrlichen Hinweis', () => {
    const seiten = [path.join(DESIGNER, 'index.html'), path.join(DESIGNER, '..', 'en', 'designer', 'index.html')];
    for (const s of seiten) {
        if (!fs.existsSync(s)) throw new Error('fehlt: ' + s);
        const h = fs.readFileSync(s, 'utf8');
        const extern = h.match(/<(script|link|img|iframe)[^>]+(src|href)="(https?:)?\/\/[^"]+"/g) || [];
        assert.deepStrictEqual(extern.filter((x) => !/rel="(canonical|alternate)"/.test(x)), [], s + ': externe Quelle');
        assert.ok(!/analytics|umami/i.test(h), s + ': Tracking gefunden');
        assert.ok(/Dolphin Surf/.test(h), s + ': Hinweis zum Dolphin Surf fehlt');
        assert.ok(!/Erprobung|Testversion|Salzburg/.test(h), s + ': verbotenes Wort');
    }
    for (const js of ['designer.js', 'designer-kern.js']) {
        const q = fs.readFileSync(path.join(DESIGNER, js), 'utf8');
        assert.ok(!/fetch\(|XMLHttpRequest|sendBeacon|WebSocket|https?:\/\//.test(q.replace(/\/\*[\s\S]*?\*\//g, '')), js + ': Netzzugriff');
    }
});

console.log('\n' + (n - fehl) + ' von ' + n + ' Tests ok');
process.exit(fehl ? 1 : 0);
