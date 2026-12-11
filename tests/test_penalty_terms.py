"""Boards whose terms set a sum of money (#2273, #2350): CV Market's three sites, 10 000 euros for each query; Posao.hr,
5 000 euros; AllJobs, 1 000 shekels, read in a tab. Each is off until the user writes its line, opens with it, and both
sentences say the sum on its own and who would owe it. No key keeps a board off whatever the user writes."""

import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import glob
import importlib.util
import io
import os
import re
import socket
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import _refusal  # noqa: E402
import _robots  # noqa: E402

SITES = {"lt": ("cvmarket-lt", "www.cvmarket.lt", "automatinius tyrimus be žmonių dalyvavimo", "sumokėti 10 000 eurų baudą"),
         "lv": ("cvmarket-lv", "www.cvmarket.lv", "automātiskie robotu vaicājumi", "10 000 eiro par katru pārkāpumu"),
         "ee": ("cvkeskus", "www.cvkeskus.ee", "automaatseid päringuid", "leppetrahvi 10 000 eurot iga rikkumise eest")}


class _Penalty(unittest.TestCase):
    SCRIPT = None

    def setUp(self):
        spec = importlib.util.spec_from_file_location("_penalty_under_test", os.path.join(SCRIPTS, self.SCRIPT))
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.reached, self.left = [], []
        self.addCleanup(lambda: self.assertEqual(self.left, [], "recorded, because `Pace` swallows what it is told"))
        self.mod.robots_allowed = lambda *a, **k: self.reached.append("rules") or {"allowed": True}
        self.mod._gated = type("G", (), {"urlopen": staticmethod(lambda *a, **k: self.reached.append("sent") or sys.exit(99))})
        # `Pace` reads the host's rules on its first wait: run alone, without `test_core`'s cut, this file would reach the host.
        self.mod.Pace = lambda *a, **k: type("P", (), {"wait": staticmethod(lambda: None)})()
        self.mod._PACE = self.mod.Pace()
        for obj, name in ((_robots, "_fetch"), (socket, "getaddrinfo")):
            self.addCleanup(setattr, obj, name, getattr(obj, name))
            setattr(obj, name, self.cut)
        for name, value in (("board_value", lambda b, k: (self.line, f"boards.{b}.{k} in /w/config.yml")), ("_said", set())):
            self.addCleanup(setattr, _refusal, name, getattr(_refusal, name))
            setattr(_refusal, name, value)
        self.addCleanup(setattr, sys, "argv", sys.argv)

    def cut(self, *a, **k):
        self.left.append(a[:1])
        raise AssertionError(f"a request was about to leave: {a[:1]}")

    def run_list(self, *argv):
        sys.argv, err = [self.SCRIPT, "list", *argv], io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
            self.mod.main()
        return e.exception.code, err.getvalue()


OWES = "The user is the one who would owe it."


class ThreeSitesWithAPenalty(_Penalty):
    SCRIPT = "cvmarket.py"
    SUM = "A SUM OF MONEY IS SET: 10 000 euros from each offender for each violation, and each automatic query is one. " + OWES

    def test_nothing_is_sent_to_any_of_the_three_without_the_line(self):
        self.assertEqual(sorted(self.mod.SITES), sorted(SITES), "a site was added: read its terms, then add it here")
        for self.line in (None, "false"):
            for site, (board, host, _ban, _penalty) in SITES.items():
                with self.subTest(site, line=self.line):
                    code, err = self.run_list("--site", site)
                    self.assertEqual((code, self.reached), (7, []), err)
                    self.assertIn(f"[{board}] {_refusal.STOPPED} — {host} refuses", err)
                    self.assertIn(f"`boards.{board}.terms_acknowledged: true`", err)
                    self.assertIn(self.SUM, err)

    def test_the_line_opens_each_of_the_three_and_the_sum_is_still_said(self):
        self.line = "true"
        for site, (board, host, _ban, _penalty) in SITES.items():
            with self.subTest(site):
                self.reached.clear()
                _refusal._said.clear()
                _code, err = self.run_list("--site", site)
                self.assertEqual(self.reached[:1], ["rules"], err)
                self.assertIn(f"[{board}] {_refusal.CROSSED} — {host} refuses", err)
                self.assertIn(self.SUM, err)

    def test_each_site_is_quoted_in_its_own_words_ban_and_penalty(self):
        self.line = None
        for site, (_board, host, ban, penalty) in SITES.items():
            with self.subTest(site):
                _code, err = self.run_list("--site", site)
                says = err.split("«")[1].split("»")[0]
                self.assertIn(ban, says)
                self.assertIn(penalty, says)
                self.assertIn(f"— https://{host}/agreements.php, read 2026-12-10", err)
                self.assertIn("every query that breaks this rule counts as a separate violation", err)

    def test_the_grouped_warning_offers_the_three_each_with_its_sum(self):
        self.line = None
        rows = [r for b, r in sorted(_refusal.declared().items()) if b in {s[0] for s in SITES.values()}]
        said = _refusal.warning(rows)
        self.assertEqual(len(rows), 3)
        self.assertIn("**3 board(s) are off", said)
        self.assertIn("terms_acknowledged: true", said)
        for board, host, ban, penalty in SITES.values():
            line = next(x for x in said.split("\n") if x.startswith(f"- `{board}`: "))
            for owed in (host, f"https://{host}/agreements.php", ban, penalty, self.SUM):
                self.assertIn(owed, line)


