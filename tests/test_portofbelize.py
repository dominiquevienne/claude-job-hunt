"""`portofbelize.py` (#2694): invented pages in the board's form. No test here reaches the network."""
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
    spec = importlib.util.spec_from_file_location("_t_portofbelize", os.path.join(SCRIPTS, "portofbelize.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://portofbelize.com"
LIST = f"{B}/index.php/category/vacancies/"


def post(slug, title="Invented Clerk Vacancy", when="2026-08-13T17:19:10-06:00", day="2026/08/13"):
    href = f"{B}/index.php/{day}/{slug}/"
    t = f'<time class="entry-date" datetime="{when}">August 13, 2026</time>' if when else ""
    return (f'<article class="entry-attachment"><div class="row"><div class="col-xs-6"><a href="{href}" class="d_block">'
            f'<img src="x.png" alt="{title}"/></a></div><div class="col-xs-6"><div class="entry-body">'
            f'<div class="entry-meta">{t}<a href="{LIST}" rel="category tag">Vacancies</a></div>'
            f'<h5 class="entry-title"><a href="{href}">{title}</a></h5> Job Vacancy: Invented Clerk ...'
            f'</div></div></div></article>')


def page(posts, links=()):
    return "".join(posts) + "".join(f'<a href="{LIST}page/{n}/">{n}</a>' for n in links)


class TheRecord(unittest.TestCase):
    def test_the_post_s_own_fields(self):
        self.assertEqual(load().record(post("invented-clerk-vacancy")), {
            "source": "portofbelize", "country": "BZ",
            "ledger_id": "portofbelize:/index.php/2026/08/13/invented-clerk-vacancy/",
            "id": "/index.php/2026/08/13/invented-clerk-vacancy/", "title": "Invented Clerk Vacancy",
            "employer": "Port of Belize Limited", "published": "2026-08-13T17:19:10-06:00",
            "excerpt": "Job Vacancy: Invented Clerk ...", "url": f"{B}/index.php/2026/08/13/invented-clerk-vacancy/"})

    def test_no_title_cannot_be_named_and_no_time_stays_none(self):
        m = load()
        self.assertIsNone(m.record(post("x", title=" ")))
        self.assertIsNone(m.record(post("y", when=None))["published"])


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
        return [json.loads(l)["title"] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_every_post_is_emitted_with_its_date_across_the_linked_pages(self):
        p2 = f"{LIST}page/2/"
        pages = {LIST: (200, page([post("a", "A"), post("b", "B", "2025-07-28T11:06:35-06:00", "2025/07/28")], (2,))),
                 p2: (200, page([post("c", "C", None, "2024/01/02"), post("a", "A")], (1,)))}
        titles, err, code, asked = self.run_list(pages)
        self.assertEqual((titles, code, asked), (["A", "B", "C"], 0, [LIST, p2]))
        self.assertIn("3 emitted, 0 posts that do not read, 3 distinct over 2 page(s); "
                      "published 2025-07-28 to 2026-08-13; 1 undated", err)

    def test_an_empty_category_an_unreadable_post_or_an_error_is_partial(self):
        self.assertEqual(self.run_list({LIST: (200, "<p>Nothing found</p>")})[2], 6)
        self.assertEqual(self.run_list({LIST: (200, page([post("a"), post("b", title="")]))})[2], 6)
        self.assertEqual(self.run_list({LIST: (503, "")})[2], 6)


class TheRequest(unittest.TestCase):
    def test_another_host_a_post_page_the_feed_or_a_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/index.php/category/vacancies/", f"{B}/index.php/2026/08/13/x/",
                    f"{LIST}feed/", f"{LIST}?s=clerk", f"{B}/wp-admin/", "http://portofbelize.com/index.php/category/vacancies/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
