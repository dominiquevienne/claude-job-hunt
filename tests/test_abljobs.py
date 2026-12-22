"""`abljobs.py` (#2697): invented pages in the board's form. No test here reaches the network."""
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
    spec = importlib.util.spec_from_file_location("_t_abljobs", os.path.join(SCRIPTS, "abljobs.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://abljobs.com"
HOME = f"{B}/jobs/bahamas/"


def row(n, url, title="Invented Baker", co="Invented Resort &middot; Nassau, Bahamas", seen="2026-12-21"):
    return (f'<li><span class="r">{n}</span><span class="nm"><a href="{url}" rel="nofollow noopener" target="_blank">'
            f'{title}</a><span class="job-co">{co}</span></span><span class="ct">{seen}</span></li>')


def page(rows, stated=None, links=()):
    head = f'<p class="updated lp-updated"><b>{stated}</b> live listings &middot; updated</p>' if stated else ""
    nav = "".join(f'<a href="{l}">x</a>' for l in links)
    return (f'<script type="application/ld+json">{{"x": "<li>not a row</li>"}}</script>{head}'
            f'<section class="board"><h2>Newest openings</h2><ol>{"".join(rows)}</ol></section>'
            f'<section class="board"><h2>Cities</h2><ol>{nav}</ol></section>')


class TheRecord(unittest.TestCase):
    def test_the_row_s_own_fields(self):
        m = load()
        r = m.record(m.rows(page([row(1, "https://jobs.example/1")]))[0], "BS", "/jobs/bahamas/")
        self.assertEqual(r, {"source": "abljobs", "country": "BS", "ledger_id": "abljobs:https://jobs.example/1",
                             "id": "https://jobs.example/1", "title": "Invented Baker", "employer": "Invented Resort",
                             "place": "Nassau, Bahamas", "first_seen": "2026-12-21", "read_on": "/jobs/bahamas/",
                             "url": "https://jobs.example/1"})

    def test_a_page_without_the_board_has_no_rows_and_an_empty_title_cannot_be_named(self):
        m = load()
        self.assertIsNone(m.rows("<p>nothing</p>"))
        self.assertIsNone(m.record(m.rows(page([row(1, "https://jobs.example/1", title=" ")]))[0], "BS", "/"))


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

    def test_the_country_page_then_each_page_it_links_once_repeats_removed_and_the_unreached_said(self):
        nassau, field = f"{B}/jobs/bahamas/nassau/", f"{B}/jobs/bahamas/field/sales/"
        pages = {HOME: (200, page([row(1, "https://j.example/a"), row(2, "https://j.example/b")], 9,
                                  links=("/jobs/bahamas/nassau/", "/jobs/bahamas/field/sales/", "/jobs/bahamas/",
                                         "/jobs/jamaica/kingston/", "/login.php?country=Bahamas"))),
                 nassau: (200, page([row(1, "https://j.example/b"), row(2, "https://j.example/c")],
                                    links=("/jobs/bahamas/eleuthera/",))),
                 field: (200, page([row(1, "https://j.example/d")]))}
        ids, err, code, asked = self.run_list(pages)
        self.assertEqual((code, asked), (0, [HOME, field, nassau]))
        self.assertEqual(ids, ["https://j.example/a", "https://j.example/b", "https://j.example/d", "https://j.example/c"])
        self.assertIn("4 emitted, 0 rows that do not read, 4 distinct over 3 page(s) (the country page and the 2 it "
                      "links); the country page states 9", err)
        self.assertIn("5 of 9 not reachable", err)

    def test_a_linked_page_that_fails_or_has_no_board_is_a_partial_run(self):
        nassau = f"{B}/jobs/bahamas/nassau/"
        home = (200, page([row(1, "https://j.example/a")], 1, links=("/jobs/bahamas/nassau/",)))
        self.assertEqual(self.run_list({HOME: home, nassau: (503, "")})[2], 6)
        self.assertEqual(self.run_list({HOME: home, nassau: (200, "<p>moved</p>")})[2], 6)

    def test_a_country_page_without_its_count_or_an_error_is_partial_and_an_unknown_country_is_never_composed(self):
        self.assertEqual(self.run_list({HOME: (200, page([row(1, "https://j.example/a")]))})[2], 6)
        self.assertEqual(self.run_list({HOME: (503, "")})[2], 6)
        self.assertEqual(self.run_list({}, country="atlantis")[2:], (7, []))


class TheRequest(unittest.TestCase):
    def test_another_host_login_a_query_another_country_or_a_deeper_path_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/jobs/bahamas/", f"{B}/login.php", f"{HOME}?page=2",
                    f"{B}/jobs/jamaica/", f"{B}/jobs/bahamas/nassau/x/", "http://abljobs.com/jobs/bahamas/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
