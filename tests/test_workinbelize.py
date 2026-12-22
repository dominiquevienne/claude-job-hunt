"""`workinbelize.py` (#2691): invented pages in the board's form. No test here reaches the network."""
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
    spec = importlib.util.spec_from_file_location("_t_workinbelize", os.path.join(SCRIPTS, "workinbelize.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://www.workinbelize.com"
LIST = f"{B}/jobs"
PIN = '<svg class="lucide lucide-map-pin" aria-hidden="true"><path d="M2"></path></svg>'


def card(slug, title="Invented Cook", place="Belize City", kinds=("Full-time",), verified=True):
    where = f"<span>{PIN}{place}</span>" if place else ""
    tick = '<span class="verified-employer" title="x"><svg></svg></span>' if verified else ""
    return (f'<article class="job-row"><span class="company-mark">IC</span><div class="job-row-main">'
            f'<h3><a href="/jobs/{slug}">{title}</a></h3><div class="job-row-by">'
            f'<a class="job-row-company" href="/companies/00000000-0000">Invented Cafe</a>{tick}</div>'
            f'<div class="job-row-meta">{where}' + "".join(f"<span>{k}</span>" for k in kinds) + '</div></div>'
            f'<div class="job-row-pay"><strong>Salary not disclosed</strong><time class="job-posted-date" '
            f'dateTime="2026-12-21T20:57:02.017Z" title="Posted 21 Dec 2026">Posted yesterday</time></div>'
            f'<div class="job-row-actions"><a class="job-row-link" href="/jobs/{slug}">View job</a></div></article>')


def page(cards, total, links=(), recommended=()):
    pager = "".join(f'<a data-slot="pagination-link" href="/jobs?page={n}">{n}</a>' for n in links)
    return (f'<p aria-live="polite"><strong>{total}</strong> <!-- -->opportunities</p>'
            f'<h2 class="job-list-heading">Recommended</h2>' + "".join(recommended)
            + '<h2>Newest jobs</h2>' + "".join(cards) + pager)


class TheRecord(unittest.TestCase):
    def test_the_card_s_own_fields(self):
        self.assertEqual(load().record(card("invented-cook-0a1b2c3d-4e5")), {
            "source": "workinbelize", "country": "BZ", "ledger_id": "workinbelize:invented-cook-0a1b2c3d-4e5",
            "id": "invented-cook-0a1b2c3d-4e5", "title": "Invented Cook", "employer": "Invented Cafe",
            "verified_employer": True, "place": "Belize City", "kinds": ["Full-time"],
            "pay": "Salary not disclosed", "posted": "2026-12-21T20:57:02.017Z",
            "url": f"{B}/jobs/invented-cook-0a1b2c3d-4e5"})

    def test_a_card_without_a_place_keeps_its_kinds_and_an_unverified_employer_says_so(self):
        r = load().record(card("x-1", place=None, kinds=("Contract", "Remote"), verified=False))
        self.assertEqual((r["place"], r["kinds"], r["verified_employer"]), (None, ["Contract", "Remote"], False))

    def test_no_title_cannot_be_named(self):
        self.assertIsNone(load().record(card("x-2", title=" ")))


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

    def test_linked_pages_lowest_first_recommended_repeats_removed_and_the_total_met(self):
        p2, p3 = f"{LIST}?page=2", f"{LIST}?page=3"
        rec = [card("c")]
        pages = {LIST: (200, page([card("a"), card("b")], 5, links=(2, 3), recommended=rec)),
                 p2: (200, page([card("c"), card("d")], 5, links=(1, 3), recommended=rec)),
                 p3: (200, page([card("e")], 5, links=(2,), recommended=rec))}
        ids, err, code, asked = self.run_list(pages)
        self.assertEqual((ids, code, asked), (["c", "a", "b", "d", "e"], 0, [LIST, p2, p3]))

    def test_a_page_never_linked_is_a_partial_run(self):
        p3 = f"{LIST}?page=3"
        ids, err, code, asked = self.run_list({LIST: (200, page([card("a")], 2, links=(3,))),
                                               p3: (200, page([card("b")], 2, links=(1,)))})
        self.assertEqual((code, asked), (6, [LIST, p3]))
        self.assertIn("pages never linked from a page read: [2]", err)

    def test_a_shortfall_a_missing_count_an_unreadable_card_or_an_error_is_partial(self):
        self.assertEqual(self.run_list({LIST: (200, page([card("a")], 2))})[2], 6)
        self.assertEqual(self.run_list({LIST: (200, card("a"))})[2], 6)
        self.assertEqual(self.run_list({LIST: (200, page([card("a"), card("b", title="")], 1))})[2], 6)
        self.assertEqual(self.run_list({LIST: (503, "")})[2], 6)


class TheRequest(unittest.TestCase):
    def test_another_host_a_job_page_an_apply_page_or_another_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/jobs", f"{B}/jobs/invented-cook-1", f"{B}/jobs/invented-cook-1/apply",
                    f"{LIST}?category=Legal", f"{LIST}?page=2&x=1", "http://www.workinbelize.com/jobs"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
