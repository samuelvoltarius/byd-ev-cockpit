"""EV-Cockpit-Pakete bauen (Windows mit Python, Linux/macOS ohne). Nur Standardbibliothek, lädt nichts herunter.

  python paket/bauen.py --laufzeit <altes ev-cockpit-windows.zip oder Ordner python/> <leerer Zielordner>
  python paket/bauen.py --pruefsumme <Ordner python/ oder altes Paket>

Jedes Paket entsteht aus dem Nichts: Es enthält nur, was auswahl() aus dem Commit nimmt, dazu Start.bat bzw. LIESMICH.txt aus paket/
und die Laufzeit. Reste alter Pakete können so nicht mitwandern. Die Laufzeit muss genau zu laufzeit.txt passen (Versionen und
Prüfsumme). Gleicher Commit und gleiche Laufzeit ergeben gleiche Dateien (Zeitstempel = Zeit des Commits).
Hochgeladen wird hier nichts.
"""
import argparse
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import time
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
NICHT = {"conftest.py", "cockpit_quelle.py"}                  # nur fuer Tests
EINZELN = {"start.sh", "DRITTANBIETER.txt", "LICENSE"}
LISTE = "paket/laufzeit.txt"


def auswahl(dateien):
    """Welche Dateien des Repos ins Paket gehoeren: Programm, static/ (mit den 3D-Modellen in static/modelle/), gemeinsam/. Nie Tests, website/, tools/, paket/, pruefdaten/."""
    return sorted(f for f in dateien
                  if (f.endswith(".py") and "/" not in f and not f.startswith("test_") and f not in NICHT)
                  or f.startswith(("static/", "gemeinsam/")) or f in EINZELN)


def modelle_pruefen(programm):
    """Abbruch, wenn ein 3D-Modell aus static/modelle/manifest.json fehlt oder nicht zur Pruefsumme passt."""
    vorn = "static/modelle/"
    if vorn + "manifest.json" not in programm:
        raise SystemExit("3D-Modelle fehlen: " + vorn + "manifest.json")
    soll = {vorn + m["file"]: m["sha256"] for m in json.loads(programm[vorn + "manifest.json"].decode("utf-8"))["models"] if m.get("verfuegbar")}
    ist = {n: hashlib.sha256(d).hexdigest() for n, d in programm.items() if n.startswith(vorn) and n.endswith(".glb")}
    if ist != soll:
        raise SystemExit("3D-Modelle passen nicht zum Manifest: %s" % sorted(n for n, _ in set(ist.items()) ^ set(soll.items())))


def crlf(b):
    return b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


# ---------------------------------------------------------------- Laufzeit
def liste_lesen(text):
    """laufzeit.txt -> ({name: version}, sha256)"""
    pakete, summe = {}, ""
    for z in text.splitlines():
        z = z.strip()
        if z.startswith("sha256="):
            summe = z[7:]
        elif z and not z.startswith("#"):
            name, version = z.split("==")
            pakete[name] = version
    return pakete, summe


def laufzeit_lesen(quelle):
    """{Pfad ab python/: Inhalt} aus einem Ordner python/ oder einem alten Windows-Paket."""
    if os.path.isdir(quelle):
        aus = {}
        for w, _, ds in os.walk(quelle):
            for d in ds:
                p = os.path.join(w, d)
                with open(p, "rb") as f:
                    aus[os.path.relpath(p, quelle).replace(os.sep, "/")] = f.read()
        return aus
    with zipfile.ZipFile(quelle) as z:
        return {n.split("/python/", 1)[1]: z.read(n) for n in z.namelist() if n.startswith("EVCockpit/python/") and not n.endswith("/")}


def pruefsumme(laufzeit):
    h = hashlib.sha256()
    for name in sorted(laufzeit):
        h.update(("%s  %s\n" % (hashlib.sha256(laufzeit[name]).hexdigest(), name)).encode("utf-8"))
    return h.hexdigest()


