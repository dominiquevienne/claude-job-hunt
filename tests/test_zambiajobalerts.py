#!/usr/bin/env python3
"""#2029, Zambia Job Alerts. Standalone: no test here reaches the network."""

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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills/job-scan/scripts")
sys.path.insert(0, SCRIPTS)


class ZambiaJobAlertsEmitsOpenAdvertsAndCountsTheArchivedAndTheClosedApart(unittest.TestCase):
    """Specimens LIVE 2026-12-10 07:19-07:28Z, REDUCED: list cards cut after the card's link (the buttons to
    `/my-account/` dropped); advert pages cut to the title, the JobPosting without its description, the text
    and the sidebar's first words. E-mails and phones were in the adverts' text: those lines are dropped.

    Mutants run on a copy, and the test each one turned red:
      1. `(archived vacancy)` never recognised            -> test_one_open_one_archived
      2. the board's past date not compared               -> test_a_past_date_closes_whichever_side_wrote_it
      3. the text's past date not compared                -> test_a_past_date_closes_whichever_side_wrote_it
      4. closing today read as closed (`<` -> `<=`)        -> test_a_past_date_closes_whichever_side_wrote_it
      5. `--max-age` cut off by one day                    -> test_full_stops_on_the_first_page_wholly_older_than_the_cut
      6. the stop fires on any old card (`all` -> `any`)   -> test_full_stops_on_the_first_page_wholly_older_than_the_cut
      7. the stop ignores an open closing date             -> test_an_old_page_with_a_closing_date_to_come_does_not_stop_the_walk
      8. tenders not set aside                             -> test_what_is_not_a_vacancy_is_counted_and_never_opened
      9. inline tags replaced by a space in the text       -> test_the_deadline_is_read_in_the_text
     10. an unread advert does not change the exit code    -> test_an_unread_advert_is_named_and_the_run_is_partial
     11. the sample reads on past its page count           -> test_the_default_is_a_declared_sample
     12. the title leaves unscrubbed                       -> test_a_contact_in_a_title_is_withheld_and_declared
    """

    TODAY = datetime.date(2026, 12, 10)
    B = "https://zambiajobalerts.com"
    OPEN_URL = B + "/job/junior-civil-engineer-internships-zachs-mwima/"
    OPEN_CARD = '''<article id="job-43761" class="zja-card zja-job-card post-43761 job_listing type-job_listing status-publish hentry job-type-internship">
	<a class="zja-job-card__main" href="https://zambiajobalerts.com/job/junior-civil-engineer-internships-zachs-mwima/">
		<div class="zja-job-logo" aria-hidden="true">
							<span>J</span>
					</div>
		<div class="zja-job-card__copy">
			<h3>Junior Civil Engineer Internships (2 Positions)</h3>
			<p>
				<strong>Zachs Mwima Building and Construction</strong>				<span>Ndola and Luanshya, Zambia</span>			</p>
			<ul class="zja-job-meta">
									<li class="zja-job-meta__deadline">Closes December 11, 2026</li>
								<li>December 10, 2026</li>
															<li>Internship</li>
												</ul>
		</div>
	</a>
</article>'''
    OPEN_AD = '''<title>Junior Civil Engineer Internships (2 Positions) at Zachs Mwima Building and Construction</title>
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"JobPosting","title":"Junior Civil Engineer Internships (2 Positions)","datePosted":"2026-12-10T06:52:06+00:00","identifier":{"@type":"PropertyValue","name":"Zachs Mwima Building and Construction","value":"43761"},"hiringOrganization":{"@type":"Organization","name":"Zachs Mwima Building and Construction"},"jobLocation":{"@type":"Place","address":{"@type":"PostalAddress","addressLocality":"Ndola and Luanshya, Zambia","addressCountry":"ZM"}},"employmentType":"INTERN","industry":"Engineering &amp; Construction","validThrough":"2026-12-11T23:59:59+00:00"}]}</script>
<section class="zja-job-description">
			<h2>Job description</h2>
			<p>Zachs Mwima Building and Construction (ZMB) is recruiting two junior civil engineering interns to work on hotel construction projects in Ndola and Luanshya, Copperbelt Province.</p>
<p>Send your CV, copies of qualifications, NRC and WhatsApp number by <strong>11 December 2026</strong>.</p>
		</section>
<aside class="zja-job-detail-sidebar">
 <div class="cs cs-match-panel"><strong>How well does this job fit you?</strong></div></aside>'''
    # «Branch Manager», page 1436, posted on February 9, 2025: no JobPosting on the page, the mark in its title
    ARCHIVED_AD = '''<title>Branch Manager at Precision Recruitment International (Archived Vacancy)</title>
<section class="zja-job-description">
			<h2>Job description</h2>
			<p>We are recruiting! Our client in Kitwe, is looking for a Branch Manager to join their team for a job vacancy within the automobile industry.</p>
		</section>
<aside class="zja-job-detail-sidebar">
 <div class="cs cs-match-panel"><strong>Applications unavailable</strong><p>This job has closed or its deadline cannot be verified. Browse current jobs in your account.</p></div></aside>'''
    # «Male Chef (Kasama Branch)»: the board's date is 30 days after the posting, the text says the same day
    TWO_DATES_AD = '''<title>Male Chef (Kasama Branch) at Lionheart Food Hub</title>
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"JobPosting","title":"Male Chef (Kasama Branch)","datePosted":"2026-12-07T10:21:56+00:00","hiringOrganization":{"@type":"Organization","name":"Lionheart Food Hub"},"jobLocation":{"@type":"Place","address":{"@type":"PostalAddress","addressLocality":"Kasama, Northern Province, Zambia","addressCountry":"ZM"}},"employmentType":"FULL_TIME","industry":"Hospitality","validThrough":"2027-01-06T23:59:59+00:00"}]}</script>
<section class="zja-job-description">
			<h2>Job description</h2>
			<p><strong>LIONHEART FOOD HUB — JOB OPPORTUNITY: MALE CHEF (1 POSITION)</strong></p>
<p><strong>Application Deadline:</strong> 7th December 2026</p>
		</section>'''

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2029_zja", os.path.join(SCRIPTS, "zambiajobalerts.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _run(self, pages, mod=None, **kw):
        mod = mod or self._mod()
        sent = []

        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        a = dict(max_pages=None, full=False, max_age=60, limit=None)
        a.update(kw)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(**a), get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent

    def _swap(self, s, *pairs):
        for old, new in pairs:
            self.assertIn(old, s)
            s = s.replace(old, new)
        return s

    def _card(self, i, posted="December 10, 2026", closes=None, title=None):
        """The live card with its own id, address, dates and title."""
        return self._swap(self.OPEN_CARD, ("43761", i), ("junior-civil-engineer-internships-zachs-mwima/", f"a{i}/"),
                          ('<li class="zja-job-meta__deadline">Closes December 11, 2026</li>',
                           f'<li class="zja-job-meta__deadline">Closes {closes}</li>' if closes else ""),
                          ("<li>December 10, 2026</li>", f"<li>{posted}</li>"),
                          ("Junior Civil Engineer Internships (2 Positions)", title or f"Job {i}"))

    def _ad(self, board=None, own=None, posted="2026-12-10"):
        """The live advert with the board's date and the text's date set, or taken out."""
        return self._swap(self.OPEN_AD, (',"validThrough":"2026-12-11T23:59:59+00:00"', f',"validThrough":"{board}T23:59:59+00:00"' if board else ""),
                          ("by <strong>11 December 2026</strong>", f"by <strong>{own}</strong>" if own else "soon"),
                          ("2026-12-10T06:52:06", posted + "T06:52:06"))

    def _url(self, i):
        return f"{self.B}/job/a{i}/"

    @staticmethod
    def _pager(*pages):
        return "".join(f'<li><a class="page-numbers" href="https://zambiajobalerts.com/jobs/page/{n}/">{n:,}</a></li>' for n in pages)

    def test_one_open_one_archived(self):
        pages = {self.B + "/jobs/": self.OPEN_CARD + self._card("3139", title="Branch Manager"),
                 self.OPEN_URL: self.OPEN_AD, self._url("3139"): self.ARCHIVED_AD}
        code, recs, err, sent = self._run(pages)
        self.assertEqual([r["id"] for r in recs], ["43761"])
        self.assertIn("**emitted 1 · archived set aside 1 · closed set aside 0**", err)
        self.assertIn("0 with no JobPosting", err)
        self.assertEqual(code, 0)
        r = recs[0]
        self.assertEqual((r["title"], r["employer"], r["place"], r["country"], r["employment_type"], r["sector"], r["openings"]),
                         ("Junior Civil Engineer Internships (2 Positions)", "Zachs Mwima Building and Construction",
                          "Ndola and Luanshya, Zambia", "ZM", "INTERN", "Engineering & Construction", 2))
        self.assertEqual((r["posted"], r["closes"], r["closes_board"], r["closes_text"], r["board_says_unavailable"], r["withheld_fields"]),
                         ("2026-12-10", "2026-12-11", "2026-12-11", "2026-12-11", False, None))
        self.assertEqual((r["url"], r["ledger_id"]), (self.OPEN_URL, "zambiajobalerts:43761"))
        self.assertGreater(r["description_chars"], 100)
        self.assertNotIn("hotel construction", json.dumps(r))
        self.assertLessEqual(set(r), set(self._mod().KEEP))

    def test_a_past_date_closes_whichever_side_wrote_it(self):
        pages = {self.B + "/jobs/": self._card("1", closes="December 9, 2026") + self._card("2") + self._card("3", "December 7, 2026")
                 + self._card("4") + self._card("5") + self._card("6"),
                 self._url("2"): self._ad(board="2026-12-09"),                                 # the card is silent, the posting is not
                 self._url("3"): self.TWO_DATES_AD,                                             # board: 6 January; text: 7 December
                 self._url("4"): self._ad(own="10 December 2026"),                              # closes today: still open
                 self._url("5"): self._ad(board="2027-01-09", own="20 December 2026"),
                 self._url("6"): self._ad(board="2026-12-10")}
        code, recs, err, sent = self._run(pages)
        self.assertNotIn(self._url("1"), sent)
        self.assertEqual([r["id"] for r in recs], ["4", "5", "6"])
        self.assertEqual([r["closes"] for r in recs], ["2026-12-10", "2026-12-20", "2026-12-10"])
        self.assertEqual((recs[1]["closes_board"], recs[1]["closes_text"]), ("2027-01-09", "2026-12-20"))
        self.assertIn("closed set aside 3** (2 by the board's date, 1 by the date in their own text)", err)
        self.assertIn("1 have a board date exactly 30 days after the posting", err)
        self.assertEqual(code, 0)

    def test_full_stops_on_the_first_page_wholly_older_than_the_cut(self):
        L = self.B + "/jobs/"
        pages = {L: self._card("11") + self._pager(2, 1436),
                 L + "page/2/": self._card("12", "October 11, 2026") + self._card("13", "October 10, 2026") + self._pager(3, 1436),
                 L + "page/3/": self._card("14", "October 10, 2026") + self._card("15", "October 9, 2026") + self._pager(4, 1436),
                 L + "page/4/": self._card("16") + self._pager(5, 1436),
                 **{self._url(str(i)): self._ad(posted="2026-10-11") for i in range(11, 17)}}
        code, recs, err, sent = self._run(pages, full=True)
        self.assertEqual([r["id"] for r in recs], ["11", "12"])      # 60 days old is kept, 61 is not
        self.assertIn(L + "page/3/", sent)                           # page 2 is only half old
        self.assertNotIn(L + "page/4/", sent)
        self.assertIn("3 list page(s) of 1436 written by the pager — stopped at page 3", err)
        self.assertIn("3 with no closing date and older than 60 days", err)
        self.assertIn("The 1433 page(s) not read hold older adverts, archive included; an open one there is missed", err)
        self.assertEqual(code, 0)

    def test_an_old_page_with_a_closing_date_to_come_does_not_stop_the_walk(self):
        L = self.B + "/jobs/"
        pages = {L: self._card("21", "October 1, 2026", closes="December 31, 2026") + self._pager(2, 3),
                 L + "page/2/": self._card("22", "September 30, 2026") + self._card("23", "October 5, 2026") + self._pager(1, 3),
                 self._url("21"): self._ad(board="2026-12-31", posted="2026-10-01")}
        code, recs, err, sent = self._run(pages, full=True)
        self.assertEqual([r["id"] for r in recs], ["21"])
        self.assertEqual(sent, [L, self._url("21"), L + "page/2/"])
        self.assertIn("stopped at page 2", err)
        self.assertIn("1 card(s) newer than the one before them", err)

    def test_the_default_is_a_declared_sample(self):
        L = self.B + "/jobs/"
        pages = {L + (f"page/{n}/" if n > 1 else ""): self._card(str(30 + n)) + self._pager(n + 1, 1436) for n in range(1, 8)}
        pages.update({self._url(str(30 + n)): self._ad() for n in range(1, 8)})
        code, recs, err, sent = self._run(pages)
        self.assertEqual(len(recs), 5)
        self.assertNotIn(L + "page/6/", sent)
        self.assertIn("5 list page(s) of 1436 written by the pager — a SAMPLE", err)
        code, recs, err, sent = self._run(pages, max_pages=2, limit=1)
        self.assertEqual((len(recs), code), (1, 0))
        self.assertIn("1 more open under `--limit`", err)

    def test_what_is_not_a_vacancy_is_counted_and_never_opened(self):
        # titles read on the board's list or rebuilt from its sitemap's addresses; «Tender Officer» is ours
        mod = self._mod()
        for t in ("INVITATION TO TENDER", "REQUEST FOR EXPRESSIONS OF INTEREST FOR CONSULTANCY", "Tender: Beverage Manufacturing Partner – Zambia",
                  "TNC Zambia Prequalification of Suppliers 2026-2028", "Registration of Suppliers of Goods and Services for 2027-2028",
                  "Preferred Supplier Listing 2027-2028", "Splash RFQ_Lease of Two (2) 4×4 Double Cab Pick-Up"):
            self.assertEqual(mod.aside(t), "tenders and calls", t)
        for t in ("Get yourself a Professional CV K23", "Professional CV Writing Services K23", "Just imagine to get a CV at K23 and apply for a job"):
            self.assertEqual(mod.aside(t), "CV sales and job-seekers", t)
        self.assertEqual(mod.aside("Call for ZANEC 2026 Education and Skills Sector Media Awards"), "scholarships and awards")
        for t in ("Procurement Officer", "Supplier Onboarding Platform Support Officer", "Bartender X2", "Tender Officer", "Community Access and Subaward Advisor",
                  "Sexual Exploitation, Abuse and Harassment Expert", "Grants Officer", "Senior Manager – Procurement and Supplies"):
            self.assertIsNone(mod.aside(t), t)
        pages = {self.B + "/jobs/": self._card("43746", title="INVITATION TO TENDER") + self.OPEN_CARD, self.OPEN_URL: self.OPEN_AD}
        code, recs, err, sent = self._run(pages)
        self.assertEqual(([r["id"] for r in recs], sent), (["43761"], [self.B + "/jobs/", self.OPEN_URL]))
        self.assertIn("not vacancies: 1 tenders and calls", err)

    def test_the_deadline_is_read_in_the_text(self):
        mod = self._mod()
        D = datetime.date
        for markup, want in (
                ("<p>Deadline for receiving applications is <strong>THURSDAY 3rd DECEMBER 2026 at 17:00 hours.</strong></p>", D(2026, 12, 3)),
                ("<p>Closing Date: 11<sup>th</sup> Dec<span>ember</span>, 202<span>6</span></p>", D(2026, 12, 11)),
                ("<p>Please send your CV to the office before the 20th of November, 2026</p>", D(2026, 11, 20)),
                ("<p>Open Period: 12/09/2026 – 12/24/2026 Format MM/DD/YYYY</p>", D(2026, 12, 24)),
                ("<p>Applications close 31 December 2026.</p>", D(2026, 12, 31)),
                ("<p>EMPLOYMENT OPPORTUNITIES 7th April, 2026</p><p>The Agency was established in close collaboration with partners on 3 May 2020.</p>", None)):
            ad = mod.read_advert(f'<section class="zja-job-description"><h2>Job description</h2>{markup}</section>')
            self.assertEqual(mod.text_deadline(ad["flat"]), want, markup)
        ad = mod.read_advert('<section class="zja-job-description">\n\t\t\t<h2>Job description</h2>\n\t\t\tunknown\n\t\t</section>')
        self.assertEqual(ad["flat"], "")                             # the board's filler is not a text of 7 characters
        self.assertEqual([mod.openings(t) for t in ("Bartender X2", "Cleaner (50 Positions)", "Multiple Positions (160)", "Driver 4x4")],
                         [2, 50, 160, None])

    def test_an_unread_advert_is_named_and_the_run_is_partial(self):
        mod = self._mod()
        pages = {self.B + "/jobs/": self.OPEN_CARD + self._card("41") + self._card("42"), self.OPEN_URL: self.OPEN_AD,
                 self._url("42"): "<title>Job 42</title>"}
        code, recs, err, sent = self._run(pages, mod)
        self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))
        self.assertIn(f"{self._url('41')}: HTTP 404 — not read, named here", err)
        self.assertIn(f"{self._url('42')}: no JobPosting and no «Archived Vacancy» mark", err)
        code, recs, err, sent = self._run({self.B + "/jobs/": "<html></html>"}, mod)
        self.assertEqual((code, recs), (mod.EXIT_PARTIAL, []))
        self.assertIn("a misreading, not an empty board", err)

    def test_a_zero_that_is_the_boards_state_is_said(self):
        code, recs, err, sent = self._run({self.B + "/jobs/": self._card("51", closes="December 1, 2026")})
        self.assertEqual((code, recs), (0, []))
        self.assertIn("zero open advert: every advert listed was read and set aside", err)

    def test_a_contact_in_a_title_is_withheld_and_declared(self):
        # the board's address «professional-cvs-available-…-260978530778» shows a phone can sit in a title; this number is made up
        pages = {self.B + "/jobs/": self._card("61", title="Driver, call +260 970 000 000"), self._url("61"): self._ad()}
        code, recs, err, sent = self._run(pages)
        self.assertNotIn("970", json.dumps(recs))
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["telephone"], True))


if __name__ == "__main__":
    unittest.main(verbosity=2)
