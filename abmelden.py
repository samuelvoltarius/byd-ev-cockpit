"""Abmelden: alles entfernen, was das Cockpit auf diesem Rechner angelegt hat (1.30).

Geloescht werden nur Dateien, die das Cockpit selbst schreibt - was der Nutzer sonst in den Ordner gelegt hat, bleibt.
Die Speicherzustaende und die Reihenfolge stehen in evcockpit._abmelden().
"""
import shutil
from pathlib import Path

DATEIEN = ("config.json", "cache.json", "car_photo.jpg", "zugang.key", "sentry.jpg", "fahrzeugbild.bin", "fahrzeugbild.json",
           "wallbox_protokoll.jsonl", "wallbox-tuya-modelle.json", "planer_faktor.json",
           "vehicles.json")                      # vehicles.json: nur noch aus alten Versionen
ORDNER = ("modelle",)                            # zwischengespeicherte 3D-Modelle
RESTE = (".neu", ".tmp")                         # Zwischendateien eines abgebrochenen Schreibvorgangs

# Was von hier aus nicht geloescht werden kann: (Bedingung an die Konfiguration, Satz)
BLEIBT = (
    (lambda c: c.get("panoptes_url"), "Die Kopplung im Auto: bitte in Panoptes unter „Gekoppelte Geräte“ entfernen."),
    (lambda c: c.get("planer_token"), "Die Verbindung im Routenplaner: bitte dort entfernen."),
    (lambda c: c.get("ha") or c.get("ha_refresh"), "Die Anmeldung und bereits übergebene Werte in Home Assistant: bitte dort entfernen."),
)
PING_BLEIBT = "Die anonyme Zähl-ID beim Zähldienst (keine Verbindung). Sie enthält keine persönlichen Daten."


def zu_loeschen(ordner):
    """Vorhandene Dateien und Ordner des Cockpits samt Resten abgebrochener Schreibvorgaenge."""
    ordner = Path(ordner)
    if not ordner.is_dir():
        return []
    out = [ordner / n for n in DATEIEN + ORDNER if (ordner / n).exists()]
    staemme = tuple({n.split(".")[0] + "." for n in DATEIEN})
    out += [f for f in ordner.iterdir() if f.is_file() and f.name.endswith(RESTE) and f.name.startswith(staemme)]
    return out


def dateien_loeschen(ordner):
    """Loescht alles aus zu_loeschen(). -> Namen, die trotz Versuch noch da sind."""
    for f in zu_loeschen(ordner):
        try:
            shutil.rmtree(f) if f.is_dir() else f.unlink()
        except OSError:
            pass
    return sorted(f.name for f in zu_loeschen(ordner))


def bleibt(cfg):
    return [satz for bedingung, satz in BLEIBT if bedingung(cfg)]
