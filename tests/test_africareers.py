"""#2038 — AfriCareers (`africareers.py`). No test reaches the network: `gate` is a no-op and `get` is a fake."""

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

# LIVE, 2026-12-10 07:18-07:30Z, reduced: the count line, one card's heading and the button of the served lists; each
# `JobPosting` keeps its real values, with the description cut short and `qualifications` and the logo dropped.
COUNT = '<p class="text-sm sm:text-base text-slate-600">100<!-- --> active positions</p>'
CARD = ('<h3 class="text-lg font-bold text-blue-700"><a class="flex-1" href="/jobs/field-research-assistant-job-at-safi-uganda" '
        'data-discover="true">Field Research Assistant</a><span class="inline-block">New!</span></h3>')
MORE = '<button class="duration-150 ease-out" style="background-color:#072E27;color:white">Load More Jobs</button>'
LD = '<script id="job-jsonld" type="application/ld+json">'
KRAY = {"@context": "https://schema.org", "@type": "JobPosting", "title": "Graduate Trainee",
        "description": "<p>Join Kray Microfinance's fast-paced team</p>", "datePosted": "2026-12-09T11:51:57.075Z",
        "validThrough": "2026-12-23T23:59:59+03:00", "hiringOrganization": {"@type": "Organization", "name": "Kray Microfinance"},
        "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressCountry": "UG"}},
        "identifier": {"@type": "PropertyValue", "name": "AfriCareers", "value": "0fdafd92-ab37-4127-bd96-264c26fd6ea9"},
        "employmentType": "FULL_TIME"}
_NBI = {"@type": "Place", "address": {"@type": "PostalAddress", "addressCountry": "UG", "addressLocality": "Nairobi"}}
ZETECH = {"@type": "JobPosting", "title": "FACULTY � IT, Computer Science, Software Engineering, Data Science and Mathematics",
          "description": "<p>Zetech University is hiring</p>", "datePosted": "2026-12-07T11:32:25.295Z",
          "validThrough": "2026-12-18T23:59:59+03:00", "hiringOrganization": {"@type": "Organization", "name": "Zetech University"},
          "jobLocation": [_NBI, _NBI], "identifier": {"value": "16233e8d-e69e-470f-aba3-952fa6df64c5"}}
LIQUID = {"@type": "JobPosting", "title": "National Account Manager", "description": "Play a critical role",
          "datePosted": "2026-08-03T07:42:54.517Z",          # live: no `validThrough`
          "hiringOrganization": {"@type": "Organization", "name": "Liquid Intelligent Technologies Uganda"},
          "jobLocation": {"address": {"addressCountry": "UG", "addressLocality": "Kampala"}},
          "identifier": {"value": "6a70467ed1286ce3600fa39f"}}
CALL = {"@type": "JobPosting", "title": "Call for Proposals: EUR 20 Million Grants for Women and Girls", "description": "x",
        "datePosted": "2026-12-05T05:56:58.912Z", "validThrough": "2027-01-31T23:59:59+03:00",
        "hiringOrganization": {"@type": "Organization", "name": "EU Delegation to Uganda"},
        "jobLocation": {"address": {"addressCountry": "UG", "addressLocality": "Kampala"}},
        "identifier": {"value": "2d5bd1fa-70c6-491d-ad35-405a0b1ae9c5"}}
# «Vacancies at National Treasury», employer «Unknown»: the page is served with no ld+json at all.
BARE = '<div><h1>Vacancies at National Treasury</h1><dl><dt>Employer</dt><dd>Unknown</dd></dl></div>' + " " * 2000


def ad(base, **change):
    return LD + json.dumps({**base, **change}) + "</script>"


def a_list(slugs, stated=None, more=False):
    cards = "".join(CARD.replace("field-research-assistant-job-at-safi-uganda", s) for s in slugs)
    return COUNT.replace("100", str(len(slugs) if stated is None else stated)) + cards + (MORE if more else "")


def locs(*urls):
    return "<urlset>" + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>"


