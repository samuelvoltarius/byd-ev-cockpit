"""1.30: Paketbau (paket/bauen.py): was hineinkommt, Laufzeit wie in laufzeit.txt, gleiche Eingabe = gleiches Paket."""
import ast
import importlib.util
import io
import os
import re
import tarfile
import tempfile
import unittest
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("paket_bauen", os.path.join(HIER, "paket", "bauen.py"))
pb = importlib.util.module_from_spec(_s)
_s.loader.exec_module(pb)


def lies(*p):
    with open(os.path.join(HIER, *p), encoding="utf-8") as f:
        return f.read()


def repo_dateien():
    aus = []
    for w, ordner, ds in os.walk(HIER):
        ordner[:] = [o for o in ordner if not o.startswith(".") and o != "__pycache__"]
        aus += [os.path.relpath(os.path.join(w, d), HIER).replace(os.sep, "/") for d in ds]
    return aus


class Inhalt(unittest.TestCase):
    def test_nur_was_hineingehoert(self):
        a = pb.auswahl(repo_dateien())
        for n in ("evcockpit.py", "abfrage_js.py", "abmelden.py", "start.sh", "LICENSE", "DRITTANBIETER.txt", "gemeinsam/farben.json",
                  "gemeinsam/QUELLE.txt", "static/leaflet.js"):
            self.assertIn(n, a)
        for n in a:
            self.assertNotRegex(n, r"^(test_|conftest|cockpit_quelle|energy_hub|website/|tools/|paket/|pruefdaten/|README)", n)

    def test_3d_modelle_sind_dabei_und_passen(self):
        a = [n for n in pb.auswahl(repo_dateien()) if n.startswith("static/modelle/")]
        programm = {}
        for n in a:
            with open(os.path.join(HIER, n), "rb") as f:
                programm[n] = f.read()
        self.assertEqual(sum(n.endswith(".glb") for n in a), 28)
        pb.modelle_pruefen(programm)
        glb = next(n for n in a if n.endswith(".glb"))
        for kaputt in (dict(programm, **{glb: b"alt"}), {n: b for n, b in programm.items() if n != glb}, {},
                       dict(programm, **{"static/modelle/fremd.glb": b"x"})):
            with self.assertRaises(SystemExit):
                pb.modelle_pruefen(kaputt)

    def test_jedes_gebrauchte_modul_ist_dabei(self):
        dabei = {n[:-3] for n in pb.auswahl(repo_dateien()) if n.endswith(".py") and "/" not in n}
        eigene = {n[:-3] for n in os.listdir(HIER) if n.endswith(".py")}
        for m in dabei:
            for k in ast.walk(ast.parse(lies(m + ".py"))):
                namen = [x.name for x in k.names] if isinstance(k, ast.Import) else [k.module or ""] if isinstance(k, ast.ImportFrom) else []
                for n in namen:
                    if n in eigene:
                        self.assertIn(n, dabei, "%s braucht %s" % (m, n))

    def test_feste_versionen_gleich_wie_start_sh(self):
        pakete, summe = pb.liste_lesen(lies("paket", "laufzeit.txt"))
        self.assertRegex(summe, r"^[0-9a-f]{64}$")
        for name, version in re.findall(r"(pybyd|paho-mqtt)==([0-9.]+)", lies("start.sh")):
            self.assertEqual(pakete[name], version)

    def test_liesmich_stimmt(self):
        for t in (lies("paket", "windows", "LIESMICH.txt"), lies("paket", "linux-mac", "LIESMICH.txt")):
            self.assertNotIn("einzige Gegenstelle", t)
            for w in ("Panoptes", "Home Assistant", "BYD-Cloud", "ab Werk AUS", "Abmelden & Daten löschen"):
                self.assertIn(w, t)
        self.assertIn("Python 3.11", lies("paket", "linux-mac", "LIESMICH.txt"))
        self.assertIn("python\\python.exe evcockpit.py", lies("paket", "windows", "Start.bat"))


class Laufzeit(unittest.TestCase):
    L = {"python.exe": b"x", "Lib/site-packages/pybyd-0.0.72.dist-info/METADATA": b"m", "Lib/site-packages/paho_mqtt-2.1.0.dist-info/METADATA": b"m"}

    def text(self, **k):
        return "python==3.12.8\npybyd==%s\npaho-mqtt==2.1.0\nsha256=%s\n" % (k.get("pybyd", "0.0.72"), k.get("summe", pb.pruefsumme(self.L)))

    def test_passt(self):
        pb.laufzeit_pruefen(self.L, self.text())

    def test_andere_version_oder_datei_bricht_ab(self):
        for laufzeit, text in ((self.L, self.text(pybyd="0.0.73")), (dict(self.L, **{"python.exe": b"y"}), self.text()),
                               (dict(self.L, **{"neu.dll": b""}), self.text())):
            with self.assertRaises(SystemExit):
                pb.laufzeit_pruefen(laufzeit, text)


class Archive(unittest.TestCase):
    def test_gleich_bei_gleicher_eingabe_und_start_sh_ausfuehrbar(self):
        d = {"start.sh": b"#!/bin/sh\n", "evcockpit.py": b"pass\n"}
        with tempfile.TemporaryDirectory() as t:
            for schreibe in (pb.zip_schreiben, pb.tar_schreiben):
                a, b = os.path.join(t, "a"), os.path.join(t, "b")
                schreibe(a, "ev-cockpit/", d, 1700000000)
                schreibe(b, "ev-cockpit/", d, 1700000000)
                with open(a, "rb") as f, open(b, "rb") as g:
                    roh = f.read()
                    self.assertEqual(roh, g.read())
                if schreibe is pb.zip_schreiben:
                    self.assertEqual(zipfile.ZipFile(io.BytesIO(roh)).getinfo("ev-cockpit/start.sh").external_attr >> 16 & 0o777, 0o755)
                else:
                    with tarfile.open(fileobj=io.BytesIO(roh)) as tf:
                        self.assertEqual(tf.getmember("ev-cockpit/start.sh").mode, 0o755)

    def test_voller_zielordner_wird_abgelehnt(self):
        with tempfile.TemporaryDirectory() as t:
            open(os.path.join(t, "alt.zip"), "w").close()
            with self.assertRaises(SystemExit):
                pb.bauen(t, "egal")


if __name__ == "__main__":
    unittest.main()
