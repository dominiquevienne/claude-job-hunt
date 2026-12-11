"""Kandideeri.ee (`kandideeri.py`, #2279): its guard, in its own file (#2096)."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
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


def load(name):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(mod, site, when, **opts):
    """The exit code, the records, the run line and the addresses asked, in order."""
    sent, out, err, code = [], io.StringIO(), io.StringIO(), 0
    def get(url):
        sent.append(url)
        found = site.get(url, (404, ""))
        return found if isinstance(found, tuple) else (200, found)
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(argparse.Namespace(**opts), get=get, **when)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def swap(s, *pairs):
    for old, new in pairs:
        assert old in s, old
        s = s.replace(old, new)
    return s


LIST, SITEMAP = "https://www.kandideeri.ee/jobs/", "https://www.kandideeri.ee/sitemap.xml"


def advert(n):
    return f"https://www.kandideeri.ee/job/{n}/vahetuse-vanem/"


def posting(n, **changes):
    """The JSON-LD of advert 1432626, LIVE 2026-12-10; the description and its contact are invented."""
    p = {"@context": "https://schema.org", "@type": "JobPosting", "datePosted": "2026-12-09T12:55:16+02:00", "validThrough": "",
         "description": "<p>Helista 5000 0000, nimi@example.org</p>", "employmentType": ["OTHER"], "title": "Vahetuse vanem (tellija) Rannarootsi Selveris",
         "url": advert(n), "hiringOrganization": {"@type": "Organization", "name": "Selver AS", "sameAs": "https://www.selver.ee"},
         "industry": "Jaekaubandus ¦ Retail", "jobLocation": {"@type": "Place", "address": {
             "addressLocality": "Haapsalu", "addressRegion": "Lääne County", "addressCountry": "Estonia", "postalCode": "", "streetAddress": "Näidise 1"}}}
    p.update(changes)
    return '<script type="application/ld+json">' + json.dumps(p, ensure_ascii=False) + "</script>"


class TheSitemapAndTheFirstPageCompleteEachOther(unittest.TestCase):
    def go(self, mapped, newest, total=None, limit=None, max_age=60, **extra):
        site = {LIST: f"<h1>{len({**mapped, **newest}) if total is None else total} töökohta leitud</h1>" + "".join(f'<a href="{advert(n)}">x</a>' for n in newest),
                SITEMAP: "".join(f"<loc>{advert(n)}</loc>" for n in mapped)}
        site.update({advert(n): p for n, p in {**mapped, **newest}.items()})
        site.update(extra.get("site", {}))
        return run(load("kandideeri"), site, {"today": datetime.date(2026, 12, 10)}, limit=limit, max_age=max_age)

    def test_an_advert_of_either_page_is_opened_once(self):
        code, recs, err, sent = self.go({1: posting(1), 2: posting(2)}, {2: posting(2), 3: posting(3)})
        self.assertEqual((code, sorted(r["id"] for r in recs)), (0, ["1", "2", "3"]))
        self.assertEqual(sorted(sent), sorted([LIST, SITEMAP, advert(1), advert(2), advert(3)]))
        self.assertFalse([u for u in sent if "?" in u])
        self.assertIn("the site states 3; 2 advert(s) in the sitemap and 1 more on the first list page: 3, of which 3 opened", err)

    def test_the_record_is_the_advert_without_its_text_or_street(self):
        _, (r,), _, _ = self.go({1: posting(1)}, {1: posting(1)})
        self.assertEqual(set(r), set(load("kandideeri").KEEP) | {"withheld_fields"})
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["region"], r["country"], r["posted"], r["closes"], r["postal_code"]),
                         ("kandideeri:1", advert(1), "Vahetuse vanem (tellija) Rannarootsi Selveris", "Selver AS", "Haapsalu", "Lääne County", "EE", "2026-12-09", None, None))
        for leak in ("5000", "example.org", "Näidise"):
            self.assertNotIn(leak, json.dumps(r, ensure_ascii=False))

    def test_a_contact_in_a_title_is_withheld(self):
        p = posting(1, title="Keevitaja 2027, tel 5000 0000 või nimi@example.org")
        _, (r,), _, _ = self.go({1: p}, {1: p})
        self.assertEqual(r["title"], "Keevitaja 2027, tel [telephone withheld] või [e-mail withheld]")
        self.assertEqual((r["withheld_fields"], r["contacts_withheld"]), (["e-mail", "telephone"], True))

    def test_the_closing_date_decides_then_the_age(self):
        old = "2026-10-10T08:00:00+03:00"
        ads = {1: posting(1, validThrough="2026-12-10T23:59:59+02:00", datePosted=old), 2: posting(2, validThrough="2026-12-09"),
               3: posting(3, datePosted="2026-10-11T08:00:00+03:00"), 4: posting(4, datePosted=old), 5: posting(5, datePosted="")}
        code, recs, err, _ = self.go(ads, {1: ads[1]})
        self.assertEqual([r["id"] for r in recs], ["1", "3"])
        self.assertIn("2 emitted (1 without a closing date, 0 not in Estonia) + 1 past the closing date + 2 without one and older than 60 days", err)
        self.assertEqual([r["id"] for r in self.go(ads, {1: ads[1]}, max_age=61)[1]], ["1", "3", "4"])

    def test_the_country_is_the_adverts_own(self):
        def at(n, land):
            return posting(n, jobLocation={"address": {"addressCountry": land}})
        _, recs, err, _ = self.go({1: at(1, "Finland"), 2: at(2, "Elbonia")}, {1: at(1, "Finland")})
        self.assertEqual([(r["country"], r["country_as_written"]) for r in recs], [("FI", "Finland"), (None, "Elbonia")])
        self.assertIn("2 not in Estonia", err)

    def test_adverts_out_of_reach_are_said_and_partial(self):
        mod = load("kandideeri")
        code, recs, err, _ = self.go({1: posting(1)}, {2: posting(2)}, total=5)
        self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 2))
        self.assertIn("3 of the stated total are not reached", err)

    def test_what_does_not_read_is_named(self):
        mod = load("kandideeri")
        code, recs, err, _ = self.go({1: posting(1), 2: posting(9), 3: (500, "")}, {1: posting(1)})
        self.assertEqual((code, [r["id"] for r in recs]), (mod.EXIT_PARTIAL, ["1"]))
        self.assertIn(f"{advert(2)}: HTTP 200, no posting with this number", err)
        self.assertIn(f"{advert(3)}: HTTP 500", err)
        for gone in (LIST, SITEMAP):
            self.assertEqual(self.go({1: posting(1)}, {1: posting(1)}, site={gone: (500, "")})[:2], (mod.EXIT_PARTIAL, []))

    def test_the_limit_stops_the_walk_and_says_so(self):
        code, recs, err, sent = self.go({n: posting(n) for n in (1, 2, 3)}, {1: posting(1)}, limit=1)
        self.assertEqual((len(recs), len(sent)), (1, 3))
        self.assertIn("1 opened and 2 not (--limit)", err)

if __name__ == "__main__":
    unittest.main()
