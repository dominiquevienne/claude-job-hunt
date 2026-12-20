"""`corporatestaffing.py` (#2611): invented pages in the board's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_corporatestaffing", os.path.join(SCRIPTS, "corporatestaffing.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://www.corporatestaffing.co.ke"
TODAY = datetime.date.today()


def ago(n):
    return (TODAY - datetime.timedelta(days=n)).isoformat()


def lst(cards, nxt=None):
    head = f'<link href="{B}/jobs/page/{nxt}/" rel="next">' if nxt else ""
    arts = "".join(f'<article class="post"><h2 class="entry-title"><a href="{B}/job/{s}/" rel="bookmark">T</a></h2>'
                   f'<time class="entry-date published" datetime="{d}T14:40:00+03:00">D</time></article>'
                   f'<a href="{B}/job/{s}/">again</a>' for s, d in cards)
    return f"<html><head>{head}</head><body>{arts}</body></html>"


def advert(pid, title="Invented Officer", deadline="31/01/2099", same="Invented Bank Ltd", schema=True, **kw):
    head = "".join(f'<div class="kt-adv-heading1_{n} wp-block-kadence-advancedheading" data-kb-block="x">{t}</div>\n'
                   for n, t in enumerate([f"Job Title: {title}", "Date Posted: 01/01/2099", "Job Type: Full Time", "Job Level: Middle",
                                          "Employer: Corporate Staffing Services", "Industry: Sales &amp; Marketing",
                                          "Salary: Ksh 1 – 2", "Location: Nairobi", "Country: Kenya", f"Deadline: {deadline}"]) if not t.endswith(": "))
    jp = {"@context": "https://schema.org/", "@type": "JobPosting", "url": f"{B}/?post_type=job&amp;p={pid}", "title": title,
          "hiringOrganization": {"@type": "Organization", "name": "Corporate Staffing Services", "sameAs": same},
          "description": "Send your CV to Invented Person, invented@example.org, +254 700 000 000"}
    jp.update(kw)
    ld = f'<script type="application/ld+json">{json.dumps({"@graph": [{"@type": "BreadcrumbList"}, jp]})}</script>' if schema else ""
    body = '<p>Send your CV to Invented Person, invented@example.org, +254 700 000 000</p>'
    return f'<html><head>{ld}</head><body class="wp-singular single-job postid-{pid} single-format-standard">{head}{body}</body></html>'


class TheRecord(unittest.TestCase):
    def test_the_header_block_the_employer_from_same_as_and_never_the_description(self):
        r = load().record(f"{B}/job/a/", advert("101"))
        self.assertEqual(r, {"source": "corporatestaffing", "country": "KE", "ledger_id": "corporatestaffing:101", "id": "101",
                             "title": "Invented Officer", "employer": "Invented Bank Ltd", "agency": "Corporate Staffing Services",
                             "place": "Nairobi", "sector": "Sales & Marketing", "contract": "Full Time", "level": "Middle",
                             "salary": "Ksh 1 – 2", "posted": "2099-01-01", "closes": "2099-01-31", "url": f"{B}/job/a/"})
        for leak in ("Invented Person", "example.org", "700 000"):
            self.assertNotIn(leak, json.dumps(r, ensure_ascii=False))

    def test_an_advert_without_a_jobposting_reads_from_its_header_block(self):
        r = load().record(f"{B}/job/a/", advert("104", schema=False))
        self.assertEqual((r["id"], r["title"], r["closes"], r["employer"]), ("104", "Invented Officer", "2099-01-31", None))

    def test_a_header_block_without_its_title_takes_the_jobposting_s(self):
        page = advert("106").replace("Job Title: Invented Officer", "Role")
        self.assertEqual(load().record(f"{B}/job/a/", page)["title"], "Invented Officer")

    def test_a_same_as_that_is_an_address_is_not_an_employer(self):
        self.assertIsNone(load().record(f"{B}/job/a/", advert("102", same="https://example.org/"))["employer"])

    def test_no_post_id_or_no_title_cannot_be_named(self):
        m = load()
        self.assertIsNone(m.record("u", advert("105").replace("postid-105", "postid-x")))
        self.assertIsNone(m.record("u", advert("103", title=" ")))

    def test_a_day_month_year_deadline_and_an_impossible_one(self):
        m = load()
        self.assertEqual((m.dmy("04/01/2027"), m.dmy("31/02/2027"), m.dmy("soon")), ("2027-01-04", None, None))


class TheListPage(unittest.TestCase):
    def test_cards_with_their_dates_and_the_next_page_from_the_head(self):
        self.assertEqual(load().list_page(lst([("a", "2099-01-02"), ("b", "2099-01-01")], nxt=2)),
                         ([(f"{B}/job/a/", "2099-01-02"), (f"{B}/job/b/", "2099-01-01")], f"{B}/jobs/page/2/"))


class ARun(unittest.TestCase):
    def run_list(self, pages, *extra):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", *extra])
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def pages(self):
        return {f"{B}/jobs/": (200, lst([("a", ago(1)), ("b", ago(2))], nxt=2)),
                f"{B}/jobs/page/2/": (200, lst([("b", ago(2)), ("c", ago(3)), ("old", ago(40))], nxt=3)),
                f"{B}/jobs/page/3/": (200, lst([("older", ago(50))], nxt=4)),
                f"{B}/job/a/": (200, advert("1")), f"{B}/job/b/": (200, advert("2", deadline="01/01/2001")),
                f"{B}/job/c/": (200, advert("3"))}

    def test_rel_next_is_followed_until_a_page_is_wholly_older_than_the_window(self):
        got, err, code, asked = self.run_list(self.pages())
        self.assertEqual(([r["id"] for r in got], code), (["1", "3"], 0))
        self.assertIn("2 emitted from the adverts of the last 30 days on 3 list pages; 1 past their closing date, 0 gone (404/410) while still listed, 0 that do not read, 2 cards older than", err)
        self.assertNotIn(f"{B}/jobs/page/4/", asked)
        self.assertNotIn(f"{B}/job/old/", asked)
        self.assertNotIn(f"{B}/job/older/", asked)
        self.assertEqual(asked.count(f"{B}/job/b/"), 1)

    def test_a_wider_window_reads_the_older_advert(self):
        got, err, code, asked = self.run_list(self.pages(), "--days", "45")
        self.assertIn(f"{B}/job/old/", asked)

    def test_an_advert_with_no_jobposting_makes_the_run_partial_after_the_others(self):
        p = self.pages()
        p[f"{B}/job/a/"] = (200, "<html><body class=\"single\"></body></html>")
        got, err, code, asked = self.run_list(p)
        self.assertEqual(([r["id"] for r in got], code), (["3"], 6))

    def test_an_advert_gone_while_still_listed_is_counted_not_partial(self):
        p = self.pages()
        p[f"{B}/job/a/"] = (410, "")
        got, err, code, asked = self.run_list(p)
        self.assertEqual(([r["id"] for r in got], code), (["3"], 0))
        self.assertIn("1 gone (404/410) while still listed", err)

    def test_limit_stops_reading(self):
        got, err, code, asked = self.run_list(self.pages(), "--limit", "1")
        self.assertEqual([r["id"] for r in got], ["1"])
        self.assertNotIn(f"{B}/jobs/page/2/", asked)

    def test_a_list_without_cards_is_a_changed_page_not_an_empty_board(self):
        got, err, code, asked = self.run_list({f"{B}/jobs/": (200, "<html></html>")})
        self.assertEqual((got, code), ([], 6))

    def test_every_request_is_sent_under_claude_user(self):
        m = load()
        sent = []

        class Stop(Exception):
            pass

        def fake_open(req, timeout=None):
            sent.append(req.get_header("User-agent"))
            raise Stop()
        m.gate = lambda url: {"allowed": True}
        m.Pace = lambda host, own=0.0: type("P", (), {"wait": lambda self: None})()
        self.addCleanup(setattr, m._gated, "urlopen", m._gated.urlopen)
        m._gated.urlopen = fake_open
        with self.assertRaises(Stop):
            m.request(f"{B}/jobs/")
        self.assertIn("Claude-User", sent[0])
        self.assertNotIn("ClaudeBot", sent[0])


if __name__ == "__main__":
    unittest.main()
