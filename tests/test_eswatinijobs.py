"""`eswatinijobs.py` (#2729): off by default (its terms forbid scraping in writing), and invented pages in the
board's JobMonster form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
DAY = dt.date(2026, 12, 22)
B = "https://eswatinijobs.com"


def load():
    spec = importlib.util.spec_from_file_location("_t_eswatinijobs", os.path.join(SCRIPTS, "eswatinijobs.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: DAY
    return mod


class Workspace:
    def __init__(self, acknowledged):
        self.d = tempfile.TemporaryDirectory()
        with open(os.path.join(self.d.name, "config.yml"), "w", encoding="utf-8") as fh:
            fh.write("boards:\n" + ("  eswatinijobs:\n    terms_acknowledged: true\n" if acknowledged else ""))

    def __enter__(self):
        self.p = mock.patch.dict(os.environ, {"JOB_HUNT_HOME": self.d.name})
        self.p.start()
        return self

    def __exit__(self, *exc):
        self.p.stop()
        self.d.cleanup()


def card(pid, title="INVENTED OFFICER – Invented Ltd", posted="2026-12-18", closes="December 31, 2026",
         place="Mbabane", blank=False):
    slug = f"role-{pid}"
    meta = "" if blank else (
        f'<span class="job-type"><a href="{B}/job-type/full-time/"><i></i><span>Full Time</span></a></span> '
        f'<span itemprop="jobLocation" class="job-location"> <i class=""></i> <a href="{B}/jobs-in-x/"><em>{place}</em>'
        f'</a> </span> <span class="job-date"> <time class="entry-date" datetime="{posted}T08:00:00+02:00"> <i></i> '
        + (f'<span class="job-date__closing"> {closes} </span>' if closes else "") + '</time> </span> '
        f'<span class="job-category"> <i class=""></i> <a href="{B}/job-category/x/"> Education</a> </span>')
    return (f'<article class="loadmore-item noo_job style-1 post-{pid} type-noo_job" data-url="{B}/jobs/{slug}/"> '
            f'<div class="loop-item-content"> <h3 class="loop-item-title"> <a href="{B}/jobs/{slug}/" title="x">{title}'
            f'</a> </h3> <p class="content-meta">{meta}</p> </div></article>')


def page(cards, of, pages=()):
    nav = "".join(f'<a class="page-numbers" href="{B}/jobs/page/{n}/">{n}</a>' for n in pages)
    return f"<div>Showing 1&ndash;15 of {of} jobs</div>" + "".join(cards) + nav


class OffByDefault(unittest.TestCase):
    def test_without_the_user_s_answer_nothing_is_sent_and_the_clause_is_said(self):
        m = load()
        sent = []
        with Workspace(False), mock.patch.object(m._gated, "urlopen", lambda *a, **k: sent.append(a)), \
                mock.patch.object(m, "robots_allowed", lambda h, p: sent.append(("robots", p))):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
                m.main(["list"])
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("boards.eswatinijobs.terms_acknowledged: true", err.getvalue())
        self.assertIn("not scrape, crawl, harvest or bulk-copy listings", err.getvalue())

    def test_with_the_answer_the_gate_asks_the_rules(self):
        m = load()
        asked = []
        with Workspace(True), mock.patch.object(m, "robots_allowed",
                                                lambda h, p: (asked.append(p), {"allowed": True, "reason": "x"})[1]):
            with contextlib.redirect_stderr(io.StringIO()):
                m.gate(f"{B}/jobs/")
        self.assertEqual(asked, ["/jobs/"])


class ARun(unittest.TestCase):
    def run_list(self, pages):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["id"] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_two_pages_tender_closed_stale_and_blank_cards_each_said_and_the_count_met(self):
        p1 = page([card(1), card(2, title="RFP: Invented Audit – Invented NGO"), card(3, closes="December 1, 2026")],
                  6, pages=(2,))
        p2 = page([card(1), card(4, posted="2026-09-01", closes=None), card(5, blank=True), card(6)], 6, pages=(1, 2))
        ids, err, code, asked = self.run_list({f"{B}/jobs/": (200, p1), f"{B}/jobs/page/2/": (200, p2)})
        self.assertEqual((code, asked, ids), (0, [f"{B}/jobs/", f"{B}/jobs/page/2/"], ["1", "4", "5", "6"]), err)
        self.assertIn("«of 6» stated; 6 distinct over 2 page(s): 4 emitted, 1 tender(s) and 1 past their closing date "
                      "(not emitted), 2 with no closing date (1 of them posted more than 60 days ago, likely stale; 1 "
                      "with no date at all on the card, age unknown), 0 card(s) that do not read", err)

    def test_the_record(self):
        m = load()
        r = m.record(card(7, title="SCHOOL SECRETARY – Ludzibini High School").replace("role-7", "a-%c2%b7-b"))
        self.assertEqual(r, {"source": "eswatinijobs", "country": "SZ", "ledger_id": "eswatinijobs:7", "id": "7",
                             "url": f"{B}/jobs/a-%c2%b7-b/", "title": "SCHOOL SECRETARY – Ludzibini High School",
                             "contract": "Full Time", "place": "Mbabane", "category": "Education",
                             "posted": "2026-12-18", "closes": "2026-12-31"})
        self.assertIsNone(m.record(card(8, title=" ")))

    def test_short_of_the_count_a_failed_page_or_an_empty_list_is_partial(self):
        ids, err, code, _ = self.run_list({f"{B}/jobs/": (200, page([card(1)], 2))})
        self.assertEqual((ids, code), (["1"], 6))
        self.assertIn("read 1 against 2 stated", err)
        self.assertEqual(self.run_list({f"{B}/jobs/": (200, page([card(1)], 1, pages=(2,)))})[2], 6)
        ids, err, code, _ = self.run_list({f"{B}/jobs/": (200, "<p>nothing</p>" * 40)})
        self.assertEqual((ids, code), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)


class TheRequest(unittest.TestCase):
    def test_another_host_path_or_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://www.eswatinijobs.com/jobs/", "http://eswatinijobs.com/jobs/", f"{B}/jobs/page/1/",
                    f"{B}/jobs/page/0/", f"{B}/jobs/?s=x", f"{B}/jobs/role-1/", f"{B}/wp-admin/", f"{B}/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
