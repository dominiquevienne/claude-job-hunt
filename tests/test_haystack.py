"""`haystack.py` (#914): the country hub pages of Haystack alone; no advert page is opened.

Standalone: nothing here reaches the network. `get` is a dictionary and `gate` is never reached, except where a test
asks `gate` itself, which refuses before any request.
"""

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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import checked_run  # noqa: E402
import haystack as hs  # noqa: E402

TODAY = datetime.date(2026, 12, 13)

# The serialised state of 2026-12-13 17:31Z, reduced to its form: each object keeps the keys and their order as served,
# the values are invented. No object holds a person's name, an e-mail or a number to call.
JOB = ('$R[{r}]={{id:"{id}",title:{title},company:"{company}",company_id:"00000000-0000-4000-8000-000000000000",'
       'company_logo_url:null,city:{city},state:{state},country:"{country}",work_mode:"hybrid",job_type:"Full time",'
       'standardized_job_type:{std},standardized_job_title:null,category:"Engineering",seniority_level:"mid-senior",'
       'salary_min:{smin},salary_max:{smax},salary_currency:{cur},salary_period:{per},posted_at:{posted},'
       'activated_at:"{listed}T09:00:00.1+00:00",created_at:"{listed}T09:00:01.2+00:00",'
       'skills:$R[{r2}]=["Python","SQL, \\"quoted\\""],source:"{source}"}}')


def job(n, title="Data Engineer", company="Example Ltd", city='"Leeds"', state="null", country="United Kingdom",
        std='"Full-time"', smin="null", smax="null", cur="null", per="null", posted='"2026-12-12T00:00:00+00:00"',
        listed="2026-12-12", source="greenhouse"):
    return JOB.format(r=100 + 2 * n, r2=101 + 2 * n, id=f"{n:08x}-0000-4000-8000-{n:012x}",
                      title=json.dumps(title, ensure_ascii=False), company=company, city=city, state=state,
                      country=country, std=std, smin=smin, smax=smax, cur=cur, per=per, posted=posted, listed=listed,
                      source=source)


def page(slug, jobs, next_page=None, stated="84,706", name="United Kingdom", ats=True):
    pager = f'<a href="/jobs/in/{slug}?page={next_page}">{next_page}</a>' if next_page else ""
    other = (',atsJobs:$R[9000]=[$R[9001]={id:"ffffffff-0000-4000-8000-ffffffffffff",title:"Not this page",'
             'country:"United Kingdom",posted_at:"2026-12-13T00:00:00+00:00",source:"oracle"}]') if ats else ""
    return (f'<html><head><script type="application/ld+json">{{"@type":"CollectionPage","description":"Browse {stated} '
            f'live jobs in {name} with salaries"}}</script></head><body><main>{pager}</main><script>'
            f'self.$R=[];($R=>$R[0]={{country:$R[23]={{slug:"{slug}"}}{other},jobs:$R[99]=[{",".join(jobs)}],'
            f'total:1}})($R)</script></body></html>')


UK = hs.hub_url("united-kingdom")
UK2 = hs.hub_url("united-kingdom", 2)


