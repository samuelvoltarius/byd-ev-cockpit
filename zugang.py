"""Zugangsschutz fuer den Cockpit-Webserver (Rundgang 08.12., F-1).

Bisher pruefte der Server nur bei POST den Origin und liess Anfragen ohne Origin durch;
GET (Position, Fahrtenbuch) war fuer jeden offen, der den Server erreicht - auch fuer
eine fremde Webseite per DNS-Rebinding und im Heimnetz-Modus fuer jedes Geraet.

Jetzt drei Schichten, jede fuer sich testbar:

1. Host-Kopf: nur bekannte Namen (localhost, IP-Adressen, der eigene Rechnername und
   ausdruecklich eingetragene Zusatznamen). Ein fremder Name = DNS-Rebinding -> 421.
2. Herkunft: Browser-Anfragen, die eine fremde Seite ausloest (Sec-Fetch-Site
   cross-site/same-site, fremder Origin oder Referer), werden abgelehnt -> kein CSRF.
3. Zugangsschluessel: Zufallswert in ``<Einstellungsordner>/zugang.key`` (einmal erzeugt,
   bleibt ueber Neustarts). Der Browser traegt ihn als Cookie (HttpOnly, SameSite=Strict);
   Programme schicken ihn im Kopf ``X-EVC-Zugang``. Ohne Schluessel weder Daten noch Steuerung.

Wie der Browser an den Schluessel kommt:
- Das Programm oeffnet den Browser mit ``?zugang=<schluessel>``; der Server setzt das Cookie
  und leitet sofort auf dieselbe Adresse ohne Schluessel weiter.
- Am selben Rechner (Verbindung von 127.0.0.1/::1 auf Host localhost/127.0.0.1) bekommt ein
  vom Menschen getippter oder per Lesezeichen geoeffneter Seitenaufruf (Sec-Fetch-Site: none,
  navigate, document) das Cookie ebenfalls - sonst waere jedes Lesezeichen kaputt. Eine fremde
  Webseite kann diese Kopfzeilen nicht erzeugen (ihre Aufrufe sind immer cross-site).
- Andere Geraete (Heimnetz-Modus) brauchen den Link/QR-Code mit Schluessel aus dem Cockpit
  oder geben den Schluessel auf der Anmeldeseite ein. Fehlversuche werden gebremst.
"""

import hmac
import html as _html
import ipaddress
import os
import secrets
import socket
import threading
import time
import urllib.parse
from pathlib import Path

DATEI = "zugang.key"
PARAM = "zugang"
KOPF = "X-EVC-Zugang"

# Ohne Schluessel erreichbar: nur Dateien ohne persoenliche Daten und die Anmeldeseite.
OFFEN_PRAEFIX = ("/static/",)
OFFEN = {"/favicon.ico", "/apple-touch-icon.png"}
# Rueckweg von der Home-Assistant-Anmeldung: kommt als Seitenaufruf von der HA-Seite (cross-site,
# ohne SameSite=Strict-Cookie). Geschuetzt durch den einmaligen, 10 Minuten gueltigen ``state``.
RUECKWEGE = {"/ha/callback"}


def cookie_name(port):
    # Cookies gelten pro Rechnername, nicht pro Port: zwei Cockpits (z. B. Testlauf) duerfen sich nicht stoeren
    return "evc_zugang_%d" % int(port)


def schluessel_laden(ordner):
    """Liest den Zugangsschluessel oder legt ihn einmal an (Datei nur fuer den eigenen Benutzer)."""
    f = Path(ordner) / DATEI
    try:
        s = f.read_text(encoding="utf-8").strip()
        if len(s) >= 24:
            return s
    except OSError:
        pass
    s = secrets.token_urlsafe(24)
    schluessel_ablegen(ordner, s)
    return s


def schluessel_ablegen(ordner, s):
    """Schreibt den Schluessel, wenn noch keiner da ist (Datei nur fuer den eigenen Benutzer)."""
    f = Path(ordner) / DATEI
    if f.exists() and f.stat().st_size >= 24:
        return
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name("%s.%d.neu" % (DATEI, os.getpid()))
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as h:
        h.write(s)
    os.replace(tmp, f)


def gleich(a, b):
    return bool(a) and bool(b) and hmac.compare_digest(str(a).encode("utf-8"), str(b).encode("utf-8"))


def host_name(host):
    """'Name:Port' -> 'name'; '[::1]:8099' -> '::1'."""
    host = (host or "").strip().lower()
    if not host:
        return ""
    if host.startswith("["):
        return host[1:host.find("]")] if "]" in host else ""
    if host.count(":") == 1:
        host = host.split(":", 1)[0]
    return host.rstrip(".")


def _ip(name):
    try:
        return ipaddress.ip_address(name)
    except ValueError:
        return None


def eigene_namen():
    try:
        n = socket.gethostname().strip().lower().rstrip(".")
    except Exception:
        return set()
    if not n:
        return set()
    kurz = n.split(".", 1)[0]
    return {n, kurz, kurz + ".local", kurz + ".lan", kurz + ".home", kurz + ".fritz.box"}


def host_erlaubt(host, zusatz=()):
    """True, wenn der Host-Kopf zu diesem Cockpit gehoeren kann. IP-Adressen sind immer erlaubt
    (DNS-Rebinding braucht einen Namen), Namen nur localhost, der eigene Rechnername und Zusatznamen."""
    n = host_name(host)
    if not n:
        return False
    if n == "localhost" or n.endswith(".localhost") or _ip(n) is not None:
        return True
    eigen = eigene_namen()
    erlaubt = eigen | {str(z).strip().lower().rstrip(".") for z in (zusatz or ()) if str(z).strip()}
    if n in erlaubt:
        return True
    # Tailscale-Name dieses Rechners (rechner.tailXXXX.ts.net): Tailscale loest ihn nur auf 100.x-Adressen auf,
    # ein fremder Name kann darueber nicht auf 127.0.0.1 umgebogen werden.
    teile = n.split(".")
    return len(teile) == 4 and teile[2:] == ["ts", "net"] and teile[0] in eigen


