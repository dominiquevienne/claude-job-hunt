"""`ngojobsinafrica.py` (#2711): invented pages in the board's form. No test here reaches the network."""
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
B = "https://ngojobsinafrica.com"
CF = f"{B}/job-location/central-african-republic/"


def load():
    spec = importlib.util.spec_from_file_location("_t_ngojobsinafrica", os.path.join(SCRIPTS, "ngojobsinafrica.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: DAY
    return mod


def art(slug, title="Invented Project Officer", org="Invented NGO", kind="Contract", when="December 21, 2026",
        until="January 12, 2027"):
    co = (f'<span class="job-company"> <a href="{B}/non-profit-organization/x/">{org}</a></span> ' if org else "")
    end = f"<span> - {until} </span>" if until else ""
    return (f'<article class="loadmore-item noo_job post-1 type-noo_job job_location-x" data-url="{B}/job/{slug}/">'
            f'<div class="loop-item-content"><h2 class="loop-item-title"><a href="{B}/job/{slug}/" title="x">{title}</a></h2>'
            f'<p class="content-meta"> {co}<span class="job-type"><a href="{B}/job-type/c/"><i></i>{kind}</a></span> '
            f'<span class="job-location"> <i></i> <a href="{CF}"><em>Central African Republic</em></a> </span> '
            f'<span class="job-date"> <time class="entry-date" datetime="x"> <i></i> <span> {when} </span> {end}</time> '
            f'</span></div></article>')


class TheRecord(unittest.TestCase):
    def test_the_block_s_own_fields(self):
        m = load()
        self.assertEqual(m.record(m.ART_RE.findall(art("a"))[0], "CF"), {
            "source": "ngojobsinafrica", "country": "CF", "ledger_id": f"ngojobsinafrica:{B}/job/a/", "id": f"{B}/job/a/",
            "title": "Invented Project Officer", "employer": "Invented NGO", "contract": "Contract",
            "place": "Central African Republic", "posted": "2026-12-21", "closes": "2027-01-12", "url": f"{B}/job/a/"})

    def test_no_organisation_no_closing_date_and_an_empty_title(self):
        m = load()
        r = m.record(m.ART_RE.findall(art("b", org=None, until=None))[0], "CF")
        self.assertEqual((r["employer"], r["closes"], r["posted"]), (None, None, "2026-12-21"))
        self.assertIsNone(m.record(m.ART_RE.findall(art("c", title=" "))[0], "CF"))
        untitled = art("d", title="").replace('title="x"', 'title="Permanent link to: &quot;&quot;"')
        self.assertIs(m.record(m.ART_RE.findall(untitled)[0], "CF"), m.UNTITLED)

    def test_a_job_the_site_left_untitled_is_said_and_does_not_make_the_run_partial(self):
        untitled = art("d", title="").replace('title="x"', 'title="Permanent link to: &quot;&quot;"')
        ids, err, code, _ = ARun.run_list(ARun(), (200, art("a") + untitled))
        self.assertEqual((ids, code), (["a"], 0))
        self.assertIn("1 the site left untitled (not emitted), 0 that do not read", err)


class ARun(unittest.TestCase):
    def run_list(self, page, country="central-african-republic"):
        m = load()
        asked = []
        pages = page if isinstance(page, dict) else {CF: page}
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", "--country", country])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["id"].rsplit("/", 2)[1] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_one_page_closed_set_aside_stale_said_repeats_once(self):
        page = (200, art("open") + art("open") + art("past", until="December 1, 2026")
                + art("old", when="August 2, 2023", until=None) + art("fresh", until=None))
        ids, err, code, asked = self.run_list(page)
        self.assertEqual((code, asked, ids), (0, [CF], ["open", "old", "fresh"]))
        self.assertIn("4 distinct over 1 page(s), 3 emitted, 1 past their closing date (not emitted), 2 with no closing "
                      "date (1 of them posted more than 60 days ago, emitted and likely stale), 0 the site left untitled (not "
                      "emitted), 0 that do not read", err)

    def test_the_pager_behind_the_load_more_button_is_walked_lowest_first_until_none_is_left(self):
        more = '<div class="loadmore-action"><a href="#" class="btn btn-default btn-block btn-loadmore">Load More</a></div>'
        nav = lambda *ns: "".join(f"<a class='page-numbers' href='{CF}page/{n}/'>{n}</a>" for n in ns)
        ids, err, code, asked = self.run_list({CF: (200, art("a") + more + nav(3, 2)),
                                               f"{CF}page/2/": (200, art("b") + art("a") + more + nav(3)),
                                               f"{CF}page/3/": (200, art("c") + more + nav(2))})
        self.assertEqual((code, asked, ids), (0, [CF, f"{CF}page/2/", f"{CF}page/3/"], ["a", "b", "c"]))
        self.assertIn("3 distinct over 3 page(s)", err)
        ids, err, code, _ = self.run_list({CF: (200, art("a") + more + nav(2)), f"{CF}page/2/": (503, "")})
        self.assertEqual((ids, code), (["a"], 6))
        self.assertIn("page 2 (503)", err)

    def test_a_load_more_control_or_an_unreadable_block_is_partial_and_an_empty_page_is_not_a_zero(self):
        ids, err, code, _ = self.run_list((200, art("a") + '<a class="btn btn-loadmore" href="#">Load More</a>'))
        self.assertEqual((ids, code), (["a"], 6))
        self.assertIn("no pager is rendered", err)
        self.assertEqual(self.run_list((200, art("a") + art("b", title="")))[2], 6)
        ids, err, code, _ = self.run_list((200, "<p>no job</p>" * 100))
        self.assertEqual((ids, code), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)
        self.assertEqual(self.run_list((503, ""))[2], 6)

    def test_an_unknown_country_is_never_composed(self):
        self.assertEqual(self.run_list((200, ""), country="atlantis")[2:], (7, []))


class TheRequest(unittest.TestCase):
    def test_another_host_another_path_or_a_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/job-location/central-african-republic/", f"{B}/job-tag/bangui/",
                    f"{B}/job-location/swaziland/", f"{CF}?page=2", f"{CF}page/1/", f"{CF}page/0/", f"{CF}page/x/", f"{B}/wp-admin/admin-ajax.php",
                    "http://ngojobsinafrica.com/job-location/central-african-republic/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
