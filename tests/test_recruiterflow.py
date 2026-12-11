"""Recruiterflow (#2195): one account's openings, held three times in the page, and adverts withdrawn under a 200."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import recruiterflow as board  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
AD = "https://recruiterflow.com/ekkiden/jobs/6896"
# As served on 2026-12-10 at 20:24:54Z for advert 7100, shortened.
GONE = "<html><head><title>Job not found</title></head><body><a>View Opportunities</a><h3>This job does not exist</h3></body></html>"


def job(i, details="Bern", **over):
    """An opening as served on 2026-12-10 at 20:24:15Z."""
    return dict({"apply_link": f"ekkiden/jobs/{i}", "details": details, "employment_type": "Full time", "job_id": i,
                 "job_name": "Process Manager (m/w/d)", "last_opened": "2026-11-16T08:54:44+0000", "remote_type": None}, **over)


def page(department, location=(), group=None, title="Careers at Ekkiden"):
    d = {"department": department, "group": department if group is None else group, "location": list(location)}
    return f"<html><head><title>{title}</title></head><script>window.jobsList = {json.dumps(d)};\nwindow.x = 1</script></html>"


def advert(**over):
    """The JobPosting of advert 6896, as served at 20:24:26Z, its text shortened."""
    d = dict({"@context": "http://schema.org/", "@type": "JobPosting", "title": "Electromécanicien itinérant (H/F/X)", "description": "<p>Texte</p>",
              "datePosted": "2026-09-15", "employmentType": "FULL_TIME", "hiringOrganization": {"@type": "Organization", "name": "Ekkiden"},
              "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Lyon", "addressRegion": "France",
                                                            "postalCode": "", "addressCountry": "France"}}}, **over)
    return f'<html><script type="application/ld+json">{json.dumps(d)}</script></html>'


def run(fn, answer, **args):
    out, err, code, sent = io.StringIO(), io.StringIO(), 0, []

    def get(url):
        sent.append(url)
        return answer if isinstance(answer, tuple) else (200, answer)

    more = {"today": TODAY} if fn is board.cmd_list else {}
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            fn(argparse.Namespace(**args), get=get, **more)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def lst(answer, **over):
    return run(board.cmd_list, answer, **dict({"tenant": "ekkiden", "place": None, "max_age": None, "limit": None}, **over))


class OneAccountHeldThreeTimes(unittest.TestCase):

    def test_the_served_opening_reads(self):
        code, rows, err, sent = lst(page([["Business", [job(7139, "Düsseldorf")]]], [["Düsseldorf", [job(7139, "Business")]]]))
        self.assertEqual((code, sent), (0, ["https://recruiterflow.com/ekkiden/jobs"]), err)
        r = {k: v for k, v in rows[0].items() if v not in (None, [], False)}
        self.assertEqual(r, {"source": "recruiterflow", "ledger_id": "recruiterflow:ekkiden:7139", "id": "7139", "employer": "Ekkiden",
                             "url": "https://recruiterflow.com/ekkiden/jobs/7139", "title": "Process Manager (m/w/d)", "place": "Düsseldorf",
                             "field": "Business", "employment_type": ["Full time"], "posted": "2026-11-16"})

    def test_an_opening_in_two_towns_leaves_once(self):
        _c, rows, err, _s = lst(page([["IT", [job(1, "Lausanne, Geneva"), job(2)]]],
                                     [["Geneva", [job(1, "IT")]], ["Lausanne", [job(1, "IT")]], ["Bern", [job(2, "IT")]]]))
        self.assertEqual([(r["id"], r["place"]) for r in rows], [("1", "Lausanne, Geneva"), ("2", "Bern")])
        self.assertIn("**2 emitted** from 2 distinct opening(s) of Ekkiden. ", err)

    def test_an_opening_in_one_view_only_is_kept(self):
        _c, rows, _e, _s = lst(page([], [["Geneva", [job(1, "IT")]], ["Bern", [job(1, "IT")]]]))
        self.assertEqual([(r["id"], r["place"], r["field"]) for r in rows], [("1", "Geneva, Bern", None)])

    def test_a_place_filters_without_accents(self):
        _c, rows, err, _s = lst(page([["IT", [job(1, "Genève"), job(2)]]]), place="geneve")
        self.assertEqual([r["id"] for r in rows], ["1"])
        self.assertIn("1 not in geneve", err)

    def test_old_openings_are_counted_and_set_aside_on_demand(self):
        served = page([["IT", [job(1), job(2, last_opened="2021-07-09T14:31:43+0000"), job(3, last_opened=None),
                               job(4, last_opened="2026-10-11T00:00:00+0000")]]])
        _c, rows, err, _s = lst(served)
        self.assertEqual(len(rows), 4)
        self.assertIn("1 last opened more than 60 days ago, still in the list", err)
        self.assertIn("1 without a date", err)
        _c, rows, err, _s = lst(served, max_age=60)
        self.assertEqual([r["id"] for r in rows], ["1", "3", "4"])
        self.assertIn("1 last opened more than 60 days ago, set aside", err)

    def test_an_internship_is_marked_and_an_account_without_its_name_has_no_employer(self):
        _c, rows, err, _s = lst(page([["IT", [job(1, employment_type="Internship"), job(2)]]], title="Open Positions"))
        self.assertEqual([(r["training"], r["employer"]) for r in rows], [(True, None), (False, None)])
        self.assertIn("1 internship(s)", err)
        self.assertIn("does not name the account", err)

    def test_an_unknown_account_or_an_unread_page_is_never_an_empty_one(self):
        self.assertEqual(lst((404, ""))[0], 2)
        for bad in ((200, "<html></html>"), (500, ""), (200, "<script>window.jobsList = {oops</script>"), (200, "<script>window.jobsList = {}</script>")):
            code, rows, err, _s = lst(bad)
            self.assertEqual((code, rows), (6, []), err)
            self.assertIn("not an empty board", err)
        self.assertEqual(lst(page([]))[:2], (0, []))
        self.assertEqual(lst(page([]), tenant="ekkiden/../x")[3], [])

    def test_an_entry_not_read_is_a_partial_run_and_a_limit_is_printed(self):
        for bad in (job(None), job(2, job_name="")):
            code, rows, err, _s = lst(page([["IT", [job(1), bad]]], group=[]))
            self.assertEqual((code, len(rows)), (6, 1))
            self.assertIn("1 entr(ies) not read", err)
        _c, rows, err, _s = lst(page([["IT", [job(1), job(2)]]]), limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("Stopped by --limit 1", err)


class AWithdrawnAdvertAnswers200(unittest.TestCase):

    def test_check_reads_the_page_and_not_the_code(self):
        for answer, want, code in ((advert(), "open", 0), (GONE, "closed", 0), ((404, ""), "closed", 0),
                                   ((200, "<html>Loading</html>"), "unverified", 6), ((403, ""), "unverified", 6), ((500, GONE), "unverified", 6)):
            got, rows, _e, sent = run(board.cmd_check, answer, url=AD)
            self.assertEqual((rows[0]["state"], got, sent), (want, code, [AD]))

    def test_the_words_of_a_withdrawn_page_inside_a_live_advert_do_not_close_it(self):
        self.assertEqual(run(board.cmd_check, advert() + "This job does not exist", url=AD)[1][0]["state"], "open")

    def test_ad_gives_the_facts_and_never_the_text(self):
        code, rows, err, _s = run(board.cmd_ad, advert(), url=AD + "/")
        self.assertEqual(code, 0, err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["title"], r["employer"], r["place"], r["country"], r["posted"], r["url"]),
                         ("recruiterflow:ekkiden:6896", "Electromécanicien itinérant (H/F/X)", "Ekkiden", "Lyon", "FR", "2026-09-15", AD))
        self.assertNotIn("Texte", json.dumps(rows))
        self.assertEqual(run(board.cmd_ad, GONE, url=AD)[:2], (2, []))
        self.assertEqual(run(board.cmd_ad, (500, ""), url=AD)[:2], (6, []))

    def test_an_address_that_is_not_an_advert_is_never_asked(self):
        for url in ("https://recruiterflow.com/ekkiden/jobs", "https://example.org/ekkiden/jobs/1", "http://recruiterflow.com/ekkiden/jobs/1"):
            code, rows, _e, sent = run(board.cmd_check, GONE, url=url)
            self.assertEqual((code, rows, sent), (2, [], []), url)


if __name__ == "__main__":
    unittest.main()
