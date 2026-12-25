"""loker_id.py reads Loker.id's job list from pages saved in the user's own browser (#2228).

`fixtures/loker-id-list.html` is CUT from the page the owner saved on 2026-12-24 (173 129 B, md5 4d8fb3d4…): the count
(«12.945 lowongan»), ten of its 21 cards chosen for their shapes (a range, a single figure and a decimal in the pay, no
pay, «Hybrid», «Remote», «Part Time», «Kontrak», «Baru» and not), and the pager. SCRUBBED: every `<img>` (logos), every
`<button>` (the save and «not interested» controls), every `<svg>` and tooltip; one card left out because its employer
names a person. No script, search form, account menu, session or tracking was copied.
`test_the_fixture_carries_nothing_personal` holds it.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
FIXTURE = os.path.join(HERE, "fixtures", "loker-id-list.html")


def load():
    spec = importlib.util.spec_from_file_location("_t2228_lo", os.path.join(SCRIPTS, "loker_id.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
PAGE = open(FIXTURE, encoding="utf-8").read()
FIRST = "15902224"


def run(files):
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(from_files=files))
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue()


def one(test, body):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(body)
    test.addCleanup(os.unlink, f.name)
    return f.name


def card(ident=FIRST):
    m = re.search(r'<article class="card\b[^>]*data-id="%s".*?</article>' % ident, PAGE, re.S)
    return m.group(0)


def swap(test, old, new, ident=FIRST):
    c = card(ident)
    test.assertIn(old, c)
    body = PAGE.replace(c, c.replace(old, new, 1), 1)
    test.assertNotEqual(body, PAGE)
    return one(test, body)


class TheFixture(unittest.TestCase):

    def test_the_fixture_carries_nothing_personal(self):
        for pat in (r"<img", r"<button", r"<svg", r"<script", r"<form", r"<input", r"session", r"token", r"csrf",
                    r"whatsapp", r"[a-z0-9._-]+@[a-z0-9-]+\.", r"\+62", r"\b08\d{8,11}\b", r"_files/", r"Erika"):
            self.assertIsNone(re.search(pat, PAGE, re.I), pat)
        self.assertEqual(len(re.findall(r"<article\b", PAGE)), 10)


class TheRoute(unittest.TestCase):

    def test_without_saved_pages_nothing_is_sent_and_the_route_is_named(self):
        code, rows, err = run(None)
        self.assertEqual((code, rows), (9, []))
        for said in ("NOT READ", "BROWSER ROUTE: open https://www.loker.id/cari-lowongan-kerja",
                     "lifts by itself is waited out (Q75)", "a box or a click stops the reading",
                     "nothing is clicked for them", "NOT an empty board"):
            self.assertIn(said, err)
        with open(os.path.join(SCRIPTS, "loker_id.py"), encoding="utf-8") as fh:
            src = fh.read()
        for client in ("urllib", "_gated", "http.client", "requests", "socket"):
            self.assertNotIn(client, src)                  # no request can leave this script


class TheCards(unittest.TestCase):

    def test_the_saved_page_reads_against_its_count_and_names_the_next(self):
        code, rows, err = run([FIXTURE])
        self.assertEqual(code, 0, err)
        self.assertEqual((len(rows), len({r["id"] for r in rows})), (10, 10))
        self.assertIn("10 job(s) read from 1 saved page(s), against 12945 stated by the page", err)
        self.assertIn("pager links the next one: https://www.loker.id/cari-lowongan-kerja/page/2", err)
        for r in rows:
            for k in M.RUN_CONTRACT["fields"]:
                self.assertTrue(r[k], (k, r["id"]))
            self.assertTrue(M.ADDRESS.fullmatch(r["url"]), r["url"])
            self.assertEqual(r["ledger_id"], "loker-id:" + r["id"])
            self.assertTrue(r["promoted"])

    def test_the_fields(self):
        _, rows, _ = run([FIXTURE])
        by = {r["id"]: r for r in rows}
        r = by[FIRST]
        self.assertEqual((r["title"], r["employer"], r["location"], r["contract"], r["level"], r["field"],
                          r["salary"], r["salary_min"], r["salary_max"], r["salary_currency"], r["posted_local"],
                          r["posted_ago"], r["new"], r["work_mode"], r["remote"]),
                         ("Personal Assistant", "PT Integritas Cipta sentosa", "Jakarta Barat", "Full Time",
                          "Junior / Entry Level", "Asisten Pribadi & Sekretaris", "Rp 5 - 7 Juta", 5_000_000,
                          7_000_000, "IDR", "2026-12-24T16:31:52", "5 jam yang lalu", True, None, False))
        self.assertEqual(r["url"], "https://www.loker.id/administrasi/asisten-pribadi/"
                                   "personal-assistant-pt-integritas-cipta-sentosa-jakarta-barat-3.html")
        hybrid = by["15902187"]
        self.assertEqual((hybrid["work_mode"], hybrid["contract"], hybrid["level"], hybrid["salary_min"]),
                         ("Hybrid", "Kontrak", "Staff / Officer", 5_700_000))
        remote = by["15902162"]
        self.assertEqual((remote["location"], remote["remote"], remote["contract"], remote["salary_min"],
                          remote["salary_max"]), ("Remote", True, "Part Time", 7_000_000, 7_000_000))
        unpaid = by["15901903"]
        self.assertEqual((unpaid["salary"], unpaid["salary_min"], unpaid["salary_currency"], unpaid["new"],
                          unpaid["posted_ago"]), (None, None, None, False, "6 hari yang lalu"))
        self.assertEqual(sum(r["new"] for r in rows), 7)
        self.assertEqual(sum(r["work_mode"] == "Hybrid" for r in rows), 2)

    def test_pay(self):
        P = M.pay
        self.assertEqual(P("Rp 5 - 7 Juta"), (5_000_000, 7_000_000))
        self.assertEqual(P("Rp 5.7 - 7 Juta"), (5_700_000, 7_000_000))
        self.assertEqual(P("Rp 1 - 1.25 Juta"), (1_000_000, 1_250_000))
        self.assertEqual(P("Rp 7 Juta"), (7_000_000, 7_000_000))
        self.assertEqual(P(" Rp  15 - 25 Juta "), (15_000_000, 25_000_000))
        for bad in ("", "Rp 500 Ribu", "Rp 5,7 - 7 Juta", "5 - 7 Juta", "Rp 5 - 7 juta", "Rp x Juta", "Rp 5.755 Juta"):
            self.assertEqual(P(bad), (None, None), bad)


class Broken(unittest.TestCase):

    def test_a_card_whose_link_is_elsewhere_or_disagrees_with_its_overlay_does_not_count(self):
        url = re.search(r'<a class="w-fit"[^>]*href="([^"]+)"', card()).group(1)
        for bad in (url.replace("https://www.loker.id", "https://evil.example"), url.replace("https://", "http://"),
                    url.replace(".html", ".htm"), url.replace("/asisten-pribadi/", "/")):
            body = PAGE.replace('href="%s"><h3' % url, 'href="%s"><h3' % bad, 1)
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 9), bad)
            self.assertIn("1 card(s) did not read", err)
        body = PAGE.replace('inset-0 opacity-0" aria-label="Lihat detail pekerjaan Personal Assistant" '
                            'data-discover="true" href="%s"' % url,
                            'inset-0 opacity-0" aria-label="Lihat detail pekerjaan Personal Assistant" '
                            'data-discover="true" href="%s"' % url.replace("-3.html", "-4.html"), 1)
        self.assertNotEqual(body, PAGE)
        self.assertEqual(run([one(self, body)])[:2][0], 6)

    def test_both_links_elsewhere_and_agreeing_still_do_not_count(self):
        url = re.search(r'<a class="w-fit"[^>]*href="([^"]+)"', card()).group(1)
        for bad in (url.replace("https://www.loker.id", "https://evil.example"), url.replace(".html", ".htm")):
            body = PAGE.replace('href="%s"' % url, 'href="%s"' % bad)
            self.assertEqual(body.count('href="%s"' % bad), 2)          # the title link and the overlay, both
            code, rows, _ = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 9), bad)

    def test_a_contract_the_place_does_not_repeat_does_not_count(self):
        code, rows, err = run([swap(self, "> · Full Time</span>", "> · Kontrak</span>")])
        self.assertEqual((code, len(rows)), (6, 9))

    def test_a_card_without_employer_place_title_or_contract_badges_does_not_count(self):
        c = card()
        for pat in (M.EMPLOYER, M.PLACE, M.TITLE):
            body = PAGE.replace(c, pat.sub("", c, count=1), 1)
            self.assertNotEqual(body, PAGE)
            code, rows, _ = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 9), pat.pattern)
        badges = M.BADGE.findall(c)
        body = PAGE.replace(c, c.replace('>%s</span>' % badges[-1], ">", 1), 1)   # one badge too few: the order shifts
        self.assertEqual(run([one(self, body)])[0], 6)

    def test_one_badge_too_many_does_not_count(self):
        code, rows, _ = run([swap(self, '<span class="badge badge-small lg:group-hover:bg-secondary-100">Full Time',
                                  '<span class="badge badge-small lg:group-hover:bg-secondary-100">Hybrid</span>'
                                  '<span class="badge badge-small lg:group-hover:bg-secondary-100">WFO</span>'
                                  '<span class="badge badge-small lg:group-hover:bg-secondary-100">Full Time')])
        self.assertEqual((code, len(rows)), (6, 9))

    def test_a_card_not_promoted_reads_its_badges_all_the_same(self):
        _, rows, _ = run([swap(self, '<span class="inline-flex items-center gap-x-1.5 py-1.5 px-3 rounded-md text-xs '
                                     'font-medium bg-red-500 text-white">Prioritas</span>', "")])
        r = [r for r in rows if r["id"] == FIRST][0]
        self.assertEqual((r["promoted"], r["contract"], r["level"]), (False, "Full Time", "Junior / Entry Level"))

    def test_a_page_with_no_card_and_a_missing_file(self):
        code, rows, err = run([one(self, "<html><title>Un instant…</title></html>")])
        self.assertEqual((code, rows), (6, []))
        self.assertIn("no job card", err)
        code, rows, err = run(["/nonexistent/page.html"])
        self.assertEqual((code, rows), (2, []))

    def test_two_saved_pages_dedupe_keep_the_first_count_and_the_last_pager(self):
        later = PAGE.replace(">12.945 lowongan<", ">13.000 lowongan<")
        later = later.replace('aria-current="page">1</span>', 'aria-current="page">2</span>')
        later = re.sub(r'(<a rel="next"[^>]*href="https://www\.loker\.id/cari-lowongan-kerja/page/)2"', r'\g<1>3"', later)
        self.assertNotEqual(later, PAGE)
        code, rows, err = run([FIXTURE, one(self, later)])
        self.assertEqual((code, len(rows)), (0, 10))
        self.assertIn("from 2 saved page(s), against 12945", err)
        self.assertIn("pager links the next one: https://www.loker.id/cari-lowongan-kerja/page/3", err)
        broken = re.sub(r'(<a rel="next"[^>]*href="https://www\.loker\.id/cari-lowongan-kerja/page/)2"', r'\g<1>5"', PAGE)
        self.assertNotEqual(broken, PAGE)
        _, _, err = run([one(self, broken)])
        self.assertNotIn("pager links", err)            # a «Next» that is not the page after names nothing
        self.assertEqual(run([one(self, PAGE.replace(">12.945 lowongan<", ">lowongan<"))])[2].count("no count"), 1)



class Unmarked(unittest.TestCase):
    """#2228, the pilot's ruling of 2026-12-25: the list marks neither, so the run says so and never prints «0»."""

    def test_the_run_says_not_marked_and_never_zero(self):
        _code, _rows, err = run([FIXTURE])
        self.assertIn("12945 stated by the page; expired and non-job notices: not marked by the source.", err)
        self.assertNotRegex(err, r"\b0 (expired|non-job)")

if __name__ == "__main__":
    unittest.main()
