"""Gemeinsame Grundlagen aller Panoptes-Teile (Kopie in gemeinsam/, Herkunft in gemeinsam/QUELLE.txt).

- Fahrzeuge: feste Kennungen (`seal/design-rwd`), gespeichert wird die Kennung, nie der Anzeigename.
  Alte gespeicherte Namen ("BYD Seal (Design/RWD)") werden ueber `aliase` auf die Kennung abgebildet.
  Das Cockpit zeigt nur Elektroautos (antrieb "bev"), keine Plug-in-Hybride.
- Format: Zahlen/Geld/Datum fuer die Anzeige wie Intl de-AT (geprueft gegen glossar.json -> format.pruefdaten).
- Farben: Panoptes-Look aus farben.json.
Nie in gemeinsam/ aendern - erst in panoptes-gemeinsam, dann neu kopieren.
"""
import datetime
import json
import os
import re

ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gemeinsam")
UNBEKANNT = "unbekannt/annahme"
NBSP = " "
# Cockpit-eigene Silhouetten (Darstellung, keine Fahrzeugdaten): Form aus fahrzeuge.json, Tang als "gross".
_SILHOUETTE = {"kompakt": "klein", "suv": "suv", "limousine": "limo"}
_SILHOUETTE_MODELL = {"tang": "gross"}

_CACHE = {}


def lies(name):
    """JSON aus gemeinsam/ (einmal je Prozess)."""
    if name not in _CACHE:
        with open(os.path.join(ORDNER, name), encoding="utf-8") as f:
            _CACHE[name] = json.load(f)
    return _CACHE[name]


def _schluessel(text):
    """Vergleich wie in fahrzeuge.json festgelegt: klein, nur Buchstaben/Ziffern."""
    return re.sub(r"[^0-9a-z]", "", str(text or "").lower())


# ---------------------------------------------------------------- Fahrzeuge
def modelle():
    """Nur Elektroautos (keine Plug-in-Hybride) mit mindestens einer Variante."""
    return [m for m in lies("fahrzeuge.json")["modelle"] if m.get("antrieb") == "bev" and m.get("varianten")]


def _anzeige(m, v):
    if v["id"] == UNBEKANNT:
        return m["name"]
    if len(m["varianten"]) == 1 and v["name"].lower() == "basis":
        return m["name"]
    return "%s %s" % (m["name"], v["name"])


def varianten():
    """Liste fuer die Auswahl: [{id, modell_id, name, modell, variante, kwh, form}], unbekannt zuletzt."""
    aus = []
    for m in modelle():
        for v in m["varianten"]:
            aus.append({"id": v["id"], "modell_id": m["id"], "name": _anzeige(m, v), "modell": m["name"],
                        "variante": "" if _anzeige(m, v) == m["name"] else v["name"],
                        "kwh": v.get("akku_netto_kwh") or v.get("akku_brutto_kwh"),
                        "form": m.get("form"), "planer_profil": v.get("planer_profil") or ""})
    aus.sort(key=lambda x: x["id"] == UNBEKANNT)
    return aus


def variante(vid):
    for v in varianten():
        if v["id"] == vid:
            return v
    return None


def aus_name(name):
    """Kennung zu einem gespeicherten Namen oder einer Kennung; '' wenn nichts passt.
    Reihenfolge: Kennung, Varianten-Alias/-Name, Modell-Alias/-Name (dann die erste Variante)."""
    s = _schluessel(name)
    if not s:
        return ""
    alle = varianten()
    for v in alle:
        if _schluessel(v["id"]) == s:
            return v["id"]
    for m in modelle():
        for v in m["varianten"]:
            namen = [a["name"] for a in v.get("aliase") or []] + [_anzeige(m, v), v.get("planer_profil") or ""]
            if any(_schluessel(n) == s for n in namen if n):
                return v["id"]
    for m in modelle():
        namen = [a["name"] for a in m.get("aliase") or []] + [m["name"], m["id"]]
        if any(_schluessel(n) == s for n in namen):
            return m["varianten"][0]["id"]
    return ""


def kwh(vid):
    """Akkugroesse laut Liste (netto, sonst brutto = Katalog); None fuer unbekannt."""
    v = variante(vid)
    return v["kwh"] if v and vid != UNBEKANNT else None


def kwh_annahme(vid):
    """Wie kwh(), aber mit der Annahme fuer unbekannte Autos (60 kWh) statt None."""
    v = variante(vid) or variante(UNBEKANNT)
    return v["kwh"] if v else 60.0


def silhouette(vid):
    v = variante(vid)
    if not v:
        return "klein"
    return _SILHOUETTE_MODELL.get(v["modell_id"]) or _SILHOUETTE.get(v["form"], "klein")


def modell_id(vid):
    return (vid or "").split("/")[0] if vid and vid != UNBEKANNT else ""


# ---------------------------------------------------------------- Format (de-AT, wie Intl)
def _gruppen(ganz, trenner):
    s = str(ganz)
    teile = []
    while len(s) > 3:
        teile.insert(0, s[-3:])
        s = s[:-3]
    teile.insert(0, s)
    return trenner.join(teile)


def zahl(wert, nachkommastellen=0, _trenner=NBSP):
    """1234.5 -> '1 234,5' (geschuetztes Leerzeichen), 0.5 -> '0,5'. Rundung kaufmaennisch."""
    if wert is None:
        return "–"
    w = float(wert)
    neg = w < 0
    t = ("%." + str(int(nachkommastellen)) + "f") % (abs(w) + 1e-9)
    ganz, _, rest = t.partition(".")
    s = _gruppen(int(ganz), _trenner) + ("," + rest if rest else "")
    return ("-" if neg and float(t) != 0 else "") + s


