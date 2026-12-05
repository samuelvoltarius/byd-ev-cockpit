/**
 * Panoptes Tacho-Designer-Kit (Webseite) — Kern ohne Oberfläche.
 *
 * Prüfen, Laden und Sichern laufen über dieselben Regeln wie die App beim Datei-Import:
 *   tacho-gestalten.js lokal(): Text ≤ MAX_ZEICHEN, JSON, format = "panoptes-tacho-design", version 1 oder 2,
 *   dann PanoptesTacho.pruefeEigen (Version 2 → pruefeFrei). Version 1 wird wie im App-Editor in Elemente zerlegt.
 * tacho-designs.js liegt unverändert aus Panoptes v0.1.43.29 daneben (MIT, eigener Code von Panoptes).
 *
 * Läuft im Browser (window.PanoptesDesigner) und in Node (module.exports = function (PanoptesTacho) {...}).
 * Kein Netz, kein Konto, keine Daten nach außen.
 */
(function (wurzel, bau) {
    'use strict';
    if (typeof module === 'object' && module.exports) module.exports = bau;
    else wurzel.PanoptesDesigner = bau(wurzel.PanoptesTacho);
})(typeof window !== 'undefined' ? window : this, function (T) {
    'use strict';
    var R = T.REGELN;
    var DATEINAME = 'panoptes-tacho-design.json';

    function kopie(o) { return JSON.parse(JSON.stringify(o)); }

    /** Version 1 (feste Plätze) wird beim Laden in Elemente zerlegt; Version 2 bleibt, wie sie ist (wie die App). */
    function alsFrei(g) {
        if (!g || !g.eigen) return null;
        if (g.eigen.version === R.VERSION_FREI || g.eigen.version === R.VERSION_V3) return { eigen: g.eigen, warnungen: g.warnungen || [] };
        var z = T.zuElementen(g.eigen, 'eigen');
        return { eigen: z.eigen, warnungen: (g.warnungen || []).concat(z.warnungen) };
    }

    /**
     * Dateitext prüfen wie die App (tacho-gestalten.js lokal() + TachoEigen.pruefenText).
     * null = keine Panoptes-Tacho-Design-Datei. Sonst { eigen (Version 2), warnungen }.
     */
    function dateiPruefen(text, vorlagenBild) {
        try {
            text = String(text == null ? '' : text);
            if (text.length > R.MAX_ZEICHEN) return null;
            var o = JSON.parse(text);
            if (!o || typeof o !== 'object' || o.format !== R.FORMAT || [R.VERSION, R.VERSION_FREI, R.VERSION_V3].indexOf(o.version) < 0) return null;
            var v = o.hintergrund && typeof o.hintergrund === 'object' ? o.hintergrund.vorlage : null;
            // Hintergrund-Vorlage ohne eingebettetes Bild (z. B. aus dem Link): Bild aus der eigenen Sammlung, dann wie ein Bild prüfen
            if (vorlageGueltig(v) && !o.bild && typeof vorlagenBild === 'string') o.bild = vorlagenBild;
            var hatteBild = typeof o.bild === 'string' && o.bild !== '';
            var g = alsFrei(T.pruefeEigen(o));
            if (g) vorlageAnhaengen(g.eigen, v, hatteBild);
            return g;
        } catch (x) { return null; }
    }

    // ------------------------------------------------------------ Hintergrund-Vorlagen (Vorschlag für Panoptes 0.1.43.31)

    /**
     * hintergrund.vorlage = Name eines fertigen Hintergrunds (tacho-hintergruende.js). Panoptes bis 0.1.43.30 kennt das Feld
     * nicht und lässt es in pruefeFrei still weg (Rückfall: Farbe/Verlauf, ein eingebettetes Bild bleibt). Der Designer hängt
     * es nach der Prüfung wieder an: nur bekannte Namen, und nicht, wenn die Prüfung das Bild verworfen hat (bild_kontrast).
     */
    var VORLAGE_RE = /^[a-z0-9-]{2,30}$/, VORLAGEN = null;
    function vorlagenSetzen(ids) { VORLAGEN = ids ? ids.slice() : null; }
    function vorlagenListe() {
        if (VORLAGEN) return VORLAGEN;
        var H = typeof window !== 'undefined' ? window.PanoptesTachoHintergruende : null;
        return H && H.LISTE ? H.LISTE.map(function (h) { return h.id; }) : [];
    }
    function vorlageGueltig(v) { return typeof v === 'string' && VORLAGE_RE.test(v) && vorlagenListe().indexOf(v) >= 0; }
    function vorlageAnhaengen(eigen, v, hatteBild) {
        if (!eigen || !eigen.hintergrund || !vorlageGueltig(v)) return eigen;
        if (hatteBild && !eigen.bild) return eigen;   // Bild fiel bei der Prüfung weg → Vorlage auch
        eigen.hintergrund.vorlage = v;
        return eigen;
    }
    /** Name der Hintergrund-Vorlage in einem Dateitext (nur bekannte Namen), sonst ''. */
    function vorlageImText(text) {
        try { var o = JSON.parse(String(text)); var v = o && o.hintergrund && o.hintergrund.vorlage; return vorlageGueltig(v) && !o.bild ? v : ''; }
        catch (x) { return ''; }
    }

    /**
     * Design als Dateitext, genau so wie der App-Editor sichert (JSON.stringify(geprüft, null, 1)).
     * Ergebnis { text, eigen, warnungen, zuGross }. warnungen = was die Prüfung beim Sichern geändert hat.
     */
    function exportieren(design) {
        var g = T.pruefeEigen(kopie(design));
        if (!g) return null;
        if (design && design.hintergrund) vorlageAnhaengen(g.eigen, design.hintergrund.vorlage, typeof design.bild === 'string' && design.bild !== '');
        var text = JSON.stringify(g.eigen, null, 1);
        return { text: text, eigen: g.eigen, warnungen: g.warnungen, zuGross: text.length > R.MAX_ZEICHEN };
    }

    /** Leerer Start: nur die Pflicht-Geschwindigkeit (wie der App-Editor). */
    function leer() { return T.leerFrei(); }

    // ------------------------------------------------------------ neue Elemente

    var NEU = {
        tempo_rund: { typ: 'rund', wert: 'tempo', form: 'ring', b: 300, h: 300, akzent: '#B5F23D' },
        tempo_zahl: { typ: 'zahl', wert: 'tempo', b: 260, h: 150 },
        leistung_rund: { typ: 'rund', wert: 'leistung', form: 'nadel', b: 260, h: 260, akzent: '#3DD6C6' },
        akku_rund: { typ: 'rund', wert: 'akku', form: 'balken', b: 220, h: 220, akzent: '#B5F23D' },
        akku_balken: { typ: 'balken', wert: 'akku', richtung: 'waagrecht', b: 260, h: 28, farbe: '#FFFFFF', akzent: '#B5F23D' },
        leistung_balken: { typ: 'balken', wert: 'leistung', richtung: 'waagrecht', b: 260, h: 28, farbe: '#FFFFFF', akzent: '#3DD6C6' },
        akku_zahl: { typ: 'zahl', wert: 'akku', b: 180, h: 70 },
        reichweite: { typ: 'zahl', wert: 'reichweite', b: 200, h: 70 },
        leistung_zahl: { typ: 'zahl', wert: 'leistung', b: 180, h: 70 },
        aussen: { typ: 'zahl', wert: 'aussen', b: 140, h: 56 },
        kmstand: { typ: 'zahl', wert: 'kmstand', b: 220, h: 50 },
        verbrauch: { typ: 'verbrauch', art: 'beide', b: 260, h: 150 },
        reifen: { typ: 'reifen', b: 220, h: 200 },
        limit: { typ: 'limit', b: 110, h: 110 },
        medien: { typ: 'medien', b: 360, h: 90 },
        karte: { typ: 'karte', blick: 'fahrt', rahmen: 4, b: 360, h: 240, akzent: '#35D0E6' },
        navi: { typ: 'navi', b: 200, h: 200 },
        // ab Panoptes 0.1.43.30 (Format 2; ältere Versionen lassen sie still weg)
        naviinfo: { typ: 'naviinfo', b: 380, h: 110, ausrichtung: 'links' },
        blitzer: { typ: 'blitzer', b: 260, h: 90 },
        waechter: { typ: 'waechter', b: 400, h: 110 },
        uhr: { typ: 'uhr', b: 160, h: 56 },
        gang: { typ: 'gang', b: 90, h: 90 },
        app: { typ: 'app', paket: '', rahmen: 4, b: 360, h: 220, akzent: '#35D0E6' },
        flaeche: { typ: 'flaeche', ecken: 12, b: 300, h: 200, farbe: '#18232E' },
        verlauf: { typ: 'verlauf', richtung: 'senkrecht', b: 300, h: 200, farbe: '#18232E', farbe2: '#05090D' },
        ring: { typ: 'ring', dicke: 6, b: 200, h: 200, farbe: '#2A3846' },
        linie: { typ: 'linie', dicke: 4, b: 300, h: 12, farbe: '#2A3846' },
        // Version 3 (05.12.2026)
        akkutemp: { typ: 'zahl', wert: 'akkutemp', b: 160, h: 60 },
        segmente_leistung: { typ: 'segmente', wert: 'leistung', anzahl: 12, b: 300, h: 26, akzent: '#FF3B1F', akzent2: '#FFB020', min: 0, max: 150 },
        segmente_akku: { typ: 'segmente', wert: 'akku', anzahl: 10, b: 300, h: 26, akzent: '#B5F23D' },
        leds: { typ: 'leds', wert: 'leistung', anzahl: 7, b: 36, h: 260, min: 0, max: 150 },
        symbol: { typ: 'symbol', zeichen: 'akku', form: 'kachel', rahmen: 3, b: 80, h: 80, akzent: '#35D0E6' },
        text: { typ: 'text', wort: 'akku', b: 220, h: 30, farbe: '#FF4B3E' },
        modus: { typ: 'modus', b: 160, h: 44, farbe: '#3DD66B' },
        kamera: { typ: 'kamera', rahmen: 4, b: 320, h: 180, akzent: '#35D0E6' },
        kachel: { typ: 'flaeche', ecken: 10, rand: 2, randfarbe: '#35D0E6', b: 300, h: 200, farbe: '#111C24' }
    };
    var V3_ARTEN = ['akkutemp', 'segmente_leistung', 'segmente_akku', 'leds', 'symbol', 'text', 'modus', 'kamera', 'kachel'];

    /**
     * Bausteine: mehrere Elemente auf einmal (eigene Gestaltung). Lage relativ zur linken oberen Ecke, Größe des Bausteins in b/h.
     * Alles aus Elementen von Version 2/3, danach einzeln weiter bearbeitbar.
     */
    function infoKachel(sym, wort, wert, rand) {
        return { b: 300, h: 84, el: [
            { typ: 'flaeche', x: 0, y: 0, b: 300, h: 84, farbe: '#111C24', ecken: 14 },
            { typ: 'symbol', zeichen: sym, form: 'kachel', rahmen: 3, x: 8, y: 8, b: 68, h: 68, farbe: rand, akzent: rand },
            { typ: 'text', wort: wort, x: 90, y: 8, b: 200, h: 24, farbe: rand, ausrichtung: 'links' },
            { typ: 'zahl', wert: wert, x: 90, y: 32, b: 200, h: 48, farbe: '#FFFFFF', ausrichtung: 'links', schrift: 'breit' }] };
    }
    var BAUSTEINE = {
        kachel_akku: infoKachel('akku', 'akku', 'akku', '#FF4B3E'),
        kachel_reichweite: infoKachel('blitz', 'reichweite', 'reichweite', '#FFD54A'),
        kachel_akkutemp: infoKachel('akkutemp', 'akkutemp', 'akkutemp', '#35D0E6'),
        kachel_leistung: infoKachel('tacho', 'leistung', 'leistung', '#3DD66B'),
        leiste_leistung: { b: 320, h: 80, el: [
            { typ: 'text', wort: 'leistung', x: 0, y: 0, b: 200, h: 24, farbe: '#FF4B3E', ausrichtung: 'links' },
            { typ: 'zahl', wert: 'leistung', x: 200, y: 0, b: 120, h: 30, farbe: '#FFFFFF', ausrichtung: 'rechts' },
            { typ: 'segmente', wert: 'leistung', x: 0, y: 40, b: 320, h: 26, anzahl: 12, akzent: '#FF3B1F', akzent2: '#FFB020', min: 0, max: 150 }] },
        leiste_akku: { b: 320, h: 80, el: [
            { typ: 'symbol', zeichen: 'akku', x: 0, y: 0, b: 34, h: 30, farbe: '#FF4B3E' },
            { typ: 'zahl', wert: 'akku', x: 200, y: 0, b: 120, h: 30, farbe: '#FFFFFF', ausrichtung: 'rechts' },
            { typ: 'segmente', wert: 'akku', x: 0, y: 40, b: 320, h: 26, anzahl: 10, akzent: '#FF4B3E', akzent2: '#FFC2BC' }] },
        gang_box: { b: 120, h: 130, el: [
            { typ: 'flaeche', x: 0, y: 0, b: 120, h: 130, farbe: '#111C24', ecken: 14, rand: 2, randfarbe: '#FFB020' },
            { typ: 'gang', x: 10, y: 8, b: 100, h: 80, farbe: '#FFB020', schrift: 'breit' },
            { typ: 'modus', x: 10, y: 92, b: 100, h: 28, farbe: '#3DD66B' }] },
        led_saeule: { b: 40, h: 300, el: [
            { typ: 'leds', wert: 'leistung', x: 0, y: 0, b: 40, h: 300, anzahl: 7, min: 0, max: 150 }] },
        tacho_sport: { b: 340, h: 340, el: [
            { typ: 'rund', wert: 'tempo', form: 'nadel', x: 0, y: 0, b: 340, h: 340, farbe: '#FFFFFF', akzent: '#FF6D00', max: 240, zahlen: true, zone: 200, zonenfarbe: '#FF3B1F' }] },
        tacho_bogen: { b: 340, h: 340, el: [
            { typ: 'rund', wert: 'tempo', form: 'ring', x: 0, y: 0, b: 340, h: 340, farbe: '#FFFFFF', akzent: '#7C4DFF', akzent2: '#FF9100', max: 200, zahlen: true }] },
        odo_zeile: { b: 360, h: 40, el: [
            { typ: 'text', wort: 'kmstand', x: 0, y: 0, b: 150, h: 40, farbe: '#9AA9B6', ausrichtung: 'links' },
            { typ: 'zahl', wert: 'kmstand', x: 150, y: 0, b: 210, h: 40, farbe: '#FFFFFF', ausrichtung: 'links' }] }
    };

    /** Elemente eines Bausteins, mittig gesetzt und geprüft. Tempo nur, wenn es noch keins gibt (sonst null). */
    function baustein(name, design) {
        var b = BAUSTEINE[name];
        if (!b) return null;
        var ox = Math.round((R.BREITE - b.b) / 2), oy = Math.round((R.HOEHE - b.h) / 2), o = [];
        for (var i = 0; i < b.el.length; i++) {
            var r = kopie(b.el[i]);
            if (r.wert === 'tempo' && (r.typ === 'rund' || r.typ === 'zahl') && hat(design, function (x) { return x.wert === 'tempo' && (x.typ === 'rund' || x.typ === 'zahl'); }) >= 0) return null;
            r.x += ox; r.y += oy;
            o.push(T.elementPruefen(r, []));
        }
        return o;
    }
    var ARTEN = Object.keys(NEU);
    var BAUSTEIN_NAMEN = Object.keys(BAUSTEINE);

    /** Neues Element mittig, Werte wie die Prüfung sie auffüllt. */
    function neuesElement(art, farbe) {
        var r = kopie(NEU[art] || NEU.uhr);
        if (!r.farbe) r.farbe = farbe || '#FFFFFF';
        r.x = Math.round((R.BREITE - r.b) / 2);
        r.y = Math.round((R.HOEHE - r.h) / 2);
        return T.elementPruefen(r, []);
    }

    /** Hat das Design schon eine Geschwindigkeit / Karte / App? */
    function hat(design, pruef) {
        var el = design.elemente || [];
        for (var i = 0; i < el.length; i++) if (pruef(el[i])) return i;
        return -1;
    }

    // ------------------------------------------------------------ Hell / Dunkel

    var SCHEMA = {
        dunkel: { hg: '#0E1620', hg2: '#05090D', info: '#FFFFFF', flaeche: '#18232E', form: '#2A3846', balken: '#B5F23D', rund: '#B5F23D', rundKw: '#3DD6C6', warm: '#FF6D3A' },
        hell: { hg: '#F2F5F8', hg2: '#D9E1E8', info: '#0B1117', flaeche: '#FFFFFF', form: '#9AA9B6', balken: '#1F6F43', rund: '#1F8A4C', rundKw: '#0E7C86', warm: '#B3261E' }
    };
    function istForm(t) { return R.FORMEN.indexOf(t) >= 0; }

    /** Hintergrund und Farben auf hell oder dunkel umstellen; Anordnung und Akzente der Instrumente bleiben. */
    function farbschema(design, name) {
        var s = SCHEMA[name] || SCHEMA.dunkel, d = kopie(design);
        d.hintergrund = d.hintergrund || {};
        d.hintergrund.farbe = s.hg;
        d.hintergrund.farbe2 = s.hg2;
        (d.elemente || []).forEach(function (e) {
            if (e.typ === 'flaeche') e.farbe = s.flaeche;
            else if (e.typ === 'verlauf') { e.farbe = s.flaeche; e.farbe2 = s.hg2; }
            else if (istForm(e.typ)) e.farbe = s.form;
            else e.farbe = s.info;
            if (e.typ === 'balken') e.akzent = s.balken;
            if (e.typ === 'flaeche' && e.rand) e.randfarbe = s.form;
            if (e.typ === 'segmente') { e.akzent = s.balken; if (e.akzent2) e.akzent2 = s.warm; }
            if (e.typ === 'leds') { e.akzent = s.balken; e.akzent2 = s.warm; }
            // Zeiger und Bogen: kräftig genug für den neuen Grund (sie tragen keine Zahl, die Prüfung lässt sie frei)
            if (e.typ === 'rund') e.akzent = e.wert === 'leistung' ? s.rundKw : s.rund;
        });
        return d;
    }

    // ------------------------------------------------------------ Beispielfahrt (Graz)

    /**
     * Simulierte Fahrt durch Graz, 96 s im Kreis: Anfahren in der 30er-Zone, Ampel, 50 km/h, kurz auf die
     * Stadtautobahn (100), wieder in die Stadt. Nur Zahlen für die Vorschau; keine echte Position, kein Netz.
     * warn = true zeigt die Warnhervorhebung (Reifen hinten links niedrig, Tempo über Limit), wie die App mit ?warn=1.
     */
    var STRECKE = [
        // [ab Sekunde, km/h am Ende des Abschnitts, Limit]
        [0, 0, 30], [3, 32, 30], [16, 30, 30], [22, 0, 50], [30, 0, 50], [38, 52, 50], [50, 58, 50],
        [56, 50, 50], [62, 98, 100], [74, 102, 100], [80, 60, 50], [88, 34, 50], [94, 0, 50], [96, 0, 30]
    ];
    var DAUER = 96;
    function tempoBei(s) {
        for (var i = 1; i < STRECKE.length; i++) {
            if (s <= STRECKE[i][0]) {
                var a = STRECKE[i - 1], b = STRECKE[i], f = (s - a[0]) / (b[0] - a[0]);
                f = f * f * (3 - 2 * f);   // weich anfahren und bremsen
                return { kmh: a[1] + (b[1] - a[1]) * f, limit: a[2], dv: (b[1] - a[1]) / (b[0] - a[0]) };
            }
        }
        return { kmh: 0, limit: 30, dv: 0 };
    }
    // Abbiegen voraus: [bis Sekunde, Valhalla-Typ, Meter beim Start]
    var MANOEVER = [[22, 10, 260], [56, 15, 520], [80, 26, 1400], [96, 10, 300]];

    function fahrt(sek, warn) {
        var s = ((sek % DAUER) + DAUER) % DAUER;
        var t = tempoBei(s), kmh = Math.max(0, t.kmh);
        // Leistung: Fahrwiderstand + Beschleunigung; beim Bremsen negativ (Rekuperation)
        var kw = 0.0018 * kmh * kmh + 0.12 * kmh + t.dv * kmh * 0.09;
        if (kmh < 1) kw = 0.4;
        var weg = 0;   // grob gefahrene Meter, nur für km-Stand und Navi
        for (var x = 0; x < s; x += 1) weg += tempoBei(x).kmh / 3.6;
        var m = MANOEVER[MANOEVER.length - 1], start = 0;
        for (var i = 0; i < MANOEVER.length; i++) { if (s <= MANOEVER[i][0]) { m = MANOEVER[i]; break; } start = MANOEVER[i][0]; }
        var bisher = 0;
        for (x = start; x < s; x += 1) bisher += tempoBei(x).kmh / 3.6;
        var dist = Math.max(20, Math.round(m[2] - bisher));
        var sk = [], rechts = T.manoeverArt(m[1]).winkel >= 0 ? 1 : -1;
        for (var k = 0; k <= 24; k++) {
            var y = k * Math.max(12, dist / 14), q = y > dist ? Math.pow((y - dist) / 10, 1.5) * rechts : 0;
            sk.push(Math.round(q), Math.round(y));
        }
        var d = {
            kmh: Math.round(kmh), kw: Math.round(kw * 10) / 10, soc: 64 - Math.floor(s / 40), reichweiteKm: 287 - Math.round(weg / 1000),
            gang: kmh < 0.5 && s < 2 ? 'P' : 'D', aussenC: 6, kmStand: 18342 + Math.floor(weg / 1000),
            reifen: warn ? [2.4, 2.4, 1.8, 2.4] : [2.4, 2.4, 2.3, 2.4],
            verbrauch: { fahrt: 14.8 + Math.round(Math.sin(s / 15) * 8) / 10, gleitend: 15.6, auto: 16.1 },
            limit: t.limit,
            akkuTempC: 27 + Math.round(s / 24), fahrmodus: t.limit >= 100 ? 'sport' : 'normal',
            medien: { titel: 'Morgenlicht am Murufer', interpret: 'Die Grazer Band' },
            navi: { typ: m[1], distanzM: dist, restM: Math.max(300, 6400 - Math.round(weg)), restS: Math.max(60, 780 - Math.round(s * 7)),
                richtung: 'NO', kurs: 35, skizze: sk, strasse: 'Annenstraße' },
            // ab 0.1.43.30: Blitzer-Hinweis (im Auto nur während einer echten Warnung) und Wächter-Meldung als Beispiel
            blitzer: { meter: 80 + Math.round((dist * 7) % 400), limit: 50 },
            waechter: { n: 2, abschreckung: 1, stand: 'beispiel', p: true, hinweis: false },
            karteQuelle: 'keine'
        };
        if (warn) {
            var zuSchnell = kmh > t.limit + 5;
            d.warn = { reifen: true, raeder: [false, false, true, false], tempo: zuSchnell, akku: false,
                hinweis: zuSchnell ? 'tempo' : 'reifen' };
        }
        return d;
    }

    // ------------------------------------------------------------ Hintergrundbild

    /** Bilddaten so verkleinern, dass sie die Regel (≤ 480 × 216, ≤ MAX_BILD Zeichen) erfüllen. Nur im Browser. */
    function bildVerkleinern(img, doc) {
        var k = Math.min(1, 480 / img.naturalWidth, 216 / img.naturalHeight);
        var w = Math.max(1, Math.round(img.naturalWidth * k)), h = Math.max(1, Math.round(img.naturalHeight * k));
        var c = doc.createElement('canvas');
        for (var stufe = 0; stufe < 8; stufe++) {
            c.width = w; c.height = h;
            var g = c.getContext('2d');
            g.drawImage(img, 0, 0, w, h);
            for (var q = 0.8; q >= 0.3; q -= 0.1) {
                var s = c.toDataURL('image/jpeg', q);
                if (s.length <= R.MAX_BILD) return s;
            }
            w = Math.max(1, Math.round(w * 0.8)); h = Math.max(1, Math.round(h * 0.8));
        }
        return null;
    }

    /**
     * Fertigen Hintergrund (tacho-hintergruende.js) übernehmen: Bild, Schleier = Hintergrundfarbe (einfarbig, Form bleibt) und
     * nur die Farben, die darauf nicht lesbar wären, auf die vorgeschlagene Ziffernfarbe. Gibt die Zahl geänderter Farben zurück.
     */
    var FARB_FELDER = ['farbe', 'akzent', 'akzent2', 'zonenfarbe', 'randfarbe'];
    function hintergrundAnwenden(d, h, daten) {
        d.bild = daten;
        d.hintergrund.art = 'farbe';
        d.hintergrund.farbe = h.schleier;
        d.hintergrund.vorlage = h.id;
        return lesbarMachen(d, h.ziffern);
    }
    /** Jedes Farbfeld eines Elements, das gegen den Hintergrund (mit Bild: schlechtester Fall) nicht reicht, wird zu `ziel`. */
    function lesbarMachen(d, ziel) {
        var n = 0;
        for (var i = 0; i < d.elemente.length; i++) {
            var e = d.elemente[i], k = T.kontrastElement(d, i);
            if (k === null || k >= R.MIN_KONTRAST) continue;
            for (var f = 0; f < FARB_FELDER.length; f++) {
                var feld = FARB_FELDER[f];
                if (typeof e[feld] !== 'string') continue;
                // Feld allein prüfen: alle anderen Farbfelder auf das Ziel, nur dieses wie es ist
                var probe = {}, x;
                for (x in e) if (e.hasOwnProperty(x)) probe[x] = FARB_FELDER.indexOf(x) >= 0 && x !== feld && typeof e[x] === 'string' ? ziel : e[x];
                var kopie = { hintergrund: d.hintergrund, bild: d.bild, elemente: d.elemente.slice() };
                kopie.elemente[i] = probe;
                var kp = T.kontrastElement(kopie, i);
                if (kp !== null && kp < R.MIN_KONTRAST) { e[feld] = ziel; n++; }
            }
        }
        return n;
    }

    /**
     * Fertig zugeschnittenes Bild (Canvas, beliebige Größe im Seitenverhältnis 1000 × 450) so als JPEG speichern, dass es
     * unter MAX_BILD Zeichen passt: erst die beste Qualität in 480 × 216, sonst kleiner. Ergebnis { daten, zeichen, qualitaet,
     * breite, hoehe } oder null. Nur im Browser; nichts geht ins Netz.
     */
    function bildKomprimieren(quelle, doc) {
        var w = Math.min(480, quelle.width), h = Math.round(w * quelle.height / quelle.width);
        var c = doc.createElement('canvas');
        for (var stufe = 0; stufe < 6; stufe++) {
            c.width = w; c.height = h;
            var g = c.getContext('2d');
            g.imageSmoothingQuality = 'high';
            g.drawImage(quelle, 0, 0, w, h);
            for (var q = 92; q >= 40; q -= 4) {
                var s = c.toDataURL('image/jpeg', q / 100);
                if (s.indexOf('data:image/jpeg;base64,') === 0 && s.length <= R.MAX_BILD) {
                    return { daten: s, zeichen: s.length, qualitaet: q, breite: w, hoehe: h };
                }
            }
            w = Math.max(48, Math.round(w * 0.85)); h = Math.round(w * quelle.height / quelle.width);
        }
        return null;
    }

    // ------------------------------------------------------------ Warnungen in Worten

    var WARN = {
        de: {
            kamera_einmal: 'Nur ein Kamera-Feld ist erlaubt; das zweite fällt weg.',
            kamera_groesse: 'Das Kamera-Feld muss mindestens 240 × 135 groß sein; es wurde vergrößert.',
            kamera_tempo: 'Das Kamera-Feld lag über der Geschwindigkeit und fällt weg.',
            text_zu_viele: 'Mehr als 20 Beschriftungen: der Rest fällt weg.',
            farbe_ungueltig: 'Eine Farbe war ungültig und wurde ersetzt.',
            zu_viele: 'Mehr als 40 Elemente: der Rest fällt weg.',
            tempo_einmal: 'Die Geschwindigkeit darf nur einmal vorkommen; die zweite fällt weg.',
            tempo_pflicht: 'Ohne Geschwindigkeit geht es nicht; sie wurde ergänzt.',
            tempo_groesse: 'Die Geschwindigkeit muss mindestens 150 × 90 groß sein; sie wurde vergrößert.',
            karte_einmal: 'Nur eine Karte ist erlaubt; die zweite fällt weg.',
            karte_groesse: 'Die Karte muss mindestens 200 × 120 groß sein; sie wurde vergrößert.',
            app_einmal: 'Nur ein App-Fenster ist erlaubt; das zweite fällt weg.',
            app_groesse: 'Das App-Fenster muss mindestens 300 × 180 groß sein; es wurde vergrößert.',
            app_tempo: 'Das App-Fenster lag über der Geschwindigkeit und fällt weg.',
            bild_ungueltig: 'Das Hintergrundbild ist ungültig und fällt weg.',
            bild_kontrast: 'Mit dem Hintergrundbild reicht der Kontrast nicht; das Bild fällt weg.',
            kontrast: 'Zu wenig Kontrast: betroffene Werte werden weiß oder schwarz.'
        },
        en: {
            kamera_einmal: 'Only one camera field is allowed; the second one is dropped.',
            kamera_groesse: 'The camera field must be at least 240 × 135; it has been enlarged.',
            kamera_tempo: 'The camera field covered the speed and is dropped.',
            text_zu_viele: 'More than 20 labels: the rest is dropped.',
            farbe_ungueltig: 'A colour was invalid and has been replaced.',
            zu_viele: 'More than 40 elements: the rest is dropped.',
            tempo_einmal: 'Speed may appear only once; the second one is dropped.',
            tempo_pflicht: 'Speed is required; it has been added.',
            tempo_groesse: 'Speed must be at least 150 × 90; it has been enlarged.',
            karte_einmal: 'Only one map is allowed; the second one is dropped.',
            karte_groesse: 'The map must be at least 200 × 120; it has been enlarged.',
            app_einmal: 'Only one app window is allowed; the second one is dropped.',
            app_groesse: 'The app window must be at least 300 × 180; it has been enlarged.',
            app_tempo: 'The app window covered the speed and is dropped.',
            bild_ungueltig: 'The background image is invalid and is dropped.',
            bild_kontrast: 'With the background image the contrast is too low; the image is dropped.',
            kontrast: 'Too little contrast: affected values become white or black.'
        }
    };
    function warnText(codes, lang) {
        var t = WARN[lang] || WARN.de, o = [];
        (codes || []).forEach(function (c) { if (o.indexOf(t[c] || c) < 0) o.push(t[c] || c); });
        return o;
    }

    return {
        DATEINAME: DATEINAME,
        REGELN: R,
        ARTEN: ARTEN,
        V3_ARTEN: V3_ARTEN,
        BAUSTEINE: BAUSTEIN_NAMEN,
        baustein: baustein,
        DAUER: DAUER,
        kopie: kopie,
        dateiPruefen: dateiPruefen,
        exportieren: exportieren,
        leer: leer,
        neuesElement: neuesElement,
        hat: hat,
        farbschema: farbschema,
        fahrt: fahrt,
        bildVerkleinern: bildVerkleinern,
        bildKomprimieren: bildKomprimieren,
        hintergrundAnwenden: hintergrundAnwenden,
        lesbarMachen: lesbarMachen,
        vorlagenSetzen: vorlagenSetzen,
        vorlageGueltig: vorlageGueltig,
        vorlageImText: vorlageImText,
        warnText: warnText
    };
});
