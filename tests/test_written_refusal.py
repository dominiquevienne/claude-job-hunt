"""A board whose publisher refuses automated access in words is off until the user acknowledges the clause (#2273, `shared/setup.md` §5j).

No test here makes a request: the rules reader and the transport raise if they are reached. Every
adapter that declares `REFUSED` is found by its source, so the next board is held to this on arrival.
"""
import ast
import contextlib
import glob
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
BOARDS = os.path.join(ROOT, "shared", "boards")
sys.path.insert(0, SCRIPTS)

import _cards  # noqa: E402
import _refusal  # noqa: E402
import _robots  # noqa: E402
import checked_run  # noqa: E402

KEY = "boards.x-board.terms_acknowledged in /w/config.yml"
R = {"board": "x-board", "host": "x.example", "by": "terms", "clause": "§ 3", "says": "Keine Roboter.", "means": "No robots.",
     "at": "https://x.example/terms", "read": "2026-12-10"}


def declaring():
    """`{script stem: its REFUSED literal}` over the directory."""
    out = {}
    for path in sorted(glob.glob(os.path.join(SCRIPTS, "*.py"))):
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        if not re.search(r"^REFUSED = \{", src, re.M):
            continue
        for node in ast.parse(src).body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "REFUSED" for t in node.targets):
                out[os.path.basename(path)[:-3]] = ast.literal_eval(node.value)
    return out


