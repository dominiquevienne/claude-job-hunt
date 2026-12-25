"""jobfinder_am.py reads JobFinder.am's server-rendered vacancy list with its deadlines (#2843).

Shape measured LIVE 2026-12-23 (20 cards a page, 8 pages, no stated count); cards below are INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t2843_jf", os.path.join(SCRIPTS, "jobfinder_am.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(i, title=None, emp=" Acme &amp; Co ", end="14/01/2027", where=("Kotayk", "Abovyan")):
    title = f"Մասնագետ {i}" if title is None else title
    loc = " / ".join(f"<span>{w}</span>" for w in where)
    return (f'<div class="d-flex job_item"><div class="job-company-position desktop">\n    '
            f'<a href="https://www.jobfinder.am/en/jobs/masnaget-{i}/{i}"\n       class="j-position">{title}</a>'
            f'<div class="j-company mt-2"><a href="/en/company/acme/1">{emp}</a></div></div>'
            f'<div class="j-schedule schedule_1 ml-0"> Full Time </div><div class="j-end-date"><span class="j-date">{end}</span></div>'
            f'<div class="j-location mt-2"> {loc} </div></div>')


def page(n_links, *cards_):
    pager = "".join(f'<a href="https://www.jobfinder.am/en/jobs?page={k}">{k}</a>' for k in n_links)
    return 200, f'<div class="jobs">{"".join(cards_)}</div>{pager}'


def run(pages, max_pages=30, limit=None):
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


class Parts(unittest.TestCase):

    def test_only_list_pages_are_asked(self):
        for good in (P1, P2, M.page_url(8), M.page_url(1234)):
            self.assertTrue(M.is_list(good), good)
        for bad in (M.LIST + "?page=1", M.LIST + "?page=0", M.LIST + "?page=12345", M.LIST + "?page=2&fields[]=3",
                    "https://www.jobfinder.am/jobs", "https://www.jobfinder.am/en/jobs/x/1", "http://www.jobfinder.am/en/jobs", ""):
            self.assertFalse(M.is_list(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch("https://www.jobfinder.am/en/jobs/x/1")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_day(self):
        self.assertEqual([M.day_of(s) for s in ("14/01/2027", "31/02/2027", "2027-01-14", "")], ["2027-01-14", None, None, None])


class List(unittest.TestCase):

    def test_the_record_and_the_end(self):
        code, rows, err, asked = run({P1: page((2, 3), card(1), card(2, where=("Russia", "Moscow"))),
                                      P2: page((1, 3), card(2), card(3)), P3: page((1, 2), card(4))})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2", "3", "4"], [P1, P2, P3]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["schedule"], r["deadline"], r["place"], r["country"]),
                         ("jobfinder-am:1", "https://www.jobfinder.am/en/jobs/masnaget-1/1", "Մասնագետ 1", "Acme & Co", "Full Time",
                          "2027-01-14", "Kotayk / Abovyan", "AM"))
        self.assertEqual((rows[1]["place"], rows[1]["country"]), ("Russia / Moscow", None))
        self.assertIn("4 vacancy(ies) read on 3 page(s), stopped at the end of the list; the pager's last page was 3", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_one_page_and_an_empty_page_end_the_list(self):
        code, rows, err, asked = run({P1: page((), card(1))})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1]))
        self.assertIn("stopped at the end of the list; the pager's last page was not shown", err)
        code, rows, err, asked = run({P1: page((2, 3), card(1)), P2: (200, '<div class="job_item">none</div>')})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))

    def test_the_page_bound(self):
        code, rows, err, asked = run({P1: page((2, 3), card(1)), P2: page((1, 3), card(2))}, max_pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at --pages 2", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card(5, title=" "), card(6, emp=""), card(7, end="soon")):
            code, rows, err, _ = run({P1: page((), card(1), bad)})
            self.assertEqual((code, len(rows)), (6, 1), bad[150:260])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>Just a moment</html>"), "no vacancy card")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run({P1: page((), card(1), card(2))}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
