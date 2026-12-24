"""airswift.py reads Airswift's jobs list, whole or filtered by place (#2783).

Measured LIVE 2026-12-23: `/jobs` states «Found 795 jobs on 33 pages», 24 server-rendered cards a
page, pager `?page_num=N`; `?location=Papua+New+Guinea` states «Found 6 jobs on 1 page»; a place
the site does not know states «Found 0» too. Cards below are INVENTED in that shape.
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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

L = "https://www.airswift.com/jobs"
PG = "Papua New Guinea"


def card(ident, title=None, where="Port Moresby , Papua New Guinea", day="19 Nov 2026", kind="Contract"):
    slug = f"role-{ident}"
    t = f'<p class="c-card-job-item__title"> <a href="/jobs/{slug}"> {title if title is not None else "Role " + ident} </a> </p>'
    w = (f'<p class="c-card-job-item__location"> <img src="x/location.svg" class="c-card-job-item__top-icon" '
         f'alt="Location"> {where} </p>') if where is not None else ""
    d = f'<img src="x/calendar.svg" alt="Date Published"> {day} </p>' if day is not None else "</p>"
    return ('<article class="c-card-job-item"> <div class="c-card-job-item__top"> <p class="x">'
            f'<img src="x/contract.svg" alt="Employment Type"> {kind} </p> <p class="y"> {d} </div> <div> {w} {t}'
            '<p class="c-card-job-item__summary"> Qualifications ... </p> </div> </article>')


def page(cards, total, pages):
    head = f'<p class="c-card-job-header__summary"> Found {total} jobs on {pages} pages </p>' if total is not None else ""
    return 200, f'<header>{head}</header><div class="c-card-job__list">{"".join(cards)}</div>'


def load():
    spec = importlib.util.spec_from_file_location("_t2783_airswift", os.path.join(SCRIPTS, "airswift.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(m, pages, location=None, max_pages=40, limit=None):
    asked = []

    def get(url):
        asked.append(url)
        return pages[url]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            m.cmd_list(argparse.Namespace(location=location, pages=max_pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


class List(unittest.TestCase):

    def test_the_whole_list_is_walked_to_the_stated_last_page_and_held_against_its_count(self):
        m = load()
        pages = {L: page([card("1000001"), card("1000002")], 3, 2),
                 f"{L}?page_num=2": page([card("1000003", where="Baku , Azerbaijan")], 3, 2)}
        code, rows, err, asked = run(m, pages)
        self.assertEqual(code, 0, err)
        self.assertEqual([r["id"] for r in rows], ["1000001", "1000002", "1000003"])
        self.assertEqual(asked, [L, f"{L}?page_num=2"])
        self.assertIn("3 job(s) read on 2 page(s); the site states 3 on 2 page(s)", err)

    def test_the_record(self):
        m = load()
        code, rows, err, _ = run(m, {L: page([card("1283617", title="Chief Financial Officer",
                                                    where="Port Moresby , National Capital District , Papua New Guinea")], 1, 1)})
        self.assertEqual(code, 0, err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["place"], r["country"], r["posted"], r["employment_type"]),
                         ("airswift:1283617", "https://www.airswift.com/jobs/role-1283617", "Chief Financial Officer",
                          "Port Moresby, National Capital District, Papua New Guinea", PG, "2026-11-19", "Contract"))
        for k in load().RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_a_repeated_card_is_read_once_and_a_short_list_is_partial(self):
        m = load()
        pages = {L: page([card("1000001"), card("1000001")], 3, 1)}
        code, rows, err, _ = run(m, pages)
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("1 read of the 3 the site states: 2 missing", err)

    def test_a_card_that_does_not_read_is_partial(self):
        m = load()
        for bad in (card("1000002", where=None), card("1000002", day=None), card("1000002", day="yesterday"),
                    card("1000002", title="")):
            code, rows, err, _ = run(m, {L: page([card("1000001"), bad], 2, 1)})
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1000001"]), bad[:80])
            self.assertIn("1 card(s) did not read", err)

    def test_the_page_bound_is_said_and_is_not_partial(self):
        m = load()
        pages = {L: page([card("1000001")], 3, 3)}
        code, rows, err, asked = run(m, pages, max_pages=1)
        self.assertEqual((code, len(rows), asked), (0, 1, [L]))
        self.assertIn("stopped at the --pages bound (1) of 3", err)

    def test_the_filter_goes_into_the_address_and_its_pages(self):
        m = load()
        u1, u2 = f"{L}?location=Papua+New+Guinea", f"{L}?location=Papua+New+Guinea&page_num=2"
        code, rows, err, asked = run(m, {u1: page([card("1000001")], 2, 2), u2: page([card("1000002")], 2, 2)}, location=PG)
        self.assertEqual((code, asked, len(rows)), (0, [u1, u2], 2), err)
        self.assertIn("in 'Papua New Guinea'", err)

    def test_a_filter_that_did_not_filter_stops_the_run(self):
        m = load()
        u1 = f"{L}?location=Papua+New+Guinea"
        code, rows, err, _ = run(m, {u1: page([card("1000001", where="Baku , Azerbaijan"),
                                              card("1000002", where="Perth , Australia")], 795, 33)}, location=PG)
        self.assertEqual((code, rows), (2, []))
        self.assertIn("the filter did not filter", err)

    def test_a_card_outside_the_place_among_matching_ones_is_kept_and_named(self):
        m = load()
        u1 = f"{L}?location=Papua+New+Guinea"
        code, rows, err, _ = run(m, {u1: page([card("1000001"), card("1000002", where="Lae , PNG")], 2, 1)}, location=PG)
        self.assertEqual((code, len(rows)), (0, 2), err)
        self.assertIn("1 card(s) outside 'Papua New Guinea' kept", err)
        self.assertIn("Lae, PNG", err)

    def test_a_zero_under_a_filter_is_said_not_to_be_a_witness(self):
        m = load()
        u1 = f"{L}?location=Solomon+Islands"
        code, rows, err, _ = run(m, {u1: page([], 0, 1)}, location="Solomon Islands")
        self.assertEqual((code, rows), (0, []))
        self.assertIn("does not show that 'Solomon Islands' has no job", err)

    def test_a_changed_page_is_broken(self):
        m = load()
        for pages in ({L: page([card("1000001")], None, None)},          # no stated count
                      {L: page([], 5, 1)},                                 # a count and no card
                      {L: (503, "")}):
            code, rows, err, _ = run(m, pages)
            self.assertEqual((code, rows), (2, []), err)
        code, rows, err, _ = run(m, {L: (503, "<p>Found 3 jobs on 1 pages</p>")})
        self.assertEqual((code, rows), (2, []))
        self.assertIn("HTTP 503", err)                  # the status is the reason, not the body after it

    def test_limit_prints_fewer_and_says_so(self):
        m = load()
        code, rows, err, _ = run(m, {L: page([card("1000001"), card("1000002")], 2, 1)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


class Addresses(unittest.TestCase):

    def test_only_pages_of_the_list_are_asked(self):
        m = load()
        for ok in (L, f"{L}?page_num=2", f"{L}?location=Fiji", f"{L}?location=Papua+New+Guinea&page_num=33"):
            self.assertTrue(m.is_list_page(ok), ok)
        for bad in (f"{L}/", f"{L}?page_num=1", f"{L}?page_num=0", f"{L}?page_num=2x", f"{L}?term=x",
                    f"{L}?location=a&location=b", "http://www.airswift.com/jobs", "https://airswift.com/jobs",
                    f"{L}/role-1000001", f"{L}#x", "https://www.airswift.com/hs-search-results?term=x"):
            self.assertFalse(m.is_list_page(bad), bad)

    def test_page_url(self):
        m = load()
        self.assertEqual([m.page_url(1), m.page_url(2), m.page_url(1, PG), m.page_url(3, PG)],
                         [L, f"{L}?page_num=2", f"{L}?location=Papua+New+Guinea", f"{L}?location=Papua+New+Guinea&page_num=3"])
        for u in (m.page_url(1), m.page_url(7, "Fiji")):
            self.assertTrue(m.is_list_page(u), u)


if __name__ == "__main__":
    unittest.main()
