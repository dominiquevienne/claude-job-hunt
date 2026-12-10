"""The request goes out under the name the rules open (#1965, the owner's Q41 of 2026-12-10)."""

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import _robots  # noqa: E402
import _ua  # noqa: E402

HOST = "jobs.example"
LIST, PAGER, SHUT = "/jobs/list", "/jobs/list?page=2", "/account"
# `*` closes the pager and opens the list; `ClaudeBot` has a group of its own, open to both.
RULES = ("User-agent: *\nDisallow: /*page=\nDisallow: /account\n\n"
         "User-agent: ClaudeBot\nAllow: /jobs/\nDisallow: /account\n")


def fetch_body():
    spec = importlib.util.spec_from_file_location("_fb_name", os.path.join(ROOT, "bin", "fetch-body.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TheNameSentIsTheNameTheRulesOpen(unittest.TestCase):
    def _rules(self, body):
        real = _robots._fetch
        for cache in (_robots._CACHE, _robots._ALIAS):
            cache.clear()
            self.addCleanup(cache.clear)
        self.addCleanup(setattr, _robots, "_fetch", real)
        _robots._fetch = lambda host: {"state": "read", "final": host, "attempts": 1, "body": body}
        return fetch_body()

    def test_claude_user_unless_the_path_is_open_to_claudebot_alone(self):
        turned = RULES.replace("ClaudeBot", "Claude-User")
        for rules, path, want in ((RULES, LIST, "Claude-User"), (RULES, PAGER, "ClaudeBot"), (turned, PAGER, "Claude-User"),
                                  (RULES, SHUT, "Claude-User"), ("", PAGER, "Claude-User")):
            with self.subTest(path=path, want=want):
                fb = self._rules(rules)
                self.assertEqual(fb.token_for(HOST, path), want)
                self.assertEqual(fb.shown_token(fb.ua_for(want)), want)

    def test_the_guard_and_the_name_agree(self):
        """`allowed()` lets the pager through for one of our names, and it is that one `identity()` and the tool give."""
        fb = self._rules(RULES)
        self.assertIs(_robots.allowed(HOST, PAGER)["allowed"], True)
        self.assertEqual(_robots.identity(HOST, PAGER)["token"], fb.token_for(HOST, PAGER).lower())

    def test_a_redirect_is_judged_for_the_name_carried(self):
        fb, seen = self._rules(RULES), {}
        fb._gated = argparse.Namespace(urlopen=lambda req, timeout=None, context=None, allow=None:
                                       seen.update(pager=allow(HOST, PAGER)["allowed"]))
        for name, opens in (("ClaudeBot", True), ("Claude-User", False)):
            with self.subTest(name):
                fb._urlopen(urllib.request.Request(f"https://{HOST}{LIST}", headers={"User-Agent": fb.ua_for(name)}))
                self.assertIs(seen["pager"], opens)

    def test_the_tool_sends_prints_and_records_the_same_name(self):
        for path, want, other in ((LIST, "Claude-User", "ClaudeBot"), (PAGER, "ClaudeBot", "Claude-User")):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as d:
                fb, sent = self._rules(RULES), []

                class Answer(io.BytesIO):
                    status, headers = 200, {}

                    def getcode(self):
                        return 200

                    def geturl(self):
                        return f"https://{HOST}{path}"

                def urlopen(req, timeout=None, context=None, allow=None):
                    sent.append(req.get_header("User-agent"))
                    return Answer(b"<p>ok</p>")
                fb._gated = argparse.Namespace(urlopen=urlopen)
                out, err, argv = os.path.join(d, "b"), io.StringIO(), sys.argv
                sys.argv = ["fetch-body.py", f"https://{HOST}{path}", "-o", out]
                try:
                    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                        code = fb.main()
                finally:
                    sys.argv = argv
                self.assertIn(code, (0, None), err.getvalue())
                self.assertEqual(len(sent), 1)
                self.assertIn(f"; {want};", sent[0])
                self.assertNotIn(other, sent[0])
                self.assertIn(f"as {want}", err.getvalue())
                with open(out + ".provenance.json", encoding="utf-8") as fh:
                    self.assertIn(want, json.dumps(json.load(fh)))

    def test_no_third_name_can_be_carried(self):
        self.assertEqual(_ua.ua_for("claude-user"), _ua.UA)
        self.assertIn("+https://github.com/dominiquevienne/claude-job-hunt", _ua.ua_for("ClaudeBot"))
        with self.assertRaises(ValueError):
            _ua.ua_for("Googlebot")


if __name__ == "__main__":
    unittest.main()
