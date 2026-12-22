#!/usr/bin/env bash
# EV-Cockpit starten (Linux / macOS / Raspberry Pi)
cd "$(dirname "$0")"

# Die BYD-Bibliothek (pybyd) braucht Python 3.11 oder neuer. Aeltere Systeme (z. B. Ubuntu 22.04) haben oft zusaetzlich
# ein neueres Python unter eigenem Namen - das wird mitgenommen.
passt() { "$1" -c 'import sys; sys.exit(sys.version_info < (3, 11))' >/dev/null 2>&1; }
PY=""
for p in python3 python3.14 python3.13 python3.12 python3.11; do
  if command -v "$p" >/dev/null && passt "$p"; then PY="$p"; break; fi
done

# Eigene Umgebung IM Programmordner (.venv). Moderne Systeme — Debian 12, Ubuntu 24.04,
# Raspberry Pi OS Bookworm, Fedora, Homebrew — verbieten "pip install" ins System (PEP 668).
# Das alte "pip install --user" ist dort auf einen Fehler gelaufen. Ein venv ist der Weg,
# den PEP 668 ausdruecklich offenlaesst, und er fasst das System des Nutzers nicht an.
# Eine .venv mit zu altem Python (frueherer, gescheiterter Start) wird neu angelegt.
if [ ! -x .venv/bin/python ] || ! passt .venv/bin/python; then
  if [ -z "$PY" ]; then
    echo
    echo "  Das EV-Cockpit braucht Python 3.11 oder neuer."
    if command -v python3 >/dev/null; then echo "  Hier installiert: $(python3 --version 2>&1)"; else echo "  Hier ist kein Python 3 installiert."; fi
    echo "  Bitte ein neueres Python installieren (z. B. python3.12) und start.sh nochmal aufrufen."
    exit 1
  fi
  echo "  Richte die Umgebung ein (einmalig, dauert etwa eine Minute) ..."
  "$PY" -m venv --clear .venv 2>/dev/null || {
    echo
    echo "  Python kann hier keine eigene Umgebung anlegen."
    echo "  Unter Debian, Ubuntu und Raspberry Pi OS fehlt dafuer ein Paket:"
    echo
    echo "      sudo apt install python3-venv"
    echo
    echo "  Danach start.sh einfach nochmal aufrufen."
    exit 1; }
fi

# Feste Versionen — dieselben wie im Windows-Paket. So laeuft bei allen derselbe Code.
.venv/bin/python -c "import pybyd, paho.mqtt.client" 2>/dev/null || {
  echo "  Lade die BYD-Bibliothek (einmalig) ..."
  .venv/bin/pip install -q --disable-pip-version-check pybyd==0.0.72 paho-mqtt==2.1.0 || {
    echo
    echo "  Download fehlgeschlagen. Bist du online?"
    echo "  Klappt es weiterhin nicht: bitte melden, office@photo-aigner.at"
    exit 1; }
}

echo "  Starte EV-Cockpit ..."
exec .venv/bin/python evcockpit.py
