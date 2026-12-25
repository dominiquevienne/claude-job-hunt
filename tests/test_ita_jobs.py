"""ita_jobs.py reads the 12 cards each ITA Jobs board shows (#2841).

Shape measured LIVE 2026-12-23 (16 boards, «(N open)» titles, 12 cards each); cards below are INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t2841_ita", os.path.join(SCRIPTS, "ita_jobs.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
U = "0f0e0d0c-0000-5000-8000-0000000000"


def card(i, title=None, emp='<a class="x" href="/companies/acme">Acme &amp; Co</a>', place="Armenia · On-site"):
    title = f"Engineer {i}" if title is None else title
    return (f'<div class="card"><h2 class="text-[17px] font-semibold"><a class="card-link-target hover:underline" '
            f'href="/jobs/{U}{i:02d}">{title}</a></h2><p class="mt-0.5 truncate text-sm text-ink-soft">{emp}</p></div>'
            f'<div class="flex"><p class="text-ink-soft">{place}</p><p class="text-ink-faint">Salary not disclosed</p></div>'
            f'<div><span class="inline-flex items-center gap-1 rounded-full px-2.5 bg-x">Senior</span>'
            f'<span class="inline-flex items-center gap-1 rounded-full px-2.5 bg-y">HR</span></div>'
            f'<p class="text-sm text-ink-faint first-letter:uppercase">added 4 days ago</p>')


def page(n, *cards_):
    return 200, f"<html><head><title>HR jobs in Armenia ({n} open) · ITA Jobs</title></head><body>{''.join(cards_)}</body></html>"


def run(pages, boards=None, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(board=boards, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


ALL, HR = M.board_url("all"), M.board_url("hr")


class Parts(unittest.TestCase):

    def test_only_the_named_boards_are_asked(self):
        self.assertEqual((ALL, HR), ("https://jobs.ita.am/vacancies", "https://jobs.ita.am/vacancies/hr"))
        for b in M.BOARDS:
            self.assertTrue(M.is_board(M.board_url(b)), b)
        for bad in ("https://jobs.ita.am/vacancies/browse?page=2", "https://jobs.ita.am/api/jobs",
                    "https://jobs.ita.am/vacancies/hr?x=1", "https://jobs.ita.am/jobs/1", "http://jobs.ita.am/vacancies"):
            self.assertFalse(M.is_board(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch("https://jobs.ita.am/vacancies/browse?page=2")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_stated_count(self):
        self.assertEqual([M.stated(page(n)[1]) for n in ("1,956", "45")], [1956, 45])
        self.assertIsNone(M.stated("<title>Junior IT jobs in Armenia · ITA Jobs</title>"))


class List(unittest.TestCase):

    def test_the_record_and_the_selection_said(self):
        code, rows, err, asked = run({ALL: page("1,956", card(1), card(2, emp="Plain Bank CJSC", place="Remote · Worldwide")),
                                      HR: page(45, card(2), card(3))}, boards=["all", "hr"])
        self.assertEqual((code, [r["id"][-2:] for r in rows], asked), (0, ["01", "02", "03"], [ALL, HR]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["country"], r["salary"], r["tags"], r["age"]),
                         (f"ita-jobs:{U}01", f"https://jobs.ita.am/jobs/{U}01", "Engineer 1", "Acme & Co", "Armenia · On-site",
                          "AM", "Salary not disclosed", ["Senior", "HR"], "added 4 days ago"))
        self.assertEqual((rows[1]["employer"], rows[1]["country"]), ("Plain Bank CJSC", None))
        self.assertIn("3 distinct card(s) read on 2 board(s) — shown/stated per board: all 2/1956, hr 2/45.", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_every_board_by_default(self):
        pages = {M.board_url(b): page(5, card(i)) for i, b in enumerate(M.BOARDS)}
        code, rows, _, asked = run(pages)
        self.assertEqual((code, len(rows), asked), (0, len(M.BOARDS), [M.board_url(b) for b in M.BOARDS]))

    def test_a_board_with_no_stated_count_is_said(self):
        code, rows, err, _ = run({M.board_url("junior"): (200, "<title>Junior · ITA Jobs</title>" + card(1))}, boards=["junior"])
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("junior 1/?", err)

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card(5, title=" "), card(6, emp="")):
            code, rows, err, _ = run({HR: page(45, card(1), bad)}, boards=["hr"])
            self.assertEqual((code, len(rows)), (6, 1), bad[:120])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>Just a moment</html>"), "no «(N open)» title and no card"),
                          (page(45), "states 45 open and no card")):
            code, rows, err, _ = run({HR: got}, boards=["hr"])
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_an_unknown_board_is_refused_before_sending(self):
        code, _, err, asked = run({}, boards=["hr", "browse"])
        self.assertEqual((code, asked), (7, []))
        self.assertIn("unknown browse", err)

    def test_limit(self):
        code, rows, err, _ = run({HR: page(45, card(1), card(2))}, boards=["hr"], limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
