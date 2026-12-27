"""Every new card says whether the publisher's terms were read, and no script stands behind terms that forbid it (#2273)."""

import _offline  # noqa: F401 — first: no test leaves the machine

import datetime
import glob
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import _cards  # noqa: E402
import _withdrawn  # noqa: E402

BOARDS = os.path.join(ROOT, "shared", "boards")
BACKLOG = os.path.join(ROOT, "tests", "terms-backlog.txt")
FROZEN = 15                      # 1009 names on 2026-12-10; lowered with every cut (15 on 2026-12-26)
RESULTS = ("forbids-automation", "competing-use", "permitted-in-writing", "personal-use", "no-clause", "none-found", "unreadable")
LINE = re.compile(r"(" + "|".join(RESULTS) + r") · (https?://\S+) · (20\d\d-\d\d-\d\d)")
VENDOR = re.compile(r"vendor · Q63 · 20\d\d-\d\d-\d\d")   # owner, 2026-12-16: an ATS vendor's own terms turn no ATS adapter off
OWNER_UNREAD = {"liguria-lavoro.md": re.compile(r"owner · Q79 · 20\d\d-\d\d-\d\d")}  # owner, 2026-12-21: Regione Liguria ships with its terms unread (#2208); that card only


def backlog():
    with open(BACKLOG, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]


def not_owed(text):
    """A card with no script that is closed in writing owes no reading: the owner's exclusion
    (`route: none · … sort du faisable …`) or a site outside the domain (`content: out-of-domain`) (#2273, 2026-12-19)."""
    d = _cards.declarations(text)
    if _cards.card_script(text):
        return False
    return "sort du faisable" in d.get("route", "") or d.get("content", "").startswith("out-of-domain")


SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")


def withdrawn_in(script):
    """The `WITHDRAWN` literal of `script` (`_withdrawn.py`, Q96), or None."""
    return _withdrawn.declared_in(os.path.join(SCRIPTS, script))


def complaint(name, text, excused):
    """What is wrong with one card, or None."""
    d = _cards.declarations(text)
    said = d.get("terms-read")
    if said is None:
        return None if name in excused or not_owed(text) else (
            f"{name}: no `terms-read:` line. Read the publisher's terms before its list, and say what they hold "
            f"(shared/reading-terms.md, «Read them first»).")
    m = LINE.fullmatch(said)
    if not m:
        return f"{name}: `terms-read:` is not `<{'|'.join(RESULTS)}> · <address> · YYYY-MM-DD`: {said[:80]!r}"
    try:
        datetime.date.fromisoformat(m.group(3))
    except ValueError:
        return f"{name}: `terms-read:` carries a date that does not exist: {m.group(3)}"
    if m.group(1) == "permitted-in-writing" and not re.search(r"(?m)^Allowed in writing: «[^»]*(?:AI|ClaudeBot|Claude-User)[^»]*»$", text):
        return (f"{name}: `permitted-in-writing` owes the line `Allowed in writing: «…»` with the publisher's own words for AI crawlers, "
                f"ClaudeBot or Claude-User. Rules that merely forbid nothing are not a permission (shared/reading-terms.md).")
    if m.group(1) == "forbids-automation" and "terms" not in d and not d.get("route", "none").startswith("none") and not _cards.card_script(text):
        return (f"{name}: its terms forbid automated access and it has a route, so it owes a `terms:` line and the section «Refused in "
                f"writing by the publisher»: without them the user is never asked (shared/setup.md 5j).")
    vendor = VENDOR.fullmatch(d.get("terms-scope", ""))
    if m.group(1) == "forbids-automation" and d.get("terms-scope") is not None and not vendor:
        return f"{name}: `terms-scope:` is not `vendor · Q63 · YYYY-MM-DD`: {d['terms-scope'][:60]!r}"
    owner = OWNER_UNREAD.get(name)
    if (_cards.card_script(text) and m.group(1) == "unreadable" and d.get("route", "").startswith("none")
            and not (owner and owner.fullmatch(d.get("terms-scope", ""))) and not withdrawn_in(_cards.card_script(text))):
        return (f"{name}: its terms were never read and its script stays behind `route: none`. Declare `WITHDRAWN` in "
                f"{_cards.card_script(text)} (_withdrawn.py, the owner's Q96), or read the terms.")
    if _cards.card_script(text) and not d.get("route", "").startswith("none"):
        if m.group(1) == "forbids-automation" and "terms" not in d and not vendor:
            return f"{name}: its terms forbid automated access and it ships a script. Withdraw it; only the owner opens it (`terms:`)."
        owner = OWNER_UNREAD.get(name)
        if m.group(1) == "unreadable" and not (owner and owner.fullmatch(d.get("terms-scope", ""))):
            return f"{name}: it ships a script and its terms were never read. Read them in a tab first."
    return None


