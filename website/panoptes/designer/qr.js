/**
 * Panoptes Tacho-Designer-Kit — QR-Code-Erzeuger (eigener Code nach der QR-Norm, ohne Fremdbibliothek).
 * Nur Byte-Modus, Fehlerkorrektur M, Version 1–40 automatisch, Maske nach Strafpunkten.
 *   PanoptesQr.matrix(text) → { groesse, punkt(x, y) → true/false } | null (zu lang)
 *   PanoptesQr.svg(text, rand) → SVG-Text | null
 * Läuft im Browser (window.PanoptesQr) und in Node (module.exports).
 */
(function (wurzel) {
    'use strict';
    // Fehlerkorrektur M: Prüf-Codewörter je Block und Anzahl Blöcke je Version (Index = Version)
    var ECC_M = [0, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28,
        28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28];
    var BLOECKE_M = [0, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10, 10, 11, 13, 14, 16, 17, 17, 18, 20, 21, 23, 25, 26, 28,
        29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49];
    var STUFE_M = 0;   // Format-Bits der Stufe M

    function utf8(s) {
        var b = [];
        for (var i = 0; i < s.length; i++) {
            var c = s.charCodeAt(i);
            if (c >= 0xd800 && c < 0xdc00 && i + 1 < s.length) { c = 0x10000 + ((c - 0xd800) << 10) + (s.charCodeAt(++i) - 0xdc00); }
            if (c < 0x80) b.push(c);
            else if (c < 0x800) b.push(0xc0 | (c >> 6), 0x80 | (c & 63));
            else if (c < 0x10000) b.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 63), 0x80 | (c & 63));
            else b.push(0xf0 | (c >> 18), 0x80 | ((c >> 12) & 63), 0x80 | ((c >> 6) & 63), 0x80 | (c & 63));
        }
        return b;
    }

    /** Anzahl Datenmodule (ohne Funktionsmuster) einer Version. */
    function rohModule(v) {
        var r = (16 * v + 128) * v + 64;
        if (v >= 2) {
            var n = Math.floor(v / 7) + 2;
            r -= (25 * n - 10) * n - 55;
            if (v >= 7) r -= 36;
        }
        return r;
    }
    function datenCodewoerter(v) { return Math.floor(rohModule(v) / 8) - ECC_M[v] * BLOECKE_M[v]; }

    // Rechnen im Körper GF(256) mit dem Polynom 0x11D
    function mal(x, y) {
        var z = 0;
        for (var i = 7; i >= 0; i--) {
            z = (z << 1) ^ ((z >>> 7) * 0x11d);
            z ^= ((y >>> i) & 1) * x;
        }
        return z & 255;
    }
    function teiler(grad) {
        var r = [], i, j, wurzelWert = 1;
        for (i = 0; i < grad; i++) r.push(0);
        r[grad - 1] = 1;
        for (i = 0; i < grad; i++) {
            for (j = 0; j < grad; j++) {
                r[j] = mal(r[j], wurzelWert);
                if (j + 1 < grad) r[j] ^= r[j + 1];
            }
            wurzelWert = mal(wurzelWert, 2);
        }
        return r;
    }
    function rest(daten, t) {
        var r = t.map(function () { return 0; });
        for (var i = 0; i < daten.length; i++) {
            var f = daten[i] ^ r.shift();
            r.push(0);
            for (var j = 0; j < t.length; j++) r[j] ^= mal(t[j], f);
        }
        return r;
    }

    function ausrichtung(v, groesse) {
        if (v === 1) return [];
        var n = Math.floor(v / 7) + 2, schritt = v === 32 ? 26 : Math.ceil((v * 4 + 4) / (n * 2 - 2)) * 2, r = [6];
        for (var pos = groesse - 7; r.length < n; pos -= schritt) r.splice(1, 0, pos);
        return r;
    }

    function matrix(text) {
        var daten = utf8(String(text)), v;
        for (v = 1; v <= 40; v++) {
            var bedarf = 4 + (v < 10 ? 8 : 16) + daten.length * 8;
            if (bedarf <= datenCodewoerter(v) * 8) break;
        }
        if (v > 40) return null;
        var groesse = v * 4 + 17, i, j, x, y;
        var feld = [], fest = [];
        for (y = 0; y < groesse; y++) { feld.push([]); fest.push([]); for (x = 0; x < groesse; x++) { feld[y].push(false); fest[y].push(false); } }
        function setze(px, py, dunkel) { feld[py][px] = dunkel; fest[py][px] = true; }

        // Funktionsmuster
        for (i = 0; i < groesse; i++) { setze(6, i, i % 2 === 0); setze(i, 6, i % 2 === 0); }
        [[3, 3], [groesse - 4, 3], [3, groesse - 4]].forEach(function (p) {
            for (var dy = -4; dy <= 4; dy++) for (var dx = -4; dx <= 4; dx++) {
                var d = Math.max(Math.abs(dx), Math.abs(dy)), xx = p[0] + dx, yy = p[1] + dy;
                if (xx >= 0 && xx < groesse && yy >= 0 && yy < groesse) setze(xx, yy, d !== 2 && d !== 4);
            }
        });
        var al = ausrichtung(v, groesse);
        for (i = 0; i < al.length; i++) for (j = 0; j < al.length; j++) {
            if ((i === 0 && j === 0) || (i === 0 && j === al.length - 1) || (i === al.length - 1 && j === 0)) continue;
            for (var ay = -2; ay <= 2; ay++) for (var ax = -2; ax <= 2; ax++) setze(al[i] + ax, al[j] + ay, Math.max(Math.abs(ax), Math.abs(ay)) !== 1);
        }
        function format(maske) {
            var d = (STUFE_M << 3) | maske, r = d;
            for (var k = 0; k < 10; k++) r = (r << 1) ^ ((r >>> 9) * 0x537);
            var b = ((d << 10) | r) ^ 0x5412, bit = function (n) { return ((b >>> n) & 1) !== 0; };
            for (k = 0; k <= 5; k++) setze(8, k, bit(k));
            setze(8, 7, bit(6)); setze(8, 8, bit(7)); setze(7, 8, bit(8));
            for (k = 9; k < 15; k++) setze(14 - k, 8, bit(k));
            for (k = 0; k < 8; k++) setze(groesse - 1 - k, 8, bit(k));
            for (k = 8; k < 15; k++) setze(8, groesse - 15 + k, bit(k));
            setze(8, groesse - 8, true);
        }
        format(0);   // Plätze reservieren
        if (v >= 7) {
            var rv = v;
            for (i = 0; i < 12; i++) rv = (rv << 1) ^ ((rv >>> 11) * 0x1f25);
            var vb = (v << 12) | rv;
            for (i = 0; i < 18; i++) {
                var vbit = ((vb >>> i) & 1) !== 0, a = groesse - 11 + i % 3, bb = Math.floor(i / 3);
                setze(a, bb, vbit); setze(bb, a, vbit);
            }
        }

        // Datenbits: Modus Byte, Länge, Daten, Abschluss, Füllbytes
        var strom = [];
        function bits(wert, n) { for (var k = n - 1; k >= 0; k--) strom.push((wert >>> k) & 1); }
        bits(4, 4); bits(daten.length, v < 10 ? 8 : 16);
        for (i = 0; i < daten.length; i++) bits(daten[i], 8);
        var kap = datenCodewoerter(v) * 8;
        bits(0, Math.min(4, kap - strom.length));
        bits(0, (8 - strom.length % 8) % 8);
        for (var fuell = 0xec; strom.length < kap; fuell ^= 0xec ^ 0x11) bits(fuell, 8);
        var cw = [];
        for (i = 0; i < strom.length; i += 8) { var w = 0; for (j = 0; j < 8; j++) w = (w << 1) | strom[i + j]; cw.push(w); }

        // Blöcke mit Fehlerkorrektur, verschränkt
        var nb = BLOECKE_M[v], ecc = ECC_M[v], roh = Math.floor(rohModule(v) / 8);
        var kurz = nb - roh % nb, kurzLaenge = Math.floor(roh / nb), t = teiler(ecc), bloecke = [], pos = 0;
        for (i = 0; i < nb; i++) {
            var dat = cw.slice(pos, pos + kurzLaenge - ecc + (i < kurz ? 0 : 1));
            pos += dat.length;
            var e = rest(dat, t);
            if (i < kurz) dat.push(0);
            bloecke.push(dat.concat(e));
        }
        var alle = [];
        for (i = 0; i < bloecke[0].length; i++) for (j = 0; j < bloecke.length; j++) {
            if (i !== kurzLaenge - ecc || j >= kurz) alle.push(bloecke[j][i]);
        }

        // Im Zickzack einsetzen
        var n = 0;
        for (var rechts = groesse - 1; rechts >= 1; rechts -= 2) {
            if (rechts === 6) rechts = 5;
            for (var senk = 0; senk < groesse; senk++) for (j = 0; j < 2; j++) {
                x = rechts - j;
                var hoch = ((rechts + 1) & 2) === 0;
                y = hoch ? groesse - 1 - senk : senk;
                if (!fest[y][x] && n < alle.length * 8) { feld[y][x] = ((alle[n >>> 3] >>> (7 - (n & 7))) & 1) !== 0; n++; }
            }
        }

        // Maske wählen (Strafpunkte: Reihen, 2×2-Blöcke, Hell/Dunkel-Gleichgewicht)
        function maskeAn(m, px, py) {
            switch (m) {
                case 0: return (px + py) % 2 === 0;
                case 1: return py % 2 === 0;
                case 2: return px % 3 === 0;
                case 3: return (px + py) % 3 === 0;
                case 4: return (Math.floor(px / 3) + Math.floor(py / 2)) % 2 === 0;
                case 5: return px * py % 2 + px * py % 3 === 0;
                case 6: return (px * py % 2 + px * py % 3) % 2 === 0;
                default: return ((px + py) % 2 + px * py % 3) % 2 === 0;
            }
        }
        function anwenden(m) {
            for (var yy = 0; yy < groesse; yy++) for (var xx = 0; xx < groesse; xx++) if (!fest[yy][xx] && maskeAn(m, xx, yy)) feld[yy][xx] = !feld[yy][xx];
        }
        function strafe() {
            var s = 0, dunkel = 0, xx, yy, lauf;
            for (yy = 0; yy < groesse; yy++) {
                lauf = 1;
                for (xx = 1; xx <= groesse; xx++) {
                    if (xx < groesse && feld[yy][xx] === feld[yy][xx - 1]) lauf++;
                    else { if (lauf >= 5) s += lauf - 2; lauf = 1; }
                }
            }
            for (xx = 0; xx < groesse; xx++) {
                lauf = 1;
                for (yy = 1; yy <= groesse; yy++) {
                    if (yy < groesse && feld[yy][xx] === feld[yy - 1][xx]) lauf++;
                    else { if (lauf >= 5) s += lauf - 2; lauf = 1; }
                }
            }
            for (yy = 0; yy < groesse - 1; yy++) for (xx = 0; xx < groesse - 1; xx++) {
                var c = feld[yy][xx];
                if (c === feld[yy][xx + 1] && c === feld[yy + 1][xx] && c === feld[yy + 1][xx + 1]) s += 3;
            }
            for (yy = 0; yy < groesse; yy++) for (xx = 0; xx < groesse; xx++) if (feld[yy][xx]) dunkel++;
            var k = Math.ceil(Math.abs(dunkel * 20 - groesse * groesse * 10) / (groesse * groesse)) - 1;
            return s + Math.max(0, k) * 10;
        }
        var beste = 0, besteStrafe = Infinity;
        for (var m = 0; m < 8; m++) {
            anwenden(m); format(m);
            var st = strafe();
            if (st < besteStrafe) { besteStrafe = st; beste = m; }
            anwenden(m);   // zurück (XOR)
        }
        anwenden(beste); format(beste);
        return { groesse: groesse, version: v, maske: beste, punkt: function (px, py) { return feld[py][px]; } };
    }

    /** SVG mit weißem Rand (Ruhezone, Standard 4 Module). */
    function svg(text, randModule) {
        var q = matrix(text);
        if (!q) return null;
        var r = randModule === undefined ? 4 : randModule, g = q.groesse + 2 * r, pfad = '';
        for (var y = 0; y < q.groesse; y++) for (var x = 0; x < q.groesse; x++) if (q.punkt(x, y)) pfad += 'M' + (x + r) + ' ' + (y + r) + 'h1v1h-1z';
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + g + ' ' + g + '" shape-rendering="crispEdges">' +
            '<rect width="' + g + '" height="' + g + '" fill="#fff"/><path fill="#000" d="' + pfad + '"/></svg>';
    }

    var api = { matrix: matrix, svg: svg };
    if (typeof module === 'object' && module.exports) module.exports = api;
    else wurzel.PanoptesQr = api;
})(typeof window !== 'undefined' ? window : this);
