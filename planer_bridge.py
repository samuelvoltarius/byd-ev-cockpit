"""Freiwillige Anbindung an den Routenplaner der BYD-Community (https://byd.serveone.at/ev/).

Was passiert (nur mit Haekchen im Assistenten und dem persoenlichen Planer-Link):
  - Ladestand melden: der Planer fuellt damit den Start-Ladestand vor. Gespeichert wird dort
    nur der letzte Wert, kein Verlauf, kein Ort.
  - Fahrten auswerten (eigenes Haekchen): Fahrten bleiben auf DIESEM Rechner. Fuer jede Fahrt
    fragt das Cockpit beim Planer nur den Modellwert ab (dort wird nichts gespeichert), rechnet
    daraus selbst den Korrekturfaktor und schickt nur diesen Faktor (Vorgabe: kein Fahrtenbuch
    auf dem Server).
Ist Panoptes im Auto gekoppelt, meldet NUR Panoptes Ladestand und Faktor (je Auto eine Quelle,
sonst flackert der Ladestand bzw. Fahrten zaehlen doppelt). Das Cockpit liest dann nur.
Jede Meldung traegt die kurze Zufalls-Kennung `auto` (nie die VIN).
Der Schluessel aus dem Link bleibt auf diesem Rechner und geht nur als Kopfzeile an den Planer.
"""
import json
import re
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request

BASIS = "https://byd.serveone.at/ev/"
UA = "ev-cockpit"
_TOKEN = re.compile(r"(?:[#&?]z=)?\b([0-9a-f]{32})\b")


def token_aus_link(text):
    """Persoenlicher Link (…/ev/#z=<32 hex>) oder nackter Schluessel -> Schluessel bzw. ''."""
    m = _TOKEN.search((text or "").strip().lower())
    return m.group(1) if m else ""


def neue_auto_kennung():
    """Kurze Zufalls-Kennung je Fahrzeug fuer das Planer-Feld `auto` (nie VIN oder VIN-Hash)."""
    return "evc-" + secrets.token_hex(4)


def panoptes_meldet(cfg):
    """True, wenn Panoptes im Auto gekoppelt ist - dann meldet Panoptes selbst an den Planer.
    Nach dem Koppeln ist der Code verbraucht und nur der JWT bleibt; beides zaehlt."""
    return bool(cfg.get("panoptes") and cfg.get("panoptes_url") and (cfg.get("panoptes_code") or cfg.get("panoptes_jwt")))


# Geraete-Schluessel (Vertrag §6) liegen als "g:<64 hex>" im selben Feld wie der alte Mitglieds-Schluessel.
GERAET = "g:"


def ist_geraet(token):
    return bool(token) and token.startswith(GERAET)


def oeffnen_url(token):
    if ist_geraet(token):
        return BASIS                       # Geraete-Schluessel meldet keinen Browser an
    return BASIS + ("#z=" + token if token else "")


def _anfrage(pfad, token, daten=None, timeout=12):
    req = urllib.request.Request(
        BASIS + "api/" + pfad, method="POST" if daten is not None else "GET",
        data=json.dumps(daten).encode("utf-8") if daten is not None else None,
        headers={("X-Geraete-Token" if ist_geraet(token) else "X-Member-Token"): (token[len(GERAET):] if ist_geraet(token) else token),
                 "Content-Type": "application/json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8") or "{}")
        except Exception:
            return e.code, {}


# ---- Mit dem Routenplaner verbinden ohne Abtippen (Vertrag §6). Code + Link anzeigen, Mensch erlaubt auf /ev/verbinden,
# das Cockpit holt den Schluessel einmal ab. pollId ist ein Abholrecht: bleibt im Prozess, nie in Datei/Log/Browser.
def geraet_start(name, anfrage=_anfrage):
    code, d = anfrage("geraet/start", "", {"geraet": (name or "EV-Cockpit")[:40], "typ": "cockpit"})
    if code != 200 or not d.get("ok") or not re.fullmatch(r"[0-9a-f]{32}", str(d.get("pollId") or "")):
        raise RuntimeError("Planer antwortet %s" % code)
    link = str(d.get("link") or "")
    return {"code": str(d.get("code_anzeige") or d.get("code") or ""), "pollId": d["pollId"],
            "link": ("https://byd.serveone.at" + link) if link.startswith("/ev/verbinden") else BASIS,
            "ablauf_s": int(d.get("ablauf_s") or 600)}


