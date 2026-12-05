/* Panoptes Tacho-Designer: Hintergrund-Sammlung. Alle Bilder selbst mit Code gezeichnet (designer_test/hintergruende_bauen.py),
   keine Fotos, keine KI-Bilder, keine Logos. Je Bild ein Vorschlag fuer Schleier- (= Hintergrund-) und Ziffernfarbe.
   Erzeugt, nicht von Hand aendern. Laeuft im Browser (window.PanoptesTachoHintergruende) und in Node (module.exports). */
(function (wurzel) {
    'use strict';
    var LISTE = [
 {
  "id": "carbon",
  "de": "Carbon",
  "en": "Carbon",
  "datei": "hintergruende/carbon.jpg",
  "schleier": "#07090C",
  "ziffern": "#FFFFFF",
  "zeichen": 22915
 },
 {
  "id": "metall",
  "de": "Gebürstetes Metall",
  "en": "Brushed metal",
  "datei": "hintergruende/metall.jpg",
  "schleier": "#11151A",
  "ziffern": "#FFFFFF",
  "zeichen": 20267
 },
 {
  "id": "leder",
  "de": "Leder",
  "en": "Leather",
  "datei": "hintergruende/leder.jpg",
  "schleier": "#140B06",
  "ziffern": "#FFF4E8",
  "zeichen": 22579
 },
 {
  "id": "riffelblech",
  "de": "Riffelblech",
  "en": "Tread plate",
  "datei": "hintergruende/riffelblech.jpg",
  "schleier": "#0E1115",
  "ziffern": "#FFFFFF",
  "zeichen": 22523
 },
 {
  "id": "granit",
  "de": "Granit",
  "en": "Granite",
  "datei": "hintergruende/granit.jpg",
  "schleier": "#0C0D0F",
  "ziffern": "#FFFFFF",
  "zeichen": 21487
 },
 {
  "id": "holz",
  "de": "Holz",
  "en": "Wood",
  "datei": "hintergruende/holz.jpg",
  "schleier": "#160B04",
  "ziffern": "#FFF1E0",
  "zeichen": 22883
 },
 {
  "id": "hoehenlinien",
  "de": "Höhenlinien",
  "en": "Contour lines",
  "datei": "hintergruende/hoehenlinien.jpg",
  "schleier": "#03140F",
  "ziffern": "#EFFFF8",
  "zeichen": 21827
 },
 {
  "id": "berge",
  "de": "Bergsilhouette",
  "en": "Mountain silhouette",
  "datei": "hintergruende/berge.jpg",
  "schleier": "#0F0A18",
  "ziffern": "#FFFFFF",
  "zeichen": 10079
 },
 {
  "id": "sterne",
  "de": "Sternenhimmel",
  "en": "Starry sky",
  "datei": "hintergruende/sterne.jpg",
  "schleier": "#02040C",
  "ziffern": "#FFFFFF",
  "zeichen": 23375
 },
 {
  "id": "nachtstrasse",
  "de": "Nachtstraße",
  "en": "Night road",
  "datei": "hintergruende/nachtstrasse.jpg",
  "schleier": "#05050A",
  "ziffern": "#FFFFFF",
  "zeichen": 10255
 },
 {
  "id": "aurora",
  "de": "Polarlicht",
  "en": "Aurora",
  "datei": "hintergruende/aurora.jpg",
  "schleier": "#010A10",
  "ziffern": "#F0FFF8",
  "zeichen": 16631
 },
 {
  "id": "nebel",
  "de": "Nebel",
  "en": "Nebula",
  "datei": "hintergruende/nebel.jpg",
  "schleier": "#05061A",
  "ziffern": "#FFFFFF",
  "zeichen": 6451
 },
 {
  "id": "hexagon",
  "de": "Hexagon",
  "en": "Hexagon",
  "datei": "hintergruende/hexagon.jpg",
  "schleier": "#060B12",
  "ziffern": "#FFFFFF",
  "zeichen": 23195
 },
 {
  "id": "rennstreifen",
  "de": "Rennstreifen",
  "en": "Racing stripes",
  "datei": "hintergruende/rennstreifen.jpg",
  "schleier": "#0B0C0E",
  "ziffern": "#FFFFFF",
  "zeichen": 12675
 },
 {
  "id": "retro",
  "de": "Retro-Raster",
  "en": "Retro grid",
  "datei": "hintergruende/retro.jpg",
  "schleier": "#0C0016",
  "ziffern": "#FFFFFF",
  "zeichen": 22503
 },
 {
  "id": "punktraster",
  "de": "Punktraster",
  "en": "Dot matrix",
  "datei": "hintergruende/punktraster.jpg",
  "schleier": "#06080D",
  "ziffern": "#FFFFFF",
  "zeichen": 22487
 },
 {
  "id": "wellen",
  "de": "Wellenlinien",
  "en": "Wave lines",
  "datei": "hintergruende/wellen.jpg",
  "schleier": "#050812",
  "ziffern": "#FFFFFF",
  "zeichen": 23443
 },
 {
  "id": "platine",
  "de": "Platine",
  "en": "Circuit board",
  "datei": "hintergruende/platine.jpg",
  "schleier": "#020D07",
  "ziffern": "#F0FFF4",
  "zeichen": 23199
 },
 {
  "id": "facetten",
  "de": "Facetten",
  "en": "Facets",
  "datei": "hintergruende/facetten.jpg",
  "schleier": "#06101F",
  "ziffern": "#FFFFFF",
  "zeichen": 14071
 },
 {
  "id": "dunkelblau",
  "de": "Ruhiges Dunkelblau",
  "en": "Calm dark blue",
  "datei": "hintergruende/dunkelblau.jpg",
  "schleier": "#040A18",
  "ziffern": "#FFFFFF",
  "zeichen": 4983
 }
];
    /** Bild als data-URL holen (bleibt im Browser; die Datei liegt neben dieser Seite). basis = Ordner von tacho-hintergruende.js. */
    function laden(id, basis, fertig) {
        var h = null;
        for (var i = 0; i < LISTE.length; i++) if (LISTE[i].id === id) h = LISTE[i];
        if (!h) { fertig(null); return; }
        var x = new XMLHttpRequest();
        x.open('GET', (basis || '') + h.datei);
        x.responseType = 'blob';
        x.onload = function () {
            if (x.status && x.status !== 200 || !x.response) { fertig(null); return; }
            var r = new FileReader();
            r.onload = function () { fertig(String(r.result).replace(/^data:[^;]*;/, 'data:image/jpeg;'), h); };
            r.onerror = function () { fertig(null); };
            r.readAsDataURL(x.response);
        };
        x.onerror = function () { fertig(null); };
        x.send();
    }
    var M = { LISTE: LISTE, laden: laden };
    if (typeof module === 'object' && module.exports) module.exports = M;
    else wurzel.PanoptesTachoHintergruende = M;
})(this);
