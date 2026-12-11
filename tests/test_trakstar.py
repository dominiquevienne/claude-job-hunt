"""Trakstar Hire (#2348): one employer's feed set against the total its page states. Nothing here reaches the network."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _robots  # noqa: E402
import trakstar as board  # noqa: E402

TODAY = datetime.date(2026, 12, 11)
HOME = "https://acme.hire.trakstar.com/"
FEED = "https://acme.hire.trakstar.com/jobfeeds/AcMe"
AD = "https://acme.hire.trakstar.com/jobs/fk0za1r/"


def setUpModule():
    """The pacer reads a host's rules on its own: the one way out is cut for this whole file."""
    cut = mock.patch.object(_robots, "_fetch", side_effect=AssertionError("a test reached the network"))
    cut.start()
    unittest.addModuleCleanup(cut.stop)


def front(total=1, name="Acme Labs", feed="/jobfeeds/AcMe"):
    """An employer's page as served on 2026-12-11 at 16:46:01Z, shortened."""
    return (f'<h1 class="company-header-title">\n                Jobs at {name}\n        </h1><a href="{feed}">Jobs RSS Feed</a>'
            f"<script>var RB = {{ init_data: {{ jobs_for_selection:   {total} , total_jobs:  {total} , paginator: {{}} }} }}</script>")


def item(i="fk0za1r", title="Staff Engineer", posted="Fri, 27 Nov 2026 00:00:00 +0530", city="Brazil - Remote", closes="", kind="contract",
         country="", host="AcMe.hire.trakstar.com", body="&lt;p&gt;Ana, ana@acme.example&lt;/p&gt;"):
    """An entry of the feed as served at 16:47:15Z: the host keeps the capitals of the account, and the link is in http."""
    return (f"<item><title>{title}</title><link>http://{host}/jobs/{i}</link><description>&lt;h2 id=\"job_meta\"&gt;Location: {city},None,None"
            f"&lt;/h2&gt;&lt;div id=\"job_description\"&gt;{body}&lt;/div&gt;&lt;div id=\"how_to_apply\"&gt;Apply&lt;/div&gt;</description>"
            f"<pubDate>{posted}</pubDate><job:locationCity>{city}</job:locationCity><job:locationState></job:locationState>"
            f"<job:locationCountry>{country}</job:locationCountry><job:closeDte>{closes}</job:closeDte><job:positionType>{kind}</job:positionType>"
            f"<job:team>Engineering</job:team></item>")


def feed(*items):
    return ('<?xml version="1.0" encoding="utf-8"?>\n<rss version="2.0"><channel xmlns:job="https://recruiterbox.com/rss/job/">'
            f'<title>Jobs at Acme Labs</title>{"".join(items)}</channel></rss>')


def posting(**over):
    """The JobPosting of an advert as served at 16:47:22Z: «None» written as a word, and its HTML escaped twice."""
    d = dict({"@context": "http://schema.org/", "@type": "JobPosting", "title": "Staff Engineer", "description": "&lt;p&gt;Text&lt;/p&gt;",
              "datePosted": "2026-11-27", "employmentType": "CONTRACTOR", "hiringOrganization": {"@type": "Organization", "name": "Acme Labs"},
              "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Brazil - Remote",
                                                            "addressRegion": "None", "postalCode": "88040400", "addressCountry": "None"}}}, **over)
    return f'<html><script type="application/ld+json">{json.dumps(d)}</script></html>'


def run(fn, answers, **args):
    out, err, code, sent = io.StringIO(), io.StringIO(), 0, []

    def get(url):
        sent.append(url)
        a = answers[url] if isinstance(answers, dict) else answers
        return a if isinstance(a, tuple) else (200, a)

    more = {"today": TODAY} if fn is board.cmd_list else {}
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            fn(argparse.Namespace(**args), get=get, **more)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def lst(items, total=None, home=None, **over):
    served = items if isinstance(items, (str, tuple)) else feed(*items)
    home = home or front(len(items) if total is None else total)
    return run(board.cmd_list, {HOME: home, FEED: served}, **dict({"tenant": "acme", "place": None, "max_age": None, "limit": None}, **over))


