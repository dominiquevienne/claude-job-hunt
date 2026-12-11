#!/usr/bin/env python3
"""JobsLinking (#2030): job posts only, closed ones counted, the country read in the post."""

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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def post(pid, date, cats, slug, title, content):
    return {"id": pid, "date": date, "categories": cats, "link": f"https://jobslinking.com/{slug}/",
            "title": {"rendered": title}, "content": {"rendered": content}}


# Read live on 2026-12-10 07:2xZ from the API: ids, dates, categories, addresses, titles and the markup around the
# closing date and the place are verbatim; the rest of each text is cut, and every contact is replaced.
HARISS = post(14938, "2026-12-09T17:02:48", [34], "senior-procurement-officer-hariss-international-ltd",
              "Senior Procurement Officer &#8211; Hariss International LTD",
              '<p class="text-base font-medium text-black">Applications close on 13 Dec 2026</p>\n</div>\n<p><strong class="font-semibold '
              'text-neutral-900">Job title: Senior Procurement Officer</strong></p>\n<p><strong class="font-semibold text-neutral-900">'
              'Work Location: Hariss International Limited – Kampala, Uganda</strong></p>')
JUBILEE = post(14916, "2026-12-09T15:59:32", [34], "business-analyst-jubilee-insurance-uganda",
               "Business Analyst  &#8211; Jubilee Insurance Uganda",
               '<p><b>quoting the Job Reference Number and Position by\xa0</b></p>\n<p><b>Deadline: Friday, 14</b><b>th</b><b> December '
               '2026.</b></p>\n<p><b>Only shortlisted candidates will be contacted.</b></p>\n<p><b>\xa0</b></p>\n')
CITY = post(14700, "2026-12-06T14:48:30", [34], "customer-care-officer-city-medicals-and-city-ambulance",
            "Customer Care Officer &#8211; City Medicals and City Ambulance",
            '<p>Use <strong>Customer Care Officer</strong> as the email subject.</p>\n<p><strong>Deadline: 7th Dec 2026</strong></p>\n')
UTAMU = post(14719, "2026-12-07T08:06:42", [34], "lawyer-universal-technology-and-management-university-utamu",
             "lawyer  &#8211; Universal Technology and Management University (UTAMU)",
             '<p><strong>Application Deadline:</strong> The position will remain open until filled.</p>\n<p><strong>Duty Station:</strong>'
             ' UTAMU Kungu Campus</p>\n<p>The successful candidate shall work full-time</p>')
EAFF = post(10119, "2026-10-14T08:51:07", [34], "program-officer-policy-and-advocacy-eastern-africa-farmers-federation",
            "Program Officer – Policy And Advocacy (Eastern Africa Farmers Federation)",
            '<p><strong>Location</strong>: Nairobi, Kenya | Full-time | <strong>Open to Ugandan Nationals Only</strong></p>\n<p>'
            '<strong>APPLICATION</strong> <strong>DEADLINE</strong>: 28 NOVEMBER 2026</p>\n')
KYANKWANZI = post(14255, "2026-11-30T11:06:53", [34], "over-52-jobs-kyankwanzi-district-service-commission",
                  "Over 52 Jobs &#8211; Kyankwanzi District Service Commission", "<p>Applications are invited</p>")
SACCO = post(14561, "2026-12-03T13:20:48", [34], "sacco-administrator-green-dot-sacco", "SACCO Administrator &#8211; Green Dot SACCO",
             '<p><strong>All applications should be sent to </strong><a href="mailto:x@example.org" target="_blank" rel="noopener"><strong>'
             'x@example.org</strong></a> by <strong>09th December 2026</strong></p>\n')
DUBAI = post(8234, "2026-09-19T07:24:45", [31], "e-t-consultant-urban-planning-specialist-world-bank",
             "E T Consultant- Urban Planning Specialist &#8211; World Bank",
             '<tr>\n<td><span style="font-size: medium;">Location:</span></td>\n<td><span style="font-size: medium;">Dubai,United Arab '
             'Emirates</span></td>\n</tr>\n<td><span style="font-size: medium;">Closing Date:</span></td>\n<td><span style="font-size: '
             'medium;">10/1/2026 (MM/DD/YYYY) at 11:59pm UTC</span></td>')
