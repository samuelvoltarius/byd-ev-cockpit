# EV-Cockpit

*🇬🇧 English · [🇩🇪 Deutsch](README.de.md)*

**A small dashboard for your BYD — runs on your own computer. Your car data stays
with you and is sent to no one.**

State of charge with an honest range estimate (calculated from your *actual* consumption,
not the flattering factory figure), pre-conditioning, battery preheat, seat heating, find
car, tyre-pressure warning, chargers on a map, electricity price — and optionally wired
into your Home Assistant. A wizard walks you through the setup in five steps.

> The interface is **bilingual — English and German**. It follows your browser's language
> automatically, and there's a 🌐 toggle in the corner to switch anytime.

Built and tested on exactly **one** car (a BYD Dolphin Surf). For other models the tool
asks your car what it can do and shows only that. If something doesn't work as expected,
please [open an issue](../../issues) — it helps everyone else.

---

## "Does my data really stay with me?" — that's why the code is open

This tool asks for your BYD cloud login. That's a matter of trust, and "trust me" isn't
enough. So the **full source is here in the open**: you (or someone you trust) can read
that the program

- stores your credentials **locally only** (`~/.evcockpit/` on your machine),
- only talks to endpoints you set up yourself: **Panoptes** in the car, your **Home Assistant** or the **BYD cloud**, plus
  evcc and devices on your private network if you want.

Everything else is **off by default** and has its own checkbox in the wizard: map, newer 3D models, nearby chargers, electricity price,
route planner, "learn real consumption", update check and the anonymous usage count (once a day a random installation ID, the
version and the car model; no name, no VIN, no location). If you also pair Panoptes for use on the go, that connection runs
encrypted through the community server, which cannot read it. As with any website visit, every endpoint you use sees your IP address.

**Please create a second BYD account for this tool** and add it to the car as a secondary
user in the BYD app. That way you don't hand over your main credentials, and you can revoke
access at any time.

---

## Getting started

### Windows
1. Download the ready-made package: **[Releases](../../releases)** → `ev-cockpit-windows.zip`
2. Unzip, double-click `Start.bat`.
3. Your browser opens on its own. If not: <http://127.0.0.1:8099>

Python is bundled in the Windows package — you don't install anything.

### Linux / macOS / Raspberry Pi
```bash
git clone https://github.com/samuelvoltarius/byd-ev-cockpit.git
cd byd-ev-cockpit
./start.sh
```
On first run `start.sh` creates its own environment in the folder (`.venv/`) and installs
the BYD library into it — your system stays untouched. If the venv package is missing on
Debian/Ubuntu/Raspberry Pi, the script tells you the exact `apt` command.

The release packages are built with `paket/bauen.py`; the bundled Python and library versions are listed in `paket/laufzeit.txt`.

Then open <http://127.0.0.1:8099> in your browser.

---

## Your car in 3D

Instead of a silhouette the cockpit shows your model in 3D: the same models as in Panoptes, in your paint colour
(colour buttons below the car). The models of the known cars are in the package: showing them sends nothing from your computer. Only for
a newer car that is not in the package yet, the wizard has the tick "Load newer 3D models" (off by default): the model
(~0.3 MB) is then downloaded once from the community server (which sees your IP address and your car model), checked by
checksum and stored on your computer. Your own photo takes precedence. If there is no
model for your car, the silhouette stays; the cockpit never shows a different car. The models are Panoptes' own, measured from photos on
Wikimedia Commons; the photos are not included. Trademarks belong to their owners. Details under "About".

## Where does the data come from? You choose

Right in the second step of the wizard, the cockpit asks where to get your car's values from:

- **BYD account:** via the BYD cloud, with a separate second account (see above). Easiest for most people.
- **Home Assistant:** your car is already there, e.g. via a BYD integration or Panoptes. Enter the address and an
  access token and press "Find my car". The cockpit suggests charge level, range, odometer, charging and location
  itself; you only confirm. It only reads, and then **never** additionally asks the BYD cloud (two pollers on one
  account disturb each other, error 6024).
- **Panoptes in the car:** directly from the Panoptes app on the infotainment system (see below).

With Home Assistant or Panoptes a BYD account is only **optional**, for remote commands such as pre-conditioning.

## Home Assistant (optional)

Enable it under "Extras" in the wizard. Your car then appears in Home Assistant on its own
(MQTT discovery) — with all values and buttons. Needs an MQTT broker (usually the Mosquitto
add-on in HA). If you have a PV system in HA, you can show your solar output next to state
of charge and electricity price — **read-only**.

## Chargers, solar systems and other vehicles (optional)