def host_lokal(host):
    n = host_name(host)
    if n == "localhost" or n.endswith(".localhost"):
        return True
    ip = _ip(n)
    return bool(ip and ip.is_loopback)


def client_lokal(adresse):
    ip = _ip(str(adresse or "").split("%", 1)[0])
    if ip is None:
        return False
    if getattr(ip, "ipv4_mapped", None):
        ip = ip.ipv4_mapped
    return ip.is_loopback


def _gleiche_herkunft(url, host):
    try:
        t = urllib.parse.urlsplit(url)
    except ValueError:
        return False
    return t.scheme in ("http", "https") and bool(t.netloc) and t.netloc.lower() == (host or "").strip().lower()


def herkunft_ok(headers):
    """False, wenn eine fremde Seite die Anfrage ausgeloest hat (CSRF)."""
    site = (headers.get("Sec-Fetch-Site") or "").lower()
    if site and site not in ("same-origin", "none"):
        return False
    host = headers.get("Host") or ""
    origin = headers.get("Origin")
    if origin:
        if origin == "null" or not _gleiche_herkunft(origin, host):
            return False
    ref = headers.get("Referer")
    if ref and not _gleiche_herkunft(ref, host):
        return False
    return True


def cookie_wert(headers, name):
    for teil in (headers.get("Cookie") or "").split(";"):
        k, _, v = teil.strip().partition("=")
        if k == name:
            return v.strip()
    return ""


def angemeldet(headers, schluessel, port):
    return gleich(cookie_wert(headers, cookie_name(port)), schluessel) or gleich(headers.get(KOPF), schluessel)


def selbst_geoeffnet(headers, client_ip):
    """Seitenaufruf durch den Menschen am selben Rechner (getippt, Lesezeichen)?"""
    if not (client_lokal(client_ip) and host_lokal(headers.get("Host"))):
        return False
    return ((headers.get("Sec-Fetch-Site") or "").lower() == "none"
            and (headers.get("Sec-Fetch-Mode") or "").lower() == "navigate"
            and (headers.get("Sec-Fetch-Dest") or "").lower() == "document"
            and herkunft_ok(headers))


def set_cookie(schluessel, port):
    return "%s=%s; Path=/; HttpOnly; SameSite=Strict; Max-Age=31536000" % (cookie_name(port), schluessel)


def link(basis, schluessel):
    return "%s/?%s=%s" % (str(basis).rstrip("/"), PARAM, urllib.parse.quote(schluessel, safe=""))


def ohne_param(pfad):
    """Entfernt ?zugang=... aus der Adresse (Weiterleitung nach dem Setzen des Cookies)."""
    u = urllib.parse.urlsplit(pfad)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(u.query, keep_blank_values=True) if k != PARAM]
    return urllib.parse.urlunsplit(("", "", u.path or "/", urllib.parse.urlencode(q), ""))


class Bremse:
    """Fehlversuche auf der Anmeldeseite: hoechstens ``max_fehler`` je ``fenster`` Sekunden und Adresse."""

    def __init__(self, max_fehler=5, fenster=300):
        self.max, self.fenster = max_fehler, fenster
        self._d = {}
        self._lock = threading.Lock()

    def gesperrt(self, ip, jetzt=None):
        jetzt = time.time() if jetzt is None else jetzt
        with self._lock:
            liste = [t for t in self._d.get(ip, []) if jetzt - t < self.fenster]
            if liste:
                self._d[ip] = liste
            else:
                self._d.pop(ip, None)
            return len(liste) >= self.max

    def fehler(self, ip, jetzt=None):
        with self._lock:
            self._d.setdefault(ip, []).append(time.time() if jetzt is None else jetzt)


def anmelde_seite(fehler=""):
    f = ('<p class=f>%s</p>' % _html.escape(fehler)) if fehler else ""
    return ("""<!doctype html><html lang=de><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>EV-Cockpit – Zugang</title><style>body{font:18px system-ui,sans-serif;background:#071A2B;color:#EAF6F8;margin:0;padding:32px;line-height:1.5}
main{max-width:560px;margin:auto}h1{font-size:26px}input{font:18px monospace;width:100%;box-sizing:border-box;padding:12px;border-radius:10px;border:1px solid #1F4256;background:#133248;color:#EAF6F8}
button{margin-top:14px;font:600 18px system-ui;padding:12px 22px;min-height:48px;border-radius:10px;border:0;background:#5FD6E6;color:#071A2B;cursor:pointer}
.f{color:#FF8A6B}small{color:#A9C7CE;font-size:16px}</style></head><body><main>
<h1>EV-Cockpit – Zugang</h1>
<p>Dieses Gerät ist für dein Cockpit noch nicht freigegeben.</p>
<p>Öffne das Cockpit am PC und scanne dort unter <b>Einstellungen</b> den QR-Code „Auf Tablet/Handy öffnen“ –
oder trage hier den Zugangsschlüssel ein. Er steht auch im schwarzen Fenster des Cockpits.</p>
__FEHLER__<form method=post action="/zugang"><label>Zugangsschlüssel<br><input name=zugang autocomplete=off autocapitalize=off spellcheck=false required></label>
<button type=submit>Freigeben</button></form>
<p><small>Am PC selbst öffnet sich das Cockpit ohne Schlüssel: im Browser <code>http://127.0.0.1:…</code> eingeben.</small></p>
</main></body></html>""".replace("__FEHLER__", f))
