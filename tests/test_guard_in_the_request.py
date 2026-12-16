"""#2265: a function that opens a connection asks the rules itself, or through a function it calls.

`ats.py` fetched join.com beside its own guarded `fetch`, so that provider was never asked about.
The check is structural: it reads the source and runs nothing."""
import _offline  # noqa: F401 — first: no test leaves the machine

import ast
import glob
import os
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
ASKS = {"robots_allowed", "robots_verdict"}
# the four keyed APIs `shared/robots-policy.md` names: their key is the permission
KEYED = {"adzuna.py", "arbeitsagentur.py", "francetravail.py", "labonnealternance.py", "usajobs.py"}  # usajobs: #2032, #100 applied 2026-12-16


def ungated(source):
    """The functions of `source` that call `urlopen` and reach no function that asks the rules."""
    name = lambda f: f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
    calls = {n.name: {name(c.func) for c in ast.walk(n) if isinstance(c, ast.Call)}
             for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef)}
    asks = {k for k, v in calls.items() if v & ASKS}
    while True:
        more = {k for k, v in calls.items() if v & asks} - asks
        if not more:
            return sorted(k for k, v in calls.items() if "urlopen" in v and k not in asks)
        asks |= more


class EveryRequestAsksTheRules(unittest.TestCase):
    def test_no_adapter_opens_a_connection_unasked(self):
        found, opening = {}, 0
        for path in sorted(glob.glob(os.path.join(SCRIPTS, "*.py"))):
            f = os.path.basename(path)
            if f.startswith("_") or f in KEYED:
                continue
            with open(path, encoding="utf-8") as fh:
                source = fh.read()
            opening += "urlopen(" in source
            if ungated(source):
                found[f] = ungated(source)
        self.assertGreater(opening, 300, "the check reads nothing")
        self.assertEqual(found, {})

    def test_the_check_sees_the_fault_and_accepts_both_sound_forms(self):
        self.assertEqual(ungated("def get(u):\n    return _gated.urlopen(u)\ndef cmd(u):\n    gate(u); get(u)\ndef gate(u):\n    robots_allowed(u)\n"), ["get"])
        self.assertEqual(ungated("def get(u):\n    gate(u)\n    return urlopen(u)\ndef gate(u):\n    robots_allowed(u)\n"), [])
        self.assertEqual(ungated("def get(u):\n    robots_allowed(u)\n    return urlopen(u)\n"), [])


if __name__ == "__main__":
    unittest.main()
