"""`itjobbank.py`: it-jobbank, Denmark (#2186). No test here reaches the network.

The JobPosting blocks and the sitemap entry are copied VERBATIM from the pages served on 2026-12-10 between 13:17Z and
13:21Z, the advert's text cut. No fixture carries a person's name, telephone or e-mail; the titles with a contact are
synthetic."""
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

TODAY = datetime.date(2026, 12, 10)
B = "https://www.it-jobbank.dk"
LIST, SITEMAP = B + "/jobsoegning", B + "/sitemap/googleforjobs.gz"
HITS = '"facets":{},"hitcount":160,"libraryid":null'

PET = r"""<script type="application/ld+json">{"@context":"https:\/\/schema.org\/","@type":"JobPosting","datePosted":"2026-12-10","description":"(cut)","employmentType":"FULL_TIME","hiringOrganization":{"@type":"Organization","logo":"https:\/\/www.it-jobbank.dk\/img\/logo\/pet_243_31082017.jpg","name":"Politiets Efterretningstjeneste","sameAs":"https:\/\/pet.dk\/da"},"identifier":{"@type":"PropertyValue","name":"Computerworld it-jobbank","value":"h1723898"},"jobLocation":{"@type":"Place","address":{"@type":"PostalAddress","addressCountry":{"@type":"Country","name":"DK"},"addressLocality":"Søborg","addressRegion":"Region Hovedstaden","postalCode":"2860","streetAddress":"Klausdalsbrovej 1"},"geo":{"@type":"GeoCoordinates","latitude":55.746076,"longitude":12.493072}},"title":"AI-udvikler i PET med flair for lyd og sprog","validThrough":"2027-01-03T22:59:59Z"}</script>"""
INTERN = r"""<script type="application/ld+json">{"@context":"https:\/\/schema.org\/","@type":"JobPosting","datePosted":"2026-12-09","description":"(cut)","employmentType":["FULL_TIME","INTERN"],"hiringOrganization":{"@type":"Organization","logo":"https:\/\/www.it-jobbank.dk\/img\/logo\/linak_243_29112016.gif","name":"LINAK A\/S","sameAs":"https:\/\/www.linak.com\/"},"identifier":{"@type":"PropertyValue","name":"Computerworld it-jobbank","value":"h1714597"},"jobLocation":{"@type":"Place","address":{"@type":"PostalAddress","addressCountry":{"@type":"Country","name":"DK"},"addressLocality":"Nordborg","addressRegion":"Region Syddanmark","postalCode":"6430","streetAddress":"Smedevænget 8"},"geo":{"@type":"GeoCoordinates","latitude":54.994745,"longitude":9.857658}},"title":"Praktik inden for embedded softwareudvikling - Foråret 2027","validThrough":"2026-12-31T22:59:59Z"}</script>"""
TWO_TOWNS = r"""<script type="application/ld+json">{"@context":"https:\/\/schema.org\/","@type":"JobPosting","datePosted":"2026-12-10","description":"(cut)","employmentType":"FULL_TIME","hiringOrganization":{"@type":"Organization","logo":"https:\/\/www.it-jobbank.dk\/img\/logo\/TV2_243_30032023.png","name":"TV2","sameAs":"https:\/\/tv2.dk\/"},"identifier":{"@type":"PropertyValue","name":"Computerworld it-jobbank","value":"h1715058"},"jobLocation":[{"@type":"Place","address":{"@type":"PostalAddress","addressCountry":{"@type":"Country","name":"DK"},"addressLocality":"Odense C","addressRegion":"Region Syddanmark","postalCode":"5000","streetAddress":"Rugårdsvej 25"},"geo":{"@type":"GeoCoordinates","latitude":55.399221,"longitude":10.371701}},{"@type":"Place","address":{"@type":"PostalAddress","addressCountry":{"@type":"Country","name":"DK"},"addressLocality":"København SV","addressRegion":"Region Hovedstaden","postalCode":"2450","streetAddress":"Teglholm Allé 16"},"geo":{"@type":"GeoCoordinates","latitude":55.649929,"longitude":12.547897}}],"title":"Staff Engineer – Data Foundation i TV 2","validThrough":"2027-01-09T22:59:59Z"}</script>"""
MAP = r"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.sitemaps.org/schemas/sitemap/0.9 http://www.sitemaps.org/schemas/sitemap/0.9/sitemap.xsd">
<url>
<loc>https://www.it-jobbank.dk/jobannonce/h1723846/integrationsudvikler-til-apier-og-dataudveksling-i-pet</loc>
<lastmod>2026-12-10T11:15:13.630Z</lastmod>
<changefreq>daily</changefreq>
<priority>1</priority>
</url>
</urlset>"""

ADDRESS = {"h1723898": B + "/jobannonce/h1723898/ai-udvikler-i-pet-med-flair-for-lyd-og-sprog",
           "h1714597": B + "/jobannonce/h1714597/praktik-inden-for-embedded-softwareudvikling-foraaret-2027",
           "h1715058": B + "/jobannonce/h1715058/staff-engineer-data-foundation-i-tv-2"}
PAGES = {"h1723898": PET, "h1714597": INTERN, "h1715058": TWO_TOWNS}


def load():
    spec = importlib.util.spec_from_file_location("_t_itjobbank", os.path.join(SCRIPTS, "itjobbank.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sitemap(*urls):
    head, unit = MAP.split("<url>")[0], "<url>" + MAP.split("<url>")[1].split("</url>")[0] + "</url>\n"
    served = unit.split("<loc>")[1].split("</loc>")[0]
    return head + "".join(unit.replace(served, u) for u in urls) + "</urlset>"


def run(*ids, today=TODAY, over=None, **opts):
    """(records, stderr, exit code, addresses asked); `over` replaces or adds a served address (a body or a code)."""
    mod, asked = load(), []
    mod.gate = lambda url: None
    served = dict({LIST: HITS, SITEMAP: sitemap(*(ADDRESS[i] for i in ids))}, **{ADDRESS[i]: PAGES[i] for i in ids})
    served.update(over or {})

    def get(url):
        asked.append(url)
        v = served.get(url, 404)
        return (v, "") if isinstance(v, int) else (200, v)
    a = argparse.Namespace(**dict({"limit": None, "max_age": 60, "with_trainees": False}, **opts))
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(a, get=get, today=today)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked


class TheAdvertReadsExactly(unittest.TestCase):
    def test_the_record(self):
        recs, err, code, asked = run("h1723898")
        self.assertEqual(code, 0, err)
        self.assertEqual(recs, [{
            "source": "itjobbank", "country": "DK", "ledger_id": "itjobbank:h1723898", "id": "h1723898", "url": ADDRESS["h1723898"],
            "title": "AI-udvikler i PET med flair for lyd og sprog", "employer": "Politiets Efterretningstjeneste", "places": ["Søborg"],
            "types": ["FULL_TIME"], "trainee": False, "posted": "2026-12-10", "closes": "2027-01-03", "withheld_fields": None,
            "contacts_withheld": None}])
        self.assertEqual(tuple(recs[0]), load().KEEP)
        self.assertEqual(asked, [LIST, SITEMAP, ADDRESS["h1723898"]])
        self.assertIn("1 advert(s) in the sitemap, the list states 160; **1 emitted**", err)

    def test_two_places_and_one_country(self):
        r = run("h1715058")[0][0]
        self.assertEqual((r["places"], r["country"]), (["Odense C", "København SV"], "DK"))

    def test_two_countries_or_none_establish_none_and_are_counted(self):
        for page in (TWO_TOWNS.replace('"name":"DK"', '"name":"PL"', 1), TWO_TOWNS.replace('"name":"DK"', '"name":""')):
            recs, err, _, _ = run("h1715058", over={ADDRESS["h1715058"]: page})
            self.assertIsNone(recs[0]["country"])
            self.assertIn("(1 with no country established)", err)


class WhatIsNotEmittedIsCounted(unittest.TestCase):
    def test_a_trainee_place_is_set_aside_or_marked(self):
        recs, err, code, _ = run("h1714597", "h1723898")
        self.assertEqual(([r["id"] for r in recs], code), (["h1723898"], 0))
        self.assertIn("1 trainee place(s) set aside", err)
        recs, err, _, _ = run("h1714597", "h1723898", with_trainees=True)
        self.assertEqual([(r["id"], r["trainee"]) for r in recs], [("h1714597", True), ("h1723898", False)])
        self.assertIn("let through by `--with-trainees`", err)

    def test_the_last_day_is_open_and_the_next_is_closed(self):
        self.assertEqual(len(run("h1723898", today=datetime.date(2027, 1, 3))[0]), 1)
        recs, err, code, _ = run("h1723898", today=datetime.date(2027, 1, 4))
        self.assertEqual((recs, code), ([], 0))
        self.assertIn("1 closed by the advert's own date", err)
        self.assertIn("0 open today among the 1 read", err)

    def test_no_closing_date_falls_under_the_age(self):
        page = PET.replace('"validThrough":"2027-01-03T22:59:59Z"', '"validThrough":null')
        self.assertIsNone(run("h1723898", over={ADDRESS["h1723898"]: page})[0][0]["closes"])
        recs, err, _, _ = run("h1723898", over={ADDRESS["h1723898"]: page}, today=datetime.date(2027, 2, 9))
        self.assertEqual(recs, [])
        self.assertIn("1 with no closing date and posted more than 60 days ago", err)

    def test_an_advert_gone_since_the_sitemap_is_counted_not_unread(self):
        recs, err, code, _ = run("h1723898", "h1715058", over={ADDRESS["h1723898"]: 410})
        self.assertEqual((len(recs), code), (1, 0))
        self.assertIn("1 gone since the sitemap", err)

    def test_the_limit_is_printed(self):
        recs, err, code, _ = run("h1723898", "h1715058", limit=1)
        self.assertEqual((len(recs), code), (1, 0))
        self.assertIn("1 open advert(s) not printed: stopped by `--limit`", err)

    def test_an_id_named_twice_is_read_once_and_another_address_is_counted(self):
        u = ADDRESS["h1723898"]
        recs, err, _, asked = run("h1723898", over={SITEMAP: sitemap(u, u, B + "/virksomhed/12/x")})
        self.assertEqual((len(recs), asked.count(u)), (1, 1))
        self.assertIn("1 address(es) of the sitemap are not adverts", err)


class AMisreadingIsNeverAnEmptyBoard(unittest.TestCase):
    def test_an_unread_advert_is_partial(self):
        for v in (500, 0, "<html>no data</html>", PET.replace("h1723898", "h9")):
            recs, err, code, _ = run("h1723898", "h1715058", over={ADDRESS["h1723898"]: v})
            self.assertEqual((len(recs), code), (1, 6), v)
            self.assertIn("PARTIAL: 1 advert(s) not read", err)

    def test_a_refusal_stops_the_run_and_counts_what_is_behind(self):
        recs, err, code, asked = run("h1723898", "h1715058", "h1714597", over={ADDRESS["h1723898"]: 403})
        self.assertEqual((recs, code, asked[-1]), ([], 6, ADDRESS["h1723898"]))
        self.assertIn("PARTIAL: 3 advert(s) not read", err)

    def test_a_sitemap_without_adverts_is_not_a_zero_while_the_list_states_some(self):
        for v in (sitemap(), sitemap(B + "/job/1"), 503):
            recs, err, code, _ = run(over={SITEMAP: v})
            self.assertEqual((recs, code), ([], 6))
        self.assertEqual(run(over={LIST: "<html></html>", SITEMAP: sitemap()})[2], 6)
        recs, err, code, _ = run(over={LIST: HITS.replace("160", "0"), SITEMAP: sitemap()})
        self.assertEqual((recs, code), ([], 0))
        self.assertIn("a real zero", err)

    def test_no_total_is_said(self):
        self.assertIn("the list states no total", run("h1723898", over={LIST: 500})[1])


class AContactInATitleIsWithheldAndSaid(unittest.TestCase):
    def title(self, t):
        r = run("h1723898", over={ADDRESS["h1723898"]: PET.replace("AI-udvikler i PET med flair for lyd og sprog", t)})[0][0]
        return r["title"], r["withheld_fields"], r["contacts_withheld"]

    def test_both_ways(self):
        self.assertEqual(self.title("Udvikler, ring 12 34 56 78"), ("Udvikler, ring [telephone withheld]", ["title:telephone"], True))
        self.assertEqual(self.title("Udvikler, navn@example.dk"), ("Udvikler, [e-mail withheld]", ["title:e-mail"], True))
        for t in ("12345678", "+46 70 123 45 67", "070-123 45 67", "0912345678"):
            self.assertEqual(self.title("Udvikler " + t)[0], "Udvikler [telephone withheld]", t)
        for t in ("Senior D365CE Developer", "Vikar 01.02.2027 - 31.12.2027", "Praktik 2026-2027", "Udvikler 8001-03-01-i-4", "PhD (MultiMAM-101309938, DC-2)"):
            self.assertEqual(self.title(t), (t, None, None))


class TheRulesAreAskedFirst(unittest.TestCase):
    def ask(self, verdict, url=LIST):
        mod, sent = load(), []
        mod.robots_allowed = lambda host, path, agents=None: {"allowed": verdict, "reason": "the test's rule"}
        mod._gated.urlopen, kept = (lambda *a, **k: sent.append(a)), mod._gated.urlopen
        try:
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(url)
        finally:
            mod._gated.urlopen = kept
        return e.exception.code, sent

    def test_a_refusal_unknown_rules_and_another_host(self):
        self.assertEqual(self.ask(False), (7, []))
        self.assertEqual(self.ask(None), (8, []))
        self.assertEqual(self.ask(True, "https://www.jobindex.dk/jobsoegning"), (7, []))


if __name__ == "__main__":
    unittest.main()
