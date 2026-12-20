"""Edarabia, Kuwait and Oman (#2237). No request leaves: the pages have the shape read on 2026-12-12, with invented names."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import edarabia as m  # noqa: E402

H = "https://www.edarabia.com"
# Fixed identifiers, written here: `hash()` is salted per process, and a drawn id once carried
# "2222", the digits the contact test asserts absent (macOS 3.12, run on #2463, 2026-12-18).
IDS = {"old-one": "31001", "new-one": "31002", "a": "31003", "b": "31004", "c": "31005", "q": "31006"}


def lst(slugs, total, country="Kuwait", nxt=None):
    items = [{"@type": "ListItem", "position": i, "item": {"@type": "Organization", "name": s, "url": f"{H}/{s}/"}} for i, s in enumerate(slugs, 1)]
    ld = json.dumps({"@context": "http://schema.org", "@type": ["ItemList", "EducationalOrganization"],
                     "name": f"{total} Jobs in {country} - Vacancies & Salaries (Dec 2026)", "itemListElement": items})
    return (f'<head>{f"<link rel=" + chr(34) + "next" + chr(34) + " href=" + chr(34) + nxt + chr(34) + "/>" if nxt else ""}</head>'
            f'<h1>{total} Jobs in {country}</h1><script type="application/ld+json">{ld}</script>')


def ad(slug, posted="2019-06-19T13:56:15+04:00", country="KW", description="<p>Teach the children.</p>", **more):
    d = {"@context": "https://schema.org/", "@type": "JobPosting", "title": slug.replace("-", " ").title(), "description": description,
         "identifier": {"@type": "PropertyValue", "name": "Edarabia", "value": IDS[slug]}, "datePosted": posted,
         "validThrough": "2027-01-10T23:59:59+04:00", "employmentType": "FULL_TIME",
         "hiringOrganization": {"@type": "Organization", "name": "Example School"},
         "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Kuwait City", "addressCountry": country}}, **more}
    return f'<script type="application/ld+json">{json.dumps(d)}</script><a href="{H}/login/?job_id=1">Apply Now</a>'


def run(site, country="kuwait", pages=1, max_age=60):
    """`site`: {address: body, or an HTTP code}. Returns (records, stderr, exit, addresses asked)."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        b = site.get(url, 404)
        return (b, "") if isinstance(b, int) else (200, b)
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            m.cmd_list(argparse.Namespace(country=country, pages=pages, max_age=max_age), get=get, today=datetime.date(2026, 12, 12))
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked


class TheDayThatCountsIsDatePosted(unittest.TestCase):
    def test_an_old_advert_with_a_future_valid_through_is_not_emitted(self):
        got, err, code, _ = run({f"{H}/jobs/kuwait/": lst(["old-one", "new-one"], 2),
                                 f"{H}/old-one/": ad("old-one"), f"{H}/new-one/": ad("new-one", posted="2026-12-01T09:00:00+04:00")})
        self.assertEqual(([r["title"] for r in got], code), (["New One"], 0))
        self.assertNotIn("closes", got[0])
        self.assertIn("1 with no closing date and posted more than 60 days ago", err)

    def test_no_age_limit_gives_them_all(self):
        got = run({f"{H}/jobs/kuwait/": lst(["old-one"], 1), f"{H}/old-one/": ad("old-one")}, max_age=0)[0]
        self.assertEqual([(r["posted"], r["country"], r["employer"], r["location"]) for r in got], [("2019-06-19", "KW", "Example School", "Kuwait City")])

    def test_the_text_is_not_emitted_and_its_contact_is_declared(self):
        r = run({f"{H}/jobs/kuwait/": lst(["a"], 1), f"{H}/a/": ad("a", description="Send to hr@example.org or +965 2222 3333")}, max_age=0)[0][0]
        self.assertEqual((r["withheld_fields"], r["id"]), (["email", "telephone"], "31003"))
        for x in ("example.org", "2222", "Send"):
            self.assertNotIn(x, json.dumps(r))


