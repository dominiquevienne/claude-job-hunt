"""Closed adverts and old undated ones never leave as open (#2166, #2167). SYNTHETIC adverts in the live shapes; today is injected."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TODAY = datetime.date(2026, 12, 10)
YESTERDAY, TOMORROW = "2026-12-09", "2026-12-11"
DAY_60, DAY_61 = "2026-10-11", "2026-10-10"


def load(name):
    spec = importlib.util.spec_from_file_location("_dates_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


class _Runs(unittest.TestCase):
    def run_cmd(self, fn, **ns):
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                fn(argparse.Namespace(**ns), today=TODAY)
            except SystemExit as e:
                code = e.code
        if "**0 open today**" in err.getvalue():          # the sentence `checked_run.py` reads, with its count
            self.assertRegex(err.getvalue(), r"(?<!\d)0 open today among the [1-9]\d* read\b")
        return [json.loads(l) for l in out.getvalue().splitlines() if l.startswith("{")], err.getvalue(), code


class MotravaySetsAsideTheAdsPastTheirOwnPage(_Runs):
    U = "00000000-0000-4000-8000-%012d"

    def run_jobs(self, untils, posted="12/1/2026", employer="Essai Ltd", **ns):
        mod = load("motravay")
        cards = "".join(f'<a data-testid="job-card-{self.U % i}" class="x" href="/jobs/MOT/{i}-poste"><h3>Poste {i}</h3>'
                        f'<span class="ml-auto"> {posted} </span></a>' for i, _ in enumerate(untils))

        def get(url):
            if url == mod.LIST:
                return 200, cards + f"<p>{len(untils)} results</p>"
            until = untils[int(re.search(r"/(\d+)-poste", url).group(1))]
            jp = {"@type": "JobPosting", "hiringOrganization": {"name": employer}}
            if until:
                jp["validThrough"] = until + "T07:16:37.453456+00:00"
            return 200, f'<script type="application/ld+json">{json.dumps(jp)}</script>'
        mod.get = get
        mod.robots_verdict = lambda host: {"sweep": True, "reason": ""}
        return self.run_cmd(mod.cmd_jobs, **dict({"limit": None, "details": True, "max_age": 60}, **ns))

    def test_past_is_counted_the_last_day_is_open_and_an_undated_one_is_emitted(self):
        rows, err, code = self.run_jobs([YESTERDAY, "2026-12-10", TOMORROW, None])
        self.assertEqual(([r["title"] for r in rows], code), (["Poste 1", "Poste 2", "Poste 3"], 0), err)
        self.assertIn("3 emitted of 4 card(s) read", err)
        self.assertIn("1 closed by the advert's own date", err)

    def test_a_list_wholly_past_says_why_it_is_zero_and_is_not_a_failure(self):
        rows, err, code = self.run_jobs([YESTERDAY, "2026-12-06"])
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("**0 open today** (the board's state, not a failure): 0 emitted of 2 card(s) read", err)
        self.assertIn("2 closed by the advert's own date", err)

    def test_an_ad_without_an_employer_is_still_judged_on_its_date(self):
        rows, _e, _c = self.run_jobs([YESTERDAY, TOMORROW], employer=None)
        self.assertEqual([r["title"] for r in rows], ["Poste 1"])

    def test_without_the_ad_pages_the_run_says_that_no_date_was_read(self):
        rows, err, _c = self.run_jobs([YESTERDAY], details=False)
        self.assertEqual(len(rows), 1)
        self.assertIn("a closed ad may be among them", err)


class TimorWorkListsOnlyWhatIsNotPast(_Runs):
    def run_listing(self, rows, **ns):
        mod = load("timorwork")
        mod.get = lambda url: (200, "page")
        seen = []

        def parse(body, today=None):
            seen.append(today)
            return [{"id": i, "closes": c, "expired": mod._expired(c, today)} for i, c in rows], []
        mod.parse_listing = parse
        got = self.run_cmd(mod.cmd_listing, **dict({"limit": None}, **ns))
        self.assertEqual(seen, [TODAY])
        return got

    def test_past_is_counted_the_last_day_is_open_and_an_unreadable_one_is_emitted(self):
        rows, err, _c = self.run_listing([("a", YESTERDAY), ("b", "2026-12-10"), ("c", None), ("d", TOMORROW)])
        self.assertEqual([(r["id"], r["expired"]) for r in rows], [("b", False), ("c", None), ("d", False)])
        self.assertIn("1 past and set aside, 1 whose deadline could not be read — emitted, and NOT counted as live", err)

    def test_the_limit_counts_live_vacancies(self):
        rows, err, _c = self.run_listing([("a", YESTERDAY), ("b", TOMORROW), ("c", TOMORROW)], limit=1)
        self.assertEqual([r["id"] for r in rows], ["b"])
        self.assertIn("1 printed under --limit", err)

    def test_a_front_wholly_past_is_a_state(self):
        rows, err, code = self.run_listing([("a", YESTERDAY)])
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("**0 open today**", err)


class TheGambiasCommissionKeepsAPastNotice(_Runs):
    def run_jobs(self, closes):
        mod = load("pscgambia")
        page = '<span class="ekit-accordion-title">Essai</span>' + "".join(
            f"<p>VACANCY ANNOUNCEMENT</p><p>JOB TITLE: Post {i}</p><p>Uploaded {c} before 11:59 GMT.</p>" for i, c in enumerate(closes))
        mod.fetch = lambda url: (200, page)
        return self.run_cmd(mod.cmd_jobs)

    def test_past_is_counted_the_last_day_is_open_and_an_unreadable_one_is_emitted(self):
        rows, err, code = self.run_jobs(["no later than 9th December, 2026", "no later than 10th December, 2026", "soon"])
        self.assertEqual(([(r["title"], r["closes"]) for r in rows], code), ([("Post 1", "2026-12-10"), ("Post 2", None)], 0))
        self.assertIn("3 announcement(s) on the page; 2 emitted, 1 set aside past their own closing date, 1 emitted without a readable one", err)

    def test_a_page_wholly_past_is_a_state_and_not_a_broken_page(self):
        rows, err, code = self.run_jobs(["no later than 30th October, 2026"])
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("**0 open today**", err)


class MyanmarsPortalKeepsItsClosedNotices(_Runs):
    ID = "com_liferay_asset_publisher_web_portlet_AssetPublisherPortlet_INSTANCE_idasset460"

    def run_jobs(self, closings, untitled=0, **ns):
        mod = load("myanmargov")
        cards = "".join('<div class="col-md-12 smallcardstyle"><div class="col-md-10">'
                        f'<a href="/d/{i}.pdf"><h2 class="fontsize18">Notice {i}</h2></a>'
                        f'<p><span class="graycolor">Closing Date::</span><span class="blueColor1">{c}</span></p></div></div>'
                        for i, c in enumerate(closings))
        cards += '<div class="col-md-12 smallcardstyle"><div class="col-md-10"><p>x</p></div></div>' * untitled
        page = (f'<h4>Job &amp; Vacancy - <span class="blueColor">{len(closings)} items</span></h4>{cards}</section>'
                f'<a href="https://myanmar.gov.mm/vacancies?p_p_id={self.ID}&_{self.ID}_delta=10&_{self.ID}_cur=2">2</a>')
        mod.request = lambda url: (200, page)
        return self.run_cmd(mod.cmd_jobs, **dict({"lang": "en", "closing_after": None, "country_code": None, "max_pages": 0}, **ns))

    def test_past_is_counted_the_last_day_is_open_and_an_unreadable_one_is_emitted(self):
        rows, err, _c = self.run_jobs(["December 09, 2026", "December 10, 2026", "soon"])
        self.assertEqual([r["title"] for r in rows], ["Notice 1", "Notice 2"], err)
        self.assertIn("2 emitted; 1 set aside, their own closing date before 2026-12-10 (UTC); 1 without a readable closing date, emitted", err)

    def test_all_past_is_a_state(self):
        rows, err, code = self.run_jobs(["December 02, 2026"])
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("**0 open today**; 1 set aside", err)

    def test_all_past_beside_a_card_not_read_is_not_said_to_be_nothing_open(self):
        rows, err, _c = self.run_jobs(["December 02, 2026"], untitled=1)
        self.assertEqual(rows, [])
        self.assertNotIn("0 open today", err)
        self.assertIn("1 card(s) carried no address or no title", err)

    def test_closing_after_moves_the_limit_and_the_closed_ones_are_said(self):
        rows, err, _c = self.run_jobs(["December 02, 2026", "June 25, 2018"], closing_after="2026-12-01")
        self.assertEqual([r["title"] for r in rows], ["Notice 0"])
        self.assertIn("1 emitted (1 dropped by --closing-after", err)
        self.assertIn("1 of the emitted entries state a closing date before 2026-12-10 (UTC), as --closing-after 2026-12-01 asks", err)


class AnArchiveWithoutAClosingDateIsCutAtSixtyDays(_Runs):
    """The five boards that write no closing date: one day inside the limit, one outside, one undated."""

    DAYS = (DAY_60, DAY_61, None)

    def check(self, rows, err, key="id"):
        self.assertEqual([r[key] for r in rows], ["0", "2"], err)
        self.assertIn("1 with no closing date and posted more than 60 days ago", err)
        self.assertIn("1 emitted with neither date", err)

    def vagaservisu(self, days, **ns):
        mod = load("vagaservisu")
        feed = {"openSearch$totalResults": {"$t": str(len(days))}, "entry": [
            {"id": {"$t": f"tag:x.post-{i}"}, "title": {"$t": "Vaga Servisu - Essai"}, "updated": {"$t": TOMORROW},
             **({"published": {"$t": d + "T09:00:00.000+09:00"}} if d else {}), "content": {"$t": "x"}} for i, d in enumerate(days)]}
        mod.feed = lambda url: feed
        return self.run_cmd(mod.cmd_list, **dict({"pages": None, "kind": None, "max_age": 60}, **ns))

    def tumomopegas(self, days, **ns):
        mod = load("tumomopegas")
        mod.request = lambda url: (200, f"<b>{len(days)} Empleos</b>")
        mod.cards = lambda body: [{"id": str(i), "posted": d} for i, d in enumerate(days)]
        return self.run_cmd(mod.cmd_list, **dict({"pages": None, "max_age": 60}, **ns))

    def turkmenportal(self, days, **ns):
        mod = load("turkmenportal")
        mod.get, mod.payload = (lambda url: (200, "x")), (lambda body: body)
        mod.models = lambda pl: [{"id": str(i), "title": "Essai", "date": d and d + "T13:25:31.000Z", "updated_date": TOMORROW} for i, d in enumerate(days)]
        return self.run_cmd(mod.cmd_list, **dict({"limit": None, "locale": None, "max_age": 60}, **ns))

    def timorlestegov(self, days, **ns):
        mod = load("timorlestegov")
        mod.request = lambda url: (200, "docs_details" if "page=" not in url else "")
        mod.entries_of = lambda body: [(str(i), {"title": "Essai", "date": d}) for i, d in enumerate(days)] if body else []
        return self.run_cmd(mod.cmd_jobs, **dict({"lang": "en", "country_code": None, "max_pages": 0, "max_age": 60}, **ns))

    def swissdevjobs(self, days, **ns):
        mod = load("swissdevjobs")
        mod.fetch_board = lambda: [{"_id": str(i), "name": "Essai", "activeFrom": d and d + "T00:00:00.000+01:00"} for i, d in enumerate(days)]
        return self.run_cmd(mod.cmd_list, **{**dict.fromkeys(("near", "radius_km", "search", "tech", "city", "remote", "seniority", "salary_min",
                                                              "posted_within_days", "with_description")), "max_age": 60, **ns})

    BOARDS = ("vagaservisu", "tumomopegas", "turkmenportal", "timorlestegov", "swissdevjobs")

    def test_the_sixtieth_day_is_open_the_next_is_counted_and_an_undated_one_is_emitted(self):
        for b in self.BOARDS:
            with self.subTest(b):
                rows, err, code = getattr(self, b)(self.DAYS)
                self.check(rows, err)
                self.assertEqual(code, 0)

    def test_max_age_widens_the_window(self):
        for b in self.BOARDS:
            with self.subTest(b):
                self.assertEqual(len(getattr(self, b)(self.DAYS, max_age=61)[0]), 3)

    def test_a_board_wholly_old_says_why_it_is_zero(self):
        for b in self.BOARDS[:4]:
            with self.subTest(b):
                rows, err, code = getattr(self, b)(("2022-07-12",))
                self.assertEqual((rows, code), ([], 0))
                self.assertIn("**0 open today**", err)

    def test_tumomopegas_judges_its_shortfall_on_what_it_read(self):
        _r, err, _c = self.tumomopegas(self.DAYS)
        self.assertIn("2 emitted of 3 read from 1 page(s), the site states 3 — equal.", err)

    def test_the_kind_asked_is_counted_apart_from_the_age(self):
        rows, err, _c = self.vagaservisu(self.DAYS, kind="scholarship")
        self.assertEqual(rows, [])
        self.assertNotIn("0 open today", err)
        self.assertIn("0 with no closing date and posted more than 60 days ago", err)

    def test_swissdevjobs_own_limit_replaces_ours(self):
        mod = load("swissdevjobs")
        real = datetime.date.today()
        mod.fetch_board = lambda: [{"_id": str(n), "name": "Essai", "activeFrom": (real - datetime.timedelta(days=n)).isoformat()} for n in (10, 80, 100)]
        rows, err, _c = self.run_cmd(mod.cmd_list, **dict(dict.fromkeys(("near", "radius_km", "search", "tech", "city", "remote", "seniority", "salary_min",
                                                                         "with_description")), max_age=60, posted_within_days=90))
        self.assertEqual([r["id"] for r in rows], ["10", "80"])
        self.assertNotIn("set aside", err)


class SociumJobKeepsAFutureDeadlineWhateverItsAge(_Runs):
    def run_search(self, ads, **ns):
        mod = load("sociumjob")
        mod.read_sitemap = lambda: ([(str(i), f"https://sociumjob.com/jobs/x-{i}", None) for i, _ in enumerate(ads)], len(ads))
        mod.fetch = lambda url: (200, url.rsplit("-", 1)[1])
        mod.record = lambda slug, url, lastmod, page: {"id": slug, "title": "Essai", "posted": ads[int(slug)][0], "closes": ads[int(slug)][1]}
        return self.run_cmd(mod.cmd_search, **dict({"since": None, "limit": None, "with_expired": False, "max_age": 60}, **ns))

    ADS = ((DAY_60, None), (DAY_61, None), (None, None), ("2024-01-01", TOMORROW), ("2026-12-01", YESTERDAY), ("2024-01-01", "2026-12-10"))

    def test_each_side_of_both_limits(self):
        rows, err, code = self.run_search(self.ADS)
        self.assertEqual(([r["id"] for r in rows], code), (["0", "2", "3", "5"], 0))
        self.assertIn("4 emitted, 1 past their validThrough (skipped), 2 with no validThrough (state unknown, emitted), 1 without one and older than --max-age 60 days", err)

    def test_with_expired_brings_back_the_closed_one_only(self):
        rows, _e, _c = self.run_search(self.ADS, with_expired=True)
        self.assertEqual([(r["id"], r.get("expired")) for r in rows], [("0", None), ("2", None), ("3", None), ("4", True), ("5", None)])

    def test_all_old_is_a_state_and_not_a_broken_run(self):
        rows, err, code = self.run_search(((DAY_61, None),))
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("**0 open today**", err)


if __name__ == "__main__":
    unittest.main()
