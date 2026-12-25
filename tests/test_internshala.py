"""internshala.py reads Internshala's job list under Claude-User, the one name its rules open it to (#2848, Q41/Q52).

Shape read 2026-12-23 («6123 Jobs», 50 then 40 cards, overlapping); cards below are INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t2848_is", os.path.join(SCRIPTS, "internshala.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(i, title=None, emp=" Acme Private Limited ", kind="job", pay="₹ 2,90,000 - 4,00,000", places=("Mumbai", "Pune")):
    title = f"Sales Associate {i}" if title is None else title
    locs = "".join(f"<span><a>{p}</a></span>" for p in places)
    return (f'<div class="container-fluid individual_internship x" id="i{i}" internshipId="{i}" employment_type="{kind}" data-href="/x">'
            f'<h2><a class="job-title-href" id="job_title" href="/job/detail/sales-associate-job-in-mumbai-at-acme{i}" target="_blank">{title}</a></h2>'
            f'<p class="company-name">{emp}</p><p class="row-1-item  locations">\n<i class="ic-16-map-pin"></i>{locs}</p>'
            f'<div class="row-1-item"><i class="ic-16-money"></i>\n<span class="desktop"> {pay} </span></div>'
            f'<div class="row-1-item"><i class="ic-16-briefcase"></i>\n<span>1 year(s)</span></div>'
            f'<div class="status-info"><i class="ic-16-reschedule"></i><span>4 days ago</span></div></div>')


def page(*cards_, n="6,123"):
    return 200, f'<title>Jobs</title><h1><span>{n}</span> Jobs</h1>{"".join(cards_)}'


def run(pages, max_pages=10, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(pages=max_pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


P1, P2, P3 = M.LIST, M.page_url(2), M.page_url(3)


class TheNameAndTheGuard(unittest.TestCase):

    def gate(self, url, verdict):
        sent = []
        with mock.patch.object(M, "robots_allowed", side_effect=lambda h, p, agents=None: (sent.append(agents), verdict)[1]), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            try:
                M.gate(url)
                code = 0
            except SystemExit as e:
                code = e.code
        return code, sent, err.getvalue()

    def test_the_rules_are_asked_for_claude_user_and_the_request_carries_it(self):
        code, sent, _ = self.gate(M.LIST, {"allowed": True, "group": "claude-user", "reason": "stub"})
        self.assertEqual((code, sent), (0, [("claude-user",)]))
        seen = []

        def fake(req, **k):
            seen.append(req.get_header("User-agent"))
            raise OSError("stub")
        with mock.patch.object(M, "gate"), mock.patch.object(M._PACE, "wait"), mock.patch.object(M._gated, "urlopen", fake), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            M.fetch(M.LIST)
        self.assertIn("; Claude-User;", seen[0])

    def test_without_the_claude_user_group_the_board_is_off(self):
        code, _, err = self.gate(M.LIST, {"allowed": True, "group": "*", "reason": "stub"})
        self.assertEqual(code, 7)
        self.assertIn("no longer name Claude-User", err)
        code, _, _ = self.gate(M.LIST, {"allowed": False, "group": "claude-user", "reason": "refused"})
        self.assertEqual(code, 7)
        code, _, _ = self.gate(M.LIST, {"allowed": None, "group": None, "reason": "unread"})
        self.assertEqual(code, 8)

    def test_only_list_pages_are_asked(self):
        self.assertEqual((P2, P3), ("https://internshala.com/jobs/page-2/", "https://internshala.com/jobs/page-3/"))
        for bad in (M.LIST + "page-1/", M.LIST + "page-0/", M.LIST + "page-12345/", M.LIST + "?x=1",
                    "https://internshala.com/job/detail/x1", "https://internshala.com/internships/", "http://internshala.com/jobs/", ""):
            self.assertFalse(M.is_list(bad), bad)
        code, _, err = self.gate("https://internshala.com/job/detail/x1", {"allowed": True, "group": "claude-user", "reason": "stub"})
        self.assertEqual(code, 7)
        self.assertIn("never sent", err)


class List(unittest.TestCase):

    def test_the_record_dedup_and_the_bound(self):
        code, rows, err, asked = run({P1: page(card(1), card(2), card(9, kind="internship")), P2: page(card(2), card(3, pay="Unpaid"))},
                                     max_pages=2)
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2", "3"], [P1, P2]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["places"], r["salary"], r["salary_min"],
                          r["salary_max"], r["salary_currency"], r["salary_period"], r["experience"], r["age"], r["country"]),
                         ("internshala:1", "https://internshala.com/job/detail/sales-associate-job-in-mumbai-at-acme1",
                          "Sales Associate 1", "Acme Private Limited", ["Mumbai", "Pune"], "₹ 2,90,000 - 4,00,000", 290000,
                          400000, "INR", "year", "1 year(s)", "4 days ago", "IN"))
        self.assertEqual((rows[2]["salary_min"], rows[2]["salary_currency"]), (None, None))
        self.assertIn("3 job(s) read on 2 page(s) in the site's order, against 6123 stated; stopped at --pages 2.", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_an_empty_page_is_the_end(self):
        code, rows, err, asked = run({P1: page(card(1)), P2: page()})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("stopped at the end of the list", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card(5, title=" "), card(6, emp=""), card(7).replace('class="job-title-href"', 'class="x"')):
            code, rows, err, _ = run({P1: page(card(1), bad)}, max_pages=1)
            self.assertEqual((code, len(rows)), (6, 1), bad[:200])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>Just a moment</html>"), "no «N Jobs» and no job card")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run({P1: page(card(1), card(2))}, max_pages=1, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