def geraet_abholen(poll_id, anfrage=_anfrage):
    """-> {status: wartet|erlaubt|abgelehnt|abgelaufen|fehler, token?}. Bei erlaubt: token = "g:<schluessel>" (einmalig)."""
    code, d = anfrage("geraet/abholen?pollId=" + poll_id, "")
    if code == 200 and re.fullmatch(r"[0-9a-f]{64}", str(d.get("schluessel") or "")):
        return {"status": "erlaubt", "token": GERAET + d["schluessel"], "name": str(d.get("name") or "")}
    return {"status": {202: "wartet", 403: "abgelehnt", 410: "abgelaufen"}.get(code, "fehler")}


def kopplung_angebot_abholen(token, anfrage=_anfrage):
    """Panoptes 0.1.43.28 "Alles verbinden": Hat das Auto DESSELBEN Planer-Kontos einen Einmal-Code fuer das Cockpit
    abgelegt, gibt der Planer ihn genau einmal heraus. -> {code, adresse} oder None. Das Konto prueft der Planer am
    Schluessel; der Code ist ein normaler Panoptes-Kopplungs-Code (Art cockpit), 10 min gueltig, nie gespeichert."""
    if not token:
        return None
    code, d = anfrage("kopplung-angebot/abholen", token, {})
    c = str(d.get("code") or "") if code == 200 and isinstance(d, dict) else ""
    if not re.fullmatch(r"[A-Z2-9]{8}", c):
        return None
    adr = str(d.get("adresse") or "")
    m = re.fullmatch(r"(https?://[A-Za-z0-9.\-\[\]:]{1,120})/?", adr)
    return {"code": c, "adresse": m.group(1) if m else ""}


ANGEBOT_SCHNELL_S = 30 * 60     # so lange nach Start bzw. neuem Planer-Konto jede Minute
ANGEBOT_TAKT_S = (60, 20 * 60)  # danach nur noch alle 20 min (Community-Nutzer ohne Panoptes: ~70 statt 1440 Anfragen/Tag)


def angebot_wartezeit(seit_s):
    """Sekunden bis zur naechsten Nachfrage, abhaengig von der Zeit seit Start bzw. seit dem neuen Planer-Konto."""
    return ANGEBOT_TAKT_S[0] if seit_s < ANGEBOT_SCHNELL_S else ANGEBOT_TAKT_S[1]


def angebot_uebernehmen(cfg, angebot):
    """Welche Felder das Cockpit aus einem Angebot setzt (oder None): nur, wenn es noch NICHT mit Panoptes gekoppelt ist
    und eine Adresse kennt (aus dem Angebot oder schon eingetragen). Der Code wird wie ein eingetippter behandelt:
    beim ersten Abruf gegen den Kopplungs-JWT getauscht und danach geloescht."""
    if not angebot or panoptes_meldet(cfg):
        return None
    url = angebot.get("adresse") or str(cfg.get("panoptes_url") or "")
    if not re.fullmatch(r"https?://[^/#?\s]+", url):
        return None
    return {"panoptes": True, "panoptes_url": url, "panoptes_code": angebot["code"], "panoptes_jwt": ""}


def pruefe_token(token, anfrage=_anfrage):
    """True, wenn der Planer den Schluessel als Mitglied anerkennt (die Fahrzeugliste allein
    ist oeffentlich und sagt darueber nichts)."""
    code, _ = anfrage("mein-soc", token)
    return code == 200


def fahrzeuge(token, anfrage=_anfrage):
    """Profilnamen aus dem Planer (allgemeine + eigene)."""
    code, d = anfrage("fahrzeuge", token)
    if code != 200:
        raise RuntimeError("Planer antwortet %s" % code)
    liste = d if isinstance(d, list) else (d.get("fahrzeuge") or [])
    return [{"name": f.get("name"), "akku_kwh": f.get("akku_kwh"), "eigen": bool(f.get("eigen"))}
            for f in liste if f.get("name")]


def passendes_profil(profile, modell, akku_kwh):
    """Profil, das zum Cockpit-Modell passt (Modellname + Akkugroesse), sonst ''."""
    w = [x for x in re.split(r"[^a-z0-9]+", (modell or "").lower()) if x and x != "byd"]
    best, punkte = "", 0.0
    for p in profile:
        n = (p["name"] or "").lower()
        t = sum(1 for x in w if x in n)
        if not t:
            continue
        a = p.get("akku_kwh") or 0
        s = t - (abs(a - akku_kwh) / 10.0 if akku_kwh and a else 0.5)
        if s > punkte:
            best, punkte = p["name"], s
    return best