class ThisFileLeavesTheMachineForNothing(_Penalty):
    """2026-12-11: run alone, without `test_core`'s cut, its first version read four hosts' rules."""
    SCRIPT = "posao_hr.py"

    def test_the_rules_reader_and_the_lookup_are_both_cut(self):
        for ask in (lambda: _robots._fetch("example.invalid"), lambda: socket.getaddrinfo("example.invalid", 443)):
            with self.assertRaisesRegex(AssertionError, "about to leave: .'example.invalid'"):
                ask()
        self.assertEqual(self.left, [("example.invalid",)] * 2)
        self.left.clear()


class PosaoHr(_Penalty):
    SCRIPT = "posao_hr.py"
    SUM = "A SUM OF MONEY IS SET: 5 000 euros from the user who collects adverts"

    def test_off_without_the_line_and_the_sum_is_said(self):
        for self.line in (None, "false"):
            with self.subTest(self.line):
                code, err = self.run_list()
                self.assertEqual((code, self.reached), (7, []), err)
                self.assertIn(f"[posao-hr] {_refusal.STOPPED} — www.posao.hr refuses", err)
                self.assertIn("a contractual penalty in the amount of EUR 5,000 against that user", err.split("«")[1].split("»")[0])
                self.assertIn(self.SUM, err)
                self.assertIn(OWES, err)

    def test_the_line_opens_it(self):
        self.line = "true"
        _code, err = self.run_list()
        self.assertEqual(self.reached[:1], ["rules"], err)
        self.assertIn(self.SUM, err)


# The boards no answer used to open, until 2026-12-11.
WERE_CLOSED = ("cvkeskus", "cvmarket-lv", "cvmarket-lt", "posao-hr", "rabota-md", "zhaopin", "alljobs")
MONEY = re.compile(r"(?i)\b(?:EUR|USD|GBP|CHF)\s?\d|\d[\d  .,]*\s?(?:eur[aiou]?\w*|€|\$|£|₪|ש\"ח|shekels?|dollars?|francs?|руб\w*|元)(?!\w)")


class NoBoardStaysOffWhateverTheUserAnswers(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        self.line = None
        _refusal.board_value = lambda b, k: (self.line, f"boards.{b}.{k} in /w/config.yml")
        self.all = _refusal.declared()

    def test_every_board_opens_with_its_line_and_only_with_it(self):
        self.assertEqual([b for b in WERE_CLOSED if b not in self.all], [])
        for self.line, may in ((None, False), ("false", False), ("true", True)):
            self.assertEqual([b for b, r in sorted(self.all.items()) if _refusal.answer(r)[0] is not may], [], self.line)

    def test_the_key_that_closed_a_board_for_good_does_not_come_back(self):
        self.line = "true"
        r = dict(self.all["zhaopin"], held="anything")
        self.assertTrue(_refusal.answer(r)[0])
        self.assertIn("Which of these does the user keep?", _refusal.warning([r]))
        self.assertEqual([b for b, r in self.all.items() if "held" in r], [])
        for path in glob.glob(os.path.join(ROOT, "shared", "boards", "*.md")):
            with open(path, encoding="utf-8") as fh:
                self.assertNotRegex(fh.read(), r"(?m)^Held: |^\*\*Off(?: by default)?, and held", os.path.basename(path))

    def test_alljobs_says_its_sum_in_the_tab_answer(self):
        for self.line, word in ((None, _refusal.STOPPED), ("true", _refusal.CROSSED)):
            said = _refusal.answer(self.all["alljobs"])[1]
            self.assertIn(word, said)
            self.assertIn("A SUM OF MONEY IS SET: 1 000 shekels from the user for each breach of § 5. " + OWES, said)

    def test_a_clause_with_a_sum_always_says_it_on_its_own(self):
        with_sum = {b for b, r in self.all.items() if MONEY.search(" ".join(r.get(k, "") for k in ("says", "means", "clause", "note")))}
        self.assertEqual(with_sum, {"cvkeskus", "cvmarket-lv", "cvmarket-lt", "posao-hr", "alljobs"}, "a new sum: give the board its `penalty`")
        self.assertEqual({b for b, r in self.all.items() if r.get("penalty")}, with_sum)
        for b in with_sum:
            self.assertRegex(self.all[b]["penalty"], MONEY, b)

    def test_a_board_without_a_sum_is_told_of_none(self):
        self.assertNotIn("SUM OF MONEY", _refusal.answer(self.all["rabota-md"])[1])


if __name__ == "__main__":
    unittest.main()
