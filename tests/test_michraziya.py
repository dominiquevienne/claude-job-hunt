"""michraziya.py reads page 1 of each of the 12 field pages of jobs.michraziya.co.il — off by default under § 6 of its
terms — and never asks an address with a query string or a post page (#2808).

Measured 2026-12-23 by `bin/fetch-body.py` (the single reading; no live run of the script): `/field/it` states 139 and
holds 20 cards; `/field/it?page=2` and `/?page=2` answer 403. Cards below are INVENTED in that shape.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t2808_michraziya", os.path.join(SCRIPTS, "michraziya.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
IT, LEGAL = M.field_url("it"), M.field_url("legal")


def card(ident, title=None, pub="המכון הגיאולוגי", city="ירושלים", unit="אגף סייסמולוגיה", closes="23/12/2026 · נסגר היום"):
    title = f"מרכז/ת מחקר {ident}" if title is None else title
    extra = f'<span class="ps-sep">·</span><span>{unit}</span>' if unit else ""
    return (f'<li class="ps-card jb-card is-soon"> <div class="ps-card-source"> <span class="ps-card-pub">{pub}</span> '
            f'<span class="ps-sep">·</span><span>{city}</span> {extra} '
            f'<span class="ps-sep">·</span><span class="ps-badge-kind">לעובדי הגוף המפרסם בלבד</span> '
            f'<button type="button" class="ps-fav" data-fav="{ident}"></button> </div> '
            f'<h3 class="ps-card-title"><a href="/{ident}">{title}</a></h3> '
            f'<p class="ps-card-snip jb-card-summary">Summary never kept</p> <div class="ps-facts"> '
            f'<div class="ps-fact is-urgent"> <span class="ps-fact-label">מועד אחרון להגשה</span> '
            f'<span class="ps-fact-value tnum">{closes}</span> </div> '
            f'<div class="ps-fact"><span class="ps-fact-label">מי יכול להגיש</span><span class="ps-fact-value">פתוח לכולם</span></div> '
            f'<div class="ps-fact"><span class="ps-fact-label">היקף משרה</span><span class="ps-fact-value">50% משרה</span></div> '
            f'<div class="ps-fact"><span class="ps-fact-label">תחום</span><span class="ps-fact-value">מחשוב ודיגיטל</span></div> '
            f'</div> </li>')


def page(n, *cards_):
    return 200, (f'<meta name="description" content="משרות מחשוב ודיגיטל: {n} פתוחות כעת. רק משרות שמועד ההגשה שלהן לא עבר">'
                 f'<ol>{"".join(cards_)}</ol><a href="/field/it?page=2">2</a>')


def run(answers, field=None, limit=None):
    asked = []

    def get(url):
        asked.append(url)
        return answers[url]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(field=field, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


class Parts(unittest.TestCase):

    def test_the_count_and_the_day(self):
        self.assertEqual([M.stated(page(x)[1]) for x in ("139", "1,013", "0")], [139, 1013, 0])
        self.assertIsNone(M.stated("<h1>משרות</h1>"))
        self.assertEqual([M.day_of(s) for s in ("23/12/2026 · נסגר היום", "04/01/2027", "", "2026-12-23")],
                         ["2026-12-23", "2027-01-04", None, None])

    def test_only_a_field_page_without_a_query_is_asked(self):
        for s in M.FIELDS:
            self.assertTrue(M.is_field(M.field_url(s)), s)
        for bad in (IT + "?page=2", "https://jobs.michraziya.co.il/?page=2", "https://jobs.michraziya.co.il/21404",
                    "https://jobs.michraziya.co.il/field/nope", "http://jobs.michraziya.co.il/field/it",
                    "https://jobs.michraziya.co.il/in/x", "https://jobs.michraziya.co.il/sitemap-posts.xml", ""):
            self.assertFalse(M.is_field(bad), bad)

    def test_the_address_guard_holds_once_the_line_is_written(self):
        sent = []
        ok = {"allowed": True, "reason": "stub"}
        with mock.patch.object(M._refusal, "stop", return_value=None), \
                mock.patch.object(M, "robots_allowed", return_value=ok), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                M.fetch(IT + "?page=2")
        self.assertEqual((e.exception.code, sent), (M.EXIT_REFUSED, []))
        self.assertIn("never sent", err.getvalue())


class List(unittest.TestCase):

    def test_page_one_of_each_field_and_the_window_is_said(self):
        code, rows, err, asked, _ = run({IT: page(139, card(1), card(2)), LEGAL: page(72, card(2), card(3))},
                                        field=["it", "legal"])
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2", "3"], [IT, LEGAL]), err)
        self.assertIn("3 vacancy(ies) read on page 1 of 2 field page(s), whose counts add up to 211", err)
        self.assertIn("a window on the newest only", err)

    def test_by_default_every_field_is_read_and_the_pager_never(self):
        answers = {M.field_url(s): page(1, card(i)) for i, s in enumerate(M.FIELDS)}
        code, rows, _, asked, _ = run(answers)
        self.assertEqual((code, len(rows), asked), (0, 12, [M.field_url(s) for s in M.FIELDS]))

    def test_an_unknown_field_is_refused_before_sending(self):
        code, _, err, asked, _ = run({}, field=["it", "nope"])
        self.assertEqual((code, asked), (7, []))
        self.assertIn("nope", err)

    def test_the_record(self):
        _, rows, _, _, raw = run({IT: page(1, card(21404))}, field=["it"])
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["unit"], r["closes"],
                          r["who_may_apply"], r["scope"], r["field"], r["country"]),
                         ("michraziya:21404", "https://jobs.michraziya.co.il/21404", "מרכז/ת מחקר 21404", "המכון הגיאולוגי",
                          "ירושלים", "אגף סייסמולוגיה", "2026-12-23", "פתוח לכולם", "50% משרה", "מחשוב ודיגיטל", "IL"))
        self.assertNotIn("never kept", raw)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_a_card_without_a_unit(self):
        _, rows, _, _, _ = run({IT: page(1, card(1, unit=""))}, field=["it"])
        self.assertEqual((rows[0]["place"], rows[0]["unit"]), ("ירושלים", None))

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card(5).replace('href="/5"', 'href="/x5"'), card(6, title=" ")):
            code, rows, err, _, _ = run({IT: page(3, card(1), bad)}, field=["it"])
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]), bad[:60])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_or_a_challenge_is_broken(self):
        for got, said in (((403, ""), "HTTP 403"), ((200, "<title>Un instant…</title>"), "no «N פתוחות כעת»"),
                          (page(4), "the page states 4 and no card")):
            code, rows, err, _, _ = run({IT: got}, field=["it"])
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _, _ = run({IT: page(2, card(1), card(2))}, field=["it"], limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


class OffByDefault(unittest.TestCase):

    def test_no_request_leaves_unless_the_user_has_written_the_line(self):
        sent, asked = [], []
        with mock.patch.object(M._refusal, "answer", return_value=(False, "michraziya: off")), \
                mock.patch.object(M, "robots_allowed", side_effect=lambda *a, **k: asked.append(a)), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                M.fetch(IT)
        self.assertEqual((e.exception.code, sent, asked), (M.EXIT_REFUSED, [], []))
        self.assertIn("michraziya: off", err.getvalue())


if __name__ == "__main__":
    unittest.main()
