# -*- coding: utf-8 -*-
"""1.27.0 (V-4/F-8 "Das Auto ist die Mitte"): Routen gehen ueber das Auto, genau wie in der Handy-App.

Vertrag (Panoptes 0.1.43.36, HandyApiHandler / HandyPlanVorschau / HandyRoute; Handy-App PanoptesApi.kt), alles ueber
POST /api/handy/v1/aktion mit der Handy-Kopplung (Recht "route"), direkt oder ueber die Bruecke:
  {aktion:"plan_vorschau", ziel:{name,lat,lon}|{ort_id}, zwischenziele:[<=5], geometrie}  -> sofort {ok, status:"plant"}
  {aktion:"plan_vorschau_stand"}       -> {ok, status keiner|plant|bereit|fehler, plan_id, ergebnis (plan-ergebnis/1), grund/code}
  {aktion:"route", plan_id:"p_..."}    -> genau diesen Plan ins Auto (am Auto erscheint "Route uebernehmen?"), sofort status "plant"
  {aktion:"route_stand"}               -> {ok, status keiner|plant|bereit|fehler, grund, titel, km}
Das Auto plant mit SEINER Position, seinem Akkustand, Fahrzeug und seinen Lade-Vorlieben und mit seinem eigenen Planer-Schluessel.
Das Cockpit schickt nie eine Position und braucht dafuer keine eigene Planer-Kopplung (ein Geraet = eine Kopplung, QR am Auto).
Die "_stand"-Abfragen zaehlen beim Auto nicht zum Ratenlimit; plan_vorschau hoechstens 10/min (das Auto prueft selbst)."""
import re
import urllib.error

AKTIONEN = ("plan_vorschau", "plan_vorschau_stand", "route", "route_stand")
STATUS = ("keiner", "plant", "bereit", "fehler")
MAX_ZWISCHEN = 5
_ORT_ID = re.compile(r"o_[a-z0-9]{1,32}")
_PLAN_ID = re.compile(r"p_[A-Za-z0-9_-]{4,80}")
_GRUND = re.compile(r"[a-z0-9_]{1,40}")

# Gruende aus dem Vertrag (Auto 0.1.43.36) -> ein Satz. Unbekanntes bekommt einen allgemeinen Satz, nie den rohen Code allein.
GRUND_TEXT = {
    "ort_unbekannt": "Diesen Ort kennt das Auto nicht mehr. Bitte das Ziel neu suchen.",
    "werte": "Die Angaben passen nicht. Bitte das Ziel neu aus der Liste wählen.",
    "zu_viele_zwischenziele": "Höchstens 5 Zwischenstopps.",
    "kein_planer": "Das Auto ist noch nicht mit dem Routenplaner verbunden. Das geht in Panoptes am Auto.",
    "keine_position": "Das Auto kennt seine Position gerade nicht. Bitte später noch einmal.",
    "laeuft_schon": "Das Auto plant schon eine Route. Bitte kurz warten.",
    "zu_oft": "Zu viele Planungen in kurzer Zeit. Bitte eine Minute warten.",
    "netz": "Das Auto erreicht den Routenplaner gerade nicht.",
    "planer_recht_fehlt": "Dem Auto fehlt beim Routenplaner das Recht dafür. Bitte in Panoptes die Verbindung zum Planer erneuern.",
    "planer_fehler": "Der Routenplaner hat einen Fehler gemeldet. Bitte noch einmal.",
    "planer": "Der Routenplaner hat einen Fehler gemeldet. Bitte noch einmal.",
    "planer_alt": "Der Routenplaner ist für die Vorschau zu alt.",
    "zu_gross": "Die Route ist zu groß für die Vorschau. Bitte einen Zwischenstopp setzen.",
    "intern": "Im Auto ist bei der Planung etwas schiefgegangen. Bitte noch einmal.",
    "plan_abgelaufen": "Der Plan ist abgelaufen. Bitte neu berechnen.",
    "plan_unbekannt": "Das Auto kennt diesen Plan nicht (mehr). Bitte neu berechnen.",
    "nicht_erlaubt": "Dieses Gerät darf am Auto keine Routen schicken. In Panoptes unter „Gekoppelte Geräte“ das Recht „Route“ einschalten.",
    "aktion": "Dein Panoptes kann Routen von hier noch nicht annehmen (ab 0.1.43.36). Bitte Panoptes aktualisieren.",
    "nicht_angemeldet": "Die Verbindung zum Auto ist abgelaufen. Bitte „Steuern einrichten“ noch einmal.",
    "ratenlimit": "Zu viele Befehle in kurzer Zeit. Bitte kurz warten.",
    "keine_antwort": "Das Auto antwortet gerade nicht.",
    "plan_zeit_um": "Das Auto hat nach 5 Minuten noch keinen Plan. Bitte noch einmal.",
}


def satz(grund):
    return GRUND_TEXT.get(str(grund or ""), "Das hat nicht geklappt (%s)." % (str(grund)[:40] if grund else "unbekannt"))