The cockpit reads the vendor-neutral local API provided by [evcc](https://evcc.io/).
This makes every charger, grid/solar/battery meter and vehicle configured in evcc
available independent of brand—for example go-e, BYD, VW or Audi.

**Control (only if you want it):** by default the cockpit only reads. Per charge point you can tap
"Allow control". The cockpit may then change exactly two things via evcc: the **charge mode**
(off / now / min+PV / PV) and the **charge limit**. After every change it reads back from evcc and shows
whether it was applied. Everything else (phases, current, protection) stays with evcc. go-e and Shelly
are only ever read directly, never switched.

Hardware without a built-in evcc adapter can be configured as a **user-defined device**
using local HTTP, MQTT or Modbus. This is also the honest route for Tuya-based devices:
they need a documented local interface or a local bridge such as Home Assistant/MQTT.
A proprietary cloud-only product cannot safely be claimed as universally supported.

Enter the private IPv4 address and port (normally 7070) of the evcc server in the
cockpit. For safety, only private addresses (`10/8`, `172.16/12`, `192.168/16`, and `100.64/10` for
your own VPN) are accepted, or a name that resolves only to such addresses, and HTTP redirects are not followed.

Vehicle profiles are stored in `~/.evcockpit/vehicles.json`. The local
`POST /vehicles/profiles` API accepts `{"profiles": [...]}`; credentials are discarded
and never stored in these profiles.

## Data directly from Panoptes in the car (optional)

If the Panoptes app (formerly SurfMate) runs in the car, the cockpit reads charge level, mileage, location,
gear, lock state and outside temperature directly from it (home network or Tailscale, port 8180) — every
minute, without loading the BYD cloud. In the wizard, enter the car's address and press **"Connect to Panoptes"**:
the cockpit shows a four-digit check number and you allow it with one tap in **Telegram** or on the Panoptes page
"Paired devices" (Panoptes 0.1.7 or newer). No code to type. Older Panoptes (0.1.5 or newer) is paired under
"Advanced" with the pairing code or the link from "Pair new device". The pairing renews itself daily and can be
removed in Panoptes at any time. If the car is off or unreachable, the cockpit
asks the BYD cloud as before. **Controls (climate, lock, charging) still go through the BYD cloud.**

**Remote commands only when the car is switched off:** before every command the cockpit freshly checks
(via Panoptes or the BYD cloud) that the car is off. If it is on, not in P, or its state is unclear, the
command is not sent. Reason: a cloud command can switch off a car that is running.

## Going through clips from the SD card on your PC

Under **More → Recordings on this PC** you open the SD card from the car or a folder with Panoptes recordings. No pairing needed.
You filter by person, car, impact, type, place, day and time, see recurring parking spots grouped together, play clips and copy
a selection to another folder.

- It shows what the car has already recognised. The Cockpit does not analyse any images and uploads nothing.
- The originals are only read, never changed, moved or deleted. Copies never overwrite anything.
- The page only opens on the computer the Cockpit runs on, not on other devices in your home network.
- Not every browser plays H.265 recordings. In that case copy the clip and open it with VLC.

## BYD community route planner (optional)

Members of the [BYD community map](https://byd.serveone.at) connect the cockpit in the wizard with
**"Connect to route planner"**: the cockpit shows a code and a link, you sign in on `/ev/` and tap "Allow". The
cockpit gets its own device key with limited rights (revocable under "My devices"). The old personal link
(`byd.serveone.at/ev/#z=…`) still works under "Advanced". Then:

- **Charge level to the planner:** the planner then knows your car's starting charge level. Only the latest
  value is sent, no location, and only while the car is awake.
- **Learn real consumption** (separate tick): your trips stay on your computer. After each trip without
  charging the cockpit only asks the planner for its model value (distance, duration, outside temperature;
  nothing is stored there), computes your correction factor and sends **only that single number**.
- If **Panoptes is paired in the car**, Panoptes reports charge level and factor itself and the cockpit
  sends nothing (one source per car). Every report carries a random vehicle id, never the VIN.
- The cockpit shows a **"Plan a route"** button: it opens the same planner as `byd.serveone.at/ev/` with your
  login right inside the cockpit. Routes, vehicles and "Send to car" are the same as there. The start page shows
  the route that is ready (distance, charging stops, arrival) and the **feedback from the car** ("arrived in the
  car", "navigation running"). The route reaches the car via Panoptes; without Panoptes via the planner's phone
  link. The link key stays on your computer and is never part of the page.
- **💳 My charging cards:** under "Route planner" you tick which charging cards you have. The list is stored by
  the planner (only which cards, no charging sessions) and applies on `/ev/` too. Chargers on the map then show
  your card's price, and the planner prefers matching charging stops.

**Map:** whoever delivers the map tiles sees your IP address and the area you look at, so **without your choice
no map tiles are loaded at all**. In the wizard (or directly in the map) you choose: no map, OpenStreetMap, or the
community map (same map as the planner and the Panoptes app, from byd.serveone.at; live charger availability only
works with it). The map libraries (MapLibre, PMTiles) ship in the package, no CDN.
With "Chargers" ticked, the community map shows **live occupancy** (currently Austria, Switzerland and Germany, via the planner; source and licence are shown at the bottom of the map): free
normal, occupied **red**, out of order grey, status unknown grey with "?" (source shown at the bottom of the map). Only the map centre rounded to ~5 km is sent to the planner by POST
(no access log), at most every 2 minutes per area.

## Two cars

Start a second instance with its own config folder and port:
```bash
EVCOCKPIT_CFGDIR=~/.evcockpit-second EVCOCKPIT_PORT=8100 ./start.sh
```

## Settings (environment variables)

| Variable | Default | Meaning |
|---|---|---|
| `EVCOCKPIT_PORT` | `8099` | Port of the cockpit |
| `EVCOCKPIT_BIND` | `127.0.0.1` | Your machine only. For LAN access set to `0.0.0.0`. |
| `EVCOCKPIT_CFGDIR` | `~/.evcockpit` | Where config and credentials live |

---

## Requirements

- A BYD with cloud connectivity (a BYD app account).
- Python 3.11+ (Linux/Mac); the Windows package bundles it.
- Stands on the shoulders of [**pyBYD**](https://pypi.org/project/pybyd/) — without that
  library this wouldn't exist.

## Limitations — honestly

- Native vehicle control is **tested on a single BYD**. Other vehicles are displayed
  read-only through evcc; available data depends on the corresponding adapter. Feedback ([issues](../../issues))
  very welcome.
- Controlling charge points via evcc (mode, charge limit) has so far only been tested against a simulated
  evcc, not yet on a real charger.
- The Dolphin Surf has **no cabin temperature sensor** — so no inside temperature and no
  thermostat. Climate is switched to a target temperature, not regulated.
- **There is deliberately no unlock button.** A button in a browser that opens your car
  would be a burglary tool for anyone with access to your computer. Locking is harmless and
  is included.
- If a command doesn't go through: wait a moment and try **once** more — not frantically
  several times, the BYD cloud doesn't like that.

## What leaves your computer — only with your tick

Everything that sends data to another server needs its own tick in the wizard and is **off by default**: usage
count (random ID, version, car model; untick it and the entry is deleted on the server), update check, map source,
newer 3D models, chargers nearby, electricity price, route planner and "learn real consumption". Pairing with Panoptes
stays in your home network or Tailscale.

**Passwords and keys on your computer** go into your operating system's keyring: on Windows encrypted with the
data protection (DPAPI) of your user account, on macOS in the Keychain, on Linux in the Secret Service (GNOME keyring,
KWallet; needs `secret-tool`). The settings file then only holds a reference. Without a keyring (e.g. a Raspberry
without desktop) they stay in the settings file readable only by your user (0600), and the cockpit shows a warning.

## Notes / liability

**DE:** Privates Freizeitprojekt, kostenlos und ohne Gewähr. Nutzung auf eigenes Risiko und nur privat mit dem eigenen Fahrzeug. Für eine rechtmäßige Nutzung (Datenschutz, Kamera-Aufnahmen, Fernbefehle, Straßenverkehr) sind allein die Nutzer verantwortlich. Wächter-Aufnahmen sind nur für den eigenen Privatgrund gedacht, ohne öffentlichen Raum oder Nachbargrund. Soweit gesetzlich zulässig, übernimmt der Entwickler keine Haftung; Haftung für Vorsatz, grobe Fahrlässigkeit, Personenschäden und zwingende Verbraucherrechte bleiben unberührt. Nicht mit BYD verbunden; alle Marken gehören ihren Inhabern. Siehe auch LICENSE.

**EN:** Private hobby project, free and without warranty. Use at your own risk, for private use with your own vehicle only. Users alone are responsible for lawful use (data protection, camera recordings, remote commands, traffic rules). Guardian recordings are intended for your own private property only, without capturing public space or neighbouring property. To the extent permitted by law, the developer accepts no liability; liability for intent, gross negligence, personal injury and mandatory consumer rights remains unaffected. Not affiliated with BYD; all trademarks belong to their owners. See also LICENSE.

The setup wizard shows these notes in its first step; you can only continue after ticking the box.

Third-party parts in the package (libraries, fonts) and their licence texts: [DRITTANBIETER.txt](DRITTANBIETER.txt).

## Questions & bugs

Please [open an issue](../../issues) — that's the best way to reach the maintainer, and it
helps everyone else too.
