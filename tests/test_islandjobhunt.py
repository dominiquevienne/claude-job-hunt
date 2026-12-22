"""`islandjobhunt.py` (#2700): invented pages in the board's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
DAY = dt.date(2026, 12, 22)


def load():
    spec = importlib.util.spec_from_file_location("_t_islandjobhunt", os.path.join(SCRIPTS, "islandjobhunt.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: DAY
    return mod


B = "https://islandjobhunt.com"
P1 = f"{B}/jobs/bahamas"


def item(jid, title="Invented Cabana Attendant", employer="Invented Resort", info=("Full-time", "Nassau, BS"), age="3d ago"):
    emp = (f'<a href="/companies/invented-{jid}" class="job-info-link-item jb-color"> {employer} </a>'
           if employer else "")
    rest = "".join(f'<a class="job-info-link-item jb-color" href="/jobs/x-{i}"> {x} </a>' for i, x in enumerate(info))
    return (f'<div class="job-listings-item jb-pt-lg" data-jobId="{jid}"><a class="job-details-link" '
            f'href="/jobs/{jid}-invented" ><h3 class="jb-title">{title}</h3></a>{emp}{rest}'
            f'<span class="d-md-inline jb-x">{age}</span><a class="btn" href="/jobs/{jid}/apply">Apply</a></div>')


def page(items, pages=()):
    nav = "".join(f'<a href="/jobs/bahamas?page={n}">{n}</a>' for n in pages)
    return f'<main>{"".join(items)}</main><ul class="pagination">{nav}</ul><footer>{item(999)}</footer>'


class TheRecord(unittest.TestCase):
    def test_the_block_s_own_fields_and_the_day_its_age_gives(self):
        m = load()
        (jid, block), = m.items(page([item(7)]))
        self.assertEqual(m.record(jid, block, "BS", DAY), {
            "source": "islandjobhunt", "country": "BS", "ledger_id": "islandjobhunt:7", "id": "7",
            "title": "Invented Cabana Attendant", "employer": "Invented Resort", "contract": "Full-time",
            "place": "Nassau, BS", "age": "3d ago", "posted": "2026-12-19", "url": f"{B}/jobs/7-invented"})

    def test_ages(self):
        m = load()
        self.assertEqual([m.posted(a, DAY) for a in ("17h ago", "30h ago", "2w ago", "2m ago", "1y ago", "5min ago", "")],
                         ["2026-12-22", "2026-12-21", "2026-12-08", None, None, None, None])

    def test_no_employer_no_place_and_an_empty_title(self):
        m = load()
        (jid, block), = m.items(page([item(8, employer=None, info=("Contract",))]))
        r = m.record(jid, block, "BS", DAY)
        self.assertEqual((r["employer"], r["contract"], r["place"]), (None, "Contract", None))
        (jid, block), = m.items(page([item(9, title=" ")]))
        self.assertIsNone(m.record(jid, block, "BS", DAY))

    def test_what_follows_the_pager_is_not_a_job(self):
        self.assertEqual([j for j, _ in load().items(page([item(1), item(2)]))], ["1", "2"])


class ARun(unittest.TestCase):
    def run_list(self, pages, country="bahamas"):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", "--country", country])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["id"] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_lowest_page_linked_and_not_read_until_none_is_left_repeats_once_and_the_old_said(self):
        pages = {P1: (200, page([item(1), item(2, age="2m ago")], pages=(3, 2))),
                 f"{P1}?page=2": (200, page([item(2), item(3, age="40d ago")], pages=(1, 3))),
                 f"{P1}?page=3": (200, page([item(4)], pages=(2,)))}
        ids, err, code, asked = self.run_list(pages)
        self.assertEqual((code, asked), (0, [P1, f"{P1}?page=2", f"{P1}?page=3"]))
        self.assertEqual(ids, ["1", "2", "3", "4"])
        self.assertIn("4 emitted, 0 that do not read, 4 distinct over 3 page(s); the board states no count", err)
        self.assertIn("by date: 2 of 4 posted more than 30 days ago", err)
        self.assertIn("0 with no age the adapter reads", err)

    def test_a_linked_page_that_fails_or_holds_no_job_is_a_partial_run(self):
        first = (200, page([item(1)], pages=(2,)))
        self.assertEqual(self.run_list({P1: first, f"{P1}?page=2": (503, "")})[2], 6)
        self.assertEqual(self.run_list({P1: first, f"{P1}?page=2": (200, page([]))})[2], 6)
        self.assertEqual(self.run_list({P1: (200, page([item(1, title="")]))})[2], 6)

    def test_an_unknown_country_is_never_composed(self):
        self.assertEqual(self.run_list({}, country="atlantis")[2:], (7, []))


class TheRequest(unittest.TestCase):
    def test_another_host_another_path_or_another_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/jobs/bahamas", f"{B}/rss/jobs", f"{B}/jobs/barbados", f"{B}/jobs/1-x",
                    f"{P1}?page=0", f"{P1}?page=2&q=x", f"{P1}?location=nassau", "http://islandjobhunt.com/jobs/bahamas"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
