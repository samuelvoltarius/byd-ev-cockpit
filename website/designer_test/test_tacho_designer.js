/**
 * Test des Tacho-Designer-Kits: exportierte Designs gegen die Prüfregeln der App.
 * Aufruf: node website/designer_test/test_tacho_designer.js   (Exit 0 = alles gut)
 *
 * Geprüft wird mit tacho-designs.js aus Panoptes (1:1, Stand in app_stand.json, übernommen mit app_uebernehmen.js) und dem
 * Weg, den tacho-gestalten.js beim Datei-Import geht (lokal(): Länge, JSON, format, version, pruefeEigen → pruefeFrei).
 * Die Vertragsfälle der App (app-faelle/, dieselben wie in TachoFreiTest/TachoAusbauTest) belegen, dass der Designer
 * genauso prüft wie die App; tacho-v3-faelle.json und tacho-stil-faelle.json erzeugt das Kit selbst (faelle_v3_bauen.js).
 */
'use strict';
const fs = require('fs');
const path = require('path');
const assert = require('assert');
const crypto = require('crypto');
const { execFileSync } = require('child_process');
const { lade, ladeAlt030, DESIGNER } = require('./lade');
const T030 = ladeAlt030();   // so prüft ein Auto mit Panoptes 0.1.43.30
const { T, K } = lade();
const R = T.REGELN;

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

const STAND = JSON.parse(fs.readFileSync(path.join(__dirname, 'app_stand.json'), 'utf8'));

test('tacho-designs.js = Panoptes ' + STAND.stand.slice(0, 9) + ' (1:1), nur wenn F:/surfmate da ist', () => {
    const repo = process.env.SURFMATE_REPO || 'F:/surfmate';
    if (!fs.existsSync(repo)) { console.log('     (übersprungen: kein Panoptes-Repo)'); return; }
    const app = lf(execFileSync('git', ['-C', repo, 'show', STAND.stand + ':app/src/main/assets/web/shared/tacho-designs.js']));
    assert.ok(app.equals(lf(fs.readFileSync(path.join(DESIGNER, 'tacho-designs.js')))), 'tacho-designs.js weicht ab (app_uebernehmen.js laufen lassen)');
});

