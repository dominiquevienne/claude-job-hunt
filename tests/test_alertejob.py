"""`alertejob.py` (#2624): invented pages in the board's form. No test here reaches the network."""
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
    spec = importlib.util.spec_from_file_location("_t_alertejob", os.path.join(SCRIPTS, "alertejob.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://alertejob.org"


def card(pid, title="(01) INVENTED OFFICER", locations=("Burkina Faso", "AFRIQUE"), contract="CDD", slug=None):
    href = f"{B}/job/{slug or pid}/"
    locs = ", ".join(f'<a href="{B}/job-location/x/">{n}</a>' for n in locations)
    typ = f'<a class="type-job" href="{B}/job-type/x/" style="">{contract}</a>' if contract else ""
    return (f'<article id="post-{pid}" class="map-item layout-job job-list default post-{pid} job_listing type-job_listing">'
            f' <div class="clearfix"> <div class="employer-logo"> <a href="{href}"> <img src="x.jpg" /> </a> </div>'
            f' <div class="job-list-content"> <div class="title-wrapper flex-middle-sm"> <h2 class="job-title">'
            f'<a href="{href}" rel="bookmark">{title}</a></h2> </div> <div class="job-metas"> <div class="category-job">'
            f' <div class="job-category with-icon"> <i class="flaticon-briefcase-1"></i> <a href="{B}/job-category/x/">Droit</a>,'
            f' <a href="{B}/job-category/y/">Droit / Législation</a> </div> </div> <div class="job-location">'
            f' <i class="flaticon-location"></i> {locs} </div> </div> <div class="job-metas-bottom">'
            f' <div class="job-type with-title"> {typ} </div> </div> </div> </div> </article>')


def page(cards, total, links=()):
    pager = "".join(f'<a href="{B}/job-list/page/{n}/">{n}</a>' for n in links)
    return (f'<div class="results-count"> Showing <span class="first">1</span> &ndash; <span class="last">10</span> '
            f'of {total} results</div>' + "".join(cards) + pager)


class TheRecord(unittest.TestCase):
    def test_the_card_s_own_fields_and_the_iso2_of_its_one_country(self):
        r = load().record("101", card("101"))
        self.assertEqual(r, {"source": "alertejob", "country": "BF", "countries": ["BF"], "ledger_id": "alertejob:101",
                             "id": "101", "title": "(01) INVENTED OFFICER", "employer": None,
                             "categories": ["Droit", "Droit / Législation"], "locations": ["Burkina Faso", "AFRIQUE"],
                             "contract": "CDD", "url": f"{B}/job/101/"})

    def test_a_slug_job_page_is_kept_and_several_countries_leave_country_null(self):
        r = load().record("102", card("102", slug="invented-officer", locations=("Niger", "Mali", "AFRIQUE")))
        self.assertEqual((r["url"], r["country"], r["countries"]), (f"{B}/job/invented-officer/", None, ["NE", "ML"]))

    def test_no_title_cannot_be_named(self):
        self.assertIsNone(load().record("103", card("103", title=" ")))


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
        p2, p3 = f"{B}/job-list/page/2/", f"{B}/job-list/page/3/"
        pages = {f"{B}/job-list/": (200, page([card("1"), card("2")], 5, links=(2, 3))),
                 p2: (200, page([card("3"), card("1")], 5, links=(3,))),
                 p3: (200, page([card("4"), card("5", locations=("Atlantis",))], 5, links=(2,)))}
        ids, err, code, asked = self.run_list(pages)
        self.assertEqual((ids, code, asked), (["1", "2", "3", "4", "5"], 0, [f"{B}/job-list/", p2, p3]))
        self.assertIn("no ISO2 here (kept in `locations`): Atlantis", err)

    def test_a_shortfall_against_the_stated_total_is_a_partial_run(self):
        self.assertEqual(self.run_list({f"{B}/job-list/": (200, page([card("1")], 2))})[2], 6)

    def test_a_list_without_its_count_is_a_partial_run(self):
        self.assertEqual(self.run_list({f"{B}/job-list/": (200, card("1"))})[2], 6)

    def test_an_unreadable_card_is_a_partial_run(self):
        self.assertEqual(self.run_list({f"{B}/job-list/": (200, page([card("1"), card("2", title="")], 1))})[2], 6)


class TheRequest(unittest.TestCase):
    def test_another_host_or_a_path_outside_the_list_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/job-list/", f"{B}/job/101/", f"{B}/wp-json/wp/v2/job_listing", "http://alertejob.org/job-list/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
