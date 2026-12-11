"""Ish-bor, INTERNSG and JobTH (#2285, #2290, #2194).
No request leaves: each page is the shape read on 2026-12-10, with invented names, addresses and numbers."""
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
    """(records, stderr, exit code, addresses asked). An address outside `web` answers 404."""
    spec = importlib.util.spec_from_file_location("_three_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        return (200, web[url]) if url in web else (404, "")
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(argparse.Namespace(**{"max_age": 60, "pages": 1, **args}), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked


def posting(**k):
    return '<script type="application/ld+json">' + json.dumps({"@type": "JobPosting", **k}, ensure_ascii=False) + "</script>"


class IshBor(unittest.TestCase):
    U = "https://ish-bor.uz/ishlar"

    def _page(self, *ads, total=26):
        return f'<h1>Ishlar <span>({total})</span></h1>' + "".join(f'<h3><a href="/ishlar/id/{n}">{t}</a></h3><a href="/ishlar/id/{n}">Batafsil</a>' for n, t in ads)

    def _ad(self, title, posted="2026-12-09T10:00:00+05:00", text="Ish bor"):
        return posting(title=title, datePosted=posted, description=text, hiringOrganization={"name": "Falonchi Pistonchi"}, jobLocation={"address": {"addressLocality": "Nukus"}})

    def test_what_is_not_a_job_is_counted_and_the_account_name_is_kept_out(self):
        no = ["Ish kerak kassir", "Ищу работу няни", "Нужны средства под залог", "Нужен займ"]
        yes = ["Oshpaz kerak", "Ishchi kerak", "Кредитный специалист", "Продавец"]
        web = {self.U: self._page(*enumerate(no + yes, 1))}
        web.update({f"{self.U}/id/{n}": self._ad(t, text="Tel: +998 90 123 45 67") for n, t in enumerate(no + yes, 1)})
        got, err, code, asked = run("ishbor", web)
        self.assertEqual(([r["title"] for r in got], code, len(asked)), (yes, 0, 5))
        self.assertIn("4 that are not a job offer", err)
        self.assertIn("1 of 3 page(s) read, 8 advert(s) of the 26", err)
        self.assertEqual((got[0]["employer"], got[0]["location"], got[0]["withheld_fields"]), (None, "Nukus", ["contact:name", "telephone"]))
        self.assertNotIn("Falonchi", json.dumps(got))

    def test_sixty_days_and_a_page_seen_again(self):
        web = {self.U: self._page((1, "Oshpaz"), (2, "Haydovchi")), self.U + "?page=2": self._page((2, "Haydovchi"), (3, "Quruvchi")),
               self.U + "/id/1": self._ad("Oshpaz"), self.U + "/id/2": self._ad("Haydovchi", "2026-09-01"), self.U + "/id/3": "<p>x</p>"}
        got, err, code, _ = run("ishbor", web, pages=2)
        self.assertEqual(([r["id"] for r in got], code), (["1"], 6))
        self.assertIn("1 seen twice", err)
        self.assertIn("1 with no closing date", err)

    def test_a_list_that_does_not_read_is_not_an_empty_board(self):
        for page in ("<p>x</p>", self._page()):
            self.assertEqual(run("ishbor", {self.U: page})[::2], ([], 6))
        got, _, code, asked = run("ishbor", {self.U: self._page((1, "Oshpaz")), self.U + "/id/1": self._ad("Oshpaz")}, pages=3)
        self.assertEqual((len(got), code, [u for u in asked if "page=" in u]), (1, 6, [self.U + "?page=2"]))


class Internsg(unittest.TestCase):
    U = "https://www.internsg.com/jobs/"

    def _page(self, *ads):
        return ("<div>Showing <strong>1&ndash;20</strong> of <strong>2,400+</strong> jobs</div><a href=\"/jobs/47/#isg-top\">47</a>" + "".join(
            f'<a class="ast-row job-listing-row list-even" href="https://www.internsg.com/job/{i}/"><b>x</b>'
            + "".join(f'<span data-tooltip="{k}"></span>' for k in ("Domain of email used by this company", *kinds)) + "</a>" for i, *kinds in ads))

    def _ad(self, until):
        return posting(title="Events Intern", datePosted="2026-12-08T18:10:25+08:00", validThrough=until, description="Write to hr@example.org",
                       hiringOrganization={"name": "Example Pte Ltd"}, jobLocation={"address": {"streetAddress": "1 Example Road", "addressRegion": "Outram", "addressCountry": "SG"}},
                       baseSalary={"currency": "SGD", "value": {"unitText": "MONTH", "minValue": 800, "maxValue": 1000}})

    def test_the_badges_the_dates_and_the_street(self):
        ad = "https://www.internsg.com/job/"
        web = {self.U: self._page(("a", "Internship / Traineeship", "Part-time / Temporary"), ("b", "Internship / Traineeship"), ("c",)),
               ad + "a/": self._ad("February 9, 2027 4:00pm"), ad + "b/": self._ad("December 1, 2026 4:00pm"), ad + "c/": "<p>This position is already closed</p>"}
        got, err, code, _ = run("internsg", web)
        self.assertEqual(([r["id"] for r in got], code), (["a"], 0))
        self.assertEqual((got[0]["kinds"], got[0]["closes"], got[0]["salary_max"], got[0]["location"]), (["Internship", "Part-time"], "2027-02-09", 1000, "Outram"))
        self.assertEqual(got[0]["withheld_fields"], ["email", "premises:street"])
        self.assertNotIn("Example Road", json.dumps(got))
        self.assertIn("kinds emitted: 1 Internship, 1 Part-time", err)
        self.assertIn("2 closed by", err)
        self.assertIn("1 of 47 page(s) read, 3 advert(s) of the 2,400+", err)

    def test_the_next_page_has_its_own_address(self):
        self.assertIn(self.U + "2/", run("internsg", {self.U: self._page(("a",))}, pages=2)[3])


class Jobth(unittest.TestCase):
    def _u(self, n, cat=""):
        return f"https://www.jobth.com/searchjob2.php?typejob={cat}&city=&province=&keyword=&page={n}"

    def _page(self, *ids):
        return "".join(f'<a href="/x/{i}.html" target=_blank title="x" class="w3-large LinkVisited"><b>x</b></a><a href="/y/{i}.html?m=sbc" target=blank>y</a>'
                       for i in ids) + "<p>ตรวจสอบระบบทั้งหมดพบ 34,236 งาน.</p>"

    def _ad(self, until):
        return posting(title="พนักงานขาย", datePosted="2026-11-27T00:00:00+07:00", validThrough=until, hiringOrganization={"name": "บริษัท ตัวอย่าง จำกัด"},
                       baseSalary={"currency": "THB", "minValue": 0, "maxValue": 0}, jobLocation={"address": {"streetAddress": "ซอยตัวอย่าง 9", "addressLocality": "เมือง", "addressRegion": "ระยอง"}}
                       ) + "<p>โทร 02-001-8800</p><p>วิธีการรับสมัครงาน สมัครงาน ติดต่อ คุณตัวอย่าง รายละเอียดบริษัท ที่มาจาก JobTH.com</p>"

    def test_the_closing_day_decides_and_the_contact_is_kept_out(self):
        ad, a, b = "https://www.jobth.com/detailjob.php?gid=", "0000000001ABCDE", "0000000002ABCDE"
        web = {self._u(1): self._page(a, b), ad + a: self._ad("2027-01-28T00:00:00+07:00"), ad + b: self._ad("2026-12-01T00:00:00+07:00")}
        got, err, code, _ = run("jobth", web, category=None)
        self.assertEqual(([r["id"] for r in got], code), ([a], 0))
        self.assertEqual((got[0]["closes"], got[0]["salary_min"], got[0]["salary_currency"], got[0]["location"]), ("2027-01-28", None, None, "เมือง, ระยอง"))
        self.assertEqual(got[0]["withheld_fields"], ["contact:name", "premises:street"], "the board's own telephone, in its header, is not the advert's")
        self.assertNotIn("คุณตัวอย่าง", json.dumps(got, ensure_ascii=False))
        self.assertIn("1 of 3424 page(s) read", err)
        self.assertIn("1 closed by", err)

    def test_an_advert_without_its_closing_day_did_not_read(self):
        i = "0000000001ABCDE"
        web = {self._u(1): self._page(i), "https://www.jobth.com/detailjob.php?gid=" + i: self._ad(None)}
        self.assertEqual(run("jobth", web, category=None)[::2], ([], 6))

    def test_a_category_is_asked_for_by_its_number(self):
        self.assertEqual(run("jobth", {}, category="000008")[3], [self._u(1, "000008")])


if __name__ == "__main__":
    unittest.main()
