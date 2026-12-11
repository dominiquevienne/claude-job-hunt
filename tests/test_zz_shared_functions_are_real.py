"""Every test module leaves the shared network functions as it found them (#1965).

`_gated` and `_robots` are one object for the whole run: a module that replaces `_gated.urlopen` and
does not put it back hands its stub to every test after it. 2026-12-10: `test_kirkkorekry.py` and
`test_nsz_rs.py` did, and six tests of another branch failed on `main` for it. The check runs when unittest
leaves a module, names the module at fault and puts the function back; this file sorts last, so its
test reads the whole run."""

import _offline  # noqa: F401 — first: no test leaves the machine

import os
import sys
import types
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import _gated  # noqa: E402
import _robots  # noqa: E402

SHARED = {(m, name): getattr(m, name) for m, name in (
    (_gated, "urlopen"), (_gated, "gated_opener"), (_robots, "_fetch_live"), (_robots, "allowed"),
    (urllib.request, "urlopen"), (urllib.request, "build_opener"))}
LEFT, SEEN = [], set()


def look(module):
    """Record and undo what `module` left in place of a shared function."""
    SEEN.add(module)
    for (owner, name), real in SHARED.items():
        if getattr(owner, name) is not real:
            LEFT.append(f"{module} leaves {owner.__name__}.{name} replaced")
            setattr(owner, name, real)


_leave = unittest.TestSuite._handleModuleTearDown


def _leave_and_look(suite, result):
    module = getattr(getattr(result, "_previousTestClass", None), "__module__", None)
    _leave(suite, result)
    if module:
        look(module)


unittest.TestSuite._handleModuleTearDown = _leave_and_look


class SharedFunctionsAreRealAfterEveryModule(unittest.TestCase):
    def test_no_module_left_a_stub_behind(self):
        self.assertEqual(LEFT, [], "use self.addCleanup(setattr, …) or mock.patch.object")

    def test_a_module_that_forgets_is_named_and_undone(self):
        def module(name, test):
            made = types.ModuleType(name)
            made.T = type("T", (unittest.TestCase,), {"test": test, "__module__": name})
            self.addCleanup(sys.modules.pop, name, None)
            sys.modules[name] = made
            return made.T("test")
        real, after = _gated.urlopen, []
        before, seen = list(LEFT), set(SEEN)
        self.addCleanup(lambda: (LEFT.__setitem__(slice(None), before), SEEN.intersection_update(seen)))
        result = unittest.TestResult()
        unittest.TestSuite([
            module("_forgets", lambda t: setattr(_gated, "urlopen", lambda *a, **k: None)),
            module("_puts_back", lambda t: (after.append(_gated.urlopen), t.addCleanup(setattr, _gated, "urlopen", real),
                                           setattr(_gated, "urlopen", None))),
        ]).run(result)
        self.assertEqual((result.testsRun, result.errors, result.failures), (2, [], []))
        self.assertEqual(LEFT[len(before):], ["_forgets leaves _gated.urlopen replaced"])
        self.assertEqual(after, [real], "the next module received the stub")
        self.assertLessEqual({"_forgets", "_puts_back"}, SEEN)


if __name__ == "__main__":
    unittest.main()