test('Wörter im Bild: tacho-worte.js hat für DE und EN jedes Wort, das der Renderer braucht', () => {
    const quelle = fs.readFileSync(path.join(DESIGNER, 'tacho-designs.js'), 'utf8');
    const ctx = { window: {} };
    require('vm').runInNewContext(fs.readFileSync(path.join(DESIGNER, 'tacho-worte.js'), 'utf8'), ctx);
    const W = ctx.window.PanoptesTachoWorte;
    const noetig = new Set();
    for (const m of quelle.matchAll(/wortN?\('([a-z_0-9]+)'(?:,\s*'([a-z_0-9]+)')?/g)) { noetig.add(m[1]); if (m[2]) noetig.add(m[2]); }
    for (const m of quelle.matchAll(/wort\('(w|m)_' \+/g)) noetig.add(m[1] + '_akku');   // w_<wert>, m_<modus>: Stichprobe
    assert.ok(noetig.size >= 15, 'zu wenige Wörter gefunden: ' + noetig.size);
    for (const l of ['de', 'en']) {
        assert.ok(W && W[l], 'Sprache ' + l + ' fehlt');
        for (const k of noetig) if (k !== 'm_akku' && !k.endsWith('_')) assert.ok(typeof W[l][k] === 'string' && W[l][k].length, l + ': ' + k);
        for (const k of ['m_eco', 'm_normal', 'm_sport', 'm_schnee']) assert.ok(W[l][k], l + ': ' + k);
        for (const w of R.WOERTER) assert.ok(W[l]['w_' + w], l + ': w_' + w);
    }
    assert.strictEqual(W.en.w_akku, 'Battery');
    assert.strictEqual(W.de.w_akku, 'Akku');
    // Renderer übernimmt sie und gibt sie zurück; ohne Wörter bleibt die Beschriftung leer (nie eine fremde Sprache)
    assert.strictEqual(T.sprache('en', W.en), 'en');
    assert.strictEqual(T.spracheJetzt(), 'en');
    T.sprache('de', W.de);
});

const FALL_DATEIEN = ['tacho-v3-faelle.json', 'tacho-stil-faelle.json'].map((d) => [d, path.join(__dirname, d)])
    .concat(fs.readdirSync(path.join(__dirname, 'app-faelle')).sort().map((d) => ['app-faelle/' + d, path.join(__dirname, 'app-faelle', d)]));
for (const [datei, voll] of FALL_DATEIEN) {
    const roh = JSON.parse(fs.readFileSync(voll, 'utf8'));
    const faelle = Array.isArray(roh) ? roh : roh.frei;   // tacho-ausbau-faelle.json: Teil "frei" (Teil "abschnitte" ist Kern-intern)
    if (!Array.isArray(faelle)) continue;
    test('Vertragsfälle ' + datei + ' (' + faelle.length + ')', () => {
        for (const f of faelle) {
            const g = rein(T.pruefeFrei(rein(f.ein)));
            assert.deepStrictEqual(g.eigen, f.aus, 'Fall ' + f.name + ': Ergebnis');
            assert.deepStrictEqual(g.warnungen, f.warnungen, 'Fall ' + f.name + ': Warnungen');
        }
    });
}
test('gleiche Fälle wie die App: tacho-v3-faelle.json und tacho-stil-faelle.json liegen dort unverändert', () => {
    const lese = (d) => JSON.stringify(JSON.parse(fs.readFileSync(d, 'utf8')));
    assert.strictEqual(lese(path.join(__dirname, 'tacho-v3-faelle.json')), lese(path.join(__dirname, 'app-faelle', 'tacho-v3-faelle.json')));
    assert.strictEqual(lese(path.join(__dirname, 'tacho-stil-faelle.json')), lese(path.join(__dirname, 'app-faelle', 'tacho-stil-faelle-kit.json')));
});

// ---- Datei-Prüfung wie tacho-gestalten.js lokal()

/** Genau die Prüfung der App beim Datei-Import (tacho-gestalten.js, Funktion lokal), hier nachgestellt. */
function appImport(text) {
    if (text.length > R.MAX_ZEICHEN) return null;
    const o = JSON.parse(text);
    if (!o || typeof o !== 'object' || o.format !== R.FORMAT || [R.VERSION, R.VERSION_FREI, R.VERSION_V3].indexOf(o.version) < 0) return null;
    return T.pruefeEigen(o);
}

function sauber(text, name) {
    assert.ok(text.length <= R.MAX_ZEICHEN, name + ': zu lang (' + text.length + ')');
    const roh = JSON.parse(text);
    assert.strictEqual(roh.format, 'panoptes-tacho-design', name + ': format');
    assert.strictEqual(roh.version, T.istV3(roh) ? 3 : 2, name + ': version');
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
    for (const art of K.ARTEN) if (ohne.indexOf(art) < 0 && art !== 'app' && art !== 'kamera') d.elemente.push(K.neuesElement(art));
    for (const schema of ['dunkel', 'hell']) {
        const ex = K.exportieren(K.farbschema(d, schema));
        assert.deepStrictEqual(rein(ex.warnungen), [], schema + ': ' + ex.warnungen.join(', '));
        sauber(ex.text, 'alle Arten ' + schema);
    }
});

test('Bausteine (Kacheln, Leisten, Gang-Box, Sport-Tacho) gehen sauber durch die Prüfung', () => {
    assert.ok(K.BAUSTEINE.length >= 8);
    for (const name of K.BAUSTEINE) {
        const d = K.leer();
        d.elemente[0].x = 0; d.elemente[0].y = 0;   // Tempo in die Ecke
        let neu = K.baustein(name, d);
        if (neu === null) {   // Baustein bringt eigenes Tempo mit
            d.elemente = [];
            neu = K.baustein(name, d);
        }
        assert.ok(neu && neu.length, name);
        d.elemente = d.elemente.concat(neu);
        const ex = K.exportieren(d);
        assert.deepStrictEqual(rein(ex.warnungen), [], name + ': ' + ex.warnungen.join(', '));
        sauber(ex.text, 'Baustein ' + name);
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
        '{"format":"panoptes-tacho-design","version":4,"elemente":[]}', '{"format":"anderes","version":2,"elemente":[]}',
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

test('Seiten DE/EN (Designer, Empfang) laden nichts von außen und haben den ehrlichen Hinweis', () => {
    const seiten = ['designer', 'designer/empfang'].reduce((l, u) => l.concat([path.join(DESIGNER, '..', u, 'index.html'), path.join(DESIGNER, '..', 'en', u, 'index.html')]), []);
    for (const s of seiten) {
        if (!fs.existsSync(s)) throw new Error('fehlt: ' + s);
        const h = fs.readFileSync(s, 'utf8');
        const extern = h.match(/<(script|link|img|iframe)[^>]+(src|href)="(https?:)?\/\/[^"]+"/g) || [];
        assert.deepStrictEqual(extern.filter((x) => !/rel="(canonical|alternate)"/.test(x)), [], s + ': externe Quelle');
        assert.ok(!/analytics|umami/i.test(h), s + ': Tracking gefunden');
        assert.ok(/Dolphin Surf/.test(h), s + ': Hinweis zum Dolphin Surf fehlt');
        assert.ok(!/Erprobung|Testversion|Salzburg/.test(h), s + ': verbotenes Wort');
    }
    for (const js of ['designer.js', 'designer-kern.js', 'empfang.js', 'qr.js']) {
        let q = fs.readFileSync(path.join(DESIGNER, js), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
        if (js === 'designer.js') {
            // Einziger Netzweg: kurzer Code über den Galerie-Server, AUS bis Alfred den Server freigibt
            assert.ok(/var CODE_WEG = false;/.test(q), 'CODE_WEG muss aus sein');
            q = q.replace("fetch('/tacho-galerie/api/senden'", '');
        }
        q = q.replace(/'https:\/\/byd\.serveone\.at\/panoptes\/designer\/empfang\/#pt1\.'/g, '').replace(/http:\/\/www\.w3\.org\/2000\/svg/g, '');
        assert.ok(!/fetch\(|XMLHttpRequest|sendBeacon|WebSocket|https?:\/\//.test(q), js + ': Netzzugriff');
    }
});

test('An mein Auto senden: pt1-Link wie Panoptes, passt in den QR, Rückweg ergibt dasselbe Design', () => {
    const Teilen = require(path.join(DESIGNER, 'tacho-teilen.js'));
    const Q = require(path.join(DESIGNER, 'qr.js'));
    const zlib = require('zlib');
    const designs = beispiele.map((b) => K.dateiPruefen(fs.readFileSync(path.join(DESIGNER, 'beispiele', b), 'utf8')).eigen);
    const v3 = K.leer(); v3.elemente.push(...K.baustein('kachel_akku', v3), ...K.baustein('leiste_leistung', v3));
    designs.push(K.exportieren(v3).eigen);
    for (const e of designs) {
        const t = Teilen.teilLink(rein(e));
        assert.ok(t && t.link.length <= 1800, 'zu lang');
        assert.ok(t.link.indexOf('https://byd.serveone.at/panoptes/designer/empfang/#pt1.') === 0, t.link.slice(0, 60));
        const code = t.link.split('#pt1.')[1];
        const text = zlib.inflateRawSync(Buffer.from(code.replace(/-/g, '+').replace(/_/g, '/'), 'base64')).toString('utf8');
        assert.strictEqual(Teilen.ausPt1(code), text);
        assert.ok(Teilen.pruefeGeteilt(text).ok, 'pruefeGeteilt lehnt ab');
        const g = K.dateiPruefen(text);
        assert.deepStrictEqual(rein(g.eigen), rein(e));
        assert.deepStrictEqual(rein(g.warnungen), []);
        const q = Q.matrix(t.link);
        assert.ok(q && q.version <= 35, 'QR-Version ' + (q && q.version));
    }
    // Bild kommt nie in den Link
    const mit = K.leer(); mit.bild = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGNgYGAAAAAEAAH2FzhVAAAAAElFTkSuQmCC';
    const tb = Teilen.teilLink(rein(K.exportieren(mit).eigen));
    assert.ok(tb.ohneBild && tb.link.indexOf('iVBOR') < 0);
});

test('tacho-teilen.js = Stand der Galerie-Sitzung (nur wenn ihr Worktree da ist)', () => {
    const fremd = 'F:/surfmate/.claude/worktrees/tacho-galerie-teilen-014330-2b78e9/app/src/main/assets/web/shared/tacho-teilen.js';
    if (!fs.existsSync(fremd)) { console.log('     (übersprungen: Worktree der Galerie-Sitzung fehlt)'); return; }
    assert.ok(lf(fs.readFileSync(fremd)).equals(lf(fs.readFileSync(path.join(DESIGNER, 'tacho-teilen.js')))), 'tacho-teilen.js neu übernehmen');
});

test('QR-Erzeuger: Byte-Modus, Stufe M, Größe passt zur Version', () => {
    const Q = require(path.join(DESIGNER, 'qr.js'));
    for (const [text, v] of [['Graz', 1], ['x'.repeat(100), 6], ['x'.repeat(620), 19], ['x'.repeat(1800), 35]]) {
        const q = Q.matrix(text);
        assert.strictEqual(q.version, v, text.length + ' Zeichen');
        assert.strictEqual(q.groesse, 17 + 4 * v);
        // Suchmuster links oben: dunkler Rand, heller Ring, dunkler Kern
        assert.ok(q.punkt(0, 0) && q.punkt(6, 6) && !q.punkt(1, 1) && q.punkt(3, 3) && !q.punkt(7, 7));
    }
    assert.strictEqual(Q.matrix('x'.repeat(2400)), null);
});

// ---- Fertige Hintergründe (tacho-hintergruende.js + hintergruende/*.jpg)

const HG = require(path.join(DESIGNER, 'tacho-hintergruende.js'));
const hgDaten = (h) => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(DESIGNER, h.datei)).toString('base64');

test('Hintergründe: 16 bis 24 Stück, Namen DE/EN, Farben, keine Orts- oder Markennamen', () => {
    assert.ok(HG.LISTE.length >= 16 && HG.LISTE.length <= 24, 'Anzahl ' + HG.LISTE.length);
    const ids = new Set();
    for (const h of HG.LISTE) {
        assert.ok(/^[a-z0-9-]{2,30}$/.test(h.id) && !ids.has(h.id), 'id ' + h.id); ids.add(h.id);
        assert.ok(h.de && h.en, 'Namen ' + h.id);
        assert.ok(/^#[0-9A-F]{6}$/.test(h.schleier) && /^#[0-9A-F]{6}$/.test(h.ziffern), 'Farben ' + h.id);
        assert.ok(!/salzburg|graz|wien|byd|tesla|bmw|audi|vw|mercedes/i.test(h.id + h.de + h.en), 'Name ' + h.id);
    }
});

test('Hintergründe: echtes Baseline-JPEG, höchstens MAX_BILD Zeichen, App nimmt das Bild ohne Warnung', () => {
    for (const h of HG.LISTE) {
        const b = fs.readFileSync(path.join(DESIGNER, h.datei));
        assert.ok(b[0] === 0xFF && b[1] === 0xD8 && b[2] === 0xFF, h.id + ': kein JPEG');
        assert.ok(b.includes(Buffer.from([0xFF, 0xC0])) && !b.includes(Buffer.from([0xFF, 0xC2])), h.id + ': nicht Baseline');
        const d = hgDaten(h);
        assert.strictEqual(d.length, h.zeichen, h.id + ': Zeichenzahl in der Liste');
        assert.ok(d.length <= R.MAX_BILD, h.id + ': ' + d.length + ' Zeichen');
        // Datei-Import wie die App (tacho-gestalten lokal → pruefeFrei): Bild bleibt, keine Warnung
        const roh = { format: R.FORMAT, version: 2, basis: 'klar', hintergrund: { art: 'farbe', farbe: h.schleier }, bild: d,
            elemente: [{ typ: 'zahl', wert: 'tempo', x: 370, y: 150, b: 260, h: 150, farbe: h.ziffern },
                { typ: 'uhr', x: 20, y: 20, b: 200, h: 60, farbe: h.ziffern }, { typ: 'gang', x: 800, y: 20, b: 90, h: 90, farbe: h.ziffern }] };
        const g = appImport(JSON.stringify(roh));
        assert.ok(g, h.id + ': abgelehnt');
        assert.deepStrictEqual(rein(g.warnungen), [], h.id + ': ' + g.warnungen.join(','));
        assert.strictEqual(g.eigen.bild, d, h.id + ': Bild fällt weg');
    }
});

test('Hintergründe auf jede Vorlage angewendet: Export ohne Warnung, Bild bleibt, App-Import ohne Warnung', () => {
    let faelle = 0;
    for (const h of HG.LISTE) {
        const d0 = hgDaten(h);
        for (const f of beispiele) {
            const d = K.dateiPruefen(fs.readFileSync(path.join(DESIGNER, 'beispiele', f), 'utf8')).eigen;
            K.hintergrundAnwenden(d, h, d0);
            const ex = K.exportieren(d);
            assert.deepStrictEqual(rein(ex.warnungen), [], h.id + ' auf ' + f + ': ' + ex.warnungen.join(','));
            assert.strictEqual(ex.eigen.bild, d0, h.id + ' auf ' + f + ': Bild fällt weg');
            const g = appImport(ex.text);
            assert.ok(g && !g.warnungen.length, h.id + ' auf ' + f + ': App-Import');
            faelle++;
        }
    }
    assert.ok(faelle >= 16 * 30, faelle + ' Fälle');
});

test('lesbarMachen ändert nur Farben, die nicht reichen', () => {
    const d = K.leer(); d.hintergrund = { art: 'farbe', farbe: '#000000', farbe2: '#000000', richtung: 'senkrecht' };
    d.elemente.push({ typ: 'zahl', wert: 'akku', x: 20, y: 20, b: 180, h: 70, farbe: '#FFD54A', schrift: 'schmal', ausrichtung: 'mitte' });
    assert.strictEqual(K.lesbarMachen(d, '#FFFFFF'), 0, 'schon lesbar');
    d.elemente[1].farbe = '#101010';
    assert.strictEqual(K.lesbarMachen(d, '#FFFFFF'), 1);
    assert.strictEqual(d.elemente[1].farbe, '#FFFFFF');
});

// ---- Hintergrund-Vorlagen im Link (hintergrund.vorlage, Vorschlag für Panoptes 0.1.43.31)

const TeilenV = require(path.join(DESIGNER, 'tacho-teilen.js'));
const ausLink = (link) => TeilenV.ausPt1(link.slice(link.indexOf('#pt1.') + 5));

test('Vorlage: Datei hat Bild UND Namen; Panoptes 0.1.43.30 (pruefeFrei) lässt den Namen still weg, Bild bleibt, keine Warnung', () => {
    for (const h of HG.LISTE) {
        const d = K.dateiPruefen(fs.readFileSync(path.join(DESIGNER, 'beispiele', 'graz-klassik.json'), 'utf8')).eigen;
        K.hintergrundAnwenden(d, h, hgDaten(h));
        const ex = K.exportieren(d);
        assert.strictEqual(ex.eigen.hintergrund.vorlage, h.id);
        assert.strictEqual(ex.eigen.bild, hgDaten(h));
        assert.strictEqual(ex.eigen.version, 2, 'Vorlage ändert die Version nicht');
        const alt = rein(T030.pruefeFrei(JSON.parse(ex.text)));
        assert.deepStrictEqual(alt.warnungen, [], h.id);
        assert.strictEqual(alt.eigen.hintergrund.vorlage, undefined, h.id + ': 0.1.43.30 kennt das Feld nicht');
        assert.strictEqual(alt.eigen.bild, ex.eigen.bild, h.id + ': Bild bleibt in 0.1.43.30');
        // Wieder laden im Designer: Name bleibt
        assert.strictEqual(K.dateiPruefen(ex.text).eigen.hintergrund.vorlage, h.id);
    }
});

test('Vorlage im Link: nur der Name geht mit, passt in den QR; mit Bild aus der Sammlung entsteht wieder genau das Design', () => {
    let n = 0;
    for (const h of HG.LISTE) {
        for (const f of beispiele) {
            const d = K.dateiPruefen(fs.readFileSync(path.join(DESIGNER, 'beispiele', f), 'utf8')).eigen;
            K.hintergrundAnwenden(d, h, hgDaten(h));
            const ex = K.exportieren(d);
            const t = TeilenV.teilLink(rein(ex.eigen));
            assert.ok(t, h.id + ' auf ' + f + ': passt nicht in den Link');
            const text = ausLink(t.link);
            assert.ok(TeilenV.pruefeGeteilt(text).ok, h.id + ' auf ' + f + ': pruefeGeteilt');
            const o = JSON.parse(text);
            assert.strictEqual(o.bild, undefined); assert.strictEqual(o.hintergrund.vorlage, h.id);
            assert.strictEqual(K.vorlageImText(text), h.id);
            // Empfänger mit Sammlung (Designer, Panoptes ab 0.1.43.31): gleiches Design wie die Datei
            const g = K.dateiPruefen(text, hgDaten(h));
            assert.deepStrictEqual(rein(g.warnungen), [], h.id + ' auf ' + f);
            assert.deepStrictEqual(rein(g.eigen), rein(ex.eigen), h.id + ' auf ' + f + ': Rückweg');
            // Empfänger ohne Sammlung (Panoptes 0.1.43.30): Farbe, kein Bild, keine Warnung (lesbar auch ohne Bild)
            const alt = rein(T030.pruefeFrei(JSON.parse(text)));
            assert.deepStrictEqual(alt.warnungen, [], h.id + ' auf ' + f + ': 0.1.43.30');
            assert.strictEqual(alt.eigen.bild, undefined);
            n++;
        }
    }
    assert.ok(n >= 16 * 30);
});

test('Vorlage: unbekannte oder kaputte Namen fallen weg; verwirft die Prüfung das Bild, fällt auch der Name weg', () => {
    for (const v of ['unbekannt', 'Carbon', '../carbon', 'carbon.jpg', '', 7, null, 'x'.repeat(40)]) {
        const d = K.leer(); d.hintergrund.vorlage = v;
        assert.strictEqual(K.exportieren(d).eigen.hintergrund.vorlage, undefined, String(v));
        assert.strictEqual(K.vorlageImText(JSON.stringify(Object.assign(K.leer(), { hintergrund: { art: 'farbe', farbe: '#000000', vorlage: v } }))), '');
    }
    // Mittelgrau unter dem Bild: weder Weiß noch Schwarz reicht → App wirft das Bild weg (bild_kontrast), Vorlage geht mit
    const h = HG.LISTE[0], d = K.leer();
    d.bild = hgDaten(h); d.hintergrund = { art: 'farbe', farbe: '#777777', farbe2: '#777777', richtung: 'senkrecht', vorlage: h.id };
    const ex = K.exportieren(d);
    assert.ok(ex.warnungen.indexOf('bild_kontrast') >= 0);
    assert.strictEqual(ex.eigen.bild, undefined);
    assert.strictEqual(ex.eigen.hintergrund.vorlage, undefined);
});

test('Vertragsfälle Hintergrund-Vorlagen für die App (tacho-hg-vorlage-faelle.json) stimmen mit dem Designer überein', () => {
    const faelle = JSON.parse(fs.readFileSync(path.join(__dirname, 'tacho-hg-vorlage-faelle.json'), 'utf8'));
    assert.ok(faelle.vorlagen.length === HG.LISTE.length);
    for (const v of faelle.vorlagen) {
        const h = HG.LISTE.find((x) => x.id === v.id);
        assert.ok(h && h.sha256 === v.sha256 && h.schleier === v.schleier, v.id);
        assert.strictEqual(crypto.createHash('sha256').update(fs.readFileSync(path.join(DESIGNER, h.datei))).digest('hex'), v.sha256, v.id + ': Datei');
    }
    for (const f of faelle.faelle) {
        const bild = f.bild_aus_sammlung ? hgDaten(HG.LISTE.find((x) => x.id === f.bild_aus_sammlung)) : undefined;
        const g = K.dateiPruefen(JSON.stringify(f.ein), bild);
        const aus = rein(g.eigen);
        if (aus.bild) aus.bild = 'sha256:' + crypto.createHash('sha256').update(aus.bild).digest('hex');
        assert.deepStrictEqual(aus, f.aus_031, f.name + ' (ab 0.1.43.31)');
        assert.deepStrictEqual(rein(g.warnungen), f.warnungen_031, f.name);
        const alt = rein(T030.pruefeFrei(f.ein));
        if (alt.eigen.bild) alt.eigen.bild = 'sha256:' + crypto.createHash('sha256').update(alt.eigen.bild).digest('hex');
        assert.deepStrictEqual(alt.eigen, f.aus_030, f.name + ' (0.1.43.30)');
    }
});

console.log('\n' + (n - fehl) + ' von ' + n + ' Tests ok');
process.exit(fehl ? 1 : 0);