def geld(wert, waehrung="EUR"):
    """61.43 -> '€ 61,43', 1234.5 -> '€ 1.234,50' (Geld mit Punkt als Tausendertrenner)."""
    if wert is None:
        return "–"
    w = float(wert)
    t = "%.2f" % (abs(w) + 1e-9)
    ganz, _, rest = t.partition(".")
    zeichen = {"EUR": "€"}.get(waehrung, waehrung)
    teile = []
    s = ganz
    while len(s) > 3:
        teile.insert(0, s[-3:])
        s = s[:-3]
    teile.insert(0, s)
    return ("-" if w < 0 else "") + zeichen + NBSP + ".".join(teile) + "," + rest


def prozent(wert, nachkommastellen=0):
    return zahl(wert, nachkommastellen) + NBSP + "%"


def einheit(wert, nachkommastellen, einheit_):
    return zahl(wert, nachkommastellen) + NBSP + einheit_


def reifendruck(kpa):
    """247 kPa -> '2,5 bar' (eine Nachkommastelle)."""
    return einheit(float(kpa) / 100.0, 1, "bar")


def _letzter_sonntag(jahr, monat):
    d = datetime.date(jahr, monat + 1, 1) - datetime.timedelta(days=1) if monat < 12 else datetime.date(jahr, 12, 31)
    return d - datetime.timedelta(days=(d.weekday() + 1) % 7)


def wien(zeit):
    """UTC-Zeitpunkt -> Ortszeit Europe/Vienna (EU-Sommerzeit: letzter So. Maerz bis letzter So. Oktober,
    jeweils 01:00 UTC). Ohne tzdata, das das eingebettete Windows-Python nicht hat."""
    if isinstance(zeit, str):
        zeit = datetime.datetime.fromisoformat(zeit.replace("Z", "+00:00"))
    if zeit.tzinfo is None:
        zeit = zeit.replace(tzinfo=datetime.timezone.utc)
    u = zeit.astimezone(datetime.timezone.utc)
    beginn = datetime.datetime.combine(_letzter_sonntag(u.year, 3), datetime.time(1), datetime.timezone.utc)
    ende = datetime.datetime.combine(_letzter_sonntag(u.year, 10), datetime.time(1), datetime.timezone.utc)
    return (u + datetime.timedelta(hours=2 if beginn <= u < ende else 1)).replace(tzinfo=None)


MONATE = ("Jänner", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
          "November", "Dezember")


def datum(zeit):
    return wien(zeit).strftime("%d.%m.%Y")


def uhrzeit(zeit):
    return wien(zeit).strftime("%H:%M")


def datum_zeit(zeit):
    return datum(zeit) + ", " + uhrzeit(zeit)


def datum_lang(zeit):
    w = wien(zeit)
    return "%d. %s %d" % (w.day, MONATE[w.month - 1], w.year)


def dauer(minuten):
    m = int(round(float(minuten)))
    h, m = divmod(m, 60)
    if h and m:
        return "%d%sh %d%smin" % (h, NBSP, m, NBSP)
    return ("%d%sh" % (h, NBSP)) if h else ("%d%smin" % (m, NBSP))


def formatiere(p):
    """Ein Eintrag aus glossar.json -> format.pruefdaten -> Anzeige-Text."""
    art = p["art"]
    if art == "zahl":
        return zahl(p["wert"], p.get("nachkommastellen", 0))
    if art == "geld":
        return geld(p["wert"], p.get("waehrung", "EUR"))
    if art == "prozent":
        return prozent(p["wert"], p.get("nachkommastellen", 0))
    if art == "einheit":
        return einheit(p["wert"], p.get("nachkommastellen", 0), p["einheit"])
    if art == "reifendruck":
        return reifendruck(p["wert_kpa"])
    if art == "datum":
        return datum(p["wert"])
    if art == "zeit":
        return uhrzeit(p["wert"])
    if art == "datum_zeit":
        return datum_zeit(p["wert"])
    if art == "datum_lang":
        return datum_lang(p["wert"])
    if art == "dauer":
        return dauer(p["wert_min"])
    raise ValueError("unbekannte Art: %s" % art)


# ---------------------------------------------------------------- Farben
def farben(thema="dunkel"):
    return dict(lies("farben.json")["themen"][thema])


# Variablen der Cockpit-Seiten -> Rolle in farben.json. Hier (und nur hier) steht, welche Farbe eine Seite unter welchem Namen bekommt.
_VARIABLEN = (("bg", "hintergrund"), ("deep", "hintergrund"), ("surface", "flaeche"), ("ocean", "flaeche"), ("soft", "flaeche_hoch"),
              ("border", "linie"), ("line", "linie"), ("txt", "text"), ("ink", "text"), ("mut", "text_leise"), ("ink-2", "text_leise"),
              ("ink-3", "text_gedaempft"), ("blue", "info"), ("cyan", "info"), ("aqua", "info"), ("lime", "hauptaktion"),
              ("lime-ink", "auf_hauptaktion"), ("ok", "erfolg"), ("amber", "warnung"), ("warn", "warnung"), ("coral", "fehler"),
              ("danger", "fehler"))


def farb_variablen(thema="dunkel"):
    """Inhalt fuer ':root{...}' aller Seiten (Platzhalter @@FARBEN@@). Hell macht hell_look beim Ausliefern daraus."""
    f = farben(thema)
    return ";".join("--%s:%s" % (name, f[rolle]) for name, rolle in _VARIABLEN)
