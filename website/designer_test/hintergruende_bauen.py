"""Zeichnet die Hintergrund-Sammlung des Tacho-Designers (nur Code, keine Fotos, keine KI, keine Logos).

Aufruf: python website/designer_test/hintergruende_bauen.py
Ergebnis: panoptes/designer/hintergruende/<id>.jpg (480 x 216, Baseline-JPEG, als data-URL <= GRENZE Zeichen)
          und panoptes/designer/tacho-hintergruende.js (Liste mit Namen DE/EN, Schleier- und Ziffernfarbe, Groesse).
Jedes Bild liegt in Panoptes unter einem Schleier der Hintergrundfarbe (70 %); darum sind die Bilder kraeftig gezeichnet.
Feste Zufallszahlen: gleiche Eingabe, gleiche Bilder.
"""
import base64
import hashlib
import io
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, "..", "panoptes", "designer")
W, H = 960, 432            # gezeichnet in doppelter Groesse, dann verkleinert (glatte Kanten)
AUS = (480, 216)           # Formatgrenze der App
GRENZE = 23500             # Zeichen der data-URL (App: MAX_BILD 24000), etwas Luft

Y, X = np.mgrid[0:H, 0:W].astype(np.float32)


def rauschen(n, seed, glatt=Image.BICUBIC):
    """Glattes Wertrauschen 0..1 in Groesse W x H aus einem Raster mit n Zellen in der Breite."""
    r = np.random.default_rng(seed)
    g = r.random((max(2, int(n * H / W)) + 1, n + 1)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), glatt)
    return np.asarray(im, dtype=np.float32) / 255.0


def fbm(seed, start=4, stufen=5):
    s, a, t = np.zeros((H, W), np.float32), 1.0, 0.0
    for i in range(stufen):
        s += a * rauschen(start * 2 ** i, seed + i)
        t += a
        a *= 0.5
    return s / t


