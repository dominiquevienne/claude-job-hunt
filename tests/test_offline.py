"""The network cut holds for one test file run alone, not only for the full suite (#2356)."""

import _offline  # noqa: F401 — first: no test leaves the machine

import ast
import glob
import os
import subprocess
import sys
import tempfile
import unittest

TESTS = os.path.dirname(os.path.abspath(__file__))

LEAKS = """{first}
import socket
import unittest


class Leaks(unittest.TestCase):
    def test_it_asks_and_swallows_the_answer(self):
        try:
            socket.getaddrinfo("example.invalid", 443)
        except OSError:
            pass
"""


def first_import(src):
    """The first import of a module, `__future__` apart, as it is written."""
    for node in ast.parse(src).body:
        if isinstance(node, (ast.Import, ast.ImportFrom)) and getattr(node, "module", None) != "__future__":
            return ast.unparse(node)
    return None


class OneFileRunAloneIsCutToo(unittest.TestCase):
    def test_every_file_of_tests_imports_the_cut_before_anything_else(self):
        files = sorted(glob.glob(os.path.join(TESTS, "test_*.py")))
        self.assertGreaterEqual(len(files), 116, "the walk narrowed: it no longer sees the test files")
        late = []
        for path in files:
            with open(path, encoding="utf-8") as fh:
                if first_import(fh.read()) != "import _offline":
                    late.append(os.path.basename(path))
        self.assertEqual(late, [], "write `import _offline` as the first import: without it, this file run alone can reach real hosts")

    def test_the_walk_sees_a_file_without_it_and_one_that_has_it_late(self):
        for src, want in (("import os\nimport _offline\n", "import os"), ("X = 1\n", None),
                          ('"""d"""\nfrom __future__ import annotations\nimport _offline\nimport os\n', "import _offline")):
            self.assertEqual(first_import(src), want)

    def alone(self, first):
        """A test file run alone, in its own process; `example.invalid` is a reserved name and no host answers it."""
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_leaks.py"), "w", encoding="utf-8") as fh:
                fh.write(LEAKS.format(first=first))
            run = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", d, "-p", "test_leaks.py"], cwd=d,
                                 env=dict(os.environ, PYTHONPATH=TESTS, PYTHONIOENCODING="utf-8"), capture_output=True, text=True, encoding="utf-8")
        return run.returncode, run.stderr

    def test_alone_a_swallowed_attempt_fails_the_test_by_name(self):
        code, err = self.alone("import _offline")
        self.assertNotEqual(code, 0, err)
        self.assertIn("test_it_asks_and_swallows_the_answer tried to leave the machine 1 time(s)", err)
        self.assertIn("example.invalid", err)

    def test_alone_and_without_the_import_nothing_would_say_so(self):
        self.assertEqual(self.alone("")[0], 0, "the case above proves nothing if this one fails too")


if __name__ == "__main__":
    unittest.main()
