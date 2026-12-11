"""`techcareer.py`, Techcareer.net, Turkey (#2126). No test here reaches the network."""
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


def load(name, gated=False):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not gated:
        mod.gate = lambda url: None
    return mod


def run(fn, *a, **k):
    """(rows, stderr, exit code)"""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **k)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), code


class TheRulesComeBeforeAnyRequest(unittest.TestCase):
    def _gate(self, allowed):
        mod = load("techcareer", gated=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": allowed, "reason": "the test's rule"}
        mod._gated.urlopen = lambda *a, **k: self.fail("a request left")
        mod._PACE.wait = lambda: None
        _, err, code = run(mod.fetch, "https://www.techcareer.net/jobs?jobs[isCompleted]=false&jobs[page]=2&searchIdIsFiltered=false")
        self.assertEqual(asked, [("www.techcareer.net", "/jobs?jobs[isCompleted]=false&jobs[page]=2&searchIdIsFiltered=false", ("claude-user",))])
        return code

    def test_a_refusal_stops_with_7_and_unknown_rules_with_8(self):
        saved = load("techcareer")._gated.urlopen
        try:
            self.assertEqual((self._gate(False), self._gate(None)), (7, 8))
        finally:
            load("techcareer")._gated.urlopen = saved


# Items and the `head` of an advert as `__NEXT_DATA__` served them, LIVE 2026-12-10 13:14Z and 13:24Z; the rest of the page cut.
OPEN = {'id': 10484,
 'title': 'Dijital Pazarlama Uzman Yardımcısı',
 'isCompanyHidden': None,
 'hiddenCompanyInfo': '',
 'isDisabledJob': False,
 'isAllLocationsSelected': False,
 'slug': 'dijital-pazarlama-uzman-yardmcs-4613048',
 'workPlaces': ['İş Yerinde'],
 'jobTitle': 'Dijital Pazarlama Uzman Yardımcısı',
 'jobTitleEn': 'Digital Marketing Assistant Specialist',
 'jobTitleSlug': 'dijital-pazarlama-uzman-yardimcisi',
 'jobTitleId': 1198,
 'applyLink': '',
 'location': 'İstanbul(Avr.) / Türkiye',
 'otherLocations': 0,
 'owner': {'name': 'ALİX AVİEN KOZMETİK SANAYİ TİCARET A.Ş.',
           'logo': 'http://cdn1.kariyer.net/UploadFiles/Clients/SquareLogo/044/ai_kk_343044_6022024015300.png',
           'isCompanyHidden': None}}

HIDDEN = {'id': 10475,
 'title': 'IT Destek Uzmanı (Helpdesk / Sistem Destek)',
 'isCompanyHidden': True,
 'hiddenCompanyInfo': 'Gizli Firma',
 'isDisabledJob': False,
 'isAllLocationsSelected': False,
 'slug': 'it-destek-uzman-helpdesk-sistem-destek-4610769',
 'workPlaces': ['İş Yerinde'],
 'jobTitle': 'Sistem Destek Uzmanı',
 'jobTitleEn': 'System Support Specialist',
 'jobTitleSlug': 'sistem-destek-uzmani',
 'jobTitleId': 934,
 'applyLink': '',
 'location': 'İstanbul(Asya) / Türkiye',
 'otherLocations': 0,
 'owner': {'name': '', 'logo': '', 'isCompanyHidden': True}}

HEAD = {'id': 10484,
 'hidden': False,
 'title': 'Dijital Pazarlama Uzman Yardımcısı',
 'isDisabledJob': False,
 'isCompanyHidden': None,
 'hiddenCompanyInfo': '',
 'isAllLocationsSelected': False,
 'slug': 'dijital-pazarlama-uzman-yardmcs-4613048',
 'isCompleted': False,
 'isDraftJob': False,
 'startDate': '2026-12-10T00:00:00.000Z',
 'endDate': '2027-01-08T00:00:00.000Z',
 'applyLink': None,
 'workPlaces': ['İş Yerinde'],
 'typeOfWorks': ['Tam Zamanlı'],
 'yearsOfExperiences': ['Deneyim: 2-4 Yıl'],
 'positionLevels': [],
 'jobTitle': 'Dijital Pazarlama Uzman Yardımcısı',
 'jobTitleEn': 'Digital Marketing Assistant Specialist',
 'jobTitleSlug': 'dijital-pazarlama-uzman-yardimcisi',
 'jobTitleId': 1198,
 'location': 'İstanbul(Avr.) / Türkiye',
 'otherLocations': [],
 'company': {'name': 'ALİX AVİEN KOZMETİK SANAYİ TİCARET A.Ş.',
             'logo': 'http://cdn1.kariyer.net/UploadFiles/Clients/SquareLogo/044/ai_kk_343044_6022024015300.png',
             'slug': ''}}


def page(props):
    return ('<script id="__NEXT_DATA__" type="application/json">' + json.dumps({"props": {"pageProps": props}, "buildId": "x"}, ensure_ascii=False)
            + "</script>")


def listed(items, n=1, count=1, total=None):
    return page({"initialJobList": {"jobListItems": items, "pagination": {"page": n, "pageCount": count, "pageSize": 20,
                                                                          "total": len(items) if total is None else total}}})


def advert(**change):
    return page({"jobDetail": {"head": {**HEAD, **change}, "content": {"description": "<p>x</p>"}}})


class TheOpenListIsWalkedByItsOwnPager(unittest.TestCase):
    NEXT = "https://www.techcareer.net/jobs?jobs[isCompleted]=false&jobs[page]=2&searchIdIsFiltered=false"
    AD = "https://www.techcareer.net/jobs/detail/"

    def _run(self, pages, limit=None, n=None, today=TODAY):
        mod = load("techcareer")
        asked = []

        def get(url):
            asked.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        return (*run(mod.cmd_list, argparse.Namespace(limit=limit, pages=n, max_age=60), get=get, today=today), asked, mod)

    def test_the_real_advert_reads_exactly(self):
        rows, err, code, _, mod = self._run({mod_list(): listed([OPEN]), self.AD + OPEN["slug"]: advert()})
        self.assertEqual((code, tuple(rows[0])), (0, mod.KEEP))
        self.assertEqual(rows[0], {
            "source": "techcareer", "country": "TR", "ledger_id": "techcareer:10484", "id": "10484",
            "url": "https://www.techcareer.net/jobs/detail/dijital-pazarlama-uzman-yardmcs-4613048", "title": "Dijital Pazarlama Uzman Yardımcısı",
            "employer": "ALİX AVİEN KOZMETİK SANAYİ TİCARET A.Ş.", "employer_hidden": False, "employer_note": None,
            "place": "İstanbul(Avr.) / Türkiye", "other_places": None, "workplace": "İş Yerinde", "contract": "Tam Zamanlı",
            "experience": "Deneyim: 2-4 Yıl", "internship": False, "position": "Dijital Pazarlama Uzman Yardımcısı",
            "posted": "2026-12-10", "closes": "2027-01-08", "withheld_fields": None, "contacts_withheld": None})
        self.assertIn("**1 emitted** against 1 the site states — equal", err)

    def test_two_pages_a_repeat_and_a_hidden_employer(self):
        pages = {mod_list(): listed([OPEN], 1, 2, 3), self.NEXT: listed([OPEN, HIDDEN], 2, 2, 3),
                 self.AD + OPEN["slug"]: advert(), self.AD + HIDDEN["slug"]: advert()}
        rows, err, code, asked, _ = self._run(pages)
        self.assertEqual([(r["id"], r["employer"], r["employer_hidden"], r["employer_note"]) for r in rows],
                         [("10484", "ALİX AVİEN KOZMETİK SANAYİ TİCARET A.Ş.", False, None), ("10475", None, True, "Gizli Firma")])
        self.assertEqual((code, asked[:2]), (0, [mod_list(), self.NEXT]))
        self.assertIn("1 repeat(s) counted once; **2 emitted** against 3", err)
        self.assertIn("1 with an employer the site hides", err)

    def test_a_hidden_employer_is_never_named_even_if_the_data_names_it(self):
        item = {**OPEN, "isCompanyHidden": True}
        rows, *_ = self._run({mod_list(): listed([item]), self.AD + OPEN["slug"]: advert()})
        self.assertEqual((rows[0]["employer"], rows[0]["employer_hidden"]), (None, True))

    def test_a_page_that_says_it_is_another_is_not_read(self):
        """`?page=N` serves page 1 again with a 200: the number in the data is what tells."""
        rows, err, code, *_ = self._run({mod_list(): listed([OPEN], 1, 2, 21), self.NEXT: listed([HIDDEN], 1, 2, 21), self.AD + OPEN["slug"]: advert()})
        self.assertEqual(([r["id"] for r in rows], code), (["10484"], 6))
        self.assertIn("the page says it is 1", err)

    def test_closed_by_date_or_by_the_sites_word_is_counted_and_not_emitted(self):
        one = {mod_list(): listed([OPEN])}
        ad = self.AD + OPEN["slug"]
        self.assertEqual(len(self._run({**one, ad: advert(endDate="2026-12-10T00:00:00.000Z")})[0]), 1)
        for change in ({"endDate": "2026-12-09T00:00:00.000Z"}, {"isCompleted": True}, {"isDisabledJob": True}):
            rows, err, code, *_ = self._run({**one, ad: advert(**change)})
            self.assertEqual((rows, code), ([], 0), change)
            self.assertIn("1 closed by the advert's own date or word", err)
            self.assertIn("0 open today among the 1 read", err)
            self.assertIn("The gap to the stated total: 1 closed", err)
        rows, *_ = self._run({**one, ad: advert(endDate=None, startDate="2026-10-01T00:00:00.000Z")})
        self.assertEqual(rows, [])

    def test_the_day_is_the_one_in_turkey(self):
        rows, *_ = self._run({mod_list(): listed([OPEN]), self.AD + OPEN["slug"]: advert(startDate="2026-12-06T21:00:00.000Z", endDate="2027-01-07T21:00:00.000Z")})
        self.assertEqual((rows[0]["posted"], rows[0]["closes"]), ("2026-12-07", "2027-01-08"))

    def test_an_internship_is_flagged_and_counted_and_a_country_is_never_assumed(self):
        item = {**OPEN, "location": "Berlin / Almanya"}
        rows, err, *_ = self._run({mod_list(): listed([item]), self.AD + OPEN["slug"]: advert(typeOfWorks=["Stajyer"])})
        self.assertEqual((rows[0]["internship"], rows[0]["contract"], rows[0]["country"]), (True, "Stajyer", None))
        self.assertIn("1 internship(s)", err)
        self.assertIn("country not established 1", err)

    def test_an_unread_advert_is_emitted_without_dates_and_the_run_is_partial(self):
        for extra in ({}, {self.AD + OPEN["slug"]: page({"pageSlug": "jobDetail"})}):
            rows, err, code, *_ = self._run({mod_list(): listed([OPEN]), **extra})
            self.assertEqual((code, rows[0]["closes"], rows[0]["title"]), (6, None, "Dijital Pazarlama Uzman Yardımcısı"))
            self.assertIn("1 advert page(s) not read", err)

    def test_a_changed_first_page_is_a_misreading(self):
        for body in ("<html></html>", page({"jobs": []}), listed([]), listed([OPEN]).replace("__NEXT_DATA__", "__DATA__")):
            rows, err, code, *_ = self._run({mod_list(): body})
            self.assertEqual((rows, code), ([], 6))
            self.assertIn("a misreading, not an empty board", err)
        rows, err, code, *_ = self._run({mod_list(): listed([OPEN, {**HIDDEN, "slug": None}]), self.AD + OPEN["slug"]: advert()})
        self.assertEqual((len(rows), code), (1, 6))

    def test_stops_are_said(self):
        pages = {mod_list(): listed([OPEN, HIDDEN], 1, 2, 22), self.AD + OPEN["slug"]: advert()}
        rows, err, code, asked, _ = self._run(pages, limit=1, n=1)
        self.assertEqual((len(rows), code, len(asked)), (1, 0, 2))
        self.assertIn("STOPPED: --pages 1 of the 2 the site states; --limit 1, 1 advert(s) not opened.", err)

    def test_a_contact_in_a_title_is_taken_out_and_said(self):
        item = {**OPEN, "title": "Yazılımcı 0532 555 01 23 uno@example.com"}
        rows, *_ = self._run({mod_list(): listed([item]), self.AD + OPEN["slug"]: advert()})
        self.assertEqual((rows[0]["title"], rows[0]["withheld_fields"], rows[0]["contacts_withheld"]),
                         ("Yazılımcı [telephone withheld] [e-mail withheld]", ["title:e-mail", "title:telephone"], True))


def mod_list():
    return "https://www.techcareer.net/jobs"



class ARefusalEndsTheRequests(unittest.TestCase):
    def _run(self, served, refusal):
        mod, asked = load("techcareer"), []

        def get(url):
            asked.append(url)
            return (200, served[url]) if url in served else (refusal, "")
        return (*run(mod.cmd_list, argparse.Namespace(limit=None, pages=None, max_age=60), get=get, today=TODAY), asked)

    def test_the_first_refusal_is_the_last_request(self):
        two = listed([OPEN, {**OPEN, "id": 99, "slug": "another"}], count=1)
        three = listed([OPEN], count=3)
        for refusal in (401, 403, 429):
            for page_, unread in ((two, 2), (three, 1)):    # refused on an advert, then on the second list page
                rows, err, code, asked = self._run({mod_list(): page_}, refusal)
                self.assertEqual((rows, code, len(asked)), ([], 6, 2))
                self.assertIn(f"the host refused (HTTP {refusal}). {unread} advert(s) not read", err)
        self.assertEqual(self._run({}, 403)[2], 7)

    def test_a_contact_in_the_words_of_a_hidden_employer_is_taken_out(self):
        item = {**OPEN, "isCompanyHidden": True, "hiddenCompanyInfo": "Gizli Firma, uno@example.it"}
        rows = self._run({mod_list(): listed([item]), "https://www.techcareer.net/jobs/detail/" + OPEN["slug"]: advert()}, 404)[0]
        self.assertEqual((rows[0]["employer_note"], rows[0]["withheld_fields"], rows[0]["contacts_withheld"]),
                         ("Gizli Firma, [e-mail withheld]", ["employer_note:e-mail"], True))


if __name__ == "__main__":
    unittest.main()
