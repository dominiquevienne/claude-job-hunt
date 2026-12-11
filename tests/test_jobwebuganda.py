"""`jobwebuganda.py` (#2028): the written pager of JobWeb Uganda, each advert opened for its closing date.

Standalone: nothing here reaches the network. `gate` is a no-op and `get` is a dictionary.
"""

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

# Specimens LIVE 2026-12-10 07:19-07:45Z, reduced: whole blocks were cut out, what is left is the served
# markup. The `JobPosting` lost its `description`. No specimen holds a person's name, e-mail or number.
CARD = '''<li class="job">
<div id="titlo">
<strong><a href="https://jobwebuganda.com/jobs/program-associate-ii-solidaridad/">Program Associate II at Solidaridad</a></strong>
</div>
<div id="type-tag"><span class="jtype full-time">Full-Time</span></div>
<div id="type-tag-prev"><span class="jtype full-time">Full-Time</span></div>
<div id="exc">
<div class="lista">
JOB VACANCY: PROJECT ASSOCIATE (II) Organisation: Solidaridad Location: Acholi and Lango, Uganda Contract Duration: One Year, Renewable Based on Performance Job Category: Project M ...
</div>
<div class="clear"></div>
</div>
<dt>location</dt>
<div  id="location"><strong>Location: </strong> Uganda </div>
<dt>Date</dt>
<div id="date"><span class="year"> 08/Dec/2026</span></div>
</li>'''
PAGING = '''<div class="paging">
<span aria-current="page" class="page-numbers current">1</span>
<a class="page-numbers" href="https://jobwebuganda.com/jobs/page/2/">2</a>
<a class="page-numbers" href="https://jobwebuganda.com/jobs/page/3/">3</a>
<span class="page-numbers dots">&hellip;</span>
<a class="page-numbers" href="https://jobwebuganda.com/jobs/page/61/">61</a>
<a class="next page-numbers" href="https://jobwebuganda.com/jobs/page/2/">Next &raquo;</a>	</div>'''
LAST = '''<div class="paging">
<a class="prev page-numbers" href="https://jobwebuganda.com/jobs/page/60/">&laquo; Previous</a>
<a class="page-numbers" href="https://jobwebuganda.com/jobs/page/1/">1</a>
<span class="page-numbers dots">&hellip;</span>
<a class="page-numbers" href="https://jobwebuganda.com/jobs/page/59/">59</a>
<a class="page-numbers" href="https://jobwebuganda.com/jobs/page/60/">60</a>
<span aria-current="page" class="page-numbers current">61</span>	</div>'''
COUNTER = '''<div class="counter">
Today:<span> 606</span>  Jobs</div>'''
SOLIDARIDAD = '''<body data-rsssl=1 id="top" class="job_listing-template-default single single-job_listing postid-158895 style-default  wp-schema-pro-1.4.0"><script type="application/ld+json">{"@context": "https://schema.org", "@type": "JobPosting", "title": "Program Associate II at Solidaridad", "datePosted": "2026-12-08T05:35:17", "validThrough": "2026-12-31T00:00:00", "employmentType": "FULL_TIME", "hiringOrganization": {"@type": "Organization", "name": "Solidaridad", "sameAs": "https://jobwebuganda.com/jobs/program-associate-ii-solidaridad/"}, "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "streetAddress": "KAMPALA", "addressLocality": "KAMPALA", "postalCode": "00256", "addressRegion": "KAMPALA", "addressCountry": "UG"}}, "baseSalary": {"@type": "MonetaryAmount", "currency": "UGX", "value": {"@type": "QuantitativeValue", "value": "137048", "minValue": "479669", "maxValue": "3426212", "unitText": "MONTH"}}}</script><ul><li id="topss"><b>Company:</b> <a href="" rel="nofollow">Solidaridad</a> </li><li id="topss"><b>Location:</b> Uganda</li><li id="topss"><b>State:</b> <a href="https://jobwebuganda.com/job-location/uganda/" rel="tag">Uganda</a></li><li id="topss"><b>Job type:</b>  <span class="jtype full-time">Full-Time</span></li><li id="topss"><b>Job category:</b> <a href="https://jobwebuganda.com/job-category/administrative-jobs-in-uganda/" rel="tag">Administrative Jobs in Uganda</a></li></ul><h1 class="how-to-apply">Job Description</h1><h1><span class="s1"><b>JOB VACANCY: PROJECT ASSOCIATE (II)</b></span></h1>
<p class="p3"><b>Organisation:</b> Solidaridad<br />
<span class="s1"><b>Location:</b></span> Acholi and Lango, Uganda<br />
<span class="s1"><b>Contract Duration:</b></span> One Year, Renewable Based on Performance<br />
<span class="s1"><b>Job Category:</b></span> Project Management, Agriculture and Development<br />
<span class="s1"><b>Experience Required:</b></span> 1–3 Years<br />
<span class="s1"><b>Minimum Education:</b></span> Master’s Degree<br />
<span class="s1"><b>Application Deadline:</b></span> 20th December 2026</p><div class='heateorSssClear'></div><div class='heateor_sss_sharing_title'>Sharing is Caring! Click on the Icons Below and Share</div><section id="listing-fields"></section><h1 class="how-to-apply">Method of Application</h1>
<font size="3">Interested and qualified for this  <span class="google-anno-t">job</span>?
<a href="https://solidaridadnetworkeca.bamboohr.com/careers/86">Click Here to Apply Now</a>
Application deadline: 20 December 2026.</font><!-- details list --><div class="details"></div><div id="apply_form" class="section_content "><h2>Apply for this Job</h2>'''
IKAYA = '''<body data-rsssl=1 id="top" class="job_listing-template-default single single-job_listing postid-158911 style-default  wp-schema-pro-1.4.0"><script type="application/ld+json">{"@context": "https://schema.org", "@type": "JobPosting", "title": "Host and Valet Staff at Ikaya Restaurant", "datePosted": "2026-12-08T05:53:16", "validThrough": "2026-12-31T00:00:00", "employmentType": "FULL_TIME", "hiringOrganization": {"@type": "Organization", "name": "Ikaya Restaurant", "sameAs": "https://jobwebuganda.com/jobs/host-valet-staff-ikaya-restaurant/"}, "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "streetAddress": "KAMPALA", "addressLocality": "KAMPALA", "postalCode": "00256", "addressRegion": "KAMPALA", "addressCountry": "UG"}}, "baseSalary": {"@type": "MonetaryAmount", "currency": "UGX", "value": {"@type": "QuantitativeValue", "value": "137048", "minValue": "479669", "maxValue": "3426212", "unitText": "MONTH"}}}</script><ul><li id="topss"><b>Company:</b> <a href="" rel="nofollow">Ikaya Restaurant</a> </li><li id="topss"><b>Location:</b> Uganda</li><li id="topss"><b>State:</b> <a href="https://jobwebuganda.com/job-location/uganda/" rel="tag">Uganda</a></li><li id="topss"><b>Job type:</b>  <span class="jtype full-time">Full-Time</span></li><li id="topss"><b>Job category:</b> <a href="https://jobwebuganda.com/job-category/administrative-jobs-in-uganda/" rel="tag">Administrative Jobs in Uganda</a></li></ul><h1 class="how-to-apply">Job Description</h1><h1><span class="s1"><b>JOB VACANCY: HOST AND VALET STAFF</b></span></h1>
<p class="p3"><b>Company:</b> Ikaya Restaurant<br />
<span class="s1"><b>Location:</b></span> Parliament Avenue, Kampala, Uganda<br />
<span class="s1"><b>Employment Type:</b></span> Full-Time<br />
<span class="s1"><b>Industry:</b></span> Hospitality and Tourism<br />
<span class="s1"><b>Experience Required:</b></span> 1 Year<br />
<span class="s1"><b>Application Deadline:</b></span> 8th December 2026</p><div class='heateorSssClear'></div><div class='heateor_sss_sharing_title'>Sharing is Caring! Click on the Icons Below and Share</div><section id="listing-fields"></section><h1 class="how-to-apply">Method of Application</h1><!-- details list --><div class="details"></div><div id="apply_form" class="section_content "><h2>Apply for this Job</h2>'''
ZOA = '''<body data-rsssl=1 id="top" class="job_listing-template-default single single-job_listing postid-158847 style-default  wp-schema-pro-1.4.0"><script type="application/ld+json">{"@context": "https://schema.org", "@type": "JobPosting", "title": "Research Assistants, UNICEF at ZOA Uganda", "datePosted": "2026-11-23T14:31:32", "validThrough": "2026-12-06T00:00:00", "employmentType": "FULL_TIME", "hiringOrganization": {"@type": "Organization", "name": "ZOA Uganda", "sameAs": "https://jobwebuganda.com/jobs/research-assistants-unicef-zoa-uganda/"}, "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "streetAddress": "KAMPALA", "addressLocality": "KAMPALA", "postalCode": "00256", "addressRegion": "KAMPALA", "addressCountry": "UG"}}, "baseSalary": {"@type": "MonetaryAmount", "currency": "UGX", "value": {"@type": "QuantitativeValue", "value": "137048", "minValue": "479669", "maxValue": "3426212", "unitText": "MONTH"}}}</script><ul><li id="topss"><b>Company:</b> <a href="" rel="nofollow">ZOA Uganda</a> </li><li id="topss"><b>Location:</b> Uganda</li><li id="topss"><b>State:</b> <a href="https://jobwebuganda.com/job-location/uganda/" rel="tag">Uganda</a></li><li id="topss"><b>Job type:</b>  <span class="jtype full-time">Full-Time</span></li><li id="topss"><b>Job category:</b> <a href="https://jobwebuganda.com/job-category/international-jobs-in-uganda/" rel="tag">International Jobs in Uganda</a></li></ul><h1 class="how-to-apply">Job Description</h1><h1><span class="s1"><b>JOB VACANCY: RESEARCH ASSISTANTS (10 POSITIONS)</b></span></h1>
<p class="p3"><b>Organisation:</b> ZOA Uganda<br />
<span class="s1"><b>Job Title:</b></span> Research Assistant<br />
<span class="s1"><b>Number of Vacancies:</b></span> 10<br />
<span class="s1"><b>Duty Stations:</b></span> Napak, Moroto, Nakapiripirit, Nabilatuk and Amudat, Uganda</p><p class="p3"><b>Application Deadline:</b> Not specified in the provided advertisement.</p><div class='heateorSssClear'></div><div class='heateor_sss_sharing_title'>Sharing is Caring! Click on the Icons Below and Share</div><section id="listing-fields"></section><h1 class="how-to-apply">Method of Application</h1><!-- details list --><div class="details"></div><div id="apply_form" class="section_content "><h2>Apply for this Job</h2>'''
OLD_MUTUAL = '''<body data-rsssl=1 id="top" class="job_listing-template-default single single-job_listing postid-158731 style-default  wp-schema-pro-1.4.0"><script type="application/ld+json">{"@context": "https://schema.org", "@type": "JobPosting", "title": "Field Sales Representatives (Females Only) at Old Mutual", "datePosted": "2026-10-28T05:32:00", "validThrough": "2026-11-08T00:00:00", "employmentType": "FULL_TIME", "hiringOrganization": {"@type": "Organization", "name": "Old Mutual", "sameAs": "https://jobwebuganda.com/jobs/field-sales-representatives-females-old-mutual/"}, "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "streetAddress": "KAMPALA", "addressLocality": "KAMPALA", "postalCode": "00256", "addressRegion": "KAMPALA", "addressCountry": "UG"}}, "baseSalary": {"@type": "MonetaryAmount", "currency": "UGX", "value": {"@type": "QuantitativeValue", "value": "137048", "minValue": "479669", "maxValue": "3426212", "unitText": "MONTH"}}}</script><ul><li id="topss"><b>Company:</b> <a href="" rel="nofollow">Old Mutual </a> </li><li id="topss"><b>Location:</b> Uganda</li><li id="topss"><b>State:</b> <a href="https://jobwebuganda.com/job-location/uganda/" rel="tag">Uganda</a></li><li id="topss"><b>Job type:</b>  <span class="jtype full-time">Full-Time</span></li><li id="topss"><b>Job category:</b> <a href="https://jobwebuganda.com/job-category/sales-jobs-in-uganda/" rel="tag">Sales Jobs in Uganda</a></li></ul><h1 class="how-to-apply">Job Description</h1>Deli Group is seeking dynamic, results-driven and customer-focused Field Sales Representatives to join our growing sales team in Uganda.<div class='heateorSssClear'></div><div class='heateor_sss_sharing_title'>Sharing is Caring! Click on the Icons Below and Share</div><section id="listing-fields"></section><h1 class="how-to-apply">Method of Application</h1>
<font size="3">Interested and qualified candidates who meet the mandatory stationery sales experience requirement are encouraged to apply.
Application Deadline: 23rd October 2026<!-- details list --><div class="details"></div><div id="apply_form" class="section_content "><h2>Apply for this Job</h2>'''
ROUNDUP = '''<body data-rsssl=1 id="top" class="job_listing-template-default single single-job_listing postid-76212 style-default  wp-schema-pro-1.4.0"><ul><li id="topss"><b>Company:</b> <a href="" rel="nofollow">Group of Companies</a> </li><li id="topss"><b>Location:</b> Uganda</li><li id="topss"><b>State:</b> <a href="https://jobwebuganda.com/job-location/kampala-ug/" rel="tag">Kampala, UG</a></li><li id="topss"><b>Job type:</b>  <span class="jtype full-time">Full-Time</span></li><li id="topss"><b>Job category:</b> <a href="https://jobwebuganda.com/job-category/graduates-jobs-in-uganda/" rel="tag">Graduates Jobs in Uganda</a></li></ul><h1 class="how-to-apply">Job Description</h1>1. Platinum Credit (U) Ltd</h2>
<p>Platinum Credit (U) Ltd is a subsidiary of Platcorp Holdings Ltd which operates<br />
as a holding company and through its subsidiaries provides emergency loans to<br />
individuals in the East African region. They are a leading Regional Micro Finance<br />
Company providing emergency loans to employed individuals in Eastern Africa with a<br />
branch network in Uganda, Kenya and Tanzania. Platinum Credit (U) Ltd has introduced<br />
a new product available to formally employed persons working in the Private Sector</p>
<h3>a. Regional Collections Officer</h3>
<p><span style="color: #0000ff;"><a style="color: #0000ff;" href="https://jobwebuganda.com/jobs/regional-collections-officer-platinum-credit/" target="_blank" rel="noopener noreferrer">Click here to Read Details &amp; Apply</a></span></p>
<h3>b. Data Analyst</h3>
<p><span style="color: #0000ff;"><a style="color: #0000ff;" href="https://jobwebuganda.com/jobs/data-analyst-platinum-credit/" target="_blank" rel="noopener noreferrer">Click here to Read Details &amp; Apply</a></span></p>
<h3>c. Loans Officers (10 Job Vacancies)</h3>
<p><span style="color: #0000ff;"><a style="color: #0000ff;" href="https://jobwebuganda.com/jobs/loans-officers-10-job-vacancies-platinum-credit-u-ltd-2/" target="_blank" rel="noopener noreferrer">Click here to Read Details &amp; Apply</a></span></p>
<h2>2. Pride Microfinance Limited</h2>
<p>Pride Microfinance Limited (MDI)<div class='heateorSssClear'></div><div class='heateor_sss_sharing_title'>Sharing is Caring! Click on the Icons Below and Share</div><section id="listing-fields"></section><h1 class="how-to-apply">Method of Application</h1><!-- details list --><div class="details"></div><div id="apply_form" class="section_content "><h2>Apply for this Job</h2>'''


