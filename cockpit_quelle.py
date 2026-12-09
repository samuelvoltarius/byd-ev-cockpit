"""Nur fuer Tests: Quelltext des Cockpits als ein Text.

Seit Q-5 (Panoptes 0.1.43.41) stehen die grossen HTML-Seiten und die Sprachschicht nicht mehr in
evcockpit.py, sondern in cockpit_seiten.py und cockpit_texte.py. Tests, die den Quelltext durchsuchen,
lesen alle drei Dateien - sonst wuerden Pruefungen wie assertNotIn stillschweigend schwaecher.
"""
import os

HIER = os.path.dirname(os.path.abspath(__file__))
DATEIEN = ("evcockpit.py", "cockpit_texte.py", "cockpit_seiten.py")


def lesen():
    """evcockpit.py zuerst, dann die herausgeloesten Teile (je durch einen Zeilenumbruch getrennt)."""
    return "\n".join(open(os.path.join(HIER, n), encoding="utf-8").read() for n in DATEIEN)