class ThePagesAndTheirLimits(unittest.TestCase):
    def test_the_next_page_is_the_one_the_page_names(self):
        site = {f"{H}/jobs/kuwait/": lst(["a", "b"], 3, nxt=f"{H}/jobs/kuwait/?pg=2"), f"{H}/jobs/kuwait/?pg=2": lst(["b", "c"], 3),
                **{f"{H}/{s}/": ad(s) for s in "abc"}}
        got, err, code, asked = run(site, pages=0, max_age=0)
        self.assertEqual((len(got), code), (3, 0), err)
        self.assertEqual(asked[:2], [f"{H}/jobs/kuwait/", f"{H}/jobs/kuwait/?pg=2"])
        got, err, code, asked = run(site, pages=1, max_age=0)
        self.assertEqual((len(got), code, len(asked)), (2, 0, 3))
        self.assertIn("2 of the 3 stated read on 1 page(s)", err)

    def test_a_next_page_elsewhere_is_not_followed(self):
        for nxt in ("https://evil.example/jobs/kuwait/?pg=2", f"{H}/login/?pg=2", f"{H}/jobs/oman/?pg=2"):
            asked = run({f"{H}/jobs/kuwait/": lst(["a"], 2, nxt=nxt), f"{H}/a/": ad("a")}, pages=0)[3]
            self.assertEqual(asked, [f"{H}/jobs/kuwait/", f"{H}/a/"], nxt)

    def test_an_advert_under_an_account_or_elsewhere_is_never_opened(self):
        page = lst(["a"], 1).replace(f'"{H}/a/"', f'"{H}/login/"')
        self.assertEqual(run({f"{H}/jobs/kuwait/": page})[3], [f"{H}/jobs/kuwait/"])
        self.assertFalse(m.advert("https://evil.example/a/"))
        self.assertTrue(m.advert(f"{H}/32533/hsse-advisor/"))

    def test_the_whole_list_short_of_its_total_is_a_part(self):
        got, err, code, _ = run({f"{H}/jobs/kuwait/": lst(["a"], 5), f"{H}/a/": ad("a")}, pages=0, max_age=0)
        self.assertEqual((len(got), code), (1, 6))
        self.assertIn("A PART", err)

    def test_an_advert_that_does_not_read_makes_a_part(self):
        got, err, code, _ = run({f"{H}/jobs/kuwait/": lst(["a", "b"], 2), f"{H}/a/": ad("a"), f"{H}/b/": 500}, max_age=0)
        self.assertEqual((len(got), code), (1, 6))
        self.assertIn(f"{H}/b/ (HTTP 500)", err)

    def test_a_first_page_that_does_not_read_is_not_an_empty_board(self):
        for first in (403, "<html></html>", "<h1>5 Jobs in Kuwait</h1>"):
            self.assertEqual(run({f"{H}/jobs/kuwait/": first})[::2][:2], ([], 6), first)

    def test_every_country_by_default(self):
        got, err, code, asked = run({f"{H}/jobs/kuwait/": lst(["a"], 1), f"{H}/jobs/oman/": lst(["b"], 1, country="Oman"),
                                     f"{H}/jobs/lebanon/": lst(["c"], 1, country="Lebanon"), f"{H}/jobs/bahrain/": lst(["new-one"], 1, country="Bahrain"), f"{H}/jobs/qatar/": lst(["q"], 1, country="Qatar"), f"{H}/q/": ad("q", country="QA"),
                                     f"{H}/a/": ad("a"), f"{H}/b/": ad("b", country="OM"), f"{H}/c/": ad("c", country="LB"),
                                     f"{H}/new-one/": ad("new-one", country="BH")},
                                    country=None, max_age=0)
        self.assertEqual(([r["country"] for r in got], code), (["KW", "OM", "LB", "BH", "QA"], 0))
        self.assertIn("Bahrain: 1 of the 1 stated", err)
        self.assertIn("Qatar: 1 of the 1 stated", err)
        self.assertIn("Oman: 1 of the 1 stated", err)
        self.assertIn("Lebanon: 1 of the 1 stated", err)
        self.assertIn(f"{H}/jobs/lebanon/", asked)

    def test_lebanon_reads_its_own_list_and_states_its_total(self):
        got, err, code, asked = run({f"{H}/jobs/lebanon/": lst(["c"], 15, country="Lebanon"), f"{H}/c/": ad("c", country="LB")},
                                    country="lebanon", max_age=0)
        self.assertEqual((asked, [r["country"] for r in got], code), ([f"{H}/jobs/lebanon/", f"{H}/c/"], ["LB"], 0))
        self.assertIn("Lebanon: 1 of the 15 stated", err)


if __name__ == "__main__":
    unittest.main()