class JobwebUgandaEmitsWhatIsOpenByItsOwnDateAndNamesTheArchiveCounter(unittest.TestCase):
    """Mutants run on a copy of the script; each turned the named test red on its own assertion:
      M1  `closes < today` -> `closes <= today`            test_closing_today_is_open_and_closing_yesterday_is_not
      M2  `ad["closes"] or ad["valid"]` -> valid first      test_the_text_deadline_wins_over_the_page_default
      M3  `c["posted"] < cut` -> `<=` (undated)             test_an_undated_advert_is_kept_up_to_max_age_and_not_beyond
      M4  `all(` -> `any(` in the pager stop                test_full_walks_until_a_page_is_wholly_older_than_the_cut
      M5  `adverts_linked > 1` -> `> 99`                    test_a_roundup_is_counted_and_never_emitted
      M6  `set_aside` returns None                          test_title_classes_are_set_aside_unopened_and_a_job_about_tenders_is_not
      M7  the sample stop is dropped                        test_the_default_is_a_declared_sample
      M8  the stated count read from the last page number   test_the_today_counter_is_printed_as_the_archive
      M9  `max(found` -> `min(found`                        test_two_deadlines_keep_the_later_one
      M10 `in_text` always True                             test_an_employer_the_text_never_names_is_flagged
      M11 an unread advert no longer added to `unread`      test_an_advert_that_is_not_served_makes_the_run_partial
    """

    TODAY = datetime.date(2026, 12, 10)
    SLUG = "https://jobwebuganda.com/jobs/program-associate-ii-solidaridad/"

    def setUp(self):
        path = os.environ.get("JOBWEBUGANDA_UNDER_TEST") or os.path.join(SCRIPTS, "jobwebuganda.py")
        spec = importlib.util.spec_from_file_location("_t2028", path)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.mod.gate = lambda url: None
        self.mod.fetch = None   # a call that forgot `get` fails instead of reaching the host

    def swap(self, s, *pairs):
        for old, new in pairs:
            self.assertIn(old, s)
            s = s.replace(old, new)
        return s

    def card(self, slug, title="Program Associate II at Solidaridad", date="08/Dec/2026"):
        return self.swap(CARD, ("program-associate-ii-solidaridad", slug), ("Program Associate II at Solidaridad", title), ("08/Dec/2026", date))

    def url(self, slug):
        return f"https://jobwebuganda.com/jobs/{slug}/"

    def paging(self, n, more=True):
        """The served pager, its current page moved to `n`; the last page's own form when `more` is false."""
        if not more:
            return LAST
        return self.swap(PAGING, ("/page/2/", f"/page/{n + 1}/"))

    def advert(self, deadline, valid="2026-12-31"):
        """The Solidaridad page with another deadline; None removes it from the text."""
        text = f"{deadline}" if deadline else "open"
        s = self.swap(SOLIDARIDAD, ("2026-12-31T00:00:00", f"{valid}T00:00:00"),
                      ("Application deadline: 20 December 2026.", ""), ("20th December 2026", text))
        return s if deadline else self.swap(s, ("Application Deadline:", "Status:"))

    def run_list(self, pages, **kw):
        sent = []

        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        ns = argparse.Namespace(**{"max_pages": None, "full": False, "max_age": 60, "limit": None, **kw})
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.cmd_list(ns, get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent

    def page(self, *cards, n=1, more=False):
        return COUNTER + '<ol class="jobs">' + "".join(cards) + "</ol>" + self.paging(n, more)

    def test_the_served_advert_reads_whole(self):
        code, recs, err, sent = self.run_list({self.mod.LIST: self.page(CARD), self.SLUG: SOLIDARIDAD})
        self.assertEqual(sent, [self.mod.LIST, self.SLUG])
        self.assertEqual(recs, [{
            "source": "jobwebuganda", "country": "UG", "ledger_id": "jobwebuganda:158895", "id": "158895", "url": self.SLUG,
            "title": "Program Associate II at Solidaridad", "employer": "Solidaridad", "employer_in_text": True,
            "category": "Administrative Jobs in Uganda", "location": "Acholi and Lango, Uganda", "employment_type": None,
            "openings": None, "posted": "2026-12-08", "closes": "2026-12-20", "closes_from": "text",
            "closes_as_written": "20th December 2026", "valid_through": "2026-12-31",
            "description_chars": recs[0]["description_chars"], "withheld_fields": []}])
        self.assertGreater(recs[0]["description_chars"], 200)
        self.assertIn("**emitted 1 · closed set aside 0**", err)
        self.assertEqual(code, 0)

    def test_the_site_wide_salary_and_address_are_never_emitted(self):
        # the same figures sit on every JobPosting, whatever the employer
        for s in (SOLIDARIDAD, IKAYA, ZOA, OLD_MUTUAL):
            self.assertIn('"minValue": "479669"', s)
        _, recs, _, _ = self.run_list({self.mod.LIST: self.page(CARD), self.SLUG: SOLIDARIDAD})
        self.assertNotIn("479669", json.dumps(recs))
        self.assertNotIn("KAMPALA", json.dumps(recs))

    def test_the_text_deadline_wins_over_the_page_default(self):
        # Ikaya: the text says 8 December, the JobPosting 31 December
        code, recs, err, _ = self.run_list({self.mod.LIST: self.page(CARD), self.SLUG: IKAYA})
        self.assertEqual(recs, [])
        self.assertIn("closed set aside 1** (1 by the advert's own text, 0 by the page's validThrough alone)", err)
        self.assertIn("0 emitted and everything in scope was read", err)
        self.assertEqual(code, 0)

    def test_a_deadline_not_specified_falls_back_on_the_page_and_says_so(self):
        pages = {self.mod.LIST: self.page(CARD), self.SLUG: ZOA}
        _, recs, err, _ = self.run_list(pages)
        self.assertEqual(recs, [])
        self.assertIn("(0 by the advert's own text, 1 by the page's validThrough alone)", err)
        self.assertIn("speak of a deadline with no date this reads (validThrough used instead): 158847", err)
        self.assertIn("some may still be open: 158847.", err)
        pages[self.SLUG] = self.swap(ZOA, ("2026-12-06T00:00:00", "2026-12-18T00:00:00"))
        _, recs, _, _ = self.run_list(pages)
        self.assertEqual([(r["closes"], r["closes_from"], r["closes_as_written"], r["openings"], r["location"]) for r in recs],
                         [("2026-12-18", "validThrough", None, 10, "Napak, Moroto, Nakapiripirit, Nabilatuk and Amudat, Uganda")])

    def test_closing_today_is_open_and_closing_yesterday_is_not(self):
        pages = {self.mod.LIST: self.page(self.card("a"), self.card("b")),
                 self.url("a"): self.advert("10th December 2026"), self.url("b"): self.advert("9th December 2026")}
        _, recs, err, _ = self.run_list(pages)
        self.assertEqual([r["url"] for r in recs], [self.url("a")])
        self.assertIn("closed set aside 1**", err)

    def test_two_deadlines_keep_the_later_one(self):
        d = self.mod.deadline("Application Deadline: 5th December 2026 text Application deadline: 20 December 2026.")
        self.assertEqual(d, (datetime.date(2026, 12, 20), "20 December 2026", 2))
        # «tight deadlines» is a skill, not a closing date
        self.assertEqual(self.mod.deadline("Ability to manage multiple assignments and meet tight deadlines."), (None, None, 0))

    def test_dates_read_in_the_forms_the_adverts_write(self):
        D = lambda s: self.mod.a_date(s)[0]
        self.assertEqual(D("23 rd October 2026"), datetime.date(2026, 10, 23))
        self.assertEqual(D(": 25th June, 2026"), datetime.date(2026, 6, 25))
        self.assertEqual(D("December 20, 2026"), datetime.date(2026, 12, 20))
        self.assertEqual(D("20/12/2026"), datetime.date(2026, 12, 20))
        self.assertIsNone(D("Not specified in the provided advertisement"))
        self.assertIsNone(D("31 February 2026"))

    def test_an_undated_advert_is_kept_up_to_max_age_and_not_beyond(self):
        undated = self.swap(self.advert(None), ('"validThrough": "2026-12-31T00:00:00"', '"validThrough": ""'))
        pages = {self.mod.LIST: self.page(self.card("a", date="11/Oct/2026"), self.card("b", date="10/Oct/2026")),
                 self.url("a"): undated, self.url("b"): undated}
        _, recs, err, _ = self.run_list(pages)
        self.assertEqual([(r["url"], r["closes"], r["closes_from"]) for r in recs], [(self.url("a"), None, None)])
        self.assertIn("no closing date and older than 60 days: 1 ", err)
        self.assertIn("1 emitted with no closing date anywhere", err)

    def test_a_roundup_is_counted_and_never_emitted(self):
        code, recs, err, _ = self.run_list({self.mod.LIST: self.page(CARD), self.SLUG: ROUNDUP})
        self.assertEqual((code, recs), (0, []))
        self.assertIn("set aside: round-up 1 ", err)

    def test_title_classes_are_set_aside_unopened_and_a_job_about_tenders_is_not(self):
        S = self.mod.set_aside
        self.assertEqual([S("Invitation to Bid: Supply of Vehicles"), S("Masters Scholarships 2027"), S("I am looking for a job in Kampala"),
                          S("Adult Entertainment Hostess")], ["tender", "scholarship", "job seeker", "adult"])
        for t in ("Tender Officer at Roko", "Scholarships Coordinator at Windle Trust", "Submit your CV – New Recruitment at TVET Council",
                  "Adult Literacy Teacher at ABC", "Executive Housekeeper at Marriott"):
            self.assertIsNone(S(t), t)
        pages = {self.mod.LIST: self.page(self.card("t", "Invitation to Bid: Supply of Vehicles"), CARD), self.SLUG: SOLIDARIDAD}
        code, recs, err, sent = self.run_list(pages)
        self.assertNotIn(self.url("t"), sent)
        self.assertEqual((code, len(recs)), (0, 1))
        self.assertIn("set aside: tender 1 · round-up 0 ", err)

    def test_the_default_is_a_declared_sample(self):
        P = lambda n: f"https://jobwebuganda.com/jobs/page/{n}/"
        pages = {self.mod.LIST: self.page(self.card("a"), n=1, more=True)}
        pages.update({P(n): self.page(self.card(f"p{n}"), n=n, more=True) for n in (2, 3, 4)})
        pages.update({self.url(s): SOLIDARIDAD for s in ("a", "p2", "p3", "p4")})
        _, recs, err, sent = self.run_list(pages)
        self.assertEqual([u for u in sent if "/page/" in u], [P(2), P(3)])
        self.assertEqual(len(recs), 3)
        self.assertIn("3 list page(s) of 61 — a SAMPLE", err)

    def test_full_walks_until_a_page_is_wholly_older_than_the_cut(self):
        P = lambda n: f"https://jobwebuganda.com/jobs/page/{n}/"
        pages = {self.mod.LIST: self.page(self.card("a"), self.card("b", date="01/Oct/2026"), n=1, more=True),
                 P(2): self.page(self.card("c", date="10/Oct/2026"), self.card("d", date="09/Oct/2026"), n=2, more=True),
                 P(3): self.page(self.card("e"), n=3, more=True)}
        pages.update({self.url(s): SOLIDARIDAD for s in "abcde"})
        code, recs, err, sent = self.run_list(pages, full=True)
        self.assertEqual([u for u in sent if "/page/" in u], [P(2)])
        self.assertEqual(len(recs), 4)        # old by its posting date, open by its own closing date
        self.assertIn("stopped because page 2 is wholly older than 60 days", err)
        self.assertNotIn("SAMPLE", err)
        self.assertEqual(code, 0)

    def test_the_pager_is_followed_only_while_the_page_writes_the_next(self):
        _, _, err, sent = self.run_list({self.mod.LIST: self.page(CARD), self.SLUG: SOLIDARIDAD}, full=True)
        self.assertEqual([u for u in sent if "/page/" in u], [])
        self.assertIn("page 1 writes no next page", err)

    def test_the_today_counter_is_printed_as_the_archive(self):
        _, _, err, _ = self.run_list({self.mod.LIST: self.page(CARD), self.SLUG: SOLIDARIDAD})
        self.assertIn("«Today: 606 Jobs»: the published archive, every age, not the open adverts. 1 of these 606 rows were read, 605 were not.", err)

    def test_an_employer_the_text_never_names_is_flagged(self):
        # the site files under «Old Mutual» an advert whose text is Deli Group's
        pages = {self.mod.LIST: self.page(CARD), self.SLUG: self.swap(OLD_MUTUAL, ("23rd October 2026", "23rd December 2026"))}
        _, recs, err, _ = self.run_list(pages)
        self.assertEqual([(r["employer"], r["employer_in_text"]) for r in recs], [("Old Mutual", False)])
        self.assertIn("(`employer_in_text` false): 158731.", err)

    def test_an_advert_that_is_not_served_makes_the_run_partial(self):
        code, recs, err, _ = self.run_list({self.mod.LIST: self.page(CARD, self.card("gone")), self.SLUG: SOLIDARIDAD})
        self.assertEqual((code, len(recs)), (self.mod.EXIT_PARTIAL, 1))
        self.assertIn("not read 1 ", err)
        self.assertIn(self.url("gone") + ": HTTP 404", err)

    def test_a_list_or_an_advert_that_changed_shape_is_partial_never_an_empty_board(self):
        code, recs, err, _ = self.run_list({self.mod.LIST: COUNTER})
        self.assertEqual((code, recs), (self.mod.EXIT_PARTIAL, []))
        self.assertIn("this is not an empty board", err)
        code, _, err, _ = self.run_list({self.mod.LIST: self.page(CARD), self.SLUG: "<html></html>"})
        self.assertEqual(code, self.mod.EXIT_PARTIAL)
        code, _, err, _ = self.run_list({self.mod.LIST: self.page(CARD, self.card("x", date="soon")), self.SLUG: SOLIDARIDAD})
        self.assertEqual(code, self.mod.EXIT_PARTIAL)
        self.assertIn("cards that do not read 1.", err)

    def test_a_number_of_openings_is_a_field(self):
        self.assertEqual(self.mod.title_openings("Sales Team Leaders (SME, Logbook, Civil Servant Loans) Product  x45 at Platinum Credit (U) Ltd"), 45)
        self.assertEqual(self.mod.title_openings("Research Assistants (10 Positions) at ZOA Uganda"), 10)
        self.assertIsNone(self.mod.title_openings("Medium Truck Drivers at Premier Distilleries Ltd"))

    def test_a_contact_written_in_an_emitted_field_is_withheld_and_declared(self):
        title = "Driver at Acme, jobs@example.org or 0700 000 000"
        pages = {self.mod.LIST: self.page(self.card("a", title)), self.url("a"): SOLIDARIDAD}
        _, recs, _, _ = self.run_list(pages)
        self.assertEqual(recs[0]["title"], "Driver at Acme, [e-mail withheld] or [telephone withheld]")
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["email", "telephone"], True))

    def test_limit_stops_opening_adverts(self):
        pages = {self.mod.LIST: self.page(self.card("a"), self.card("b"), n=1, more=True), self.url("a"): SOLIDARIDAD}
        code, recs, err, sent = self.run_list(pages, limit=1)
        self.assertEqual(sent, [self.mod.LIST, self.url("a")])
        self.assertIn("not opened under --limit 1 ", err)
        self.assertIn("stopped by --limit", err)
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
