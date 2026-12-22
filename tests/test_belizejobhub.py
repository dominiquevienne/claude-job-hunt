"""`belizejobhub.py` (#2689): invented pages in the board's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_belizejobhub", os.path.join(SCRIPTS, "belizejobhub.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://belizejobhub.com"
LIST = f"{B}/search-jobs"


def card(jid, title="Invented Cook", typ="Contract", place="San Pedro", date="Dec 21, 2026"):
    return (f'<li class="col-lg-4 col-md-6 "><div class="jobint bjh-job-card"><div class="bjh-job-card-top">'
            f'<a href="{B}/company/invented-resort" class="company-logo bjh-card-logo" title="Invented Resort"></a>'
            f'<div class="bjh-card-tags"><span class="bjh-badge bjh-badge-new">New</span></div></div>'
            f'<div class="fticon"><i class="fas fa-briefcase"></i> {typ}</div>'
            f'<div class="bjh-origin" aria-label="Listing source"> <span>Posted by employer</span>'
            f' <span class="source">Apply in Belize Job Hub</span> </div>'
            f'<h4><a href="{B}/job/invented-cook-{jid}" title="{title}">{title}</a></h4>'
            f'<a href="{B}/company/invented-resort" class="bjh-company-name" title="Invented Resort">Invented Resort</a>'
            f'<div class="bjh-card-meta"><span><i class="fas fa-map-marker-alt"></i> {place}</span>'
            f'<span><i class="far fa-calendar"></i> {date}</span></div>'
            f'<div class="salary bjh-salary muted">Salary: <strong>Disclosed during hiring</strong></div>'
            f'</div></li>\n<!-- job end -->\n')


def page(cards, total, links=()):
    pager = "".join(f'<a href="{B}/search-jobs?page={n}">{n}</a>' for n in links)
    return (f'<div>{total} Jobs Found Showing Jobs : 1 - 24 Total {total}</div>' + "".join(cards) + pager)


class TheRecord(unittest.TestCase):
    def test_the_card_s_own_fields(self):
        self.assertEqual(load().record(card("12")), {
            "source": "belizejobhub", "country": "BZ", "ledger_id": "belizejobhub:12", "id": "12",
            "title": "Invented Cook", "employer": "Invented Resort", "contract": "Contract",
            "origin": "Posted by employer Apply in Belize Job Hub", "place": "San Pedro",
            "date": "2026-12-21", "date_raw": "Dec 21, 2026", "salary": "Disclosed during hiring",
            "url": f"{B}/job/invented-cook-12"})

    def test_an_empty_type_and_an_unread_date_stay_none(self):
        r = load().record(card("13", typ=" ", date="yesterday"))
        self.assertEqual((r["contract"], r["date"], r["date_raw"]), (None, None, "yesterday"))

    def test_no_title_cannot_be_named(self):
        self.assertIsNone(load().record(card("14", title=" ")))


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

    def test_the_pages_the_list_links_are_read_lowest_first_once_and_the_total_is_met(self):
        p2, p3 = f"{LIST}?page=2", f"{LIST}?page=3"
        pages = {LIST: (200, page([card("1"), card("2")], 5, links=(2, 3))),
                 p2: (200, page([card("3"), card("1")], 5, links=(1, 3))),
                 p3: (200, page([card("4"), card("5")], 5, links=(2,)))}
        ids, err, code, asked = self.run_list(pages)
        self.assertEqual((ids, code, asked), (["1", "2", "3", "4", "5"], 0, [LIST, p2, p3]))
        self.assertIn("5 emitted, 0 cards that do not read, 5 distinct over 3 page(s); the list states 5", err)

    def test_a_shortfall_against_the_stated_total_is_a_partial_run(self):
        self.assertEqual(self.run_list({LIST: (200, page([card("1")], 2))})[2], 6)

    def test_a_list_without_its_count_an_unreadable_card_or_an_error_is_partial(self):
        self.assertEqual(self.run_list({LIST: (200, card("1"))})[2], 6)
        self.assertEqual(self.run_list({LIST: (200, page([card("1"), card("2", title="")], 1))})[2], 6)
        self.assertEqual(self.run_list({LIST: (503, "")})[2], 6)


class TheRequest(unittest.TestCase):
    def test_another_host_a_job_page_the_refused_api_or_another_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/search-jobs", f"{B}/job/invented-cook-12", f"{B}/api/jobs",
                    f"{LIST}?industry_id%5B%5D=19", f"{LIST}?page=2&x=1", "http://belizejobhub.com/search-jobs"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