def _zahl(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v else None


def ort(o):
    """Ziel/Zwischenziel fuer das Auto: Favorit nur als {ort_id} (das Auto loest auf), sonst Name + Lage. Ungueltig -> None."""
    if not isinstance(o, dict):
        return None
    oid = o.get("ort_id")
    if oid is not None:
        return {"ort_id": oid} if isinstance(oid, str) and _ORT_ID.fullmatch(oid) else None
    lat, lon = _zahl(o.get("lat")), _zahl(o.get("lon"))
    if lat is None or lon is None or not (-90 <= lat <= 90 and -180 <= lon <= 180) or (lat == 0 and lon == 0):
        return None
    r = {"lat": round(float(lat), 6), "lon": round(float(lon), 6)}
    n = re.sub(r"[\x00-\x1f]", " ", str(o.get("name") or "")).strip()[:80]
    if n:
        r = dict({"name": n}, **r)
    return r


def plan_vorschau_body(ziel, zwischen=None, geometrie="kurz"):
    """-> Rumpf fuer plan_vorschau; ValueError mit Satz bei falschen Angaben. Nie eine Position des Cockpits."""
    z = ort(ziel)
    if not z:
        raise ValueError("Bitte ein Ziel aus der Liste wählen.")
    zw = list(zwischen or [])
    if len(zw) > MAX_ZWISCHEN:
        raise ValueError(GRUND_TEXT["zu_viele_zwischenziele"])
    zz = [ort(x) for x in zw]
    if any(x is None for x in zz):
        raise ValueError("Bitte jeden Zwischenstopp aus der Liste wählen oder entfernen.")
    b = {"aktion": "plan_vorschau", "ziel": z, "geometrie": geometrie if geometrie in ("keine", "kurz", "voll") else "kurz"}
    if zz:
        b["zwischenziele"] = zz
    return b


def route_ziel_body(ziel, zwischen=None):
    """Weg A (wie PanoptesApi.route in der Handy-App): ohne Vorschau, das Auto plant selbst und fragt am Display
    "Route uebernehmen?". Rueckfall, wenn das Auto plan_vorschau nicht kennt ("aktion") oder der Planer zu alt ist ("planer_alt")."""
    b = plan_vorschau_body(ziel, zwischen)
    b.pop("geometrie", None)
    b["aktion"] = "route"
    return b


def favoriten(url, jwt, http=None):
    """Favoriten des Autos (GET /api/orte, Kern 0.1.38.10, Recht "route"): nur Kennung und Name, nie Koordinaten.
    -> [{ort_id, name}] oder None (aelteres Panoptes, Recht aus, keine Verbindung -> keine Favoriten-Knoepfe)."""
    if http is None:
        from panoptes_source import _http as http
    if not jwt or not url:
        return None
    try:
        d = http(url.rstrip("/") + "/api/orte", None, jwt=jwt)
    except Exception:
        return None
    if not isinstance(d, dict) or d.get("_status") or not isinstance(d.get("liste"), list):
        return None
    out = []
    for o in d["liste"][:50]:
        if not isinstance(o, dict) or not isinstance(o.get("id"), str) or not _ORT_ID.fullmatch(o["id"]):
            continue
        e = o.get("eigenschaften") if isinstance(o.get("eigenschaften"), dict) else {}
        if e.get("favorit") is False:
            continue
        n = re.sub(r"[\x00-\x1f<>]", " ", str(o.get("name") or "")).strip()[:60] or "Favorit"
        out.append({"ort_id": o["id"], "name": n})
    return out


def route_body(plan_id):
    if not isinstance(plan_id, str) or not _PLAN_ID.fullmatch(plan_id):
        raise ValueError(GRUND_TEXT["plan_abgelaufen"])
    return {"aktion": "route", "plan_id": plan_id}


def frage(url, jwt, body, http=None):
    """Eine Routen-Aktion am Auto -> geprueftes {ok, status, ...} oder {ok:False, grund}. Nur die vier Routen-Aktionen."""
    if http is None:
        from panoptes_source import _http as http
    from panoptes_source import NichtAngemeldet
    if not isinstance(body, dict) or body.get("aktion") not in AKTIONEN:
        return {"ok": False, "grund": "nicht_erlaubt"}
    if not jwt or not url:
        return {"ok": False, "grund": "nicht_angemeldet"}
    try:
        d = http(url.rstrip("/") + "/api/handy/v1/aktion", body, jwt=jwt)
    except NichtAngemeldet:
        return {"ok": False, "grund": "nicht_angemeldet"}
    except urllib.error.HTTPError as e:
        return {"ok": False, "grund": {404: "aktion", 429: "ratenlimit"}.get(e.code, "keine_antwort")}
    except Exception:
        return {"ok": False, "grund": "keine_antwort"}
    if not isinstance(d, dict):
        return {"ok": False, "grund": "keine_antwort"}
    if d.get("ok") is not True:
        g = d.get("grund") or d.get("code") or d.get("fehler") or ("nicht_erlaubt" if d.get("_status") == 403 else "")
        g = str(g or "unbekannt")
        return {"ok": False, "grund": g if _GRUND.fullmatch(g) else "unbekannt"}
    r = {"ok": True, "status": d.get("status") if d.get("status") in STATUS else "plant"}
    g = d.get("grund") or d.get("code")
    if isinstance(g, str) and _GRUND.fullmatch(g):
        r["grund"] = g
    pid = d.get("plan_id")
    if isinstance(pid, str) and _PLAN_ID.fullmatch(pid):
        r["plan_id"] = pid
    if isinstance(d.get("ergebnis"), dict):
        r["ergebnis"] = d["ergebnis"]
    t = d.get("titel")
    if isinstance(t, str) and t.strip():
        r["titel"] = re.sub(r"[\x00-\x1f<>]", " ", t).strip()[:120]
    if _zahl(d.get("km")) is not None:
        r["km"] = round(float(d["km"]), 1)
    return r