def load(stem):
    spec = importlib.util.spec_from_file_location("_refused_" + stem, os.path.join(SCRIPTS, stem + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class _Keyed(unittest.TestCase):
    """The user's line, given or not; the config is never read."""

    def setUp(self):
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        _refusal._said.clear()
        self.addCleanup(_refusal._said.clear)
        self.asked = []
        self.key(None)

    def key(self, value):
        def board_value(board, key):
            self.asked.append((board, key))
            return value, f"{'' if value else 'no '}boards.{board}.{key} in /w/config.yml"
        _refusal.board_value = board_value

    def ask(self, r=R, host=None):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
            _refusal.stop(r, host)
        return e.exception.code, err.getvalue()


class OffUntilTheUserWritesTheLineAndUnchangedAfter(_Keyed):
    def test_without_the_line_it_stops_and_says_everything_the_user_needs(self):
        for value in (None, "false", "", "yes"):
            with self.subTest(value):
                self.key(value)
                code, err = self.ask()
                self.assertEqual(code, 7)
                self.assertEqual(err.count("\n"), 1, "one line: `checked_run.py` reads it by line")
                for needed in (_refusal.STOPPED, "x.example", "its terms of use, § 3", "«Keine Roboter.»", "No robots.", R["at"],
                               "read 2026-12-10", "`boards.x-board.terms_acknowledged: true`", "No request was made", "not a zero",
                               "refusal stands", "their own responsibility", "A browser tab that Claude drives is automation too"):
                    self.assertIn(needed, err)
                self.assertNotIn(_refusal.CROSSED, err)
                for advice in ("risk", "recommend", "may block"):
                    self.assertNotIn(advice, err, "the text states; it neither advises nor assesses")
                self.assertNotIn("robots.txt", err, "the terms refuse here, not the rules file")
                self.assertNotIn("override_robots", err, "that key is for a `Disallow`")

    def test_with_the_line_the_script_goes_on_and_says_the_clause_once(self):
        self.key("true")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertIsNone(_refusal.stop(R))
            _refusal.stop(R)
        err = err.getvalue()
        self.assertEqual(err.count("\n"), 1, "said once, whatever the number of requests")
        for needed in (_refusal.CROSSED, "«Keine Roboter.»", R["at"], "read 2026-12-10", KEY, "refusal stands", "responsibility", "automation too", "To stop"):
            self.assertIn(needed, err)
        self.assertNotIn(_refusal.STOPPED, err)

    def test_a_board_held_stays_off_whatever_the_user_wrote(self):
        for value in (None, "true"):
            self.key(value)
            code, err = self.ask(dict(R, held="the owner has not settled its clause on AI"))
            self.assertEqual(code, 7)
            self.assertIn("stays off whatever config.yml says: the owner has not settled its clause on AI", err)
            self.assertIn(_refusal.STOPPED, err)
            self.assertNotIn("It runs once you write", err)

    def test_a_comment_of_the_rules_file_is_called_that(self):
        _code, err = self.ask(dict(R, by="robots-comment"))
        self.assertIn("a comment of its robots.txt", err)
        self.assertNotIn("terms of use", err)

    def test_an_adapter_of_several_cards_names_the_card_of_the_host_asked(self):
        _code, err = self.ask(dict(R, boards={"x.example": "x-board", "y.example": "y-board"}), "y.example")
        self.assertIn("boards.y-board.terms_acknowledged", err)
        self.assertIn("y.example refuses", err)
        self.assertEqual(self.asked, [("y-board", "terms_acknowledged")])


class NoScriptOfSuchABoardSendsFirst(_Keyed):
    def test_the_walk_finds_the_boards_and_their_declarations_are_whole(self):
        found = declaring()
        self.assertGreaterEqual(len(found), FLOOR, "a board lost its declaration, or the walk narrowed")
        for stem, r in found.items():
            with self.subTest(stem):
                self.assertEqual([f for f in _refusal.FIELDS if not r.get(f)], [])
                self.assertIn(r["by"], _refusal.WHERE)
                self.assertRegex(r["read"], r"^20\d\d-\d\d-\d\d$")
                self.assertRegex(r["at"], r"^https?://")

    def test_nothing_leaves_not_even_for_the_rules_until_the_line_is_written(self):
        for stem, r in declaring().items():
            with self.subTest(stem):
                got, err, reached = self.run_it(stem, [checked_sweep(stem)] + OWED.get(stem, []))
                self.assertEqual((got, reached), (7, []), err[-600:])
                self.assertIn(_refusal.STOPPED, err)
                self.assertIn(r["says"], err)
                self.assertIn((r["board"], "terms_acknowledged"), self.asked)

    def test_once_it_is_written_every_script_goes_back_to_its_own_guard(self):
        self.key("true")
        for stem, r in declaring().items():
            with self.subTest(stem):
                _refusal._said.clear()
                _got, err, reached = self.run_it(stem, [checked_sweep(stem)] + OWED.get(stem, []))
                if r.get("held"):
                    self.assertEqual((_got, reached), (7, []), err[-400:])
                    self.assertIn(r["held"], err)
                    continue
                self.assertEqual(reached[:1], ["rules"], f"the rules file is asked before anything else: {err[-400:]}")
                self.assertIn(_refusal.CROSSED, err)
                self.assertIn(r["says"], err)

    def test_the_reading_of_one_advert_does_not_go_round_it(self):
        ran = 0
        for stem, r in declaring().items():
            with open(os.path.join(SCRIPTS, stem + ".py"), encoding="utf-8") as fh:
                src = fh.read()
            if 'add_parser("ad"' not in src or '"--url"' not in src:
                continue
            with self.subTest(stem):
                _got, err, reached = self.run_it(stem, ["ad", "--url", ADVERT.get(stem, f"https://{r['host']}/x-1")])
                self.assertEqual(reached, [], err[-400:])
                ran += _refusal.STOPPED in err
        self.assertGreaterEqual(ran, ADVERTS, "the stop was reached on fewer adverts than it was")

    def test_the_guard_of_each_script_stops_whatever_command_calls_it(self):
        """`jobup.py` also stops at the top of its two commands; a third one would only have its guard."""
        real = _robots.allowed
        self.addCleanup(setattr, _robots, "allowed", real)
        for stem, r in declaring().items():
            m = load(stem)
            guard = getattr(m, "gate", None) or (lambda url, f=getattr(m, "_robots_gate", None): f(url, "x"))
            reached = []
            m.robots_allowed = _robots.allowed = lambda *a, **k: reached.append(a) or sys.exit(99)
            with self.subTest(stem), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                guard(f"https://{r['host']}/x-1")
            self.assertEqual((e.exception.code, reached), (7, []), stem)

    def test_a_clause_of_one_site_does_not_stop_the_other_site_of_the_same_script(self):
        m = load("founditgulf")
        m.robots_allowed = lambda *a, **k: {"allowed": True, "reason": "the test's rule"}
        m.gate("https://www.founditgulf.com/x-1")
        self.assertEqual(self.asked, [], "the Gulf's terms carry no such clause: its board is not asked about")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.gate("https://www.foundit.com.ph/x-1")
        self.assertEqual(e.exception.code, 7)

    def test_jobly_off_leaves_cvonline_hungary_on(self):
        m = load("jobly")
        m.robots_allowed = lambda *a, **k: {"allowed": True, "reason": "the test's rule"}
        m.gate("https://www.cvonline.hu/hu/allashirdetesek")
        self.assertEqual(self.asked, [], "CVOnline Hungary has another publisher: its board is not asked about")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.gate("https://www.jobly.fi/tyopaikat")
        self.assertEqual(e.exception.code, 7)

    def test_each_hays_front_waits_for_its_own_line(self):
        """#2309: the French terms and the Spanish ones are two texts, so one line does not open the other front."""
        for code, board, other in (("fr", "hays-fr", "hays-es"), ("es", "hays-es", "hays-fr")):
            with self.subTest(code):
                _refusal._said.clear()
                _refusal.board_value = lambda b, k, o=other: ("true" if b == o else None, f"boards.{b}.{k} in /w/config.yml")
                got, err, reached = self.run_it("hays", ["search", "--limit", "1", "--host", code])
                self.assertEqual((got, reached), (7, []), err[-400:])
                self.assertIn(f"[{board}] {_refusal.STOPPED}", err)

    def test_randstad_czechia_off_leaves_the_other_fronts_on(self):
        m = load("randstadfr")
        m.robots_allowed = lambda *a, **k: {"allowed": True, "reason": "the test's rule"}
        for host in ("www.randstad.fr", "www.randstad.hu", "www.randstad.it", "www.randstad.de"):
            m._robots_gate(f"https://{host}/x-1", "x")
        self.assertEqual(self.asked, [], "each front has its own terms: their boards are not asked about")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m._robots_gate("https://www.randstad.cz/x-1", "x")
        self.assertEqual(e.exception.code, 7)
        self.assertIn("only the Czech site is off", _refusal.answer(m.REFUSED)[1])

    def run_it(self, stem, argv):
        """`(exit, stderr, what was reached)`; nothing can leave: the rules, the transport and any child are cut."""
        m, reached, undo = load(stem), [], []

        def cut(what):
            def f(*a, **k):
                reached.append(what)
                raise SystemExit(99)
            return f
        self.assertTrue(hasattr(m, "robots_allowed") or hasattr(m, "_robots"), stem)
        for obj, name, what in ((_robots, "_fetch", "rules"), (_robots, "allowed", "rules"), (m, "robots_allowed", "rules"),
                                (subprocess, "run", "sent"), (m, "_gated", None)):
            if hasattr(obj, name):
                real = getattr(obj, name)
                setattr(obj, name, cut(what) if what else type("G", (), {"urlopen": staticmethod(cut("sent"))}))
                undo.append((obj, name, real))
        was, sys.argv = sys.argv, [stem + ".py"] + argv
        err, code = io.StringIO(), 0
        try:
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                m.main()
        except SystemExit as e:
            code = e.code
        finally:
            sys.argv = was
            for obj, name, real in undo:
                setattr(obj, name, real)
        return code, err.getvalue(), reached

    def test_the_card_quotes_the_same_sentence_its_address_and_its_date(self):
        for stem, r in declaring().items():
            with self.subTest(stem):
                for host, board in r.get("boards", {r["host"]: r["board"]}).items():
                    self.card_says(stem, _refusal.of(r, host), board)

    def test_the_warning_quotes_each_host_as_its_refusal_does(self):
        """2026-12-10: the grouped warning gave Estonia and Latvia the Lithuanian sentence, which only the stop replaced."""
        told, seen = _refusal.declared(), 0
        for stem, r in declaring().items():
            for host, board in r.get("boards", {}).items():
                with self.subTest(stem, host=host):
                    err = io.StringIO()
                    with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
                        _refusal.stop(r, host)
                    own = r.get("words", {}).get(host, {})
                    for k in ("says", "at"):
                        want = own.get(k, r[k])
                        self.assertIn(want, err.getvalue())
                        self.assertIn(want, _refusal.warning([told[board]]))
                    seen += bool(own)
        self.assertGreaterEqual(seen, 2, "no host with its own sentence was read: the check is empty")

    def card_says(self, stem, r, board):
        with open(os.path.join(BOARDS, board + ".md"), encoding="utf-8") as fh:
            card = re.sub(r"\s+", " ", re.sub(r"^> ?", "", fh.read(), flags=re.M))
        self.assertIn(f"<!-- script: {stem}.py", card, "`board` is the name of the card, the one `boards:` uses")
        self.assertIn("## Refused in writing by the publisher", card)
        for k in ("says", "at", "read") + (("note",) if "note" in r else ()):
            self.assertIn(re.sub(r"\s+", " ", r[k]), card, k)
        self.assertIn(f"boards.{board}.terms_acknowledged", card)
        self.assertIn(f"<!-- terms: forbids-automation · {r['clause']} · {r['read']} -->", card)


FLOOR = 87

OWED = {"goafrica": ["--country", "ga"], "jobup": ["--site", "jobup", "--term", "dev"], "jobroom": ["--keywords", "dev"], "anefa": ["--all"],
        "hays": ["--limit", "1"], "hellowork": ["--domaine", "informatique"],
        "jobstore": ["--country", "in"], "jobvite": ["--tenant", "x"],
        "buscojobs": ["--host", "ve.buscojobs.com"], "harri": ["--tenant", "x"], "jobtoday": ["--city", "madrid"],
        "mellikar": ["--category", "manual-worker"], "bumeran": ["--site", "bumeran.com.ar"],
        "liepin": ["--path", "/city-bj/career/10101/"], "founditgulf": ["--host", "www.foundit.com.ph"],
        "toptrabajos": ["--country", "AR"], "zhaopin": ["--position", "java"],
        "randstadfr": ["--host", "cz", "--limit", "1"]}     # what a sweep of this adapter cannot start without
ADVERT = {}                                                          # an address its `ad` accepts, when the plain one is refused before the stop
ADVERTS = 0


def checked_sweep(stem):
    with open(os.path.join(SCRIPTS, stem + ".py"), encoding="utf-8") as fh:
        return checked_run.sweeps(checked_run.declared(fh.read()))[0]


class OneWarningForAllOfThemAndNothingTicked(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        self.conf = {"a": {"enabled": "true"}, "b": {"enabled": "true", "terms_acknowledged": "true"},
                     "c": {"enabled": "true", "terms_acknowledged": "false"}, "d": {"enabled": "false"}, "f": {"enabled": "true"}}
        self.where = " in /w/config.yml"
        _refusal.board_value = lambda b, k: (self.conf.get(b, {}).get(k), f"boards.{b}.{k}{self.where}")
        self.refused = {b: dict(R, board=b, host=b + ".example", at=f"https://{b}.example/terms") for b in "abcde"}
        self.addCleanup(setattr, _refusal, "declared", _refusal.declared)
        _refusal.declared = lambda: self.refused

    def said(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = _refusal.main(list(argv))
        return rc, out.getvalue(), err.getvalue()

    def test_the_enabled_boards_without_an_answer_and_no_other(self):
        rc, out, _err = self.said()
        self.assertEqual((rc, re.findall(r"(?m)^- `(\w+)`", out)), (0, ["a"]))
        self.conf["d"]["enabled"] = "true"
        _rc, out, _err = self.said()
        self.assertEqual(re.findall(r"(?m)^- `(\w+)`", out), ["a", "d"])
        self.assertIn("**2 board(s) are off", out)
        for needed in ("d.example refuses", "«Keine Roboter.»", "https://d.example/terms", "read 2026-12-10", "refusal stands", "own responsibility",
                       "automation too", "None is chosen in advance", "no answer means off", "terms_acknowledged: true", "terms_acknowledged: false"):
            self.assertIn(needed, out)

    def test_a_board_held_is_named_and_not_offered(self):
        self.refused["a"]["held"] = "not settled"
        out = self.said()[1]
        self.assertIn("nothing to choose yet", out)
        self.assertIn("`a` stays off whatever the answer: not settled", out)
        self.assertNotIn("Which of these", out)
        self.conf["d"]["enabled"] = "true"
        out = self.said()[1]
        self.assertIn("**1 board(s) are off", out)
        self.assertEqual(re.findall(r"(?m)^- `(\w+)`:", out), ["d"])
        self.assertIn("`a` stays off whatever the answer: not settled", out)

    def test_one_publisher_of_several_boards_is_quoted_once(self):
        self.conf["d"]["enabled"] = "true"
        self.refused["d"]["at"] = self.refused["a"]["at"]
        out = self.said()[1]
        self.assertIn("**2 board(s) are off", out)
        self.assertIn("- `a`, `d`: a.example, d.example refuses", out)
        self.assertEqual(out.count("«Keine Roboter.»"), 1)

    def test_a_board_about_to_be_enabled_is_named_before_it_is(self):
        self.assertEqual(re.findall(r"(?m)^- `(\w+)`", self.said("d", "e", "f")[1]), ["d", "e"])
        self.assertIn("No board to ask about", self.said("f")[1])

    def test_a_config_that_cannot_be_read_is_not_an_empty_list(self):
        self.where = " consulted: no workspace resolved".replace(" in ", "")
        rc, out, err = self.said()
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("unknown", err)


class TheWarningReadsTheRealAdapters(unittest.TestCase):
    def test_every_declaration_is_found_one_entry_per_card(self):
        owed = {b for r in declaring().values() for b in r.get("boards", {r["host"]: r["board"]}).values()}
        found = _refusal.declared()
        self.assertEqual(set(found) & owed, owed)
        for board in set(found) - owed:         # the others are stated by a card, and no adapter serves them
            with open(os.path.join(BOARDS, board + ".md"), encoding="utf-8") as fh:
                self.assertIsNone(_cards.card_script(fh.read()), board)

    def test_no_card_states_a_refusal_the_gate_does_not_know(self):
        stated = set()
        for path in glob.glob(os.path.join(BOARDS, "*.md")):
            with open(path, encoding="utf-8") as fh:
                if re.search(r"(?m)^<!-- terms: forbids-automation ", fh.read()):
                    stated.add(os.path.basename(path)[:-3])
        self.assertGreaterEqual(len(stated), 43)
        self.assertEqual(stated, set(_refusal.declared()))

    def test_a_board_read_in_a_tab_is_quoted_from_its_card_whole(self):
        found = _refusal.declared()
        scripts = {b for r in declaring().values() for b in r.get("boards", {r["host"]: r["board"]}).values()}
        tabs = set(found) - scripts
        self.assertGreaterEqual(len(tabs), 6)
        for board in tabs:
            with self.subTest(board):
                r = found[board]
                self.assertEqual([f for f in _refusal.FIELDS if not r.get(f)], [])
                self.assertNotIn("the sentence is on the card", r["says"])
                self.assertRegex(r["at"], r"^https?://")
                with open(os.path.join(BOARDS, board + ".md"), encoding="utf-8") as fh:
                    src = fh.read()
                self.assertIn(f"boards.{board}.terms_acknowledged", src)
                self.assertEqual("means" in r, "\nIn English: " in src)
                self.assertEqual("note" in r, "\nScope: " in src)
        self.assertIn("2026-09-14", found["trabajopolis"]["read"])


CARD = """# A board

<!-- hosts: www.t.example, t.example -->
<!-- script: none -->
<!-- terms: forbids-automation · § 9 · 2026-12-10 -->

## Refused in writing by the publisher

> «Pas de « robots » ici.»

In English: no «robots»
here.

<https://t.example/cgu>, read 2026-12-10.

Scope: narrow.

## Next

> «another sentence»

Held: not of this section.
"""


class NoTabIsOpenedOnABoardThatRefusesInWords(_Keyed):
    def setUp(self):
        super().setUp()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.boards, self.log = tmp.name, os.path.join(tmp.name, "board-health", "runs.jsonl")
        self.card("t-board", CARD)
        self.card("open-board", "# B\n\n<!-- script: none -->\n<!-- terms-read: no-clause · https://o.example · 2026-12-10 -->\n")

    def card(self, name, text):
        with open(os.path.join(self.boards, name + ".md"), "w", encoding="utf-8") as fh:
            fh.write(text)

    def tab(self, board):
        err = io.StringIO()
        rc = checked_run.tab(board, log=self.log, err=err, boards=self.boards)
        return rc, err.getvalue(), checked_run.entries(self.log)

    def test_without_the_line_the_tab_is_off_and_the_report_names_the_board(self):
        rc, err, log = self.tab("t-board")
        self.assertEqual(rc, 9)
        for needed in (_refusal.STOPPED, "«Pas de « robots » ici.»", "no «robots» here", "https://t.example/cgu", "§ 9", "www.t.example refuses",
                       "Scope: narrow", "boards.t-board.terms_acknowledged: true", "open no tab"):
            self.assertIn(needed, err)
        self.assertNotIn("another sentence", err)
        self.assertEqual((len(log), log[0]["verified"], log[0]["class"], log[0]["exit"]), (1, False, None, 9))
        rows = checked_run.disclaimers(self.log, "2026-01-01", "stopped")
        self.assertEqual([r[0] for r in rows], ["t-board.browser"])
        self.assertIn("t-board.browser", checked_run.stopped_block(rows))
        self.assertEqual(checked_run.disclaimers(self.log, "2026-01-01"), [])
        self.assertEqual(checked_run.last_verified(self.log), {})

    def test_with_the_line_the_tab_opens_and_the_report_says_the_clause(self):
        self.key("true")
        rc, err, _log = self.tab("t-board")
        self.assertEqual(rc, 0)
        self.assertIn(_refusal.CROSSED, err)
        self.assertEqual([r[0] for r in checked_run.disclaimers(self.log, "2026-01-01")], ["t-board.browser"])
        self.assertEqual(checked_run.disclaimers(self.log, "2026-01-01", "stopped"), [])

    def test_a_board_without_a_refusal_opens_and_an_unknown_one_does_not(self):
        rc, err, log = self.tab("open-board")
        self.assertEqual((rc, log, self.asked), (0, [], []))
        self.assertIn("no written refusal", err)
        self.assertNotIn(self.tab("no-such-card")[0], (0, 9))

    def test_a_card_whose_section_is_missing_still_keeps_the_tab_closed(self):
        self.card("t-board", CARD.split("## Refused")[0])
        rc, err, _log = self.tab("t-board")
        self.assertEqual(rc, 9)
        self.assertIn("the sentence is on the card, shared/boards/t-board.md", err)

    def test_a_card_that_only_records_the_reading_keeps_the_tab_closed_too(self):
        self.card("t-board", "# B\n\n<!-- hosts: www.t.example -->\n<!-- script: none -->\n"
                             "<!-- terms-read: forbids-automation · https://t.example/cgu · 2026-12-11 -->\n")
        rc, err, log = self.tab("t-board")
        self.assertEqual((rc, len(log)), (9, 1))
        for needed in (_refusal.STOPPED, "www.t.example refuses", "shared/boards/t-board.md", "https://t.example/cgu", "read 2026-12-11"):
            self.assertIn(needed, err)
        self.key("true")                        # the user can still go past it, in their own name
        self.assertEqual(self.tab("t-board")[0], 0)

    def test_the_other_readings_of_the_terms_close_nothing(self):
        for result in ("competing-use", "personal-use", "no-clause", "none-found", "unreadable"):
            with self.subTest(result):
                self.card("t-board", f"# B\n\n<!-- script: none -->\n<!-- terms-read: {result} · https://t.example/cgu · 2026-12-11 -->\n")
                self.assertEqual(self.tab("t-board")[0], 0)

    def test_a_board_with_a_script_is_held_to_the_same_answer_in_a_tab(self):
        err = io.StringIO()
        self.assertEqual(checked_run.tab("jobup", log=self.log, err=err), 9)
        self.assertIn(_refusal.STOPPED, err.getvalue())

    def test_the_scan_asks_before_its_first_tab(self):
        with open(os.path.join(ROOT, "skills", "job-scan", "SKILL.md"), encoding="utf-8") as fh:
            skill = fh.read()
        self.assertLess(skill.index('checked_run.py" tab <card>'), skill.index('checked_run.py" browser <card>'))


class TheLauncherKeepsItAndTheReportSaysIt(unittest.TestCase):
    SRC = ("import sys\nsys.path.insert(0, {scripts!r})\nimport _refusal\n_refusal.board_value = lambda b, k: ({on}, 'WHERE')\n"
           "RUN_CONTRACT = {{'fields': ('title', 'url'), 'sweep': ('list',)}}\n_refusal.stop({r!r})\n"
           "print('{{\"title\": \"Dev\", \"url\": \"https://x.example/1\"}}')\n{more}\n")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.log = os.path.join(self.tmp, "board-health", "runs.jsonl")

    def launch(self, on, more="", src=None):
        path = os.path.join(self.tmp, "fake.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(src or self.SRC.format(scripts=SCRIPTS, on=on, r=dict(R), more=more))
        out, err = io.StringIO(), io.StringIO()
        rc = checked_run.run(path, ["list"], log=self.log, out=out, err=err)
        with open(self.log, encoding="utf-8") as fh:
            return rc, out.getvalue(), err.getvalue(), json.loads(fh.read().splitlines()[-1])

    def report(self):
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "checked_run.py"), "--log", self.log, "disclaimers", "--since", "2026-01-01"],
                           capture_output=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_a_board_kept_out_is_neither_a_zero_nor_a_failure_and_the_report_names_it(self):
        rc, out, err, entry = self.launch(None)
        self.assertEqual((rc, out), (9, ""))
        self.assertIn("CONTRACT fake: off (exit 9)", err)
        self.assertNotIn("REPORT fake", err)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "board-requests")), "no board-request: the adapter is not broken")
        self.assertEqual((entry["class"], entry["verified"], entry["unverified"], len(entry["stopped"])), (None, False, True, 1))
        said = self.report()
        self.assertIn("NOT read", said)
        self.assertIn("«Keine Roboter.»", said)
        self.assertIn("boards.x-board.terms_acknowledged: true", said)

    def test_once_acknowledged_the_run_is_an_ordinary_one_and_the_report_says_the_clause(self):
        rc, out, err, entry = self.launch("'true'")
        self.assertEqual((rc, entry["class"], entry["verified"]), (0, None, True), err)
        self.assertIn("https://x.example/1", out)
        self.assertNotIn("stopped", entry)
        said = self.report()
        self.assertIn("Written refusals crossed or acknowledged", said)
        self.assertIn("«Keine Roboter.»", said)
        self.assertNotIn("carries no date", said)
        self.assertNotIn("NOT read", said)

    def test_another_exit_7_stays_a_closed_route_and_is_reported_as_such(self):
        rc, _out, err, entry = self.launch(None, src="import sys\nprint('ERROR: the rules refuse this path', file=sys.stderr)\nsys.exit(7)\n")
        self.assertEqual((rc, entry["class"]), (13, "route_closed"), err)
        self.assertNotIn("stopped", entry)

    def test_the_words_without_the_exit_do_not_hide_a_failure(self):
        rc, _out, err, entry = self.launch(None, src=f"import sys\nprint({_refusal.STOPPED!r}, file=sys.stderr)\nsys.exit(2)\n")
        self.assertEqual(entry["class"], "structure_changed", err)
        self.assertNotEqual(rc, 9)


if __name__ == "__main__":
    unittest.main()