def farbe(hexf):
    hexf = hexf.lstrip("#")
    return np.array([int(hexf[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def mische(a, b, t):
    """a, b Farben (hex oder Feld HxWx3), t Feld HxW 0..1."""
    a = farbe(a) if isinstance(a, str) else a
    b = farbe(b) if isinstance(b, str) else b
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t


def bild(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


# ------------------------------------------------------------------ die Hintergründe

def carbon():
    z = 22
    i, j = (X // z).astype(int), (Y // z).astype(int)
    u, v = (X % z) / z, (Y % z) / z
    quer = ((i + (j // 1)) // 2 + j) % 2 == 0            # Koeper: versetzte Richtung
    t = np.where(quer, np.sin(np.pi * v), np.sin(np.pi * u))
    glanz = 0.55 + 0.45 * np.where(quer, u, v)
    w = 0.15 + 0.85 * t * glanz
    w *= 0.75 + 0.35 * np.exp(-((X - W * 0.3) ** 2 + (Y - H * 0.2) ** 2) / (2 * (W * 0.35) ** 2))
    return bild(mische("#05070A", "#9AA4B0", w))


def metall():
    r = np.random.default_rng(2)
    n = r.random((H, W)).astype(np.float32)
    k = 90
    c = np.cumsum(np.pad(n, ((0, 0), (k, 0)), mode="wrap"), axis=1)
    n = (c[:, k:] - c[:, :-k]) / k
    n = (n - n.min()) / (n.max() - n.min())
    licht = np.exp(-((X - W * 0.62) ** 2) / (2 * (W * 0.22) ** 2)) * 0.6 + 0.3
    w = np.clip(0.25 + 0.5 * n * 0.9 + licht * 0.5 - 0.2, 0, 1)
    return bild(mische("#2A2F36", "#E6EAEE", w))


def leder():
    r = np.random.default_rng(3)
    w2, h2 = W // 2, H // 2
    pk = r.random((900, 2)) * [w2, h2]
    yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32)
    d1 = np.full((h2, w2), 1e9, np.float32)
    d2 = np.full((h2, w2), 1e9, np.float32)
    for px, py in pk:
        d = (xx - px) ** 2 + (yy - py) ** 2
        d2 = np.minimum(d2, np.maximum(d1, d))
        d1 = np.minimum(d1, d)
    rand = np.clip((np.sqrt(d2) - np.sqrt(d1)) / 3.5, 0, 1)
    rand = np.asarray(Image.fromarray((rand * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    korn = rauschen(240, 31) * 0.25
    w = 0.25 + 0.6 * rand + korn - 0.12 + 0.25 * fbm(32, 3, 3)
    return bild(mische("#1E0F07", "#B27443", w))


def hoehenlinien():
    n = fbm(4, 3, 4)
    f = (n * 16) % 1.0
    linie = np.exp(-((np.minimum(f, 1 - f)) ** 2) / (2 * 0.035 ** 2))
    dick = ((n * 16).astype(int) % 5 == 0)
    w = linie * np.where(dick, 1.0, 0.6)
    grund = mische("#062019", "#0F4A3B", n)
    return bild(grund * (1 - w[..., None]) + farbe("#7CF2C8") * w[..., None])


def berge():
    himmel = mische("#2B1B4A", "#F29A5C", (Y / H) ** 1.4)
    arr = himmel.copy()
    r = np.random.default_rng(5)
    for k, (hoehe, ton) in enumerate([(0.45, "#6B4A7A"), (0.58, "#4A3360"), (0.70, "#2C1F3F"), (0.82, "#150F22")]):
        p = r.random(6) * 6.28
        x = np.arange(W) / W
        y = sum(math.pow(0.55, o) * np.sin(x * (3 + o * 4.1) * 6.28 * (0.6 + 0.2 * k) + p[o]) for o in range(6))
        y = H * hoehe - y * H * (0.09 - 0.012 * k) - np.abs(np.sin(x * 9.4 + p[0])) * H * 0.04
        maske = Y >= y[None, :]
        arr[maske] = farbe(ton)
    sonne = np.exp(-((X - W * 0.68) ** 2 + (Y - H * 0.42) ** 2) / (2 * 40.0 ** 2))
    arr = arr + sonne[..., None] * farbe("#FFD39A") * 0.6 * (Y < H * 0.5)[..., None]
    return bild(arr)


def sterne():
    arr = mische("#020512", "#0C1C3E", 1 - Y / H)
    band = np.exp(-(((Y - H * 0.55) - (X - W / 2) * -0.35) ** 2) / (2 * (H * 0.16) ** 2)) * fbm(6, 4, 5)
    arr = arr + band[..., None] * farbe("#5F6FB0") * 0.9
    r = np.random.default_rng(6)
    im = bild(arr)
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = r.random() * W, r.random() * H
        h = r.random() ** 3
        g = int(120 + 135 * h)
        rad = 0.8 + 2.2 * h
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(g, g, min(255, g + 20)))
    return im


def nachtstrasse():
    hor = H * 0.42
    arr = mische("#05060F", "#1B1538", np.clip(Y / hor, 0, 1))
    arr[Y > hor] = farbe("#08080D")
    t = np.clip((Y - hor) / (H - hor), 0, 1)
    breite = 30 + t * W * 0.62
    mitte = W / 2
    strasse = (np.abs(X - mitte) < breite) & (Y > hor)
    arr[strasse] = farbe("#16161E")
    for seite, ton in ((-1, "#FF4A2E"), (1, "#FFB020")):
        xr = mitte + seite * breite
        spur = np.exp(-((X - xr) ** 2) / (2 * (2 + t * 6) ** 2)) * (Y > hor)
        arr = arr + spur[..., None] * farbe(ton) * 0.9
    strich = (np.abs(X - mitte) < 2 + t * 7) & (((np.log1p(t * 30) * 9) % 1.0) < 0.5) & (Y > hor)
    arr[strich] = farbe("#E8E8F0")
    glow = np.exp(-((X - mitte) ** 2 + (Y - hor) ** 2) / (2 * 60.0 ** 2))
    return bild(arr + glow[..., None] * farbe("#6E5CFF") * 0.5)


def hexagon():
    s = 30.0
    w, dy = math.sqrt(3) * s, 1.5 * s
    best = np.full((H, W), 1e9, np.float32)
    cx, cy = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    r0 = np.floor(Y / dy)
    for dr in (-1, 0, 1):
        r = r0 + dr
        off = (r % 2) * 0.5
        c0 = np.floor(X / w - off)
        for dc in (0, 1):
            mx, my = (c0 + dc + off) * w, r * dy
            d = (X - mx) ** 2 + (Y - my) ** 2
            m = d < best
            best, cx, cy = np.where(m, d, best), np.where(m, mx, cx), np.where(m, my, cy)
    px, py = np.abs(X - cx), np.abs(Y - cy)
    d = np.maximum(px, 0.5 * px + 0.866 * py)          # Wabe mit Spitze oben: Abstand zur Kante
    kante = np.exp(-((s * 0.866 - d) ** 2) / (2 * 1.8 ** 2))
    licht = 0.35 + 0.65 * np.exp(-((X - W * 0.75) ** 2 + (Y - H * 0.3) ** 2) / (2 * (W * 0.3) ** 2))
    zelle = (np.sin(cx * 0.129898 + cy * 0.78233) * 43758.5453) % 1.0
    grund = mische("#0A1018", "#18324A", zelle * 0.6 * licht)
    return bild(grund + kante[..., None] * farbe("#4FD8FF") * licht[..., None])


def rennstreifen():
    arr = mische("#121417", "#2A2E34", fbm(9, 3, 3) * 0.8)
    u = (X * math.cos(0.35) + Y * math.sin(0.35))
    for a, b, ton in ((380, 470, "#E0301E"), (490, 520, "#F2F2F2"), (540, 630, "#E0301E")):
        m = (u > a) & (u < b)
        arr[m] = farbe(ton)
    glanz = np.exp(-((Y - H * 0.3) ** 2) / (2 * (H * 0.25) ** 2)) * 0.25
    return bild(arr * (0.85 + glanz)[..., None])


def aurora():
    arr = mische("#01060C", "#04182A", Y / H)
    for k, (ton, y0, a) in enumerate((("#2BFF9E", 0.42, 1.0), ("#19D6E0", 0.32, 0.7), ("#9C5BFF", 0.22, 0.6))):
        mitte = H * y0 + np.sin(X / W * 6.28 * (1.2 + k * 0.4) + k) * H * 0.08
        unter = np.clip((mitte - Y) / (H * 0.32), 0, 1)
        vorhang = np.where(Y < mitte, np.exp(-unter * 3.2), np.exp(-((Y - mitte) ** 2) / (2 * 6.0 ** 2)))
        streif = 0.55 + 0.45 * rauschen(160, 40 + k)
        arr = arr + (vorhang * streif * a)[..., None] * farbe(ton)
    return bild(arr)


def dunkelblau():
    r = np.sqrt(((X - W * 0.3) / W) ** 2 + ((Y - H * 0.25) / H) ** 2)
    w = np.clip(1 - r * 1.3, 0, 1) + (np.random.default_rng(11).random((H, W)) - 0.5) * 0.03
    return bild(mische("#050C1C", "#2A5AA8", w))


def holz():
    n = fbm(12, 2, 4)
    planke = (Y // 108).astype(int)
    versatz = (planke * 0.37) % 1.0
    ringe = np.sin((Y % 108) * 0.22 + n * 18 + versatz * 40 + np.sin(X / W * 6 + planke) * 2.2)
    korn = rauschen(400, 13) * 0.25
    w = 0.35 + 0.3 * ringe + korn + 0.2 * n
    fuge = ((Y % 108) < 3)
    w = np.where(fuge, 0.02, w)
    return bild(mische("#2A1306", "#C07A3A", w))


def retro():
    hor = H * 0.55
    arr = mische("#12002A", "#FF4F9A", np.clip(Y / hor, 0, 1) ** 1.6)
    sx, sy, sr = W * 0.5, hor - 8, H * 0.30
    sonne = ((X - sx) ** 2 + (Y - sy) ** 2 < sr ** 2) & (Y < hor)
    schnitt = ((Y - (sy - sr)) / (sr) * 7) % 1.0 < (0.2 + 0.6 * np.clip((Y - (sy - sr)) / sr, 0, 1)) * 0.6
    arr[sonne & ~schnitt] = mische("#FFE16B", "#FF6A3D", np.clip((Y - (sy - sr)) / sr, 0, 1))[sonne & ~schnitt]
    unten = Y >= hor
    arr[unten] = farbe("#0B0018")
    t = np.clip((Y - hor) / (H - hor), 1e-3, 1)
    gx = ((X - W / 2) / (t * 1.0 + 0.04)) % 60
    gy = (1 / t) % 1.6
    netz = ((gx < 2.2 + t * 2) | (gy < 0.08 + t * 0.15)) & unten
    arr[netz] = farbe("#FF2BD6")
    return bild(arr)


def punktraster():
    s = 16
    cx, cy = (X // s) * s + s / 2, (Y // s) * s + s / 2
    t = np.clip((cx / W) * 0.7 + (1 - cy / H) * 0.5, 0, 1)
    rad = 1 + t * s * 0.48
    punkt = np.clip(rad - np.sqrt((X - cx) ** 2 + (Y - cy) ** 2) + 0.5, 0, 1)
    grund = mische("#0B0E14", "#151B26", Y / H)
    return bild(grund + punkt[..., None] * (mische("#2F6BFF", "#35E0C0", t) - grund))


def wellen():
    arr = mische("#060A14", "#0D1A2E", X / W)
    for k in range(38):
        y0 = H * (k / 38.0) + np.sin(X / W * 6.28 * 1.3 + k * 0.21) * H * 0.18 + np.sin(X / W * 6.28 * 3.1 + k * 0.5) * H * 0.03
        d = np.abs(Y - y0)
        linie = np.exp(-(d ** 2) / (2 * 1.3 ** 2))
        arr = arr + linie[..., None] * mische("#36C8FF", "#B05CFF", np.full((H, W), k / 38.0)) * 0.8
    return bild(arr)


def granit():
    n = fbm(14, 6, 6)
    r = np.random.default_rng(15).random((H, W))
    flecken = (r > 0.985) * 0.5 - (r < 0.02) * 0.35
    w = 0.25 + 0.55 * n + flecken
    return bild(mische("#1B1D20", "#B9BDC2", w))


def riffelblech():
    s = 48
    u, v = X % s, Y % s
    i, j = (X // s).astype(int), (Y // s).astype(int)
    gerade = (i + j) % 2 == 0
    a = np.where(gerade, 0.785, -0.785)
    cu, cv = u - s / 2, v - s / 2
    p = cu * np.cos(a) + cv * np.sin(a)
    q = -cu * np.sin(a) + cv * np.cos(a)
    buckel = np.clip(1 - (p / 17) ** 2 - (q / 4.5) ** 2, 0, 1)
    licht = np.clip(0.5 - q / 9, 0, 1) * (buckel > 0)
    grund = 0.45 + 0.3 * rauschen(120, 16) + 0.15 * np.exp(-((X - W * 0.4) ** 2) / (2 * (W * 0.3) ** 2))
    w = grund + buckel * 0.25 + licht * 0.35 - (buckel > 0) * (1 - licht) * 0.25
    return bild(mische("#1C2026", "#E1E6EB", w))


def nebel():
    n = fbm(17, 2, 6)
    m = fbm(18, 3, 5)
    return bild(mische(mische("#050816", "#3A2E8A", n ** 1.3), farbe("#1FA2C9"), np.clip((m - 0.5) * 2.2, 0, 1) * 0.7))


def platine():
    r = np.random.default_rng(19)
    im = bild(mische("#03140C", "#06281A", fbm(19, 3, 3)))
    d = ImageDraw.Draw(im)
    raster = 24
    for _ in range(150):
        x, y = int(r.integers(0, W // raster)) * raster, int(r.integers(0, H // raster)) * raster
        ton = (40, 200, 120) if r.random() < 0.7 else (200, 170, 60)
        punkte = [(x, y)]
        for _ in range(int(r.integers(2, 6))):
            dx, dy = [(1, 0), (0, 1), (1, 1), (1, -1), (-1, 0), (0, -1)][int(r.integers(0, 6))]
            lang = int(r.integers(1, 5)) * raster
            x, y = x + dx * lang, y + dy * lang
            punkte.append((x, y))
        d.line(punkte, fill=ton, width=4)
        for px, py in (punkte[0], punkte[-1]):
            d.ellipse([px - 6, py - 6, px + 6, py + 6], outline=ton, width=3)
    return im


def facetten():
    r = np.random.default_rng(20)
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    nx, ny = 14, 7
    pk = [[(min(W, max(0, i * W / nx + (r.random() - 0.5) * W / nx * 0.7 * (0 < i < nx))),
            min(H, max(0, j * H / ny + (r.random() - 0.5) * H / ny * 0.7 * (0 < j < ny)))) for i in range(nx + 1)] for j in range(ny + 1)]
    a, b = farbe("#0C1A33"), farbe("#3E7BD6")
    for j in range(ny):
        for i in range(nx):
            p00, p10, p01, p11 = pk[j][i], pk[j][i + 1], pk[j + 1][i], pk[j + 1][i + 1]
            for tri in ((p00, p10, p11), (p00, p11, p01)):
                mx = sum(p[0] for p in tri) / 3 / W
                my = sum(p[1] for p in tri) / 3 / H
                t = np.clip(0.15 + 0.7 * (1 - my) * (0.4 + 0.6 * mx) + (r.random() - 0.5) * 0.3, 0, 1)
                c = tuple(int(v) for v in a * (1 - t) + b * t)
                d.polygon(tri, fill=c)
    return im


# id, Zeichnen, Name DE, Name EN, Schleier (Hintergrundfarbe), Ziffernfarbe
SAMMLUNG = [
    ("carbon", carbon, "Carbon", "Carbon", "#07090C", "#FFFFFF"),
    ("metall", metall, "Gebürstetes Metall", "Brushed metal", "#11151A", "#FFFFFF"),
    ("leder", leder, "Leder", "Leather", "#140B06", "#FFF4E8"),
    ("riffelblech", riffelblech, "Riffelblech", "Tread plate", "#0E1115", "#FFFFFF"),
    ("granit", granit, "Granit", "Granite", "#0C0D0F", "#FFFFFF"),
    ("holz", holz, "Holz", "Wood", "#160B04", "#FFF1E0"),
    ("hoehenlinien", hoehenlinien, "Höhenlinien", "Contour lines", "#03140F", "#EFFFF8"),
    ("berge", berge, "Bergsilhouette", "Mountain silhouette", "#0F0A18", "#FFFFFF"),
    ("sterne", sterne, "Sternenhimmel", "Starry sky", "#02040C", "#FFFFFF"),
    ("nachtstrasse", nachtstrasse, "Nachtstraße", "Night road", "#05050A", "#FFFFFF"),
    ("aurora", aurora, "Polarlicht", "Aurora", "#010A10", "#F0FFF8"),
    ("nebel", nebel, "Nebel", "Nebula", "#05061A", "#FFFFFF"),
    ("hexagon", hexagon, "Hexagon", "Hexagon", "#060B12", "#FFFFFF"),
    ("rennstreifen", rennstreifen, "Rennstreifen", "Racing stripes", "#0B0C0E", "#FFFFFF"),
    ("retro", retro, "Retro-Raster", "Retro grid", "#0C0016", "#FFFFFF"),
    ("punktraster", punktraster, "Punktraster", "Dot matrix", "#06080D", "#FFFFFF"),
    ("wellen", wellen, "Wellenlinien", "Wave lines", "#050812", "#FFFFFF"),
    ("platine", platine, "Platine", "Circuit board", "#020D07", "#F0FFF4"),
    ("facetten", facetten, "Facetten", "Facets", "#06101F", "#FFFFFF"),
    ("dunkelblau", dunkelblau, "Ruhiges Dunkelblau", "Calm dark blue", "#040A18", "#FFFFFF"),
]


def jpeg(im):
    """Baseline-JPEG, beste Qualitaet, die als data-URL unter GRENZE passt. Feine Muster werden lieber leicht
    weichgezeichnet als mit sehr niedriger Qualitaet (Blockartefakte) gespeichert."""
    for weich, qmin in ((0, 56), (0.6, 52), (0.9, 48), (1.3, 24)):
        x = im.filter(ImageFilter.GaussianBlur(weich)) if weich else im
        for q in range(88, qmin - 1, -4):
            b = io.BytesIO()
            x.save(b, "JPEG", quality=q, optimize=True, progressive=False, subsampling=2)
            d = b.getvalue()
            if len("data:image/jpeg;base64,") + len(base64.b64encode(d)) <= GRENZE:
                return d, "q%d%s" % (q, " weich %.1f" % weich if weich else "")
    raise SystemExit("zu gross")


def main():
    ordner = os.path.join(ZIEL, "hintergruende")
    os.makedirs(ordner, exist_ok=True)
    liste = []
    for hid, f, de, en, schleier, ziffern in SAMMLUNG:
        im = f().convert("RGB").resize(AUS, Image.LANCZOS)
        d, q = jpeg(im)
        open(os.path.join(ordner, hid + ".jpg"), "wb").write(d)
        zeichen = len("data:image/jpeg;base64,") + len(base64.b64encode(d))
        liste.append({"id": hid, "de": de, "en": en, "datei": "hintergruende/" + hid + ".jpg",
                      "schleier": schleier, "ziffern": ziffern, "zeichen": zeichen, "sha256": hashlib.sha256(d).hexdigest()})
        print("%-14s %-13s %6d Bytes %6d Zeichen" % (hid, q, len(d), zeichen))
    js = ("/* Panoptes Tacho-Designer: Hintergrund-Sammlung. Alle Bilder selbst mit Code gezeichnet (designer_test/hintergruende_bauen.py),\n"
          "   keine Fotos, keine KI-Bilder, keine Logos. Je Bild ein Vorschlag fuer Schleier- (= Hintergrund-) und Ziffernfarbe.\n"
          "   Erzeugt, nicht von Hand aendern. Laeuft im Browser (window.PanoptesTachoHintergruende) und in Node (module.exports). */\n"
          "(function (wurzel) {\n"
          "    'use strict';\n"
          "    var LISTE = " + json.dumps(liste, ensure_ascii=False, indent=1) + ";\n"
          "    /** Bild als data-URL holen (bleibt im Browser; die Datei liegt neben dieser Seite). basis = Ordner von tacho-hintergruende.js. */\n"
          "    function laden(id, basis, fertig) {\n"
          "        var h = null;\n"
          "        for (var i = 0; i < LISTE.length; i++) if (LISTE[i].id === id) h = LISTE[i];\n"
          "        if (!h) { fertig(null); return; }\n"
          "        var x = new XMLHttpRequest();\n"
          "        x.open('GET', (basis || '') + h.datei);\n"
          "        x.responseType = 'blob';\n"
          "        x.onload = function () {\n"
          "            if (x.status && x.status !== 200 || !x.response) { fertig(null); return; }\n"
          "            var r = new FileReader();\n"
          "            r.onload = function () { fertig(String(r.result).replace(/^data:[^;]*;/, 'data:image/jpeg;'), h); };\n"
          "            r.onerror = function () { fertig(null); };\n"
          "            r.readAsDataURL(x.response);\n"
          "        };\n"
          "        x.onerror = function () { fertig(null); };\n"
          "        x.send();\n"
          "    }\n"
          "    var M = { LISTE: LISTE, laden: laden };\n"
          "    if (typeof module === 'object' && module.exports) module.exports = M;\n"
          "    else wurzel.PanoptesTachoHintergruende = M;\n"
          "})(this);\n")
    open(os.path.join(ZIEL, "tacho-hintergruende.js"), "w", encoding="utf-8", newline="\n").write(js)
    print(len(liste), "Hintergruende")


if __name__ == "__main__":
    main()
