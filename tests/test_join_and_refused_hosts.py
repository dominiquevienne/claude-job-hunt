"""JOIN's new page state, and four boards that name their browser route when the server refuses the client (#2258). No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib
import io
import json
import os
import sys
import unittest
import urllib.error
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import ats  # noqa: E402


class Answer(io.BytesIO):
    headers, status = {"Content-Type": "text/html; charset=utf-8"}, 200

    def getcode(self):
        return 200

    def geturl(self):
        return ""


def join(data, argv=("list", "--provider", "join", "--tenant", "acme"), gate=lambda url: None):
    body = data if isinstance(data, str) else f'<script type="application/json" id="island-page-data">{json.dumps({"pageData": data})}</script>'
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(ats._gated, "urlopen", lambda *a, **k: Answer(body.encode())), mock.patch.object(ats, "gate", gate), \
            mock.patch.object(sys, "argv", ["ats.py", *argv]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = ats.main() or 0
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


class JoinKeepsItsStateInAnotherBlock(unittest.TestCase):
    ITEM = {"id": 7, "idParam": "9-cook", "title": "Cook", "city": {"cityName": "Bern", "countryName": "Switzerland"}}

    def page(self, items, total):
        return {"job": {"description": "<p>Cook &amp; serve.</p>"}, "jobs": {"items": items, "pagination": {"pageCount": 1, "total": total}}, "company": {"name": "Acme AG"}}

    def test_the_list_is_read_and_a_count_that_differs_is_printed(self):
        code, out, err = join(self.page([self.ITEM], 2))
        self.assertEqual(code, 0, err)
        self.assertIn("join:acme:7", out)
        self.assertIn("Acme AG", out)
        self.assertIn("1 posting(s) listed, the site states 2", err)
        self.assertNotIn("the site states", join(self.page([self.ITEM], 1))[2])

    def test_the_description_is_text(self):
        with mock.patch.object(ats, "join_state", lambda url: self.page([], 0)):
            self.assertEqual(ats.join_card("acme", self.ITEM, with_description=True)["description"].strip(), "Cook & serve.")

    def test_postings_stated_and_none_listed_is_a_fault_and_a_stated_zero_is_not(self):
        self.assertEqual(join(self.page([], 4))[0], 2)
        self.assertEqual(join(self.page([], 0))[0], 0)
        code, _, err = join("<html>another app</html>")
        self.assertEqual(code, 2)
        self.assertIn("island-page-data", err)

    def test_the_rules_are_asked_on_the_address(self):
        asked = []
        join(self.page([self.ITEM], 1), gate=asked.append)
        self.assertEqual(asked, ["https://join.com/companies/acme"])


class ARefusedClientIsSentToTheTabOnTheCard(unittest.TestCase):
    RUNS = {"clasificadosonline": ["list"], "cypruswork": ["sitemap"], "encuentra24": ["search", "--prefix", "panama-es"],
            "jobology": ["search", "--site", "jobvitae.fr", "--metier", "infirmier", "--pages", "1"]}

    def run_one(self, name, argv, status):
        mod = importlib.import_module(name)

        def refuse(req, *a, **k):
            raise urllib.error.HTTPError(getattr(req, "full_url", req), status, "x", {}, None)
        ok = {"allowed": True, "certain": True, "reason": "", "agent": None, "rule": None}
        out, err = io.StringIO(), io.StringIO()
        patches = [mock.patch.object(mod._gated, "urlopen", refuse), mock.patch.object(mod, "robots_allowed", lambda *a, **k: ok), mock.patch("time.sleep"),
                   mock.patch.object(sys, "argv", [name + ".py", *argv]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)]
        patches += [mock.patch.object(mod, n, v) for n, v in (("_PACE", mock.Mock()), ("robots_verdict", lambda host: {"sweep": True, "reason": ""}),
                                                             ("prefixes", lambda: (["panama-es"], True))) if hasattr(mod, n)]     # each of them reads `robots.txt`
        with contextlib.ExitStack() as stack:
            for p in patches:
                stack.enter_context(p)
            try:
                code = mod.main() or 0
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def test_a_403_is_a_named_failure_that_gives_the_route_and_another_error_does_not(self):
        for name, argv in self.RUNS.items():
            with self.subTest(board=name):
                code, out, err = self.run_one(name, argv, 403)
                self.assertNotEqual(code, 0)
                self.assertEqual(out, "")
                self.assertIn("HTTP 403", err)
                self.assertIn("not an empty board", err)
                self.assertIn(f"shared/boards/{name}.md", err)
                self.assertNotIn("browser tab", self.run_one(name, argv, 500)[2])


if __name__ == "__main__":
    unittest.main()
