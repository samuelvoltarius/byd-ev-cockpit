"""start.sh (Linux/Mac): zu altes Python wird klar benannt statt mit "Bist du online?" abzubrechen; .venv wird passend angelegt."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
# Nachbau eines Pythons: Versionsfrage nach Umgebungsvariable, "-m venv" legt wieder diesen Nachbau an
STUB = """#!/bin/sh
echo "$(basename "$0") $*" >> "$PROTOKOLL"
case "$*" in
  *version_info*) [ "$ALT" = 1 ] && exit 1; exit 0;;
  --version) echo "Python 3.10.12"; exit 0;;
  *"venv --clear"*) mkdir -p .venv/bin; cp "$0" .venv/bin/python; cp "$0" .venv/bin/pip; exit 0;;
  *"import pybyd"*) exit 1;;
esac
exit 0
"""


@unittest.skipIf(sys.platform == "win32" or not shutil.which("bash"), "braucht Linux/macOS")
class StartSh(unittest.TestCase):
    def lauf(self, alt):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        bin_ = os.path.join(d, "bin")
        os.mkdir(bin_)
        for n in ("python3", "python3.14", "python3.13", "python3.12", "python3.11"):
            with open(os.path.join(bin_, n), "w", newline="\n") as f:
                f.write(STUB)
            os.chmod(os.path.join(bin_, n), 0o755)
        shutil.copy(os.path.join(HIER, "start.sh"), d)
        prot = os.path.join(d, "protokoll")
        r = subprocess.run(["bash", os.path.join(d, "start.sh")], capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, PATH=bin_ + os.pathsep + os.environ["PATH"], ALT="1" if alt else "0", PROTOKOLL=prot))
        return r, open(prot).read()

    def test_zu_altes_python(self):
        r, prot = self.lauf(True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Python 3.11 oder neuer", r.stdout)
        self.assertIn("3.10.12", r.stdout)
        self.assertNotIn("online", r.stdout)
        self.assertNotIn("venv", prot)

    def test_passendes_python(self):
        r, prot = self.lauf(False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("-m venv --clear .venv", prot)
        self.assertIn("pybyd==0.0.72", prot)
        self.assertIn("evcockpit.py", prot)


class Angaben(unittest.TestCase):
    def test_ueberall_dieselbe_mindestversion(self):
        for n in ("README.md", "README.de.md"):
            t = open(os.path.join(HIER, n), encoding="utf-8").read()
            self.assertIn("Python 3.11+", t)
            self.assertNotIn("3.10", t)
        self.assertIn("(3, 11)", open(os.path.join(HIER, "start.sh"), encoding="utf-8").read())


if __name__ == "__main__":
    unittest.main()
