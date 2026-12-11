"""Four adapters of 2026-12-10 (#2136, #2170, #2174, #2177).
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


def load(name):
    spec = importlib.util.spec_from_file_location("_six_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def captured(fn):
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn()
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code


def run(mod, web, /, **args):
    """(records, stderr, exit code, addresses asked). An address outside `web` answers 404 and is listed."""
    asked = []

    def get(url):
        asked.append(url)
        page = web.get(url)
        return (200, page) if page is not None else (404, "")
    return (*captured(lambda: mod.cmd_list(argparse.Namespace(**{"max_age": 60, **args}), get=get, today=TODAY)), asked)


def posting(**k):
    return '<script type="application/ld+json">' + json.dumps({"@type": "JobPosting", **k}, ensure_ascii=False) + "</script>"


class SpaReadsItsPagerAndNotItsSentence(unittest.TestCase):
    U = "https://spa.gov.my/informasi/iklan-kerjaya"
    NONE = "<p>Tiada iklan kerjaya buat masa ini.</p>"

    def _page(self, title=None, posts=4, day="16 Disember 2026", pager=0):
        notice = (f'<h3 class="el-title uk-margin-top">{title}</h3>  <div class="el-content uk-panel"><p><span>ARKIB CONTOH</span></p>'
                  f"<p>Kumpulan: Pengurusan</p><p>Kekosongan : {posts}</p><p>Simpanan: 1,020</p>"
                  f"<p>Tarikh tutup permohonan : {day} (Rabu) jam 11.59 malam.</p></div>") if title else ""
        return ('<h3 class="el-title">Rakan</h3><div class="el-content"><p>MYFutureJobs</p></div>' + notice + self.NONE
                + "".join(f'<a href="/informasi/iklan-kerjaya?start={n}">x</a>' for n in range(1, pager)))

    def test_a_live_notice_above_the_sentence_is_read(self):
        web = {self.U: self._page("PEGAWAI A", pager=3), self.U + "?start=1": self._page("PEGAWAI B", 850, "10 Disember 2026", 3),
               self.U + "?start=2": self._page("PEGAWAI C", 2, "9 Disember 2026", 3)}
        rows, err, code, asked = run(load("spamy"), web)
        self.assertEqual((code, [r["title"] for r in rows]), (0, ["PEGAWAI A", "PEGAWAI B"]))
        self.assertEqual((rows[0]["employer"], rows[0]["posts"], rows[0]["reserve"], rows[0]["closes"]), ("ARKIB CONTOH", 4, 1020, "2026-12-16"))
        self.assertIn("the pager states 3: **2 emitted** for 854 posts", err)
        self.assertIn("1 closed", err)
        self.assertEqual(len(asked), 3)

    def test_the_sentence_alone_is_the_commissions_zero(self):
        rows, err, code, _ = run(load("spamy"), {self.U: self._page()})
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("0 notices", err)

    def test_a_page_that_says_nothing_is_not_a_zero(self):
        _, err, code, _ = run(load("spamy"), {self.U: "<html>maintenance</html>"})
        self.assertEqual(code, 6)
        self.assertIn("not an empty board", err)

    def test_a_missing_page_of_the_pager_is_said(self):
        rows, err, code, _ = run(load("spamy"), {self.U: self._page("PEGAWAI A", pager=2)})
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("1 notice(s) read against 2 stated", err)


class GraReadsTheClosingDateInTheText(unittest.TestCase):
    U = "https://gra.gov.gy/careers/"

    def _web(self, *adverts):
        web = {self.U: '<a href="https://gra.gov.gy/careers/feed/">f</a>' + "".join(f'<a href="{self.U}{s}/">x</a>' * 2 for s, _, _ in adverts)}
        for s, posted, text in adverts:
            web[f"{self.U}{s}/"] = posting(title=s.title(), datePosted=posted, description=f"<p>{text}</p>")
        return web

    def test_open_closed_and_old(self):
        rows, err, code, asked = run(load("gragy"), self._web(
            ("clerk", "2026-11-27", "CVs to hr@example.gy no later than December 14, 2026 @ 15:00 hours"),
            ("driver", "2026-11-27", "CVs no later than December 9, 2026"), ("guard", "2026-09-01", "Apply in person.")))
        self.assertEqual((code, [(r["title"], r["closes"]) for r in rows]), (0, [("Clerk", "2026-12-14")]))
        self.assertIn("1 closed by the advert's own date or word, 1 with no closing date", err)
        self.assertEqual(len(asked), 4)
        self.assertNotIn("example.gy", json.dumps(rows))
        self.assertEqual((rows[0]["withheld_fields"], rows[0]["contacts_withheld"]), (["email"], True))

    def test_no_opening_is_not_called_empty(self):
        _, err, code, _ = run(load("gragy"), {self.U: "<h1>Careers</h1>"})
        self.assertEqual(code, 6)
        self.assertIn("not an empty board", err)


class BdGovtJobKeepsEveryClosingDay(unittest.TestCase):
    U = "https://bdgovtjob.net/?deadline=active_deadline"
    P2 = "https://bdgovtjob.net/page/2/?deadline=active_deadline"

    def _card(self, slug, title, days, n="৩৫"):
        return (f'<article id="p"><span class="bdg-card-cat">সরকারি চাকরি</span><h2 class="bdg-card-title"><a href="https://bdgovtjob.net/{slug}/" '
                f'rel="bookmark">{title}</a></h2><div data-days="{days}"></div><time datetime="2026-12-01T14:49:55+00:00">x</time>'
                f'<span data-d="1" data-n="{n}"></span></article>')

    def test_the_last_day_decides_and_all_are_kept(self):
        web = {self.U: self._card("dc-a", "৩৫ পদে নমুনা কার্যালয় নিয়োগ বিজ্ঞপ্তি ২০২৬", "20261208T1700,20270105,20261221T1600")
               + f'<a class="page-numbers" href="{self.P2}">2</a>',
               self.P2: self._card("dc-b", "MIST Job Circular 2026 নমুনা নিয়োগ ২০২৬", "20261209", "অনির্দিষ্ট")
               + self._card("dc-c", "নমুনা ব্যাংক নিয়োগ বিজ্ঞপ্তি", "20261210", "অনির্দিষ্ট") + self._card("dc-a", "x", "20270105")}
        rows, err, code, asked = run(load("bdgovtjob"), web, pages=40)
        self.assertEqual((code, asked, [r["id"] for r in rows]), (0, [self.U, self.P2], ["dc-a", "dc-c"]))
        self.assertEqual((rows[0]["closes"], rows[0]["closing_days"], rows[0]["posts"]),
                         ("2027-01-05", ["2026-12-08", "2026-12-21", "2027-01-05"], 35))
        self.assertEqual((rows[0]["employer"], rows[1]["employer"], rows[1]["posts"]), ("নমুনা কার্যালয়", "নমুনা ব্যাংক", None))
        self.assertEqual(rows[0]["ledger_id"], "bdgovtjob:dc-a:2027-01-05")
        self.assertIn("2 of 2 page(s)", err)
        self.assertIn("1 seen twice", err)

    def test_the_employer_is_null_when_the_title_hides_it(self):
        self.assertIsNone(load("bdgovtjob").institution("MIST Job Circular 2026 নমুনা নিয়োগ ২০২৬"))

    def test_a_page_that_fails_is_said(self):
        web = {self.U: self._card("dc-a", "ক নিয়োগ", "20270105") + f'<a href="{self.P2}">2</a>'}
        rows, err, code, _ = run(load("bdgovtjob"), web, pages=40)
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("page 2 (HTTP 404)", err)
        self.assertEqual(run(load("bdgovtjob"), {}, pages=40)[2], 6)


class KitaLulusOpensEachAdvertForItsDates(unittest.TestCase):
    L = "https://www.kitalulus.com/lowongan"

    def _row(self, slug, company="PT Contoh", **k):
        return {"slug": slug, "positionName": slug.title(), "isClosed": False, "isHighlighted": True, "salaryLowerBound": 0,
                "salaryUpperBound": 3500000, "typeStr": "Full-Time", "company": {"name": company}, "city": {"name": "Kota Bogor"},
                "province": {"name": "Jawa Barat"}, **k}

    def _list(self, *rows):
        data = json.dumps('5:["x",{"vacancies":{"list":' + json.dumps(list(rows)) + ',"__typename":"V"}}]')
        cut = data.index("positionName") - 2                  # the site cuts its data anywhere
        return "".join(f"<script>self.__next_f.push([1,{p}])</script>" for p in (data[:cut] + '"', '"' + data[cut:]))

    def test_the_first_page(self):
        a = self.L + "/detail/"
        web = {self.L: self._list(self._row("sales"), self._row("gone"), self._row("shut", isClosed=True), self._row("late"),
                                  self._row("task", "Misi Seru - KitaLulus")),
               a + "sales": posting(datePosted="2026-12-09T03:00:10.000Z", validThrough="2026-12-23T17:00:00.000Z", description="WA 0812-3456-7890"),
               a + "gone": "<p>Lowongan ini tidak lagi menerima lamaran baru</p>",
               a + "late": posting(datePosted="2026-11-01", validThrough="2026-12-09T17:00:00.000Z", description="x")}
        rows, err, code, asked = run(load("kitalulus"), web, places=[], all=False)
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["sales"]))
        r = rows[0]
        self.assertEqual((r["posted"], r["closes"], r["location"], r["salary_min"], r["salary_max"], r["promoted"]),
                         ("2026-12-09", "2026-12-23", "Kota Bogor, Jawa Barat", None, 3500000, True))
        self.assertEqual(r["withheld_fields"], ["telephone"])
        self.assertNotIn("3456", json.dumps(rows))
        self.assertEqual(asked, [self.L, a + "sales", a + "gone", a + "late"])
        self.assertIn("1 «Misi Seru» task(s) set aside", err)
        self.assertIn("3 closed", err)

    def test_an_advert_without_its_data_is_a_failure_and_not_a_closure(self):
        rows, err, code, _ = run(load("kitalulus"), {self.L: self._list(self._row("sales")), self.L + "/detail/sales": "<p>x</p>"}, places=[], all=False)
        self.assertEqual((rows, code), ([], 6))
        self.assertIn("sales (HTTP 200)", err)

    def test_a_province_is_asked_by_the_sites_own_address(self):
        m, p = load("kitalulus"), self.L + "/in-provinsi-bali"
        web = {m.PROVINCES: f"<urlset><url><loc>{p}</loc></url></urlset>", p: self._list(self._row("task", "Misi Seru"))}
        self.assertEqual(run(m, web, places=["bali"], all=False)[3], [m.PROVINCES, p])
        self.assertEqual(run(m, web, places=["atlantis"], all=False)[2:], (2, [m.PROVINCES]))


if __name__ == "__main__":
    unittest.main()
