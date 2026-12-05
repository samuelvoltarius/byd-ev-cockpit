/**
 * Lädt tacho-designs.js (unverändert aus Panoptes) und designer-kern.js in Node, ohne Browser.
 * Der Renderer braucht beim Laden nur `window`; atob für die Bildprüfung kommt aus Node.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const DESIGNER = path.join(__dirname, '..', 'panoptes', 'designer');

function lade() {
    const fenster = {
        atob: (s) => Buffer.from(s, 'base64').toString('binary'),
        navigator: { language: 'de' },
        document: { documentElement: { lang: 'de' } },
        addEventListener() {},
        requestAnimationFrame() {}
    };
    fenster.window = fenster;
    const ctx = vm.createContext(fenster);
    vm.runInContext(fs.readFileSync(path.join(DESIGNER, 'tacho-designs.js'), 'utf8'), ctx, { filename: 'tacho-designs.js' });
    const T = fenster.PanoptesTacho;
    if (!T || typeof T.pruefeFrei !== 'function') throw new Error('PanoptesTacho nicht geladen');
    const bau = require(path.join(DESIGNER, 'designer-kern.js'));
    const K = bau(T);
    const hg = path.join(DESIGNER, 'tacho-hintergruende.js');
    if (fs.existsSync(hg)) K.vorlagenSetzen(require(hg).LISTE.map((h) => h.id));
    return { T, K };
}

/** Renderer von Panoptes 0.1.43.30 (eingefroren, designer_test/tacho-designs-0.1.43.30.js): für die Rückfall-Tests
 *  „so lädt es ein Auto mit 0.1.43.30“, seit der Designer den neueren Renderer mitbringt. */
function ladeAlt030() {
    const fenster = { atob: (s) => Buffer.from(s, 'base64').toString('binary'), navigator: { language: 'de' },
        document: { documentElement: { lang: 'de' } }, addEventListener() {}, requestAnimationFrame() {} };
    fenster.window = fenster;
    vm.runInContext(fs.readFileSync(path.join(__dirname, 'tacho-designs-0.1.43.30.js'), 'utf8'), vm.createContext(fenster),
        { filename: 'tacho-designs-0.1.43.30.js' });
    if (!fenster.PanoptesTacho || typeof fenster.PanoptesTacho.pruefeFrei !== 'function') throw new Error('Renderer 0.1.43.30 nicht geladen');
    return fenster.PanoptesTacho;
}

module.exports = { lade, ladeAlt030, DESIGNER };
