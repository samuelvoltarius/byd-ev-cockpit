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

module.exports = { lade, DESIGNER };
