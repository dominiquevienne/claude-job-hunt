"""Five adapters of 2026-12-10 (#2282, #2286, #2288, #2289, #2292).
No request leaves: each page is the shape read that day, with invented names, addresses and numbers."""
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
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
TODAY = datetime.date(2026, 12, 10)


def run(name, web, /, **args):
    """(records, stderr, exit code, requests). A request outside `web` answers 404; a value that is a number is the code served."""
    spec = importlib.util.spec_from_file_location("_five_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url, form=None):
        key = url if form is None else (url, form["page"])
        asked.append(key)
        page = web.get(key, 404)
        return (page, "") if isinstance(page, int) else (200, page)
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(argparse.Namespace(**{"max_age": 60, **args}), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked


def posting(**k):
    return '<script type="application/ld+json">' + json.dumps({"@type": "JobPosting", **k}, ensure_ascii=False) + "</script>"


class Edupstairs(unittest.TestCase):
    U = "https://www.edupstairs.org/teaching-posts/"

    def _card(self, n, closes="14 Dec 2026", posted="10 Dec 2026", place="Eastern Cape · 12 Example Street"):
        end = f'<span class="sa-tp-closing-label">Closing: <strong>{closes}</strong></span>' if closes else ""
        return (f'<article class="sa-tp-vacancy-card"><span class="sa-tp-card-published">Published {posted}</span>'
                f'<h3><a href="{self.U}{n}/">Example Primary School</a></h3><div class="sa-tp-card-location">⌖ {place}</div>'
                f'<div class="sa-tp-card-description">Mathematics (Grade 8)</div><div class="sa-tp-card-tags"><span>FET Phase</span><span>2 posts</span></div>{end}</article>')

    def _web(self, one, two="", total=3):
        return {self.U: f"<p>{total} teaching posts found</p>{one}", f"{self.U}?sa_tp_page=2": two}

    def test_every_page_is_read_and_the_street_is_kept_out(self):
        got, err, code, _ = run("edupstairs", self._web(self._card(1) + self._card(2, closes="9 Dec 2026"), self._card(3, None, "1 Sep 2026")))
        self.assertEqual(([r["id"] for r in got], code), (["1"], 0))
        r = got[0]
        self.assertEqual((r["title"], r["employer"], r["location"], r["posts"], r["tags"], r["closes"]),
                         ("Mathematics (Grade 8)", "Example Primary School", "Eastern Cape", 2, ["FET Phase"], "2026-12-14"))
        self.assertEqual(r["withheld_fields"], ["premises:street"])
        self.assertNotIn("Example Street", json.dumps(got))
        self.assertIn("1 closed by the advert's own date or word, 1 with no closing date", err)

    def test_a_province_alone_withholds_nothing(self):
        got = run("edupstairs", self._web(self._card(1, place="Gauteng"), total=1))[0]
        self.assertEqual((got[0]["location"], got[0]["withheld_fields"]), ("Gauteng", []))

    def test_fewer_than_stated_is_a_part(self):
        got, _, code, asked = run("edupstairs", self._web(self._card(1)))
        self.assertEqual((len(got), code, len(asked)), (1, 6, 2))
        got, _, code, _ = run("edupstairs", self._web(self._card(1) + self._card(2), total=1))
        self.assertEqual((len(got), code), (2, 6), "more cards than the total: the two do not agree, and the run says so")

    def test_a_page_without_its_total_is_not_an_empty_board(self):
        self.assertEqual(run("edupstairs", {self.U: "<p>maintenance</p>"})[::2], ([], 6))
        self.assertEqual(run("edupstairs", {self.U: "<p>0 teaching posts found</p>"})[::2], ([], 0))


class Devnetjobsindia(unittest.TestCase):
    U = "https://devnetjobsindia.org/highlighted_jobs.aspx"

    def _web(self, *rows):
        s = 'span id="ContentPlaceHolder1_grdJobs_lbl'
        return {self.U: "".join(
            f'<{s}JobTitle_{n}">{t}</span><{s}JobCo_{n}">Example Trust</span><{s}Location_{n}">Location: Pune</span><{s}ApplyDate_{n}">Apply by: {d}</span>'
            f'<a id="ContentPlaceHolder1_grdJobs_hjJobUrl_{n}" href="https://devnetjobsindia.org/jobdescription.aspx?job_id={900 + n}">x</a>'
            for n, (t, d) in enumerate(rows))}

    def test_calls_for_proposals_are_counted_and_posts_are_emitted(self):
        calls = ["RFP - Data Collection", "RFQ_Wells in two villages", "EoI - Baseline study", "ToR for a video film", "Tender No: 4 - Ponds"]
        posts = ["Procurement Associate", "Consultant - Nutrition", "Programme Coordinator: Monitoring, Evaluat...", "Tutor"]
        got, err, code, _ = run("devnetjobsindia", self._web(*[(t, "31 Dec 2026") for t in calls + posts], ("Nurse", "9 Dec 2026")))
        self.assertEqual(([r["title"] for r in got], code), (posts, 0))
        self.assertIn("5 call(s) for proposals", err)
        self.assertIn("1 closed by", err)
        self.assertEqual([(r["title_cut"], r["consultancy"]) for r in got], [(False, False), (False, True), (True, False), (False, False)])
        self.assertEqual((got[0]["id"], got[0]["location"], got[0]["posted"], got[0]["closes"]), ("905", "Pune", None, "2026-12-31"))

    def test_a_row_without_its_date_makes_a_part(self):
        self.assertEqual(run("devnetjobsindia", self._web(("Nurse", "soon")))[::2], ([], 6))
        self.assertEqual(run("devnetjobsindia", {self.U: "<p>x</p>"})[::2], ([], 6))


class SmartjobAz(unittest.TestCase):
    H = "https://smartjob.az"

    def _web(self, **ads):
        web = {f"{self.H}/sitemap.xml": "".join(f"<url><loc>{self.H}/sitemaps/{k}/1</loc></url>" for k in ("jobs", "cvs", "companies")),
               f"{self.H}/sitemaps/jobs/1": "".join(
                   f"<url><loc>{self.H}/vakansiyalar/{k}</loc><lastmod>2026-12-0{n}T10:00:00Z</lastmod></url>" for n, k in enumerate(ads, 1))}
        web.update({f"{self.H}/vakansiyalar/{k}": v for k, v in ads.items()})
        return web

    def test_the_last_changed_first_and_never_a_cv(self):
        ad = posting(title="Aşpaz", datePosted="2026-12-01T08:00:00Z", hiringOrganization={"name": "Nümunə MMC"}, description="cv@example.org",
                     jobLocation={"address": {"addressLocality": "Bakı", "addressCountry": "AZ"}})
        got, err, code, asked = run("smartjobaz", self._web(a=ad, b=posting(title="Köhnə", datePosted="2026-09-01"), c=ad), full=False, max_adverts=2)
        self.assertEqual(([r["id"] for r in got], code), (["c"], 0))
        self.assertIn("1 with no closing date", err)
        self.assertIn("2 of 3 advert(s) read", err)
        self.assertFalse([u for u in asked if "cvs" in u or "companies" in u])
        self.assertEqual((got[0]["employer"], got[0]["location"], got[0]["posted"]), ("Nümunə MMC", "Bakı", "2026-12-01"))
        self.assertNotIn("example.org", json.dumps(got))
        self.assertTrue(got[0]["contacts_withheld"])

    def test_a_gone_advert_is_not_a_failure_and_an_unread_one_is(self):
        ad = posting(title="Aşpaz", datePosted="2026-12-01")
        self.assertEqual(run("smartjobaz", self._web(a=ad, b=410), full=True, max_adverts=2)[2], 0)
        self.assertEqual(run("smartjobaz", self._web(a=ad, b="<p>x</p>"), full=True, max_adverts=2)[2], 6)


class EjobAz(unittest.TestCase):
    U = "https://ejob.az/is-elanlari/"

    def _page(self, *ids):
        return ("<div class=\"count\">Cəmi : 61 nəticə</div><a class='to_end' href='/is-elanlari/page-3/'>x</a>"
                + "".join(f"<li><a href='/is-elani/{n}-ispolnitel/' title='x'><b>x</b></a></li>" for n in ids))

    def _ad(self, until, posted="2026-12-01"):
        return posting(title="&quot;A&quot; aşpaz", datePosted=posted, validThrough=until, hiringOrganization={"name": "&quot;Nümunə&quot; MMC"},
                       baseSalary={"currency": "AZN", "value": {"minValue": 700.0, "maxValue": 800.0}}) + "<p>Əlaqədar şəxs : Filan Filankəs Karyera</p>"

    def _web(self, ads):
        web = {self.U: self._page(1, 2), self.U + "page-2/": self._page(1, 3)}
        web.update({f"https://ejob.az/is-elani/{n}-ispolnitel/": v for n, v in ads.items()})
        return web

    def test_the_default_life_is_not_a_closing_date(self):
        got, err, code, _ = run("ejobaz", self._web({1: self._ad("2027-04-30T00:00"), 2: self._ad("2026-12-20"), 3: self._ad("2027-02-28", "2026-10-01")}), pages=2)
        self.assertEqual(([(r["id"], r["closes"]) for r in got], code), ([("1", None), ("2", "2026-12-20")], 0))
        self.assertIn("1 repeat(s) of VIP", err)
        self.assertIn("2 of 3 page(s) read, 3 advert(s) of the 61", err)
        self.assertEqual((got[0]["title"], got[0]["employer"], got[0]["salary_min"]), ('"A" aşpaz', '"Nümunə" MMC', 700.0))
        self.assertEqual(got[0]["withheld_fields"], ["contact:name"])
        self.assertNotIn("Filan", json.dumps(got, ensure_ascii=False))

    def test_an_advert_without_its_posting_makes_a_part(self):
        self.assertEqual(run("ejobaz", self._web({1: self._ad("2026-12-20"), 2: "<p>x</p>", 3: 404}), pages=2)[2], 6)
        self.assertEqual(run("ejobaz", {self.U: "<p>x</p>"}, pages=2)[::2], ([], 6))


class Phdmatch(unittest.TestCase):
    U = "https://www.phdmatch.org.tw/JobList"

    def _page(self, *cards):
        return "<span>顯示 1-10 總共 190 頁</span>" + "".join(
            f'<div class="rts__author__card x"><a href="javascript:void(0);" class="job__title h6 no-click">{t}</a>'
            f'<a href="javascript:void(0);" class="no-click">範例大學</a><a href="javascript:void(0);" class="no-click">臺北市</a>'
            f'<a href="javascript:void(0);" class="no-click">刊登日期：{d}</a><a href="/JobList/JobDetail/{n}" class="btn">x</a></div>' for n, t, d in cards)

    def _ad(self, closes="2027/01/05", title="徵聘專任助理教授一名"):
        return f"<h1>{title}</h1><ul><li>聯絡人：王範例</li><li>職缺有效日：{closes}</li></ul>"

    def _web(self, **more):
        return {self.U: self._page((1, "徵聘專任...", "2026/12/10"), (2, "講師", "2027/02/28")), (self.U + "/GetJobs", 2): self._page((3, "研究員", "2026/09/01")),
                self.U + "/JobDetail/1": self._ad(), self.U + "/JobDetail/2": self._ad("2027/02/28", "講師"), self.U + "/JobDetail/3": self._ad("", "研究員"), **more}

    def test_the_next_page_is_the_posts_the_page_itself_loads(self):
        got, err, code, asked = run("phdmatch", self._web(), pages=2)
        self.assertEqual(asked[:2], [self.U, (self.U + "/GetJobs", 2)])
        self.assertEqual(([(r["id"], r["title"], r["posted"], r["posted_as_written"], r["closes"]) for r in got], code),
                         ([("1", "徵聘專任助理教授一名", "2026-12-10", "2026/12/10", "2027-01-05"), ("2", "講師", None, "2027/02/28", "2027-02-28")], 0))
        self.assertIn("188 page(s) not read", err)
        self.assertIn("1 with no closing date", err)
        self.assertEqual(got[0]["withheld_fields"], ["contact:name"])
        self.assertNotIn("王範例", json.dumps(got, ensure_ascii=False))

    def test_a_next_page_without_posts_stops_the_list(self):
        got, err, code, asked = run("phdmatch", {**self._web(), (self.U + "/GetJobs", 2): "<p>x</p>"}, pages=5)
        self.assertEqual((len(got), code, [x for x in asked if isinstance(x, tuple)]), (2, 6, [(self.U + "/GetJobs", 2)]))
        self.assertIn("the pages after it were not asked", err)


if __name__ == "__main__":
    unittest.main()
