"""Route im Cockpit (1.10): der Routenplaner (byd.serveone.at/ev/api) ueber den Geraete-Schluessel des Cockpits.

Regel 2: Start und Ziel verlassen den Rechner NUR bei "Route berechnen" (das ist die Anfrage selbst) und bei
"Ins Auto schicken" - kein Dauerversand, nichts im Hintergrund. Koordinaten nur im POST-Body, nie in URL oder Log.
Der Schluessel bleibt im Cockpit-Prozess; der Browser sieht ihn nie.
"""
import re
import socket
import urllib.error

import planer_bridge as pb

MODI = ("kompromiss", "billig", "schnell")


def _punkt(p):
    """[lat, lon] pruefen -> (lat, lon) oder ValueError."""
    try:
        lat, lon = float(p[0]), float(p[1])
    except (TypeError, ValueError, IndexError, KeyError):
        raise ValueError("Ort fehlt")
    if not (-90 <= lat <= 90 and -180 <= lon <= 180) or (lat == 0 and lon == 0):
        raise ValueError("Ort ungültig")
    return round(lat, 6), round(lon, 6)


def _zahl(v, std, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return std
    return max(lo, min(hi, v))


def anfrage_body(w, auto_pos, auto_soc, fahrzeug, auto_kennung=""):
    """Body fuer POST plan aus dem, was der Nutzer im Reiter gewaehlt hat.
    Start = Autoposition, solange der Nutzer keinen anderen Start angibt."""
    start = _punkt(w["start"]) if w.get("start") else (_punkt(auto_pos) if auto_pos else None)
    if start is None:
        raise ValueError("Autoposition gerade nicht verfügbar – Start eingeben")
    ziel = _punkt(w.get("ziel"))
    if not fahrzeug:
        raise ValueError("Kein Fahrzeugprofil im Planer gefunden – bitte in den Einstellungen wählen")
    soc = w.get("soc_start")
    b = {"start": list(start), "ziel": list(ziel), "fahrzeug": fahrzeug,
         "soc_start": _zahl(soc if soc not in (None, "") else auto_soc, 80, 1, 100),
         "soc_ziel_min": _zahl(w.get("soc_ziel_min"), 15, 0, 80),
         "modus": w.get("modus") if w.get("modus") in MODI else "kompromiss"}
    if auto_kennung:
        b["auto"] = auto_kennung
    abf = str(w.get("abfahrt") or "")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?([+-]\d{2}:\d{2}|Z)", abf):
        b["abfahrt"] = abf                         # der Planer nimmt sie nur zwischen -1 h und +3 Tagen
    via = []
    for v in (w.get("via") or [])[:5]:            # Zwischenstopps in Fahrreihenfolge (Vertrag: via <= 5)
        lat, lon = _punkt([v.get("lat"), v.get("lon")])
        e = {"lat": lat, "lon": lon, "name": str(v.get("name") or "")[:80]}
        a = _zahl(v.get("aufenthalt_min"), 0, 0, 1440)
        if a:
            e["aufenthalt_min"] = int(a)
        via.append(e)
    if via:
        b["via"] = via
    return b


def _oeffnung(s):
    """Oeffnungszeit eines Stopps als Text; ohne Angabe ehrlich 'unbekannt'. Vertrag §10: oeffnung_text je Stopp."""
    if isinstance(s.get("oeffnung_text"), str) and s["oeffnung_text"].strip():
        return s["oeffnung_text"].strip()[:60]
    o = s.get("offen") or (s.get("saeule") or {}).get("offen")
    if isinstance(o, dict):
        if o.get("rund_um_die_uhr") or o.get("immer"):
            return "rund um die Uhr geöffnet"
        if o.get("bei_ankunft") is False or o.get("jetzt_bei_ankunft") is False:
            return "bei Ankunft geschlossen"
        if o.get("bis"):
            return "offen bis " + str(o["bis"])[:5]
    elif isinstance(o, str) and o.strip():
        return o.strip()[:60]
    return "Öffnungszeit unbekannt"


def kurz(d):
    """Planer-Antwort -> was der Reiter zeigt (keine Rohdaten, nichts Unnoetiges)."""
    if d.get("fehler"):
        raise ValueError(str(d["fehler"])[:160])
    r = d.get("route") or {}
    basis = (d.get("kosten") or {}).get("basis") or {}
    wahl = {w.get("stopp"): w for w in (basis.get("wahl") or []) if isinstance(w, dict)}
    stopps = []
    for i, s in enumerate(d.get("stopps") or []):
        sa = s.get("saeule") or {}
        stopps.append({"name": sa.get("name") or sa.get("betreiber") or "Ladestopp",
                       "betreiber": sa.get("betreiber") or sa.get("cpo") or "",
                       "lat": sa.get("lat"), "lon": sa.get("lon"), "kw": sa.get("kw"),
                       "km": sa.get("km_auf_route"), "soc_an": s.get("soc_vorher"), "soc_ab": s.get("soc_nachher"),
                       "dauer_min": s.get("ladedauer_min"), "kwh": s.get("kwh"),
                       "preis": s.get("kosten_beste_option"), "eigene_karte": bool(s.get("mit_eigener_karte")),
                       "oeffnung": _oeffnung(s), "geschlossen": s.get("geoeffnet_bei_ankunft") is False,
                       "bevorzugt": bool(s.get("bevorzugtes_netz")), "ankunft_ca": s.get("ankunft_ca"),
                       **_tarif(wahl.get(i), s)})
    kosten = basis.get("gesamt")
    return {"km": r.get("km"), "minuten": r.get("minuten"), "geometrie": r.get("geometrie") or [],
            "soc_start": d.get("soc_start"), "soc_ankunft": d.get("soc_ankunft"), "stopps": stopps,
            "lade_min": round(sum(float(x["dauer_min"] or 0) for x in stopps)),
            "fahrtplan": {k: (d.get("fahrtplan") or {}).get(k) for k in ("abfahrt_ca", "abfahrt_gewaehlt", "ankunft_ca", "fahr_min",
                                                                          "lade_min", "aufenthalt_min", "gesamt_min", "hinweis")}
            if d.get("fahrtplan") else None,
            "zwischenziele": [{k: z.get(k) for k in ("nr", "name", "km_auf_route", "soc_ankunft", "aufenthalt_min", "ankunft_ca",
                                                    "abfahrt_ca")} for z in (d.get("zwischenziele") or []) if isinstance(z, dict)][:5],
            "kosten": kosten, "kosten_text": str(basis.get("beschreibung") or "")[:80], "fahrzeug": (d.get("fahrzeug") or {}).get("name") or "",
            "modus": d.get("modus") or "", "warnungen": [str(w)[:200] for w in (d.get("warnungen") or [])][:6],
            "vorlieben": _vorlieben(d.get("filter") or {}),
            "meine_karten": d.get("meine_karten") or None}


def _tarif(w, s):
    """Mit welcher Karte zu welchem Preis, und woher der Preis stammt (Planer: kosten.basis.wahl bzw. zahlungsarten)."""
    z = None
    if w:
        z = next((x for x in s.get("zahlungsarten") or [] if x.get("tarif_id") == w.get("tarif_id")), None)
    z = z or next(iter(s.get("zahlungsarten") or []), None) or {}
    karte = (w or {}).get("gewaehlt") or " ".join(x for x in (z.get("msp"), z.get("tarif")) if x)
    preis = (w or {}).get("preis_kwh", z.get("preis_kwh"))
    herkunft = (w or {}).get("herkunft") or z.get("herkunft") or {}
    return {"karte": str(karte or "")[:60], "preis_kwh": preis if isinstance(preis, (int, float)) else None,
            "preis_quelle": str(herkunft.get("text") or "")[:80], "preis_stufe": str(herkunft.get("stufe") or "")[:20]}


def laden_lesen(pv):
    """GET /api/laden (LADEN_VERTRAG A4, Panoptes >= 0.1.10). Aelteres Panoptes (404/403) -> None."""
    try:
        d = pv._get("/api/laden")
    except urllib.error.HTTPError:
        return None
    if not isinstance(d, dict) or d.get("_status") or not d.get("ok"):
        return None
    return d


def mit_laden(body, laden):
    """Das fertige Stueck 'planer' aus dem Auto unveraendert in den Plan mischen (keine eigene Umrechnung).
    soc_ziel_min bleibt das, was der Nutzer im Route-Reiter direkt vor dem Planen sieht. planer null -> wie bisher (Konto)."""
    stueck = (laden or {}).get("planer")
    if not isinstance(stueck, dict):
        return body
    b = dict(body)
    for k, v in stueck.items():
        if k == "soc_ziel_min" or (k == "fahrzeug" and not v):
            continue
        b[k] = v
    return b


def fahrzeug_aus_laden(laden):
    """GET /api/laden -> fahrzeug.wirksam (vom Nutzer im Auto gewaehlt oder erkannt). null -> None (dann gilt die Wahl hier)."""
    w = ((laden or {}).get("fahrzeug") or {}).get("wirksam") if isinstance((laden or {}).get("fahrzeug"), dict) else None
    return str(w)[:80] if isinstance(w, str) and w.strip() else None


def laden_anzeige(laden):
    """Was die Kachel 'Laden & Kosten' zeigt: Namen aus laden.karten[].anzeige und laden.netze[].anzeige."""
    l = (laden or {}).get("laden") or {}
    return {"quelle": (laden or {}).get("quelle") or "standard",
            "karten": [str(k.get("anzeige") or "")[:80] for k in (l.get("karten") or []) if isinstance(k, dict)][:30],
            "netze": [str(n.get("anzeige") or n.get("cpo") or "")[:80] for n in (l.get("netze") or []) if isinstance(n, dict)][:20],
            "modus": l.get("netzeModus") or "bevorzugen", "nur_offen": bool(l.get("nurOffen")),
            "ankunft": l.get("ankunftSocMin")}


def _vorlieben(f):
    """Tatsaechlich angewandte Ladenetz-Vorlieben aus plan.filter (Vertrag §10); nichts gesetzt -> None."""
    netze = [str(x)[:60] for x in (f.get("bevorzugt") or [])][:20]
    if not netze and not f.get("nur_offen"):
        return None
    return {"netze": netze, "modus": "nur" if f.get("netze_modus") == "nur" else "bevorzugen",
            "umweg_min": f.get("umweg_max_min") or 0, "nur_offen": bool(f.get("nur_offen"))}


def fuer_auto(k, start, ziel, start_name, ziel_name, fahrzeug=""):
    """Gekuerzte Route -> flache Form fuer POST an-auto (Vertrag autopost.bereinigen)."""
    geo = [[round(float(p[0]), 6), round(float(p[1]), 6)] for p in (k.get("geometrie") or [])]
    if len(geo) < 2:
        raise ValueError("Keine Strecke zum Senden")
    stopps = [{"lat": s["lat"], "lon": s["lon"], "name": s["name"], "km": s["km"], "kw": s["kw"], "cpo": s["betreiber"],
               "soc_an": s["soc_an"], "soc_ab": s["soc_ab"], "dauer_min": s["dauer_min"], "kwh": s["kwh"],
               **({"preis": s["preis"]} if s.get("preis") is not None else {})}
              for s in (k.get("stopps") or [])][:20]
    return {"geometrie": geo, "stopps": stopps,
            "start": {"lat": start[0], "lon": start[1], "name": (start_name or "Start")[:80]},
            "ziel": {"lat": ziel[0], "lon": ziel[1], "name": (ziel_name or "Ziel")[:80]},
            "km": k.get("km"), "minuten": k.get("minuten"), "soc_start": k.get("soc_start"),
            "soc_ankunft": k.get("soc_ankunft"), "titel": ((start_name or "Start") + " → " + (ziel_name or "Ziel"))[:120],
            "fahrzeug": fahrzeug}


PLAN_TIMEOUT = 90          # der Browser bricht nach 100 s ab; der Server muss vorher mit Klartext antworten


def grund(e):
    """Fehlertext aus dem echten Grund (Timeout ist nicht 503 ist nicht 'kein Netz')."""
    import ssl
    r = getattr(e, "reason", None)
    if isinstance(e, (socket.timeout, TimeoutError)) or isinstance(r, (socket.timeout, TimeoutError)):
        return "Routenplaner antwortet gerade zu langsam"
    if isinstance(e, urllib.error.HTTPError) or isinstance(e, RuntimeError) and "antwortet" in str(e):
        code = getattr(e, "code", None) or "".join(ch for ch in str(e) if ch.isdigit())[:3]
        return "Routenplaner antwortet mit Fehler %s" % code if str(code) not in ("502", "503", "504") \
            else "Routenplaner startet gerade neu oder ist ausgelastet"
    if isinstance(r, ssl.SSLError) or isinstance(e, ssl.SSLError):
        return "Verbindung zum Routenplaner unsicher (Zertifikat) – abgebrochen"
    if isinstance(e, (urllib.error.URLError, ConnectionError, OSError)):
        return "Keine Verbindung zum Routenplaner – Internet prüfen"
    return "Routenplaner-Fehler (%s)" % type(e).__name__


# 1.24 PLANER_VERTRAG.md §5: einheitliche Fehler {"ok":false, "code", "fehler"} -> ein Satz fuer den Menschen.
# 1.26: abgeglichen mit dem, was der Planer wirklich sendet (planer@35daccf: werte, fahrzeug_fehlt, nur_mitglieder,
# plan_abgelaufen, methode). fremdes_auto/zu_oft/planer_fehler sendet er (noch) nicht - bleiben als Rueckfall.
PLANER_CODES = ("werte", "fahrzeug_fehlt", "nur_mitglieder", "plan_abgelaufen", "methode")
CODE_TEXT = {"werte": "Die Angaben passen nicht. Bitte Start und Ziel prüfen.",
             "fahrzeug_fehlt": "Kein Fahrzeugprofil im Planer gewählt – bitte in den Einstellungen das Auto wählen.",
             "methode": "Das Cockpit hat den Routenplaner falsch angesprochen – bitte das Cockpit aktualisieren.",
             "nur_mitglieder": "Das Cockpit ist nicht mehr mit dem Routenplaner verbunden. Bitte in den Einstellungen neu verbinden.",
             "fremdes_auto": "Dieses Auto gehört nicht zu deinem Planer-Zugang.",
             "plan_abgelaufen": "Der Plan ist abgelaufen. Bitte neu planen.",
             "zu_oft": "Zu viele Anfragen – bitte eine Minute warten.",
             "planer_fehler": "Der Routenplaner startet gerade neu. Bitte in 30 Sekunden noch einmal."}


def planen(token, body, anfrage=pb._anfrage, warte=None):
    return kurz(planen_roh(token, body, anfrage, warte))


def planen_roh(token, body, anfrage=pb._anfrage, warte=None):
    """POST plan -> Antwort des Planers (voll oder, mit body["ausgabe"]="kompakt", plan-ergebnis/1). Fehler als ValueError mit Klartext."""
    try:
        code, d = anfrage("plan", token, body, timeout=PLAN_TIMEOUT)
        if code in (502, 503, 504):              # Planer startet sanft neu (~1 s Luecke): einmal nach 2 s wiederholen
            (warte or __import__("time").sleep)(2)
            code, d = anfrage("plan", token, body, timeout=PLAN_TIMEOUT)
    except (socket.timeout, TimeoutError):
        raise ValueError("Der Routenplaner hat nach %d s nicht geantwortet – bitte gleich noch einmal versuchen" % PLAN_TIMEOUT)
    except urllib.error.URLError as e:
        if isinstance(getattr(e, "reason", None), (socket.timeout, TimeoutError)):
            raise ValueError("Der Routenplaner hat nach %d s nicht geantwortet – bitte gleich noch einmal versuchen" % PLAN_TIMEOUT)
        raise ValueError("Routenplaner nicht erreichbar – Internetverbindung prüfen")
    if (d or {}).get("code") in CODE_TEXT and code != 200:
        raise ValueError(CODE_TEXT[d["code"]])
    if code == 429:
        raise ValueError("Zu viele Anfragen – bitte eine Minute warten")
    if code in (502, 503, 504):
        raise ValueError("Der Routenplaner wird gerade neu gestartet oder ist ausgelastet (HTTP %d) – bitte in einer Minute erneut" % code)
    if code != 200:
        raise ValueError((d or {}).get("fehler") or "Planer antwortet %s" % code)
    return d or {}


def orte(token, q, anfrage=pb._anfrage):
    q = (q or "").strip()[:120]
    if len(q) < 3:
        return []
    pfad, body = ("ziel-aus-text", {"text": q}) if ("http" in q or "," in q and any(c.isdigit() for c in q)) \
        else ("orte", {"q": q, "limit": 6})
    code, d = anfrage(pfad, token, body)
    if pfad == "ziel-aus-text":
        o = (d or {}).get("ort") if code == 200 else None
        if o:
            return [{"name": o.get("name") or q, "lat": o.get("lat"), "lon": o.get("lon")}]
        code, d = anfrage("orte", token, {"q": q, "limit": 6})
    if code != 200:
        raise ValueError("Ortssuche antwortet %s" % code)
    return [{"name": o.get("name") or o.get("kurz"), "lat": o.get("lat"), "lon": o.get("lon")}
            for o in (d.get("orte") or []) if o.get("lat") is not None][:6]


def an_auto(token, plan, auto="", anfrage=pb._anfrage):
    body = {"plan": plan}
    if auto:
        body["auto"] = auto
    code, d = anfrage("an-auto", token, body)
    if code != 200 or not (d or {}).get("ok"):
        raise ValueError((d or {}).get("fehler") or "Planer antwortet %s" % code)
    return d


def an_auto_plan_id(token, plan_id, auto="", anfrage=pb._anfrage):
    """PLANER_VERTRAG §2a: "ins Auto" uebernimmt GENAU den geplanten Plan (plan_id, 2 h im Planer). 410 -> neu planen."""
    if not re.fullmatch(r"p_[A-Za-z0-9_-]{4,80}", str(plan_id or "")):
        raise ValueError(CODE_TEXT["plan_abgelaufen"])
    body = {"plan_id": plan_id}
    if auto:
        body["auto"] = auto
    code, d = anfrage("an-auto", token, body)
    if code in (404, 410):
        raise ValueError(CODE_TEXT["plan_abgelaufen"])
    if code != 200 or not (d or {}).get("ok"):
        raise ValueError(CODE_TEXT.get((d or {}).get("code")) or (d or {}).get("fehler") or "Planer antwortet %s" % code)
    return d
