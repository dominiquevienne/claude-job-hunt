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


class LedigajobbWalksTheWholeListAndOpensAdvertsOnRequest(unittest.TestCase):
    """#2025, measured LIVE 2026-12-10 (Claude-User): `FRESH` and `PAID` are two cards of `/lediga-jobb`,
    VERBATIM but for their <svg> and the whitespace between tags. `PAGER` is the last link of the pager
    of page 2. `ADVERT` is the apply link, the vacancies and the `JobPosting` of advert ce6804 cut to
    the keys read, with a SYNTHETIC telephone (that of another advert is an employer's own)."""

    FRESH = '''<div class="d-flex job-card position-relative flex-grow-1 " data-job-box><div class="d-flex foldable w-100" id="job-result-ce6804"><div class="d-flex position-relative w-100"><div data-job-card-body class="border shadow rounded row g-0 bg-white overflow-hidden position-relative cursor-pointer d-block text-decoration-none w-100 mb-4 mb-lg-5"><div class="d-flex h-100" data-box-clickable><div class="row g-0 position-relative w-100"><div class="job-body pt-4"><div class="company-logo border-top border-end  border-bottom rounded-end col-1 d-flex float-start align-items-center justify-content-center "><div class="d-flex align-items-center justify-content-center flex-fill"><div class="picture m-2"><img class="img-fluid maxh-4-f" src="https://ledigajobb-app-data.dev8398.workers.dev/Production/Public/CompanyLogos/2120000167_nacka-kommun.png?hash=333155f357728a4bd2a205564fa7bd30" alt="Nacka kommun"/></div></div></div><div class="d-flex h-100 flex-nowrap pe-4"><div class="ps-4 d-flex align-items-center flex-shrink-1 flex-grow-1"><div class="d-flex"><div class="d-flex flex-column flex-fill justify-content-center"><div class="d-flex pe-4 pe-md-0"><a class="h6 text-truncate-2 text-truncate-md-1 text-body text-decoration-none job-link" href="https://ledigajobb.se/jobb/ce6804/belysningsförvaltare"  data-job-box-title><span class="job-card__new-badge">Ny</span>
Belysningsförvaltare
</a></div><div class="d-flex flex-row align-items-center justify-content-start pe-3"><span class="d-none d-md-flex align-items-center text-decoration-none text-gray-700 maxw-md-18-f maxw-lg-27-f maxw-xl-40-f search-link"  data-box-none-clickable><span class="text-truncate-1">Nacka kommun</span></span><span class="dot d-none d-md-block"></span><span class="d-flex d-md-none maxw-lg-21-f align-items-center text-decoration-none text-gray-700" ><span class="text-truncate-1" >Nacka kommun</span></span><a class="d-none d-md-flex align-items-center text-decoration-none text-gray-700 maxw-lg-12-f maxw-xl-15-f search-link item-animation"  href="/lediga-jobb/nacka"  ><span class="text-truncate-1 maxw-md-10-f">Nacka</span></a></div></div></div></div><div class="minw-2-f position-responsive" style="z-index: 300;"><div class="d-flex justify-content-end align-items-center position-absolute"><div class="posting-save-buttons"><span class="bg-white w-2-f h-2-f p-3 d-flex justify-content-center align-items-center pointer posting-save-button" data-type="not-logged-in" data-id="ce6804" ><i class="iconify mdi-1 text-white" data-icon="mdi-bookmark"></i></span></div></div></div></div></div><div class="row g-0 d-md-none"><div class="d-flex align-items-center pt-3 pt-md-4 px-4"><a class=" d-flex align-items-center text-decoration-none text-gray-700 maxw-13-f"  href="https://ledigajobb.se/jobb/ce6804/belysningsförvaltare"  ><span class="text-truncate-1">Nacka</span></a></div></div><div class="row g-0 pt-3 pt-md-4 pb-4 align-items-end justify-content-between"><div class="overflow-hidden d-flex px-4 col-md-9 col-lg-10 px-md-0 col-8"><div class="d-flex justify-content-start align-items-center flex-wrap gap-4 overflow-hidden maxh-2-f" data-job-box-tags></div></div><div class=" d-flex col-md-3 col-lg-2 justify-content-md-end align-items-end pe-4 col-4 justify-content-end"><span class="d-inline-flex align-items-center ps-md-5 ps-lg-0" data-box-none-clickable><small class="text-accent-secondary-2-medium-dark fw-semibold">
Idag
</small><span class="read-indicator d-none" data-job-read><span class="dot read-dot"></span><span class="read-label">Läst</span></span></span></div></div></div></div><a class="job-link" href="https://ledigajobb.se/jobb/ce6804/belysningsförvaltare" style="position: absolute;left: 0;top: 0;right: 0;bottom: 0; z-index:0" tabindex="-1"></a></div></div></div></div>'''
    PAID = '''<div class="d-flex job-card position-relative flex-grow-1 " data-job-box><div class="d-flex foldable w-100" id="job-result-ce48e5"><div class="d-flex position-relative w-100"><div data-job-card-body class="border shadow rounded row g-0 bg-white overflow-hidden position-relative cursor-pointer d-block text-decoration-none w-100 mb-4 mb-lg-5"><div class="d-flex h-100" data-box-clickable><div class="row g-0 position-relative w-100"><div class="job-body pt-4"><div class="company-logo border-top border-end  border-bottom rounded-end col-1 d-flex float-start align-items-center justify-content-center "><div class="d-flex align-items-center justify-content-center flex-fill"><div class="picture m-2"><img class="img-fluid maxh-4-f" src="/company/logo?id=a8387ec3-de5c-42a5-aebe-9ccd32271bfb&h=a001ffc39b3653b974f4feff7dda9045" alt="Sk&#xE5;nska Klockgjuteriet AB"/></div></div></div><div class="d-flex h-100 flex-nowrap pe-4"><div class="ps-4 d-flex align-items-center flex-shrink-1 flex-grow-1"><div class="d-flex"><div class="d-flex flex-column flex-fill justify-content-center"><div class="d-flex pe-4 pe-md-0"><a class="h6 text-truncate-2 text-truncate-md-1 text-body text-decoration-none job-link" href="https://ledigajobb.se/jobb/ce48e5/resemontör"  data-job-box-title>
Resemontör
</a></div><div class="d-flex flex-row align-items-center justify-content-start pe-3"><span class="d-none d-md-flex align-items-center text-decoration-none text-gray-700 maxw-md-18-f maxw-lg-27-f maxw-xl-40-f search-link"  data-box-none-clickable><span class="text-truncate-1">Skånska Klockgjuteriet AB</span><span class="text-black-green-gray ms-3">Annons</span></span><span class="dot d-none d-md-block"></span><span class="d-flex d-md-none maxw-lg-21-f align-items-center text-decoration-none text-gray-700" ><span class="text-truncate-1" >Skånska Klockgjuteriet AB</span><span class="text-black-green-gray ms-3">Annons</span></span><a class="d-none d-md-flex align-items-center text-decoration-none text-gray-700 maxw-lg-12-f maxw-xl-15-f search-link item-animation"  href="/loc/lediga-jobb-harlosa"  ><span class="text-truncate-1 maxw-md-10-f">Harlösa,&nbsp;</span></a><a class="d-none d-md-flex align-items-center text-decoration-none text-gray-700 maxw-lg-12-f maxw-xl-15-f search-link item-animation"  href="/lediga-jobb/esl%C3%B6v"  ><span class="text-truncate-1 maxw-md-10-f">Eslöv</span></a></div></div></div></div><div class="minw-2-f position-responsive" style="z-index: 300;"><div class="d-flex justify-content-end align-items-center position-absolute"><div class="posting-save-buttons"><span class="bg-white w-2-f h-2-f p-3 d-flex justify-content-center align-items-center pointer posting-save-button" data-type="not-logged-in" data-id="ce48e5" ><i class="iconify mdi-1 text-white" data-icon="mdi-bookmark"></i></span></div></div></div></div></div><div class="row g-0 d-md-none"><div class="d-flex align-items-center pt-3 pt-md-4 px-4"><a class=" d-flex align-items-center text-decoration-none text-gray-700 maxw-13-f"  href="https://ledigajobb.se/jobb/ce48e5/resemontör"  ><span class="text-truncate-1">Harlösa,&nbsp;</span></a><a class=" d-flex align-items-center text-decoration-none text-gray-700 maxw-13-f"  href="https://ledigajobb.se/jobb/ce48e5/resemontör"  ><span class="text-truncate-1">Eslöv</span></a></div></div><div class="row g-0 pt-3 pt-md-4 pb-4 align-items-end justify-content-between"><div class="overflow-hidden d-flex px-4 col-md-9 col-lg-10 px-md-0 col-8"><div class="d-flex justify-content-start align-items-center flex-wrap gap-4 overflow-hidden maxh-2-f" data-job-box-tags><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 ms-0 ms-md-4" data-box-none-clickable><span class="tag-base__label">Montör</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Mekaniker</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Resemontör</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Maskinmontör</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Servicemontör</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Mekanisk montör</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Servicetekniker</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Servicemekaniker</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Industrirörmontör</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Fältservicetekniker</span></span><span class="tag-base tag-base--sm tag-display search-link job-detail-link my-1 " data-box-none-clickable><span class="tag-base__label">Installationstekniker</span></span></div></div><div class=" d-flex col-md-3 col-lg-2 justify-content-md-end align-items-end pe-4 col-4 justify-content-end"><span class="d-inline-flex align-items-center ps-md-5 ps-lg-0" data-box-none-clickable><small class="text-gray-700">
4 dec
</small><span class="read-indicator d-none" data-job-read><span class="dot read-dot"></span><span class="read-label">Läst</span></span></span></div></div></div></div><a class="job-link" href="https://ledigajobb.se/jobb/ce48e5/resemontör" style="position: absolute;left: 0;top: 0;right: 0;bottom: 0; z-index:0" tabindex="-1"></a></div></div></div></div>'''
    COUNT = '<p class="text-fade-bottom mb-0">Hitta ditt jobb bland 70 844 lediga tjänster – 5 505 nya idag!</p>'
    PAGER = '<li class="page-item"><a class="page-link" href="/lediga-jobb/{}" rel="nofollow">\n716\n</a></li>'
    VARBI = "https://nacka.varbi.com/se/what:job/jobID:997169/type:job/where:125/apply:1?utm_source=ledigajobbse&amp;utm_medium=job_listing"
    ADVERT = ('<a\nclass="btn btn-yellow-green job-apply-link job-apply-default   "\ndata-remote="false"\ndata-apply-link="@LINK@" onclick="x">'
              '<span class="text-gray-600 font-size-14">Antal platser</span>\n<span class="mt-2">3</span>'
              '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "JobPosting", "title": "Belysningsförvaltare", '
              '"datePosted": "2026-12-10T08:04:55+01:00", "hiringOrganization": {"@type": "Organization", "name": "Nacka kommun", '
              '"address": "Granitvägen 13-17", "telephone": "000-000 00 00"}, "jobLocation": {"@type": "Place", "address": '
              '{"@type": "PostalAddress", "addressCountry": "Sverige", "addressLocality": "Nacka"}}, '
              '"validThrough": "2027-01-06T22:59:59+00:00"}</script>')
    TODAY = datetime.date(2026, 12, 10)

    def _mod(self, gate=False):
        spec = importlib.util.spec_from_file_location("_t2025", os.path.join(SCRIPTS, "ledigajobb.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        return mod

    def _card(self, ident, day="Idag", place=None, href=None):
        c = self.FRESH.replace("ce6804", ident).replace("\nIdag\n", f"\n{day}\n")
        if href is not None:
            c = c.replace('href="/lediga-jobb/nacka"', href)
        return c.replace(">Nacka<", f">{place}<") if place else c

    def _ad(self, link="", **swap):
        page = self.ADVERT.replace("@LINK@", link)
        for old, new in swap.values():
            self.assertIn(old, page)
            page = page.replace(old, new)
        return page

    def _run(self, served, mod=None, today=None, **args):
        mod, sent = mod or self._mod(), []

        def get(url):
            sent.append(url.replace(mod.BASE, ""))
            return (200, served[sent[-1]]) if sent[-1] in served else (500, "")
        a = argparse.Namespace(**{"pages": None, "limit": None, "details": 0, **args})
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(a, get=get, today=today or self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    URL = "/jobb/ce6804/belysningsf%C3%B6rvaltare"

    def test_the_two_real_cards_read_exactly_and_the_unit_of_the_total_is_said(self):
        mod = self._mod()
        code, recs, err, _ = self._run({"/lediga-jobb": self.COUNT + self.FRESH + self.PAID}, mod)
        self.assertEqual(code, 0)
        nothing = dict.fromkeys(("closes", "positions", "same_as", "withheld_fields", "contacts_withheld"))
        self.assertEqual(recs[0], {"source": "ledigajobb", "country": "SE", "ledger_id": "ledigajobb:ce6804", "id": "ce6804",
                                   "url": "https://ledigajobb.se" + self.URL, "title": "Belysningsförvaltare",
                                   "employer": "Nacka kommun", "place": "Nacka", "remote": False, "hours": None,
                                   "sponsored": False, "posted": "2026-12-10", **nothing})
        self.assertEqual(tuple(recs[0]), mod.KEEP)
        self.assertEqual({k: recs[1][k] for k in ("id", "title", "employer", "place", "sponsored", "posted")},
                         {"id": "ce48e5", "title": "Resemontör", "employer": "Skånska Klockgjuteriet AB",
                          "place": "Harlösa, Eslöv", "sponsored": True, "posted": "2026-12-04"})
        self.assertIn("**2 emitted** (1 paid cards)", err)
        self.assertIn("The site states 70844 «lediga tjänster», which are vacancies", err)
        self.assertIn("2 not opened, whose `closes`, `positions` and `same_as` are null", err)

    def test_the_pager_is_walked_to_its_last_page_and_a_repeated_paid_card_is_emitted_once(self):
        code, recs, err, sent = self._run({
            "/lediga-jobb": self.COUNT + self.PAID + self._card("a1") + self.PAGER.format(3),
            "/lediga-jobb/2": self.PAID + self._card("a2") + self.PAGER.format(3), "/lediga-jobb/3": self._card("a3")})
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["ce48e5", "a1", "a2", "a3"]))
        self.assertEqual(sent, ["/lediga-jobb", "/lediga-jobb/2", "/lediga-jobb/3"])
        self.assertIn("page(s) 1 to 3 of 3 asked, 0 unread; **4 emitted**", err)
        self.assertIn("1 repeat(s)", err)
        self.assertNotIn("stopped", err)

    def test_a_contact_written_in_a_title_is_withheld_and_declared_with_what_the_advert_held(self):
        for said, left in (("Chaufför 070-000 00 00", "Chaufför [telephone withheld]"), ("Chaufför +46 70 000 00 00", "Chaufför [telephone withheld]"),
                           ("Chaufför x@example.se", "Chaufför [e-mail withheld]"), ("Säljare 50-100% 2026-2027", "Säljare 50-100% 2026-2027")):
            with self.subTest(said):
                card = self.FRESH.replace("\nBelysningsförvaltare\n", f"\n{said}\n")
                self.assertIn(said, card)
                _c, (r,), _e, _s = self._run({"/lediga-jobb": card})
                self.assertEqual((r["title"], bool(r["contacts_withheld"])), (left, "withheld" in left))
        card = self.FRESH.replace("\nBelysningsförvaltare\n", "\nChaufför 070-000 00 00\n")
        _c, (r,), _e, _s = self._run({"/lediga-jobb": card, self.URL: self._ad()}, details=1)
        self.assertEqual(r["withheld_fields"], ["title:telephone", "telephone", "address"])

    def test_an_old_advert_is_emitted_and_counted_while_its_closing_day_is_unread(self):
        cards = self._card("ce6804", "12 okt") + self._card("a2", "11 okt") + self._card("a3", "10 okt")
        _c, recs, err, _s = self._run({"/lediga-jobb": cards})
        self.assertEqual(len(recs), 3)
        self.assertIn("**1 posted more than 60 days ago whose closing day was not read**", err)

    def test_a_stop_is_printed(self):
        pages = {"/lediga-jobb": self._card("a1") + self._card("a2") + self.PAGER.format(2), "/lediga-jobb/2": self._card("a3")}
        code, recs, err, sent = self._run(pages, pages=1)
        self.assertEqual((code, len(recs), sent), (0, 2, ["/lediga-jobb"]))
        self.assertIn("stopped by --pages 1", err)
        _, recs, err, _ = self._run(pages, limit=1)
        self.assertEqual(len(recs), 1)
        self.assertIn("stopped by --limit 1", err)
        self.assertIn("The site states no total.", err)

    def test_the_place_link_gives_the_country_and_an_unnamed_place_gives_none(self):
        _, recs, err, _ = self._run({"/lediga-jobb": self._card("a1", place="Malta", href='href="/jobba-utomlands/malta"')
                                     + self._card("a2", place="Distans", href='href="/jobba-hemifrån"')
                                     + self._card("a3", place="Obestämd ort", href="")
                                     + self._card("a4", place="Atlantis", href='href="/jobba-utomlands/atlantis"')})
        self.assertEqual([(r["place"], r["country"], r["remote"]) for r in recs],
                         [("Malta", "MT", False), (None, None, True), (None, None, False), ("Atlantis", None, False)])
        self.assertIn("2 without a place, 3 without a country", err)

    def test_a_day_without_its_year_is_the_latest_past_one_and_is_dropped_once_the_order_breaks(self):
        mod = self._mod()
        self.assertEqual([mod.day(x, self.TODAY) for x in ("Idag", "Igår", "11 dec", "22 apr", "31 feb", "snart")],
                         [self.TODAY, datetime.date(2026, 12, 9), datetime.date(2025, 12, 11), datetime.date(2026, 4, 22), None, None])
        code, recs, err, _ = self._run({"/lediga-jobb": self._card("a1", "27 jan") + self.PAID + self._card("a2", "3 dec")
                                        + self._card("a3", "9 juli") + self._card("a4", "2 jan")})
        self.assertEqual([r["posted"] for r in recs], ["2026-01-27", "2026-12-04", None, None, "2026-01-02"])
        self.assertIn("2 without a posted day (2 whose year the list does not establish)", err)

    def test_an_opened_advert_gives_its_closing_day_its_vacancies_and_the_id_its_own_link_carries(self):
        pages = {"/lediga-jobb": self.FRESH + self._card("a2"), self.URL: self._ad(self.VARBI)}
        code, recs, err, sent = self._run(pages, details=1)
        self.assertEqual((code, sent), (0, ["/lediga-jobb", self.URL]))
        self.assertEqual({k: recs[0][k] for k in ("closes", "positions", "same_as", "country", "posted", "withheld_fields", "contacts_withheld")},
                         {"closes": "2027-01-06", "positions": 3, "same_as": "varbi:nacka.varbi.com:997169", "country": "SE",
                          "posted": "2026-12-10", "withheld_fields": ["telephone", "address"], "contacts_withheld": True})
        self.assertNotIn("000-000", json.dumps(recs))
        self.assertNotIn("Granit", json.dumps(recs))
        self.assertIsNone(recs[1]["closes"])
        self.assertIn("1 advert(s) opened, 0 unread: read 2 · same_as 1 (the advert's own apply link) · 0 opened without", err)

    def test_the_same_title_employer_and_place_without_a_link_is_never_a_same_as(self):
        mod = self._mod()
        for link in ("", "https://hembry.se/job-application?lang=sv", "https://arbetsformedlingen.se/platsbanken/",
                     "https://nacka.varbi.com/se/", "https://example.se/?u=https://nacka.varbi.com/se/what:job/jobID:997169/"):
            self.assertIsNone(mod.same_as(self._ad(link)), link)
        self.assertEqual(mod.same_as(self._ad("https://arbetsformedlingen.se/platsbanken/annonser/31834261")), "platsbanken:31834261")
        self.assertEqual(mod.same_as(self._ad("https://inrekraft.teamtailor.com/jobs/8762690-timvikarier-sokes-till-kvinna-utanfor-kalix/"
                                              "applications/new?promotion=2329420-arbetsformedlingen")), "teamtailor:inrekraft:8762690")
        self.assertIsNone(mod.same_as(self._ad("https://jobb.synsam.se/jobs/8854580-butikssaljare-till-synsam-kalix-75-vikariat/")))
        self.assertIsNone(mod.same_as("<p>https://arbetsformedlingen.se/platsbanken/annonser/31834261</p>"))
        _, recs, err, _ = self._run({"/lediga-jobb": self.FRESH, self.URL: self._ad("")}, mod, details=1)
        self.assertEqual((len(recs), recs[0]["same_as"]), (1, None))
        self.assertIn("same_as 0 (the advert's own apply link) · 1 opened without such a link", err)

    def test_a_logo_of_arbetsformedlingen_is_an_uncertain_copy_counted_without_an_id(self):
        logo = "https://arbetsformedlingen.se/rest/employer-logo-api/api/v1/arbetsplatser/87450240/logotyper/logo.png"
        old = self.FRESH.split('maxh-4-f" src="')[1].split('"')[0]
        _, recs, err, _ = self._run({"/lediga-jobb": self.FRESH.replace(old, logo) + self._card("a2")})
        self.assertEqual([r["same_as"] for r in recs], [None, None])
        self.assertIn("uncertain: 1 of the emitted show an employer logo served by Arbetsförmedlingen", err)

    def test_one_advert_shown_under_two_cities_is_emitted_twice_and_never_merged(self):
        _, recs, _, _ = self._run({"/lediga-jobb": self._card("a1") + self._card("a2", place="Umeå", href='href="/lediga-jobb/ume%C3%A5"')})
        self.assertEqual([(r["title"], r["place"], r["same_as"]) for r in recs],
                         [("Belysningsförvaltare", "Nacka", None), ("Belysningsförvaltare", "Umeå", None)])

    def test_an_advert_past_its_swedish_closing_day_is_counted_and_its_last_day_is_open(self):
        mod = self._mod()
        pages = {"/lediga-jobb": self.FRESH, self.URL: self._ad()}
        _, recs, err, _ = self._run(pages, mod, details=1, today=datetime.date(2027, 1, 7))
        self.assertEqual(recs, [])
        self.assertIn("**0 emitted** (0 paid cards), 1 closed by their own date (set aside)", err)
        _, recs, _, _ = self._run(pages, mod, details=1, today=datetime.date(2027, 1, 6))
        self.assertEqual(len(recs), 1)
        self.assertEqual(mod.swedish_day("2026-12-15T23:13:50.449+00:00"), datetime.date(2026, 12, 16))
        self.assertEqual(mod.swedish_day("2026-06-30T21:59:59+00:00"), datetime.date(2026, 6, 30))
        self.assertIsNone(mod.swedish_day("2026-06-30"))

    def test_an_unread_page_or_advert_is_partial_and_named(self):
        pages = {"/lediga-jobb": self._card("a1") + self.PAGER.format(3), "/lediga-jobb/3": self._card("a3")}
        code, recs, err, _ = self._run(pages)
        self.assertEqual((code, [r["id"] for r in recs]), (6, ["a1", "a3"]))
        self.assertIn("page(s) 1 to 3 of 3 asked, 1 unread [2]", err)
        for body in ({}, {self.URL: "<html>no posting</html>"}):
            code, recs, err, _ = self._run({"/lediga-jobb": self.FRESH, **body}, details=1)
            self.assertEqual((code, len(recs), recs[0]["closes"]), (6, 1, None))
            self.assertIn("0 advert(s) opened, 1 unread", err)

    def test_five_unread_pages_in_a_row_stop_the_walk(self):
        code, _, err, sent = self._run({"/lediga-jobb": self._card("a1") + self.PAGER.format(716)})
        self.assertEqual((code, len(sent)), (6, 6))
        self.assertIn("stopped by 5 pages in a row unread", err)

    def test_a_changed_markup_is_a_misreading_never_an_empty_board(self):
        for page in ("<html>Hitta ditt jobb</html>", self.FRESH.replace("data-job-box-title", "data-title"),
                     self.FRESH + self._card("a2").replace("data-job-box-title", "data-title")):
            code, recs, err, _ = self._run({"/lediga-jobb": page})
            self.assertEqual((code, recs), (6, []))
            self.assertIn("a misreading, not an empty board", err)

    def test_the_gate_asks_the_rules_as_claude_user_and_a_refusal_stops(self):
        mod, asked = self._mod(gate=True), []
        mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": "/sok" not in path, "reason": "r"}
        self.assertTrue(mod.gate("https://ledigajobb.se/lediga-jobb/2")["allowed"])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            mod.gate("https://ledigajobb.se/sok?q=x")
        self.assertEqual(e.exception.code, 7)
        self.assertEqual(asked, [("ledigajobb.se", "/lediga-jobb/2", ("claude-user",)), ("ledigajobb.se", "/sok?q=x", ("claude-user",))])


if __name__ == "__main__":
    unittest.main(verbosity=2)
