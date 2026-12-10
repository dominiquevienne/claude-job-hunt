"""CV Market's three sites set 10 000 euros for each automatic query (article 2.10, read 2026-12-10): `cvmarket.py`
sends nothing to any of them, whatever the user wrote, and quotes the sentence of the site it was asked for (#2273)."""

import contextlib
import importlib.util
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import _refusal  # noqa: E402

SITES = {"lt": ("cvmarket-lt", "www.cvmarket.lt", "automatinius tyrimus be žmonių dalyvavimo", "sumokėti 10 000 eurų baudą"),
         "lv": ("cvmarket-lv", "www.cvmarket.lv", "automātiskie robotu vaicājumi", "10 000 eiro par katru pārkāpumu"),
         "ee": ("cvkeskus", "www.cvkeskus.ee", "automaatseid päringuid", "leppetrahvi 10 000 eurot iga rikkumise eest")}


class ThreeSitesWithAPenaltyStayOff(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("_cvmarket_held", os.path.join(SCRIPTS, "cvmarket.py"))
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.reached = []
        self.mod.robots_allowed = lambda *a, **k: self.reached.append("rules") or {"allowed": True}
        self.mod._gated = type("G", (), {"urlopen": staticmethod(lambda *a, **k: self.reached.append("sent") or sys.exit(99))})
        for name, value in (("board_value", lambda b, k: (self.line, f"boards.{b}.{k} in /w/config.yml")), ("_said", set())):
            self.addCleanup(setattr, _refusal, name, getattr(_refusal, name))
            setattr(_refusal, name, value)
        self.addCleanup(setattr, sys, "argv", sys.argv)

    def run_site(self, site):
        sys.argv, err = ["cvmarket.py", "list", "--site", site], io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
            self.mod.main()
        return e.exception.code, err.getvalue()

    def test_nothing_is_sent_to_any_of_the_three_whatever_the_user_wrote(self):
        self.assertEqual(sorted(self.mod.SITES), sorted(SITES), "a site was added: read its terms, then add it here")
        for self.line in (None, "true", "false"):
            for site, (board, host, _ban, _penalty) in SITES.items():
                with self.subTest(site, line=self.line):
                    code, err = self.run_site(site)
                    self.assertEqual((code, self.reached), (7, []), err)
                    self.assertIn(f"[{board}] {_refusal.STOPPED} — {host} refuses", err)
                    self.assertIn("stays off whatever config.yml says", err)

    def test_each_site_is_quoted_in_its_own_words_ban_and_penalty(self):
        self.line = None
        for site, (_board, host, ban, penalty) in SITES.items():
            with self.subTest(site):
                _code, err = self.run_site(site)
                says = err.split("«")[1].split("»")[0]
                self.assertIn(ban, says)
                self.assertIn(penalty, says)
                self.assertIn(f"— https://{host}/agreements.php, read 2026-12-10", err)
                self.assertIn("10 000 euros from each offender", err)
                self.assertIn("every query that breaks this rule counts as a separate violation", err)

    def test_the_grouped_warning_tells_the_three_and_offers_none(self):
        self.line = None
        rows = [r for b, r in sorted(_refusal.declared().items()) if b in {s[0] for s in SITES.values()}]
        said = _refusal.warning(rows)
        self.assertEqual(len(rows), 3)
        self.assertNotIn("terms_acknowledged: true", said)
        for board, host, _ban, _penalty in SITES.values():
            self.assertIn(f"`{board}` stays off whatever the answer", said)
            self.assertIn(f"https://{host}/agreements.php", said)


if __name__ == "__main__":
    unittest.main()