def run(pages, **kw):
    """`(exit code, records, stderr, the URLs asked, the launcher's class)` of one `list`."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        return (200, pages[url]) if url in pages else (404, "")
    ns = argparse.Namespace(country=kw.get("country"), max_age=kw.get("max_age", 30), max_pages=kw.get("max_pages"),
                            full=kw.get("full", False))
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            hs.cmd_list(ns, get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    classe = checked_run.verdict(code, out.getvalue(), err.getvalue(), hs.RUN_CONTRACT, True)[0]
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), asked, classe


class TheHubArray(unittest.TestCase):

    def test_the_jobs_array_alone_is_read_never_the_ats_array(self):
        jobs = hs.adverts(page("united-kingdom", [job(1), job(2)]))
        self.assertEqual([j["id"] for j in jobs], ["00000001-0000-4000-8000-000000000001",
                                                   "00000002-0000-4000-8000-000000000002"])
        self.assertNotIn("Not this page", [j["title"] for j in jobs])

    def test_a_page_without_the_array_reads_as_none_not_as_empty(self):
        self.assertIsNone(hs.adverts("<html><body>Request blocked</body></html>"))
        self.assertEqual(hs.adverts(page("united-kingdom", [])), [])

    def test_a_quoted_comma_or_bracket_in_a_value_does_not_cut_the_object(self):
        j = hs.adverts(page("united-kingdom", [job(1, title='Lead, "Platform" [Remote] {EU}', source="lever")]))[0]
        self.assertEqual(j["title"], 'Lead, "Platform" [Remote] {EU}')
        self.assertEqual(j["source"], "lever")   # read past the title AND past the skills array

    def test_a_key_is_never_read_from_a_longer_key_that_ends_like_it(self):
        j = hs.adverts(page("united-kingdom", [job(1, std="null")]))[0]
        self.assertIsNone(j["standardized_job_type"])
        self.assertEqual(j["job_type"], "Full time")


class TheRecords(unittest.TestCase):

    def test_a_record_names_the_real_employer_and_the_system_it_was_read_from(self):
        code, recs, err, _, classe = run({UK: page("united-kingdom", [job(1, company="Acme Analytics")])},
                                         max_pages=1)
        self.assertEqual(code, 0)
        self.assertIsNone(classe, err)   # None: the contract held
        r = recs[0]
        self.assertEqual(set(r), set(hs.KEEP))
        self.assertEqual((r["employer"], r["aggregated_from"], r["country"]), ("Acme Analytics", "greenhouse", "GB"))
        self.assertEqual(r["url"], "https://haystackapp.io/jobs/00000001-0000-4000-8000-000000000001")
        self.assertEqual(r["ledger_id"], "haystack:00000001-0000-4000-8000-000000000001")
        self.assertEqual((r["posted"], r["listed"]), ("2026-12-12", "2026-12-12"))

    def test_feed_and_default_name_no_system_and_are_counted(self):
        code, recs, err, *_ = run({UK: page("united-kingdom", [job(1, source="feed"), job(2, source="default"),
                                                               job(3, source="oracle")])}, max_pages=1)
        self.assertEqual([r["aggregated_from"] for r in recs], [None, None, "oracle"])
        self.assertIn("1 emitted advert(s) name the system they were read from (`aggregated_from`), 2 do not", err)

    def test_a_salary_leaves_only_when_the_state_carries_a_bound(self):
        code, recs, *_ = run({UK: page("united-kingdom", [
            job(1, smin="45000", smax="60000", cur='"GBP"', per='"year"'),
            job(2, cur='"EUR"')])}, max_pages=1)
        self.assertEqual(recs[0]["salary"], {"min": 45000, "max": 60000, "currency": "GBP", "period": "year"})
        self.assertIsNone(recs[1]["salary"])   # a currency alone is no figure

    def test_a_missing_posted_at_is_judged_on_the_listing_day_and_said(self):
        code, recs, err, *_ = run({UK: page("united-kingdom", [job(1, posted="null", listed="2026-12-13"),
                                                               job(2, posted="null", listed="2026-10-01")])},
                                  max_pages=1)
        self.assertEqual([(r["posted"], r["listed"]) for r in recs], [(None, "2026-12-13")])
        self.assertIn("1 emitted advert(s) carry no `posted_at`", err)
        self.assertIn("posted (else listed) more than 30 days ago: 1", err)

    def test_an_old_posting_relisted_today_is_not_emitted(self):
        code, recs, err, *_ = run({UK: page("united-kingdom", [
            job(1, posted='"2026-06-30T00:00:00+00:00"', listed="2026-12-13")])}, max_pages=1)
        self.assertEqual(recs, [])
        self.assertIn("kept", err.lower())

    def test_an_advert_of_another_country_in_the_hub_is_counted_not_emitted(self):
        code, recs, err, *_ = run({UK: page("united-kingdom", [job(1, country="Ireland"), job(2)])}, max_pages=1)
        self.assertEqual(len(recs), 1)
        self.assertIn("another country than the hub's: 1", err)

    def test_the_location_joins_city_and_state_and_is_null_when_both_are(self):
        code, recs, *_ = run({UK: page("united-kingdom", [job(1, city='"Zug"', state='"Zug"'),
                                                          job(2, city="null")])}, max_pages=1)
        self.assertEqual([r["location"] for r in recs], ["Zug, Zug", None])


class ThePages(unittest.TestCase):

    def test_the_default_sample_is_two_pages_of_the_british_hub(self):
        pages = {UK: page("united-kingdom", [job(1)], next_page=2), UK2: page("united-kingdom", [job(2)], next_page=3)}
        code, recs, err, asked, _ = run(pages)
        self.assertEqual(asked, [UK, UK2])
        self.assertEqual(len(recs), 2)
        self.assertIn("a SAMPLE", err)
        self.assertIn("«Browse 84,706 live jobs»: printed, never compared", err)

    def test_full_stops_at_a_page_wholly_listed_before_the_cut(self):
        pages = {UK: page("united-kingdom", [job(1)], next_page=2),
                 UK2: page("united-kingdom", [job(2, listed="2026-10-01", posted="null")], next_page=3)}
        code, recs, err, asked, _ = run(pages, full=True)
        self.assertEqual(asked, [UK, UK2])
        self.assertIn("page 2 was wholly listed more than 30 days ago", err)

    def test_full_stops_where_no_next_page_is_written(self):
        code, recs, err, asked, _ = run({UK: page("united-kingdom", [job(1)])}, full=True)
        self.assertEqual(asked, [UK])
        self.assertIn("page 1 writes no page 2", err)

    def test_an_advert_met_again_on_a_later_page_is_emitted_once(self):
        pages = {UK: page("united-kingdom", [job(1)], next_page=2), UK2: page("united-kingdom", [job(1), job(2)])}
        code, recs, err, *_ = run(pages)
        self.assertEqual(len(recs), 2)
        self.assertIn("already read this run: 1", err)

    def test_a_first_page_that_does_not_read_is_partial_never_an_empty_board(self):
        code, recs, err, *_ = run({})
        self.assertEqual(code, hs.EXIT_PARTIAL)
        self.assertIn("this is not an empty board", err)

    def test_a_later_page_that_does_not_read_is_named_and_partial(self):
        code, recs, err, *_ = run({UK: page("united-kingdom", [job(1)], next_page=2)})
        self.assertEqual(code, hs.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn(f"{UK2}: HTTP 404", err)

    def test_two_countries_are_read_in_turn_each_with_its_code(self):
        ch = hs.hub_url("switzerland")
        pages = {UK: page("united-kingdom", [job(1)]),
                 ch: page("switzerland", [job(2, country="Switzerland")], name="Switzerland", stated="256")}
        code, recs, err, asked, _ = run(pages, country=["united-kingdom", "switzerland"])
        self.assertEqual(asked, [UK, ch])
        self.assertEqual([r["country"] for r in recs], ["GB", "CH"])

    def test_an_unknown_country_is_refused_before_any_request(self):
        code, recs, err, asked, _ = run({}, country=["narnia"])
        self.assertEqual((code, asked), (hs.EXIT_BROKEN, []))


class TheGate(unittest.TestCase):
    """The rules are asked first (the call-site contract of `test_core`); then the shape of the URL, which refuses
    even where the rules would allow."""

    def refused(self, url):
        err, open_rules = io.StringIO(), {"allowed": True, "reason": "stub: the rules allow it"}
        with mock.patch.object(hs, "robots_allowed", return_value=open_rules), \
                contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as cm:
            hs.gate(url)
        self.assertEqual(cm.exception.code, hs.EXIT_BROKEN)
        self.assertIn("never sent", err.getvalue())

    def test_only_hub_pages_of_the_apex_host_are_asked(self):
        for url in ("https://web.haystackapp.io/jobs/in/united-kingdom",   # the old host, CloudFront's 403
                    "https://eu.haystackapp.io/jobs/in/united-kingdom",
                    "https://haystackapp.io/jobs/00000001-0000-4000-8000-000000000001",   # an advert page
                    "https://haystackapp.io/api/jobs",
                    "https://haystackapp.io/jobs/in/narnia",
                    "https://haystackapp.io/jobs/in/united-kingdom?page=2&q=x",
                    "https://haystackapp.io/jobs?country=United%20Kingdom"):
            with self.subTest(url=url):
                self.refused(url)

    def test_a_hub_page_passes_the_shape_once_the_rules_allow_it(self):
        open_rules = {"allowed": True, "reason": "stub"}
        with mock.patch.object(hs, "robots_allowed", return_value=open_rules):
            self.assertIs(hs.gate(hs.hub_url("switzerland", 9)), open_rules)


if __name__ == "__main__":
    unittest.main()