SCHOLARSHIPS = post(13833, "2026-11-24T16:06:59", [34], "commonwealth-shared-scholarships", "Commonwealth Shared Scholarships",
                    "<p>Applications are open</p>")
DISTRIBUTORS = post(14940, "2026-12-09T19:25:24", [289], "distributors-britania-allied-industries-limited",
                    "Distributors &#8211; Britania Allied Industries Limited",
                    "<p><strong>Application Deadline: 24 December 2026</strong></p>\n</article>\n")
CATS = [{"id": 289, "slug": "bids-tenders", "count": 174}, {"id": 31, "slug": "jobs-abroad", "count": 99},
        {"id": 34, "slug": "jobs-in-uganda", "count": 5508}, {"id": 290, "slug": "scholarships", "count": 65}]


def again(p, pid, **kw):
    return dict(p, id=pid, **kw)


class JobslinkingEmitsJobPostsAndReadsTheCountryInThePost(unittest.TestCase):
    """Twelve mutants run on a copy of the script, 2026-12-10, one at a time, each red on the test named:
    closed filter off -> an_open_post; closing today counted as closed -> closes_today; max-age off by one ->
    sixty_days; tender and scholarship categories ignored, round-ups emitted -> tenders_scholarships_and_roundups;
    age stop off, stated total replaced by the posts read -> the_walk_stops; stop kept on a list out of order ->
    out_of_order; UG stamped on every post of the Ugandan category -> the_country; no limit on a far date -> dates_are_read;
    an unread page exits 0 -> an_unread_page; contacts not cut -> a_contact_never_leaves."""

    TODAY = datetime.date(2026, 12, 10)

    def setUp(self):
        spec = importlib.util.spec_from_file_location("_t2030_jobslinking", os.path.join(SCRIPTS, "jobslinking.py"))
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.mod.gate = lambda url: None

    def url(self, n):
        return self.mod.POSTS.format(ids="34,31", n=n)

    def run_list(self, pages, total=None, today=None, **kw):
        table = {self.mod.CATEGORIES: CATS}
        table.update({self.url(n): p for n, p in pages.items()})
        sent = []

        def get(url):
            sent.append(url)
            return (200, json.dumps(table[url]), str(total or sum(map(len, pages.values())))) if url in table else (500, "", None)

        ns = argparse.Namespace(**{"full": False, "max_pages": None, "max_age": 60, "limit": None, **kw})
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.cmd_list(ns, get=get, today=today or self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent

    def test_an_open_post_is_one_row_and_a_closed_one_is_counted(self):
        code, recs, err, sent = self.run_list({1: [HARISS, JUBILEE, CITY, SACCO]})
        self.assertEqual([r["id"] for r in recs], ["14938", "14916"])
        one = recs[0]
        self.assertEqual(set(one), set(self.mod.KEEP))
        self.assertEqual((one["title"], one["employer"], one["closes"], one["posted"], one["country"], one["country_basis"]),
                         ("Senior Procurement Officer – Hariss International LTD", "Hariss International LTD", "2026-12-13",
                          "2026-12-09", "UG", "location line"))
        self.assertEqual(recs[1]["closes"], "2026-12-14")            # «14</b><b>th</b>» is one date
        self.assertIn("**emitted 2** (UG 2) · set aside: 2 past their closing date", err)
        self.assertEqual((code, sent), (0, [self.mod.CATEGORIES, self.url(1)]))

    def test_a_post_that_closes_today_is_still_open(self):
        _, recs, err, _ = self.run_list({1: [CITY]}, today=datetime.date(2026, 12, 7))
        self.assertEqual([r["closes"] for r in recs], ["2026-12-07"])
        _, recs, err, _ = self.run_list({1: [CITY]}, today=datetime.date(2026, 12, 8))
        self.assertEqual(recs, [])
        self.assertIn("this zero is the board's state", err)

    def test_with_no_closing_date_a_post_is_kept_sixty_days(self):
        pages = {1: [UTAMU, again(UTAMU, 2, date="2026-10-11T08:00:00"), again(UTAMU, 3, date="2026-10-10T08:00:00")]}
        _, recs, err, _ = self.run_list(pages)
        self.assertEqual([(r["id"], r["closes"]) for r in recs], [("14719", None), ("2", None)])
        self.assertIn("1 with no closing date and older than 60 days", err)
        self.assertIn("2 state no closing date", err)

    def test_tenders_scholarships_and_roundups_are_set_aside_by_category_or_title(self):
        roundup = again(KYANKWANZI, 5, title={"rendered": "Over 52 Jobs &#8211; December 2026"})
        rfq = again(HARISS, 6, title={"rendered": "Request for Proposals &#8211; Hariss International LTD"})
        code, recs, err, _ = self.run_list({1: [again(DISTRIBUTORS, 14940, categories=[34, 289]), rfq, HARISS, SCHOLARSHIPS,
                                                again(HARISS, 7, categories=[34, 290]), roundup]})
        self.assertEqual([r["id"] for r in recs], ["14938"])
        self.assertIn("2 tenders, 2 scholarships, 0 seeking a job, 0 spam, 1 round-ups", err)
        self.assertIn("other categories, never requested, as the site counts them: bids-tenders 174 · scholarships 65", err)

    def test_the_titles_that_are_jobs_stay_jobs(self):
        for t in ("Senior Procurement Officer – Hariss International LTD", "Grants Finance Officer – Medical Teams International Uganda",
                  "Tender Officer – Acme", "Scholarship Coordinator – Acme", "Over 52 Jobs – Kyankwanzi District Service Commission",
                  "BID MANAGER – SPIDD AFRICA", "SCHOOL BURSAR – The Stoneridge School", "22 JOB VACANCIES AT NEMA",
                  "Several Jobs at Acorns University", "Cafe Manager job in Mukono"):
            self.assertIsNone(self.mod.aside(t, ["jobs-in-uganda"]), t)

    def test_several_roles_of_one_employer_are_one_row_and_the_number_a_field(self):
        _, recs, _, _ = self.run_list({1: [KYANKWANZI]})
        self.assertEqual([(r["openings"], r["openings_as_written"], r["employer"]) for r in recs],
                         [(52, "Over 52 Jobs", "Kyankwanzi District Service Commission")])

    def test_the_country_is_the_posts_not_the_blogs(self):
        day = datetime.date(2026, 9, 30)
        _, recs, _, _ = self.run_list({1: [EAFF, DUBAI]}, today=day)
        self.assertEqual([(r["country"], r["country_basis"], r["category"]) for r in recs],
                         [("KE", "location line", "jobs-in-uganda"), ("AE", "location line", "jobs-abroad")])
        C = self.mod.country_of
        self.assertEqual(C("Officer – Malteser International", "Kampala or Nairobi", "", True), (None, "location line", ["UG", "KE"]))
        self.assertEqual(C("Analyst – X", "Kampala, with regular travel to Nairobi", "", True), ("UG", "location line", ["UG"]))
        self.assertEqual(C("Accounts Assistant (HACO Industries)", None, "Send your CV", False), (None, None, []))
        self.assertEqual(C("Officer – HEKS", None, "The programme runs in South Sudan", True)[0::2], (None, ["SS"]))
        self.assertEqual(C("Chauffeur – High Commission of India", None, "Send your CV", True), ("UG", "category", []))
        self.assertEqual(C("Electrician – China Forestry", None, "Send your CV", True), (None, "title", ["CN"]))
        self.assertEqual(C("Director – Uganda Communications Commission", None, "", False), (None, None, []))

    def test_dates_are_read_as_the_posts_write_them(self):
        P = datetime.date(2026, 11, 24)
        for text, iso in (("Closing Date: 12/09/2026", "2026-12-09"),            # day first would fall before the posting
                          ("Deadline: 05/12/2026", "2026-12-05"), ("Closing Date:12/4/2026 (MM/DD/YYYY)", "2026-12-04"),
                          ("not LATER than Tuesday 15th /12/26 at 5pm", "2026-12-15"), ("Closing Date 2026/12/03 Reference", "2026-12-03"),
                          ("Deadline for submission: 31 November 2026", "2026-11-30"), ("Deadline: on or before 7th January", "2027-01-07"),
                          ("IT Risk Manager Deadline: 02/01/2027", "2027-01-02"), ("Closing 7th December, 2026 CLICK HERE", "2026-12-07"),
                          ("Job Expires: 11-Dec-2026", "2026-12-11"), ("subject line Forklift Driver 13th December 2026 All applications", "2026-12-13"),
                          ("later than 08:00 am Tuesday, 8th December 2026.", "2026-12-08"),
                          ("Send your CV to us before 5:00 PM, 15/12/2026", "2026-12-15")):
            self.assertEqual(str(self.mod.closing(text, P)[0]), iso, text)
        # the posting of 26 January: «02/06» is February, the nearer reading
        self.assertEqual(str(self.mod.closing("Deadline: 02/06/2026", datetime.date(2026, 1, 26))[0]), "2026-02-06")
        for text in ("End date: 30 June 2027", "work under pressure and meet deadlines. Start date: 1 January 2027", "Project runs by 4 May 2027"):
            self.assertEqual(self.mod.closing(text, P), (None, None), text)

    def _old(self, pid, text="<p>no date</p>", day="2026-10-01"):
        return again(HARISS, pid, date=day + "T08:00:00", content={"rendered": text})

    def test_the_walk_stops_on_a_page_wholly_older_than_the_cut_and_says_what_it_may_miss(self):
        late = self._old(22, "<p>Deadline: 1 February 2027</p>", "2026-09-01")
        pages = {1: [HARISS], 2: [JUBILEE, self._old(20)], 3: [self._old(21)], 4: [late]}
        code, recs, err, sent = self.run_list(pages, total=400)
        self.assertEqual(sent[-1], self.url(3))
        self.assertIn("stopped at page 3, wholly older than 60 days (a post older than that with a closing date still to come is missed)", err)
        self.assertIn("the site states 400 post(s)", err)
        self.assertIn("4 read on 3 page(s) of 4, 396 not read", err)
        code, recs, err, sent = self.run_list(pages, total=400, full=True)
        self.assertEqual((sent[-1], [r["id"] for r in recs]), (self.url(4), ["14938", "14916", "22"]))
        self.assertIn("1 are older than 60 days, open by their own date", err)

    def test_a_list_out_of_order_switches_the_stop_off(self):
        code, recs, err, sent = self.run_list({1: [self._old(20), HARISS], 2: [self._old(21)], 3: [JUBILEE]}, total=300)
        self.assertEqual([r["id"] for r in recs], ["14938", "14916"])
        self.assertIn("NOT in date order", err)

    def test_an_unread_page_is_partial_and_a_sample_says_so(self):
        code, recs, err, _ = self.run_list({1: [HARISS], 3: [JUBILEE]}, total=300)
        self.assertEqual((code, len(recs)), (self.mod.EXIT_PARTIAL, 2))
        self.assertIn("1 page(s) unread", err)
        code, recs, err, sent = self.run_list({1: [HARISS], 2: [JUBILEE]}, total=200, max_pages=1)
        self.assertEqual((code, len(recs), len(sent)), (0, 1, 2))
        self.assertIn("--max-pages 1, a SAMPLE", err)
        code, recs, err, _ = self.run_list({1: []}, total=1)
        self.assertEqual(code, self.mod.EXIT_BROKEN)

    def test_a_contact_never_leaves_with_the_record(self):
        p = again(HARISS, 9, title={"rendered": "Driver, call +256 700 000 000 &#8211; Acme"},
                  content={"rendered": "<p>Location: Kampala, write to x@example.org</p><p>Contact: x@example.org</p>"})
        _, recs, _, _ = self.run_list({1: [p, HARISS]})
        self.assertNotRegex(json.dumps(recs), r"example\.org|700 000")
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["e-mail", "telephone"], True))
        self.assertEqual((recs[1]["withheld_fields"], recs[1]["contacts_withheld"]), ([], False))
        self.assertEqual(self.mod.scrub("Graduate Programme 2026 - 2027"), "Graduate Programme 2026 - 2027")


if __name__ == "__main__":
    unittest.main()
