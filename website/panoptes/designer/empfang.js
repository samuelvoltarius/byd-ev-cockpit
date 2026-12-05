/**
 * Panoptes Tacho-Designer-Kit — Empfangsseite für Links „…/panoptes/designer/empfang/#pt1.<Code>“.
 * Liest das Design nur aus dem Anker (geht nie an einen Server), prüft es wie Panoptes (pruefeGeteilt, dann wie der
 * Datei-Import) und zeigt es mit der Beispielfahrt. Übernehmen geschieht in Panoptes selbst.
 */
(function () {
    'use strict';
    var T = window.PanoptesTacho, K = window.PanoptesDesigner, TEILEN = window.PanoptesTachoTeilen, R = T && T.REGELN;
    var wurzel = document.getElementById('empfang');
    if (!T || !K || !TEILEN || !wurzel) return;
    var LANG = (document.documentElement.lang || 'de').slice(0, 2) === 'en' ? 'en' : 'de';
    // Seit Panoptes 0.1.43.30 hat der Renderer keine festen Texte: Wörter der Seitensprache übergeben (tacho-worte.js)
    if (T.sprache && window.PanoptesTachoWorte) T.sprache(LANG, window.PanoptesTachoWorte[LANG]);
    var TX = {
        de: { leer: 'In diesem Link steckt kein Tacho-Design. Öffne den Link so, wie ihn der Designer oder Panoptes erzeugt hat.',
            kaputt: 'Dieser Link enthält kein gültiges Panoptes-Tacho-Design.', ok: 'Design geprüft: Panoptes übernimmt es so, wie du es hier siehst.',
            aendert: 'Panoptes ändert beim Laden:', kopieren: 'Link kopieren', kopiert: 'Kopiert.', bearbeiten: 'Im Designer weiterbearbeiten',
            datei: 'Als Datei sichern', v3: 'Dieses Design nutzt neue Elemente (Format 3). Es braucht eine Panoptes-Version, die Format 3 kann.' },
        en: { leer: 'This link does not contain a cluster design. Open the link exactly as the designer or Panoptes created it.',
            kaputt: 'This link does not contain a valid Panoptes cluster design.', ok: 'Design checked: Panoptes takes it exactly as you see it here.',
            aendert: 'When loading, Panoptes changes:', kopieren: 'Copy link', kopiert: 'Copied.', bearbeiten: 'Keep editing in the designer',
            datei: 'Save as file', v3: 'This design uses new elements (format 3). It needs a Panoptes version that supports format 3.' }
    }, tx = TX[LANG];

    function el(tag, attr, kinder) {
        var e = document.createElement(tag), k;
        for (k in attr || {}) if (attr.hasOwnProperty(k)) {
            if (k === 'text') e.textContent = attr[k]; else if (k === 'klasse') e.className = attr[k];
            else if (k.indexOf('on') === 0) e.addEventListener(k.slice(2), attr[k]); else e.setAttribute(k, attr[k]);
        }
        (kinder || []).forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
        return e;
    }
    function meldung(text, schlecht) { wurzel.innerHTML = ''; wurzel.appendChild(el('p', { klasse: 'bd-hinweis', text: text })); if (schlecht) wurzel.className = 'dz schlecht'; }

    function pt1Text(code) {
        if (!/^[A-Za-z0-9_-]{1,3000}$/.test(code)) return Promise.resolve(null);
        var t = TEILEN.ausPt1(code);
        if (t) return Promise.resolve(t);
        if (typeof DecompressionStream !== 'function') return Promise.resolve(null);
        try {
            var b = atob(code.replace(/-/g, '+').replace(/_/g, '/')), u = new Uint8Array(b.length);
            for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
            return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text()
                .then(function (s) { return s.length <= R.MAX_ZEICHEN ? s : null; }, function () { return null; });
        } catch (x) { return Promise.resolve(null); }
    }

    // Sprachwechsel behält das Design im Anker
    Array.prototype.forEach.call(document.querySelectorAll('a[data-sprache]'), function (a) {
        if (location.hash) a.setAttribute('href', a.getAttribute('href').split('#')[0] + location.hash);
    });

    var h = String(location.hash || '');
    if (h.indexOf('#pt1.') !== 0) { meldung(tx.leer); return; }
    var code = h.slice(5);
    // Fertiger Hintergrund nur als Name im Link: Bild aus der Sammlung neben dieser Seite holen (gleicher Server, kein Dritter)
    var HG = window.PanoptesTachoHintergruende;
    var hgBasis = (function () {
        var s = document.querySelector('script[src*="tacho-hintergruende.js"]');
        return s ? s.getAttribute('src').replace(/tacho-hintergruende\.js.*$/, '') : '';
    })();
    function mitVorlage(text) {
        var v = text ? K.vorlageImText(text) : '';
        if (!v || !HG) return Promise.resolve(undefined);
        return new Promise(function (ok) { HG.laden(v, hgBasis, function (d) { ok(d || undefined); }); });
    }
    pt1Text(code).then(function (text) {
        return mitVorlage(text).then(function (bild) { return { text: text, bild: bild }; });
    }).then(function (x) {
        var text = x.text;
        var streng = text ? TEILEN.pruefeGeteilt(text) : null;
        var g = streng && streng.ok ? K.dateiPruefen(text, x.bild) : null;
        if (!g) { meldung(tx.kaputt, true); return; }
        wurzel.innerHTML = '';
        var buehne = el('div', { klasse: 'dz-buehne' }), c = el('canvas', { klasse: 'dz-canvas', role: 'img', 'aria-label': 'Tacho' });
        buehne.appendChild(c);
        wurzel.appendChild(el('figure', { klasse: 'dz-vorschau' }, [buehne]));
        var w = K.warnText(g.warnungen, LANG);
        if (w.length) {
            var ul = el('ul');
            w.forEach(function (s) { ul.appendChild(el('li', { text: s })); });
            wurzel.appendChild(el('div', { klasse: 'dz-pruefung schlecht' }, [el('p', { text: '⚠ ' + tx.aendert }), ul]));
        } else wurzel.appendChild(el('div', { klasse: 'dz-pruefung gut' }, [el('p', { text: '✓ ' + tx.ok })]));
        if (T.istV3 && T.istV3(g.eigen)) wurzel.appendChild(el('p', { klasse: 'dz-klein', text: 'ℹ ' + tx.v3 }));
        var link = 'https://byd.serveone.at/panoptes/designer/empfang/#pt1.' + code;
        var meld = el('span', { klasse: 'dz-klein', 'aria-live': 'polite' });
        var feldLink = el('input', { type: 'text', readonly: '', value: link, klasse: 'dz-link', 'aria-label': 'Link' });
        wurzel.appendChild(el('div', { klasse: 'dz-reihe' }, [feldLink,
            el('button', { type: 'button', klasse: 'dz-k haupt', text: '⧉ ' + tx.kopieren, onclick: function () {
                feldLink.select();
                var ok = function () { meld.textContent = tx.kopiert; };
                if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(link).then(ok, function () { document.execCommand('copy'); ok(); });
                else { document.execCommand('copy'); ok(); }
            } }), meld]));
        wurzel.appendChild(el('div', { klasse: 'dz-reihe' }, [
            el('a', { klasse: 'dz-k', href: '../#pt1.' + code, text: '✎ ' + tx.bearbeiten }),
            el('button', { type: 'button', klasse: 'dz-k', text: '⤓ ' + tx.datei, onclick: function () {
                var ex = K.exportieren(g.eigen), a = document.createElement('a');
                a.href = URL.createObjectURL(new Blob([ex.text], { type: 'application/json' }));
                a.download = K.DATEINAME; document.body.appendChild(a); a.click();
                setTimeout(function () { URL.revokeObjectURL(a.href); a.parentNode.removeChild(a); }, 1000);
            } })]));
        var tacho = T.create(c, { design: T.EIGEN });
        tacho.eigen(g.eigen);
        var sek = 0;
        tacho.setze(K.fahrt(0, false));
        setInterval(function () { sek += 0.25; tacho.setze(K.fahrt(sek, false)); }, 250);
    });
})();