def card(terms=None, script="x.py", more=""):
    return f"# X\n\n<!-- script: {script} -->\n<!-- countries: XX -->\n" + (f"<!-- terms-read: {terms} -->\n" if terms else "") + more


class ACardSaysWhetherTheTermsWereRead(unittest.TestCase):
    def test_the_more_permissive_text_counts_only_when_it_names_ai_or_us(self):
        """#2350: an open `robots.txt` is not a permission, or no clause would ever close a board."""
        line = "permitted-in-writing · https://a.example/terms · 2026-12-10"
        for more, ok in (("", False), ("\nAllowed in writing: «User-agent: * Allow: /»\n", False),
                         ("\nAllowed in writing: «AI crawlers - ALLOWED»\n", True), ("\nAllowed in writing: «ClaudeBot may read»\n", True)):
            with self.subTest(more):
                said = complaint("a.md", card(line, more=more), set())
                self.assertIsNone(said) if ok else self.assertIn("Allowed in writing", said)

    def test_an_ats_vendors_refusal_keeps_its_adapter_only_when_the_card_says_whose_terms_they_are(self):
        """Q63 (owner, 2026-12-16): «on n'éteint aucun adaptateur ATS sur la foi des conditions de son éditeur»."""
        line = "forbids-automation · https://v.example/terms · 2026-12-16"
        for more, ok in (("", False), ("<!-- terms-scope: vendor · Q63 · 2026-12-16 -->\n", True),
                         ("<!-- terms-scope: vendor -->\n", False), ("<!-- terms-scope: employer · Q63 · 2026-12-16 -->\n", False)):
            with self.subTest(more):
                said = complaint("v.md", card(line, more=more), set())
                self.assertIsNone(said) if ok else self.assertIsNotNone(said)

    def test_every_card_records_it_or_is_older_than_the_rule(self):
        excused, bad, n = set(backlog()), [], 0
        for path in sorted(glob.glob(os.path.join(BOARDS, "*.md"))):
            name = os.path.basename(path)
            if name == "README.md":
                continue
            n += 1
            with open(path, encoding="utf-8") as fh:
                bad.append(complaint(name, fh.read(), excused))
        self.assertGreater(n, 900, "the walk narrowed: it no longer sees the cards")
        self.assertEqual([b for b in bad if b], [], "\n".join(b for b in bad if b))

    def test_the_backlog_only_shrinks(self):
        names = backlog()
        self.assertEqual(len(names), len(set(names)), "a name is there twice")
        self.assertLessEqual(len(names), FROZEN, "a name was added: read the terms of that board instead")

    def test_a_card_without_the_line_fails_unless_it_is_older(self):
        self.assertIn("no `terms-read:`", complaint("new.md", card(), {"old.md"}))
        self.assertIn("no `terms-read:`", complaint("new.md", card(script="none"), {"old.md"}))       # a measured card owes it too
        self.assertIsNone(complaint("old.md", card(), {"old.md"}))

    def test_a_card_closed_in_writing_owes_no_reading_unless_it_ships_a_script(self):
        """The 20 cards that left the backlog on 2026-12-19: 15 excluded by the owner, 5 outside the domain."""
        excluded = "<!-- route: none · non faisable — « sort du faisable », décision du propriétaire -->\n"
        outside = "<!-- content: out-of-domain · a shop, not a board · 2026-12-19 -->\n"
        for more in (excluded, outside):
            with self.subTest(more):
                self.assertIsNone(complaint("new.md", card(script="none", more=more), set()))
                self.assertIn("no `terms-read:`", complaint("new.md", card(more=more), set()) or "")    # a script still owes it
        prose = "\nThe owner once wrote « sort du faisable » about a neighbour.\n<!-- content: measured · out-of-domain later · 2026-12-19 -->\n"
        self.assertIn("no `terms-read:`", complaint("new.md", card(script="none", more=prose), set()) or "")  # prose is no declaration

    def test_each_result_is_accepted_and_another_shape_is_not(self):
        for r in RESULTS:
            with self.subTest(r):
                self.assertIsNone(complaint("a.md", card(f"{r} · https://a.example/terms · 2026-12-10", script="none",
                                                        more="\nAllowed in writing: «AI crawlers - ALLOWED»\n"), set()))
        for wrong in ("read · https://a.example/terms · 2026-12-10", "no-clause · 2026-12-10", "no-clause · https://a.example/terms",
                      "no-clause · the footer · 2026-12-10", "no-clause · https://a.example/terms · 2026-12-10 · and more"):
            with self.subTest(wrong):
                self.assertIn("is not", complaint("a.md", card(wrong), {"a.md"}))                     # being older excuses no wrong line
        self.assertIn("does not exist", complaint("a.md", card("no-clause · https://a.example/terms · 2026-13-41"), set()))

    def test_no_script_behind_terms_that_forbid_it_or_were_not_read(self):
        forbids, unread = "forbids-automation · https://a.example/terms · 2026-12-10", "unreadable · https://a.example/terms · 2026-12-10"
        self.assertIn("Withdraw it", complaint("a.md", card(forbids), {"a.md"}))
        self.assertIn("never read", complaint("a.md", card(unread), set()))
        # Q79 (owner, 2026-12-21): only the owner's own line lets a script ship over unread terms, and only that line.
        q79 = "<!-- terms-scope: owner · Q79 · 2026-12-21 -->\n"
        self.assertIsNone(complaint("liguria-lavoro.md", card(unread, more=q79), set()))
        for other in ("a.md", "liguria.md", "lavoroperte-puglia.md", "x-liguria-lavoro.md"):
            with self.subTest(other=other):                                                        # the owner's line covers no other card
                self.assertIn("never read", complaint(other, card(unread, more=q79), set()))
        for wrong in ("vendor · Q63 · 2026-12-16", "owner · Q78 · 2026-12-21", "owner · Q79", "owner"):
            with self.subTest(wrong):
                self.assertIn("never read", complaint("liguria-lavoro.md", card(unread, more=f"<!-- terms-scope: {wrong} -->\n"), set()))
        tab = "<!-- route: browser · 12 · 2026-12-10 -->\n"
        self.assertIn("owes a `terms:` line", complaint("a.md", card(forbids, script="none", more=tab), {"a.md"}))
        self.assertIsNone(complaint("a.md", card(forbids, script="none", more=tab + "<!-- terms: forbids-automation · § 4 · 2026-12-10 -->\n"), set()))
        self.assertIsNone(complaint("a.md", card(forbids, script="none"), set()))                     # no route: the tab check is enough
        self.assertIsNone(complaint("a.md", card("no-clause · https://a.example/terms · 2026-12-10"), set()))
        self.assertIsNone(complaint("a.md", card("competing-use · https://a.example/terms · 2026-12-10"), set()))
        self.assertIsNone(complaint("a.md", card(forbids, more="<!-- terms: forbids-automation · clause 4 · 2026-12-10 -->\n"), set()))
        self.assertIsNone(complaint("a.md", card(forbids, more="<!-- route: none · non faisable · 2026-12-10 -->\n"), set()))
        # Q96 (owner, 2026-12-24): `route: none` no longer hides a script over unread terms; only a WITHDRAWN script does.
        off = "<!-- route: none · withdrawn until its terms are read — owner, Q96, 2026-12-24 · 2026-12-24 -->\n"
        self.assertIn("Declare `WITHDRAWN`", complaint("a.md", card(unread, more=off), set()))
        self.assertIsNone(complaint("mabumbe.md", card(unread, script="mabumbe.py", more=off), set()))
        self.assertIn("Declare `WITHDRAWN`", complaint("a.md", card(unread, script="jobup.py", more=off), set()))


if __name__ == "__main__":
    unittest.main()