class TheFeedIsSetAgainstTheTotalOfThePage(unittest.TestCase):

    def test_the_served_opening_reads(self):
        code, rows, err, sent = lst([item()], tenant="AcMe")
        self.assertEqual((code, sent), (0, [HOME, FEED]), err)
        r = {k: v for k, v in rows[0].items() if v not in (None, [], False)}
        self.assertEqual(r, {"source": "trakstar", "ledger_id": "trakstar:acme:fk0za1r", "id": "fk0za1r", "url": AD, "title": "Staff Engineer",
                             "employer": "Acme Labs", "place": "Brazil - Remote", "field": "Engineering", "employment_type": ["contract"],
                             "posted": "2026-11-27", "description_chars": len("Ana, ana@acme.example")})
        self.assertIn("**1 emitted** from 1 opening(s) in the feed of Acme Labs, 1 stated by its page. ", err)

    def test_the_text_and_its_contact_never_leave(self):
        self.assertNotIn("ana", json.dumps(lst([item()])[1]).lower().replace("management", ""))

    def test_a_feed_shorter_than_the_page_is_a_partial_run(self):
        code, rows, err, _s = lst([item()], total=3)
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("THE TWO DIFFER", err)

    def test_an_entry_of_another_host_or_without_a_title_is_not_read(self):
        for bad in (item("b1", host="other.hire.trakstar.com"), item("b1", title=""), item("b1", host="acme.hire.trakstar.com.example.org")):
            code, rows, err, _s = lst([item(), bad])
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["fk0za1r"]))
            self.assertIn("1 entr(ies) not read", err)

    def test_none_is_a_hole_and_not_a_place(self):
        r = lst([item(city="None", country="None", kind="None")])[1][0]
        self.assertEqual((r["place"], r["country"], r["employment_type"]), (None, None, None))

    def test_a_closing_date_is_obeyed_and_one_not_understood_is_counted(self):
        code, rows, err, _s = lst([item("a", closes="2026-12-10"), item("b", closes="2026-12-11"), item("c", closes="soon"),
                                   item("d", closes="Thu, 10 Dec 2026 00:00:00 +0530")])
        self.assertEqual((code, [(r["id"], r["closes"]) for r in rows]), (0, [("b", "2026-12-11"), ("c", None)]))
        self.assertIn("2 past their closing date", err)
        self.assertIn("1 whose closing date could not be read", err)

    def test_old_openings_are_counted_and_set_aside_on_demand(self):
        served = [item("a"), item("b", posted="Tue, 30 Jun 2026 00:00:00 +0530"), item("c", posted="")]
        _c, rows, err, _s = lst(served)
        self.assertEqual([(r["id"], r["posted"]) for r in rows], [("a", "2026-11-27"), ("b", "2026-06-30"), ("c", None)])
        self.assertIn("1 posted more than 60 days ago, still in the list", err)
        self.assertIn("1 without a date", err)
        _c, rows, err, _s = lst(served, max_age=60)
        self.assertEqual([r["id"] for r in rows], ["a", "c"])
        self.assertIn("1 posted more than 60 days ago, set aside", err)

    def test_a_place_filters_and_a_limit_is_printed(self):
        served = [item("a", city="Oregon, Salem"), item("b", city="Washington, Seattle"), item("c", city="Oregon, Keizer")]
        _c, rows, err, _s = lst(served, place="oregon")
        self.assertEqual([r["id"] for r in rows], ["a", "c"])
        self.assertIn("1 not in oregon", err)
        _c, rows, err, _s = lst(served, limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("Stopped by --limit 1", err)


class NoOpeningsIsNotNoEmployerNorAMisreading(unittest.TestCase):

    def test_an_employer_without_openings_states_zero(self):
        code, rows, err, sent = lst([], total=0)
        self.assertEqual((code, rows, sent), (0, [], [HOME]))
        self.assertIn("states 0 openings", err)

    def test_an_unknown_employer_is_an_error(self):
        code, rows, err, sent = lst([], home=(404, ""))
        self.assertEqual((code, rows, sent), (2, [], [HOME]))
        self.assertIn("no such employer", err)

    def test_a_page_or_a_feed_not_understood_is_never_an_empty_board(self):
        for home in ((200, "<html></html>"), (500, ""), (200, front(2, feed="/elsewhere"))):
            code, rows, err, sent = lst([item()], home=home)
            self.assertEqual((code, rows, sent), (6, [], [HOME]), err)
        for served in ((500, ""), "<html><p>no</html>", "<html></html>"):
            code, rows, err, _s = lst(served, total=4)
            self.assertEqual((code, rows), (6, []))
            self.assertIn("the page states 4", err)

    def test_a_tenant_that_is_not_one_word_is_never_asked(self):
        for bad in ("acme.example.org/", "acme/jobs", "-acme", ""):
            self.assertEqual(lst([item()], tenant=bad)[::3], (2, []), bad)


class OneAdvert(unittest.TestCase):

    def test_check_tells_open_closed_and_not_known(self):
        for answer, want, code in ((posting(), "open", 0), ((404, ""), "closed", 0), ((200, "<html>Loading</html>"), "unverified", 6),
                                   ((403, ""), "unverified", 6), ((500, posting()), "unverified", 6)):
            got, rows, _e, sent = run(board.cmd_check, answer, url=AD)
            self.assertEqual((rows[0]["state"], got, sent), (want, code, [AD]))

    def test_ad_gives_the_facts_and_never_the_text(self):
        code, rows, err, sent = run(board.cmd_ad, posting(), url=AD[:-1])
        self.assertEqual((code, sent), (0, [AD]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["title"], r["employer"], r["place"], r["region"], r["country"], r["posted"], r["description_chars"]),
                         ("trakstar:acme:fk0za1r", "Staff Engineer", "Acme Labs", "Brazil - Remote", None, None, "2026-11-27", len("Text")))
        self.assertEqual(run(board.cmd_ad, (404, ""), url=AD)[:2], (2, []))
        self.assertEqual(run(board.cmd_ad, (500, ""), url=AD)[:2], (6, []))

    def test_an_address_that_is_not_an_advert_is_never_asked(self):
        for url in (HOME, "http://acme.hire.trakstar.com/jobs/a1/", "https://hire.trakstar.com/jobs/a1/", "https://acme.example.org/jobs/a1/",
                    "https://acme.hire.trakstar.com/published_jobs_list_v2/"):
            code, rows, _e, sent = run(board.cmd_check, posting(), url=url)
            self.assertEqual((code, rows, sent), (2, [], []), url)


if __name__ == "__main__":
    unittest.main()
