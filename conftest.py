"""Alle Tests laufen in einem eigenen Einstellungsordner - nie im echten ~/.evcockpit
(evcockpit legt CFG_DIR beim ersten Import fest; ohne das schrieb z. B. der Zugangsschluessel dorthin)."""
import os
import tempfile

if not os.environ.get("EVCOCKPIT_CFGDIR"):
    os.environ["EVCOCKPIT_CFGDIR"] = tempfile.mkdtemp(prefix="evc-test-")