def laufzeit_pruefen(laufzeit, text):
    """Abbruch, wenn Pakete, Versionen oder eine Datei von laufzeit.txt abweichen."""
    soll, summe = liste_lesen(text)
    soll.pop("python", None)
    ist = {}
    for n in laufzeit:
        m = re.match(r"Lib/site-packages/([^/]+)-([^/-]+)\.dist-info/METADATA$", n)
        if m:
            ist[m.group(1).replace("_", "-").lower()] = m.group(2)
    if ist != soll:
        raise SystemExit("Laufzeit passt nicht zu laufzeit.txt: %s" % sorted(set(ist.items()) ^ set(soll.items())))
    if pruefsumme(laufzeit) != summe:
        raise SystemExit("Laufzeit wurde verändert: Prüfsumme %s statt %s" % (pruefsumme(laufzeit), summe))


# ---------------------------------------------------------------- Schreiben
def zip_schreiben(ziel, vorne, dateien, zeit):
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(dateien):
            i = zipfile.ZipInfo(vorne + name, time.gmtime(zeit)[:6])
            i.compress_type = zipfile.ZIP_DEFLATED
            i.create_system = 3
            i.external_attr = (0o100755 if name == "start.sh" else 0o100644) << 16
            z.writestr(i, dateien[name])


def tar_schreiben(ziel, vorne, dateien, zeit):
    with open(ziel, "wb") as roh, gzip.GzipFile("", "wb", fileobj=roh, mtime=zeit) as gz, tarfile.open(fileobj=gz, mode="w") as t:
        for name in sorted(dateien):
            i = tarfile.TarInfo(vorne + name)
            i.size, i.mtime, i.mode = len(dateien[name]), zeit, 0o755 if name == "start.sh" else 0o644
            t.addfile(i, io.BytesIO(dateien[name]))


def bauen(ziel, laufzeit_quelle, commit="HEAD", repo=REPO):
    def git(*a):
        return subprocess.check_output(["git", "-C", repo] + list(a))
    if os.path.isdir(ziel) and os.listdir(ziel):
        raise SystemExit("Zielordner ist nicht leer: " + ziel)
    alle = git("-c", "core.quotepath=off", "ls-tree", "-r", "--name-only", commit).decode("utf-8").splitlines()
    zeit = int(git("show", "-s", "--format=%ct", commit))

    def datei(name):
        return git("show", "%s:%s" % (commit, name))
    laufzeit = laufzeit_lesen(laufzeit_quelle)
    laufzeit_pruefen(laufzeit, datei(LISTE).decode("utf-8"))
    programm = {f: datei(f) for f in auswahl(alle)}
    modelle_pruefen(programm)
    windows = {f: b for f, b in programm.items() if f != "start.sh"}
    windows["Start.bat"] = crlf(datei("paket/windows/Start.bat"))
    windows["LIESMICH.txt"] = crlf(datei("paket/windows/LIESMICH.txt"))
    windows.update({"python/" + n: b for n, b in laufzeit.items()})
    unix = dict(programm, **{"LIESMICH.txt": datei("paket/linux-mac/LIESMICH.txt")})
    os.makedirs(ziel, exist_ok=True)
    zip_schreiben(os.path.join(ziel, "ev-cockpit-windows.zip"), "EVCockpit/", windows, zeit)
    zip_schreiben(os.path.join(ziel, "ev-cockpit-linux-mac.zip"), "ev-cockpit/", unix, zeit)
    tar_schreiben(os.path.join(ziel, "ev-cockpit-linux-mac.tar.gz"), "ev-cockpit/", unix, zeit)
    zeilen = []
    for name in sorted(os.listdir(ziel)):
        with open(os.path.join(ziel, name), "rb") as f:
            b = f.read()
        zeilen.append("%s  %s\n" % (hashlib.sha256(b).hexdigest(), name))
        print("%-30s %10d Bytes" % (name, len(b)))
    with open(os.path.join(ziel, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as f:
        f.writelines(zeilen)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="EV-Cockpit-Pakete bauen")
    p.add_argument("ziel", nargs="?", help="leerer Zielordner")
    p.add_argument("--laufzeit", help="altes ev-cockpit-windows.zip oder Ordner python/")
    p.add_argument("--commit", default="HEAD")
    p.add_argument("--pruefsumme", metavar="LAUFZEIT")
    a = p.parse_args()
    if a.pruefsumme:
        print(pruefsumme(laufzeit_lesen(a.pruefsumme)))
    elif a.ziel and a.laufzeit:
        bauen(a.ziel, a.laufzeit, a.commit)
    else:
        p.print_usage()
        sys.exit(2)
