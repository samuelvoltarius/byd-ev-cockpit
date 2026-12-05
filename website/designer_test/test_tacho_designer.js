/**
 * Test des Tacho-Designer-Kits: exportierte Designs gegen die Prüfregeln der App.
 * Aufruf: node website/designer_test/test_tacho_designer.js   (Exit 0 = alles gut)
 *
 * Geprüft wird mit tacho-designs.js aus Panoptes v0.1.43.29 plus Erweiterung v3 (TACHO_DESIGNS_V3.diff) und dem Weg, den
 * tacho-gestalten.js beim Datei-Import geht (lokal(): Länge, JSON, format, version, pruefeEigen → pruefeFrei).
 * Die gemeinsamen Vertragsfälle der App (tacho-frei-faelle.json, tacho-frei-app-faelle.json, dieselben wie im
 * Java-Test TachoFreiTest) belegen, dass v2 unverändert geprüft wird; tacho-v3-faelle.json ist der Vertrag für die App (v3).
 */
'use strict';
const fs = require('fs');
const path = require('path');
const assert = require('assert');
const { execFileSync } = require('child_process');
const { lade, DESIGNER } = require('./lade');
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

test('tacho-designs.js = Panoptes v0.1.43.29 + Erweiterung v3 (TACHO_DESIGNS_V3.diff), nur wenn F:/surfmate da ist', () => {
    const repo = process.env.SURFMATE_REPO || 'F:/surfmate';
    if (!fs.existsSync(repo)) { console.log('     (übersprungen: kein Panoptes-Repo)'); return; }
    const alt = lf(execFileSync('git', ['-C', repo, 'show', 'v0.1.43.29:app/src/main/assets/web/shared/tacho-designs.js'])).toString('utf8');
    const neu = lf(fs.readFileSync(path.join(DESIGNER, 'tacho-designs.js'))).toString('utf8');
    // Diff anwenden (einfacher Unified-Diff-Leser): Ergebnis muss die Datei hier sein
    const NL = String.fromCharCode(10);
    const diff = lf(fs.readFileSync(path.join(__dirname, 'TACHO_DESIGNS_V3.diff'))).toString('utf8').split(NL);
    const a = alt.split(NL), o = [];
    let pos = 0;
    for (let i = 0; i < diff.length; i++) {
        const m = /^@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@/.exec(diff[i]);
        if (!m) continue;
        const start = parseInt(m[1], 10) - 1;
        while (pos < start) o.push(a[pos++]);
        for (i++; i < diff.length && !diff[i].startsWith('@@'); i++) {
            const z = diff[i], k = z.charAt(0), t = z.slice(1);
            if (k === ' ') { assert.strictEqual(a[pos], t, 'Kontext passt nicht bei Zeile ' + (pos + 1)); o.push(t); pos++; }
            else if (k === '-') { assert.strictEqual(a[pos], t, 'Entfernte Zeile passt nicht bei ' + (pos + 1)); pos++; }
            else if (k === '+') o.push(t);
        }
        i--;
    }
    while (pos < a.length) o.push(a[pos++]);
    assert.ok(o.join(NL) === neu, 'tacho-designs.js weicht von Basis + Diff ab (Diff neu erzeugen)');
});

for (const datei of ['tacho-frei-faelle.json', 'tacho-frei-app-faelle.json', 'tacho-v3-faelle.json', 'tacho-stil-faelle.json', 'tacho-stil-app-faelle.json']) {
    const faelle = JSON.parse(fs.readFileSync(path.join(__dirname, datei), 'utf8'));
    test('Vertragsfälle ' + datei + ' (' + faelle.length + ')', () => {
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

console.log('\n' + (n - fehl) + ' von ' + n + ' Tests ok');
process.exit(fehl ? 1 : 0);