class Fahrtenschreiber:
    """Erkennt Fahrten aus aufeinanderfolgenden Abfragen (Kilometerstand, Ladestand, Laden).

    Start: der Kilometerstand steigt. Ende: zwei Abfragen ohne neuen Kilometer, oder 10 min
    Stillstand. Zeitpunkte jeweils in der Mitte zwischen zwei Abfragen (die Abfrage kommt nur
    alle paar Minuten). Faellt waehrenddessen Laden an, wird die Fahrt verworfen.
    """
    MIN_KM = 15.0
    MIN_MIN = 10.0
    STILL_S = 600

    def __init__(self):
        self.letzte = None      # (t, km, soc)
        self.fahrt = None
        self.still = 0

    def neu(self, t, km, soc, laedt, temp=None):
        """Eine Abfrage einspeisen; liefert eine fertige Fahrt (dict) oder None."""
        if km is None or soc is None:
            return None
        km, soc = float(km), float(soc)
        alt, self.letzte = self.letzte, (t, km, soc)
        if alt is None:
            return None
        t0, km0, soc0 = alt
        if self.fahrt is None:
            if km > km0 + 0.5 and not laedt:
                self.fahrt = {"start_t": (t0 + t) / 2.0, "start_km": km0, "start_soc": soc0,
                              "bewegt_t": t, "ende_t": t, "temps": [], "geladen": False}
                if temp is not None:
                    self.fahrt["temps"].append(float(temp))
            return None
        f = self.fahrt
        if laedt or soc > f["start_soc"] + 0.5:
            f["geladen"] = True
        if temp is not None:
            f["temps"].append(float(temp))
        if km > km0 + 0.05:
            f["bewegt_t"], self.still = t, 0
            return None
        self.still += 1
        if self.still == 1:
            f["ende_t"] = (f["bewegt_t"] + t) / 2.0
        if self.still >= 2 or t - f["bewegt_t"] >= self.STILL_S:
            return self._abschluss(km, soc)
        return None

    def _abschluss(self, km, soc):
        f, self.fahrt, self.still = self.fahrt, None, 0
        strecke = km - f["start_km"]
        dauer = (f["ende_t"] - f["start_t"]) / 60.0
        if f["geladen"] or strecke < self.MIN_KM or dauer < self.MIN_MIN or soc >= f["start_soc"]:
            return None
        temps = sorted(f["temps"])
        aus = {"km": round(strecke, 1), "dauer_min": round(dauer), "soc_start": f["start_soc"],
               "soc_ende": soc}
        if temps:
            aus["temp_c"] = temps[len(temps) // 2]
        return aus


SCHRUMPF_K = 4.0
FAKTOR_MIN, FAKTOR_MAX = 0.70, 1.40


PLAUS_MIN, PLAUS_MAX = 0.4, 2.5


def verhaeltnis_aus(fahrt):
    """Gemessene Batterie-kWh / Modell-kWh, auf 4 Stellen - oder None (unvollstaendig, geladen, ausserhalb 0,4-2,5).
    Gleiche Regel wie das gemeinsame Kartenmodul panoptes-karte (verhaeltnis), geprueft gegen dessen Pruefdaten.
    fahrt: {modell_kwh, kwh} oder {modell_kwh, akku_kwh, soc_start, soc_ende}."""
    try:
        modell = float(fahrt.get("modell_kwh") or 0)
        if modell <= 0:
            return None
        if fahrt.get("kwh") is not None:
            kwh = float(fahrt["kwh"])
        else:
            kwh = float(fahrt["akku_kwh"]) * (float(fahrt["soc_start"]) - float(fahrt["soc_ende"])) / 100.0
    except (TypeError, ValueError, KeyError):
        return None
    v = kwh / modell
    return round(v, 4) if PLAUS_MIN <= v <= PLAUS_MAX else None


def faktor_aus(verhaeltnisse):
    """Median der Verhaeltnisse gemessen/Modell, bei wenigen Fahrten zu 1.0 hin gezogen (wie im Planer)."""
    if not verhaeltnisse:
        return 1.0
    v = sorted(verhaeltnisse)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0
    return max(FAKTOR_MIN, min(FAKTOR_MAX, 1.0 + (med - 1.0) * (n / (n + SCHRUMPF_K))))


class Bruecke:
    """Haelt den Zustand fuer Cockpit-Thread und Anzeige. `speicher` = (laden, speichern) fuer die
    lokalen Verhaeltnisse je Profil (bleiben auf diesem Rechner)."""
    SOC_TAKT_S = 900
    MAX_JE_PROFIL = 200

    def __init__(self, anfrage=_anfrage, uhr=time.time, speicher=None):
        self.anfrage, self.uhr = anfrage, uhr
        self.laden, self.speichern = speicher or ((lambda: {}), (lambda d: None))
        self.schreiber = Fahrtenschreiber()
        self.soc_gesendet = None
        self.soc_t = 0.0
        self.status = {"soc": None, "soc_t": None, "fahrten": 0, "fahrt_letzte": None, "fehler": ""}

    def nach_abfrage(self, cfg, st):
        token = cfg.get("planer_token") or ""
        if not (cfg.get("planer") and token):
            return
        if panoptes_meldet(cfg):
            self.status["panoptes"] = True      # Panoptes meldet selbst - hier nur lesen
            return
        self.status["panoptes"] = False
        auto = cfg.get("planer_auto") or ""
        jetzt = self.uhr()
        soc = st.get("soc")
        if st.get("online") == "ON" and soc is not None and (
                self.soc_gesendet is None or abs(float(soc) - self.soc_gesendet) >= 1
                or jetzt - self.soc_t >= self.SOC_TAKT_S):
            daten = {"soc": float(soc), "quelle": "ev-cockpit"}
            if auto:
                daten["auto"] = auto
            name = str(cfg.get("model") or "").strip()[:30]
            if name:
                daten["auto_name"] = name          # Anzeigename im Planer ("Meine Autos"), nie VIN
            code, d = self.anfrage("mein-soc", token, daten)
            if code == 200:
                self.soc_gesendet, self.soc_t = float(soc), jetzt
                self.status.update({"soc": float(soc), "soc_t": jetzt, "fehler": ""})
            else:
                self.status["fehler"] = d.get("fehler") or ("Planer antwortet %s" % code)
        fahrt = self.schreiber.neu(jetzt, st.get("odometer"), soc, st.get("charging") == "ON",
                                   st.get("temp_out"))
        if fahrt and cfg.get("planer_fahrten") and cfg.get("planer_fahrzeug"):
            self._fahrt_auswerten(token, cfg["planer_fahrzeug"], fahrt, jetzt, auto)

    def _fahrt_auswerten(self, token, profil, fahrt, jetzt, auto=""):
        # 1. Modellwert holen (der Planer speichert nichts). Nur was das Modell braucht -
        #    der Ladestand vorher/nachher bleibt hier.
        frage = {k: fahrt[k] for k in ("km", "dauer_min", "temp_c") if k in fahrt}
        code, m = self.anfrage("modell-verbrauch", token, dict(frage, fahrzeug=profil))
        if code != 200 or not m.get("ok"):
            self.status["fehler"] = "Fahrt nicht ausgewertet: %s" % (m.get("fehler") or code)
            return
        verh = verhaeltnis_aus({"modell_kwh": m.get("modell_kwh"), "akku_kwh": m.get("akku_kwh"),
                                "soc_start": fahrt["soc_start"], "soc_ende": fahrt["soc_ende"]})
        if verh is None:
            self.status["fehler"] = "Fahrt unplausibel - nicht gezaehlt"
            return
        kwh = (m.get("akku_kwh") or 0) * (fahrt["soc_start"] - fahrt["soc_ende"]) / 100.0
        # 2. lokal merken (nur Verhaeltnisse, keine Fahrtdaten) und Faktor rechnen
        alle = self.laden() or {}
        liste = (alle.get(profil) or [])[-(self.MAX_JE_PROFIL - 1):] + [verh]
        alle[profil] = liste
        self.speichern(alle)
        f = faktor_aus(liste)
        # 3. nur den fertigen Faktor senden
        daten = {"fahrzeug": profil, "faktor": round(f, 3), "fahrten": len(liste), "quelle": "ev-cockpit"}
        if auto:
            daten["auto"] = auto
        code, d = self.anfrage("mein-faktor", token, daten)
        if code == 200 and d.get("ok"):
            self.status["fahrten"] = len(liste)
            self.status["fahrt_letzte"] = {"km": fahrt["km"], "kwh_100km": round(kwh / fahrt["km"] * 100, 1),
                                           "faktor": round(f, 3), "t": jetzt}
            self.status["fehler"] = ""
        else:
            self.status["fehler"] = "Faktor nicht uebernommen: %s" % (d.get("fehler") or code)


STATUS_TEXT = {"angenommen": "im Auto angekommen", "navigation": "Navigation läuft", "abgelehnt": "im Auto abgelehnt"}


def route_kurz(token, auto="", anfrage=_anfrage):
    """Bereitliegende Route + Rueckmeldung aus dem Auto, fuer die Cockpit-Startseite (liest nur).
    -> None (keine Route) oder {titel, km, minuten, stopps, soc_ankunft, erstellt, abgeholt, status, stopp}"""
    q = "?auto=" + urllib.parse.quote(auto) if auto else ""
    code, d = anfrage("meine-route" + q, token)
    if code != 200:
        raise RuntimeError("Planer antwortet %s" % code)
    plan = d.get("plan")
    if not plan:
        return None
    st = plan.get("status") or {}
    if not st:
        c2, s2 = anfrage("auto-status" + q, token)
        st = (s2.get("status") or {}) if c2 == 200 else {}
    stopps = plan.get("stopps") or []
    preise = [s.get("preis") for s in stopps]
    kosten = round(sum(preise), 2) if stopps and all(isinstance(p, (int, float)) for p in preise) else None
    return {"titel": plan.get("titel") or "", "km": plan.get("km"), "minuten": plan.get("minuten"), "kosten": kosten,
            "stopps": len(stopps), "soc_ankunft": plan.get("soc_ankunft"), "erstellt": plan.get("erstellt"),
            "abgeholt": bool(plan.get("schon_abgeholt")),
            "status": STATUS_TEXT.get(st.get("status"), ""), "stopp": st.get("stopp")}


# ---- Meine Ladekarten (Vertrag API_FUER_SURFMATE.md 3d). Gespeichert wird beim Planer nur, WELCHE Karten
# jemand hat - keine Ladevorgaenge. Die Liste ist dieselbe wie auf /ev/ mit Login (und spaeter in Panoptes).
MAX_KARTEN = 30


def tarife(anfrage=_anfrage):
    """Oeffentliche Tarifliste des Planers: [{id, msp, name, ist_adhoc}], nach Anbieter sortiert."""
    code, d = anfrage("tarife", "")
    if code != 200:
        raise RuntimeError("Planer antwortet %s" % code)
    liste = d.get("tarife") if isinstance(d, dict) else d
    aus = [{"id": int(t["id"]), "msp": str(t.get("msp") or ""), "name": str(t.get("name") or ""),
            "ist_adhoc": bool(t.get("ist_adhoc"))} for t in (liste or []) if isinstance(t, dict) and "id" in t]
    return sorted(aus, key=lambda t: (t["ist_adhoc"], t["msp"].lower(), t["name"].lower()))


def meine_karten(token, anfrage=_anfrage):
    """-> Liste der Tarif-IDs des Mitglieds, oder None, solange der Planer das noch nicht kann (404)."""
    code, d = anfrage("meine-karten", token)
    if code == 404:
        return None
    if code != 200:
        raise RuntimeError("Planer antwortet %s" % code)
    return [int(k["tarif_id"]) for k in (d.get("karten") or []) if isinstance(k, dict) and "tarif_id" in k]


def setze_karten(token, ids, anfrage=_anfrage):
    """Ersetzt die Kartenliste beim Planer; liest sie danach zurueck (Planer laesst unbekannte IDs still fallen)."""
    sauber = []
    for i in ids or []:
        if isinstance(i, bool):
            continue
        try:
            i = int(i)
        except (TypeError, ValueError):
            continue
        if i > 0 and i not in sauber:
            sauber.append(i)
    if len(sauber) > MAX_KARTEN:
        raise ValueError("Höchstens %d Ladekarten" % MAX_KARTEN)
    code, d = anfrage("meine-karten", token, {"karten": sauber})
    if code == 404:
        raise RuntimeError("Der Planer kann Ladekarten noch nicht speichern")
    if code != 200:
        raise RuntimeError(d.get("fehler") or ("Planer antwortet %s" % code))
    return meine_karten(token, anfrage=anfrage)