class AfriCareersReadsEachAdvertsOwnCountryAndCallsTheHundredAWindow(unittest.TestCase):
    """Thirteen mutants, each made on a copy of the script and run with `python3 -B` on 2026-12-10; each turned red the
    test named here, on its own assertion:

    - closing today dropped; closed filter off; max-age one day short -> `..._closed_old_bare_and_gone_...`
    - set-aside classes off; the role exemption off -> `..._a_call_for_proposals_is_set_aside_...`
    - country stamped «UG» -> `..._two_countries_keeps_both_...`
    - the town ignored; the linking country page ignored -> `..._a_disagreement_is_printed_never_corrected`
    - the «Load More Jobs» window read as a total -> `..._against_a_hundred_that_is_a_window`
    - the stated count unchecked; `--full` ignoring the sitemap -> `..._full_reads_the_sitemap_...`
    - unread pages exiting 0 -> `..._an_unread_page_is_partial_...`
    - the title not scrubbed -> `..._a_contact_in_a_title_is_withheld_...`
    """

    TODAY = datetime.date(2026, 12, 10)

    def setUp(self):
        spec = importlib.util.spec_from_file_location("_t2038_afc", os.path.join(SCRIPTS, "africareers.py"))
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.mod.gate = lambda url: None
        self.B = self.mod.BASE

    def _site(self, home, declared=(), countries=None, ads=None, more=False, stated=None):
        B = self.B
        pages = {B + "/": a_list(home, stated, more),
                 B + "/sitemap.xml": locs(B + "/sitemap-jobs-1.xml", B + "/sitemap-landings.xml", B + "/sitemap-legacy.xml"),
                 B + "/sitemap-jobs-1.xml": locs(*[f"{B}/jobs/{s}" for s in (declared or home)]),
                 B + "/sitemap-landings.xml": locs(B + "/urgent-jobs", B + "/country/remote-jobs",
                                                   *[f"{B}/country/jobs-in-{c}" for c in (countries or {})])}
        pages.update({f"{B}/country/jobs-in-{c}": v for c, v in (countries or {}).items()})
        pages.update({f"{B}/jobs/{s}": v for s, v in (ads or {}).items()})
        return pages

    def _run(self, pages, full=False, limit=None):
        sent = []

        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.cmd_list(argparse.Namespace(full=full, max_age=60, limit=limit), get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent

    def test_the_record_and_the_per_country_count_against_a_hundred_that_is_a_window(self):
        pages = self._site(["kray"], declared=["kray", "elsewhere"], more=True, ads={"kray": ad(KRAY)},
                           countries={"uganda": a_list(["kray"])})
        code, recs, err, sent = self._run(pages)
        self.assertEqual(code, 0, err)
        r = recs[0]
        self.assertEqual(set(r), set(self.mod.KEEP) - {"contacts_withheld"})    # nothing was withheld, so nothing is declared
        self.assertEqual((r["country"], r["countries"], r["country_disagreement"], r["title"], r["employer"], r["location"]),
                         ("UG", ["UG"], None, "Graduate Trainee", "Kray Microfinance", None))
        self.assertEqual((r["ledger_id"], r["url"], r["posted"], r["closes"], r["employment_type"], r["description_chars"]),
                         ("africareers:0fdafd92-ab37-4127-bd96-264c26fd6ea9", self.B + "/jobs/kray", "2026-12-09", "2026-12-23",
                          "FULL_TIME", 40))
        self.assertEqual(sent.count(self.B + "/jobs/kray"), 1)          # on two lists, read once
        self.assertNotIn(self.B + "/jobs/elsewhere", sent)
        self.assertNotIn(self.B + "/sitemap-legacy.xml", sent)
        self.assertNotIn(self.B + "/country/remote-jobs", sent)
        self.assertIn("a SAMPLE: 1 adverts linked by the lists, of 2 in the sitemap", err)
        self.assertIn("**emitted 1 · per country: UG 1** against «1 active positions» on the home page (a window, not a total)", err)
        self.assertIn("UG: states «1 active positions», 1 linked\n", err)     # no button: the whole count

    def test_the_country_is_the_adverts_own_and_a_disagreement_is_printed_never_corrected(self):
        pages = self._site(["kray", "zetech"], ads={"kray": ad(KRAY), "zetech": ad(ZETECH)},
                           countries={"kenya": a_list(["kray"])})
        code, recs, err, _ = self._run(pages)
        kray, zetech = recs
        self.assertEqual((kray["country"], kray["country_disagreement"]), ("UG", ["listed under: KE"]))
        self.assertEqual((zetech["country"], zetech["location"], zetech["country_disagreement"]),
                         ("UG", "Nairobi", ["town: Nairobi (KE)"]))
        self.assertIn("/jobs/zetech: addressCountry says UG, but town: Nairobi (KE) — emitted as stated, not corrected", err)
        self.assertIn("per country: UG 2", err)
        self.assertIn("Country disagreements: 2.", err)

    def test_what_names_a_country_and_what_does_not(self):
        D = self.mod.disagreements
        self.assertEqual(D(["KE"], "Sales Director - Kenya", ["Nairobi"], {"KE"}), [])
        self.assertEqual(D(["KE"], "Regional Lead, Uganda and Kenya", [], ()), [])         # one of the two is the stated one
        self.assertEqual(D(["UG"], "Field Officer - South Sudan", [], ()), ["title: South Sudan (SS)"])
        self.assertEqual(D(["SS"], "Field Officer - South Sudan", [], ()), [])            # never read as «Sudan»
        self.assertEqual(D(["UG"], "Field Officer", ["Adjumani"], ()), [])                # an unknown town is no evidence
        self.assertEqual(D([], "Accountant", ["Kigali"], ()), ["town: Kigali (RW)"])

    def test_an_advert_with_two_countries_keeps_both_and_one_with_none_is_said_so(self):
        two = [{"address": {"addressCountry": c}} for c in ("UG", "KE", "UG")]
        pages = self._site(["a", "b"], ads={"a": ad(KRAY, jobLocation=two),
                                            "b": ad(KRAY, jobLocation=None, identifier=None)})
        code, recs, err, _ = self._run(pages)
        self.assertEqual([(r["country"], r["countries"]) for r in recs], [(None, ["UG", "KE"]), (None, [])])
        self.assertEqual(recs[1]["ledger_id"], "africareers:b")                  # no identifier: the address names it
        self.assertIn("per country: UG+KE 1, no country 1", err)

    def test_closed_old_bare_and_gone_adverts_are_counted_apart(self):
        day = lambda d: ad(LIQUID, datePosted=d + "T07:00:00Z", identifier={"value": d})
        pages = self._site(["past", "today", "old", "d60", "d61", "bare", "gone"], ads={
            "past": ad(KRAY, validThrough="2026-12-09T23:59:59+03:00", identifier={"value": "past"}),
            "today": ad(KRAY, validThrough="2026-12-10T23:59:59+03:00", identifier={"value": "today"}),
            "old": ad(LIQUID), "d60": day("2026-10-11"), "d61": day("2026-10-10"), "bare": BARE})
        code, recs, err, _ = self._run(pages)
        self.assertEqual([r["id"] for r in recs], ["today", "2026-10-11"])
        self.assertIn("1 past their closing date · 2 with no closing date and older than 60 days", err)
        self.assertIn("1 page(s) with no JobPosting · 1 gone (404/410)", err)
        self.assertEqual(code, 0)

    def test_a_call_for_proposals_is_set_aside_and_a_role_that_handles_bids_is_not(self):
        code, recs, err, _ = self._run(self._site(["call", "kray"], ads={"call": ad(CALL), "kray": ad(KRAY)}))
        self.assertEqual([r["title"] for r in recs], ["Graduate Trainee"])
        self.assertIn("Set aside: tenders and calls for proposals 1 ·", err)
        N = self.mod.not_a_vacancy
        # the first four are advert names of the live sitemap, 2026-12-10; the others are composed
        for t in ("Capture and Bid Manager", "Call for Interns/Volunteers", "Kindergarten Bursar (2 Positions)",
                  "Partnerships and Grants Manager", "Procurement Officer - Tenders"):
            self.assertIsNone(N(t), t)
        for t, k in (("Tender for Supply of Laptops", "tenders and calls for proposals"), ("Scholarships 2027", "scholarships"),
                     ("Driver looking for a job", "seeking a job"), ("Escort girls wanted", "adult adverts")):
            self.assertEqual(N(t), k, t)

    def test_openings_is_a_field_and_never_a_multiplier(self):
        O = self.mod.openings
        self.assertEqual([O(t) for t in ("Enumerators (50 Positions)", "42 Jobs - External Advert No.3 of 2026 (Various Posts)",
                                         "Finance And Budget Officer, P3", "2027 Graduate Leadership Programme", "Driver (2 Posts)")],
                         [50, 42, None, None, 2])
        _, recs, _, _ = self._run(self._site(["e"], ads={"e": ad(KRAY, title="Enumerators (50 Positions)")}))
        self.assertEqual([r["openings"] for r in recs], [50])

    def test_full_reads_the_sitemap_and_a_list_that_disagrees_with_its_number_is_partial(self):
        ads = {"kray": ad(KRAY), "elsewhere": ad(ZETECH)}
        code, recs, err, sent = self._run(self._site(["kray"], declared=["kray", "elsewhere"], ads=ads,
                                                     countries={"uganda": a_list(["kray"])}), full=True)
        self.assertEqual((code, len(recs)), (0, 2))
        self.assertIn("the 2 adverts of the sitemap;", err)
        self.assertNotIn("SAMPLE", err)
        self.assertNotIn(self.B + "/country/jobs-in-uganda", sent)
        code, recs, err, _ = self._run(self._site(["kray"], ads=ads, stated=7))
        self.assertEqual((code, len(recs)), (self.mod.EXIT_PARTIAL, 1))
        self.assertIn("states 7 and links 1 advert(s)", err)

    def test_an_unread_page_is_partial_and_an_empty_home_is_never_an_empty_board(self):
        pages = self._site(["kray", "lost"], ads={"kray": ad(KRAY), "lost": LD.replace("ld+json", "x") + '"JobPosting"</script>'})
        code, recs, err, _ = self._run(pages)
        self.assertEqual((code, len(recs)), (self.mod.EXIT_PARTIAL, 1))
        self.assertIn("1 unread", err)
        code, recs, err, sent = self._run({self.B + "/": "<html></html>"})
        self.assertEqual((code, recs, sent), (self.mod.EXIT_PARTIAL, [], [self.B + "/"]))

    def test_a_contact_in_a_title_is_withheld_and_declared_and_a_country_page_at_zero_is_not_an_error(self):
        pages = self._site(["kray"], ads={"kray": ad(KRAY, title="Driver, write to jobs@example.org or +256 700 000 000")},
                           countries={"ghana": COUNT.replace("100", "0")})
        code, recs, err, _ = self._run(pages)
        self.assertEqual(recs[0]["title"], "Driver, write to [e-mail withheld] or [telephone withheld]")
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["e-mail", "telephone"], True))
        self.assertIn("GH: states «0 active positions», 0 linked", err)
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
