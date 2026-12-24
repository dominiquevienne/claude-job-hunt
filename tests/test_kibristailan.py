"""kibristailan.py reads Kıbrısta İlan's jobs category from pages saved in the user's own browser (#723).

`fixtures/kibristailan-list.html` is CUT from the page the owner saved on 2026-12-24 (59 170 B, md5 7d38ae26…): the
count panel, the table's 14 job-offer rows, the pager. SCRUBBED: the two «İş arıyorum» rows (job seekers' own posts —
people) were dropped entirely, and every `<img>` removed; no header, sign-in link, form, script or footer was copied.
`test_the_fixture_carries_nothing_personal` holds it. The seeker filter is exercised on a real row whose title is
rewritten in the test, never on a seeker's post.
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
FIXTURE = os.path.join(HERE, "fixtures", "kibristailan-list.html")


def load():
    spec = importlib.util.spec_from_file_location("_t723_ki", os.path.join(SCRIPTS, "kibristailan.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
PAGE = open(FIXTURE, encoding="utf-8").read()
FIRST = M.ROW.search(PAGE).group(0)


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


class TheFixture(unittest.TestCase):

    def test_the_fixture_carries_nothing_personal(self):
        for pat in (r"arıyorum", r"is-ariyorum", r"<img", r"<script", r"<form", r"<input", r"@", r"giris-yap",
                    r"kayit", r"mailto", r"tel:", r"\+90", r"05\d{9}", r"token", r"session"):
            self.assertIsNone(re.search(pat, PAGE, re.I), pat)


class TheRoute(unittest.TestCase):

    def test_without_saved_pages_nothing_is_sent_and_the_route_is_named(self):
        code, rows, err = run(None)
        self.assertEqual((code, rows), (9, []))
        for said in ("NOT READ", "BROWSER ROUTE: open https://www.kibristailan.com/29220/is-ilanlari",
                     "the user passes its check by hand, nothing is clicked", "NOT an empty board"):
            self.assertIn(said, err)
        src = open(os.path.join(SCRIPTS, "kibristailan.py"), encoding="utf-8").read()
        for client in ("urllib", "_gated", "http.client", "requests", "socket"):
            self.assertNotIn(client, src)


class TheRows(unittest.TestCase):

    def test_the_saved_page_reads_against_its_count_and_names_the_next(self):
        code, rows, err = run([FIXTURE])
        self.assertEqual(code, 0, err)
        self.assertEqual((len(rows), len({r["id"] for r in rows})), (14, 14))
        self.assertIn("14 job offer(s) read from 1 saved page(s), against 262 listing(s) stated", err)
        self.assertIn("0 job seeker post(s)", err)
        self.assertIn("pager links the next one: https://www.kibristailan.com/29220/is-ilanlari/2", err)
        for r in rows:
            for k in M.RUN_CONTRACT["fields"]:
                self.assertTrue(r[k], (k, r["id"]))
            self.assertTrue(r["url"].endswith("-" + r["id"]))

    def test_the_fields(self):
        _, rows, _ = run([FIXTURE])
        self.assertEqual(rows[0], {
            "source": "kibristailan", "country": "CYN", "id": "247869", "ledger_id": "kibristailan:247869",
            "url": "https://www.kibristailan.com/kutlay-muhendislik-schindler-yonetici-asistani-bayan-247869",
            "title": "Kutlay Mühendislik - Schindler - Yönetici Asistanı (Bayan)", "pay": "Görüşülür",
            "pay_negotiable": True, "posted_on": "2026-12-23", "city": "Girne", "district": None})
        by = {r["id"]: r for r in rows}
        self.assertEqual((by["247864"]["pay"], by["247864"]["pay_negotiable"]), (None, False))     # «0»
        self.assertEqual((by["247862"]["pay"], by["247862"]["pay_negotiable"]), (None, False))     # empty
        self.assertEqual((by["247853"]["city"], by["247853"]["district"]), ("Lefkoşa", "Alayköy"))
        self.assertEqual(by["247865"]["url"], "https://www.kibristailan.com/maths-study-support-%E2%80%93-yeni-kent-247865")

    def test_dates(self):
        D = lambda s: M.date_of(re.search(r"(\d{1,2}) (\w{4,7}) (\d{4})", s))
        self.assertEqual(D("1 Ocak 2027"), "2027-01-01")
        self.assertEqual(D("9 Şubat 2027"), "2027-02-09")
        self.assertEqual(D("30 Eylül 2026"), "2026-09-30")
        for bad in ("23 Aralik 2026", "32 Aralık 2026", "0 Aralık 2026", "23 December 2026"):
            self.assertIsNone(D(bad), bad)
        self.assertIsNone(M.date_of(None))


class Seekers(unittest.TestCase):

    def test_a_job_seekers_post_is_counted_and_never_emitted(self):
        t = M.TITLE.search(FIRST).group(2)
        for title in ("İş arıyorum Şantiye Şefi", "İŞ ARIYORUM garson", "İş Arıyorum"):
            body = PAGE.replace(FIRST, FIRST.replace(">%s</a>" % t, ">%s</a>" % title), 1)
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (0, 13), title)
            self.assertNotIn("247869", {r["id"] for r in rows})
            self.assertIn("1 job seeker post(s)", err)
        body = PAGE.replace(FIRST, FIRST.replace(">%s</a>" % t, ">Garson - İş arıyorum değil</a>"), 1)
        _, rows, _ = run([one(self, body)])
        self.assertEqual(len(rows), 14)                    # only a title that BEGINS so is a seeker's post

    def test_a_page_of_seekers_only_is_not_a_broken_page(self):
        body = M.ROW.sub(lambda m: m.group(0).replace(M.TITLE.search(m.group(0)).group(2), "İş arıyorum x"), PAGE)
        code, rows, err = run([one(self, body)])
        self.assertEqual((code, rows), (0, []))
        self.assertIn("14 job seeker post(s)", err)


class Broken(unittest.TestCase):

    def test_a_row_whose_link_is_elsewhere_or_whose_id_disagrees_does_not_count(self):
        url = M.TITLE.search(FIRST).group(1)
        for bad in (url.replace("https://www.kibristailan.com", "https://evil.example"),
                    url.replace("https://", "http://"), url + "?x=1", url.replace("-247869", "247869")):
            body = PAGE.replace(FIRST, FIRST.replace('<span class="baslik"><a href="%s"' % url,
                                                     '<span class="baslik"><a href="%s"' % bad), 1)
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 13), bad)
            self.assertIn("1 row(s) did not read", err)
        body = PAGE.replace(FIRST, FIRST.replace('data-href="%s"' % url, 'data-href="%s0"' % url[:-1]), 1)
        self.assertNotEqual(body, PAGE)
        self.assertEqual(run([one(self, body)])[:2][0], 6)   # data-href and the title link must name one id

    def test_a_row_without_date_or_city_does_not_count(self):
        for pat in (M.DATE, M.PLACE):
            body = PAGE.replace(FIRST, pat.sub("", FIRST, count=1), 1)
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 13), pat.pattern)

    def test_a_page_with_no_row_and_a_missing_file(self):
        code, rows, err = run([one(self, "<html><title>Just a moment...</title></html>")])
        self.assertEqual((code, rows), (6, []))
        self.assertIn("no listing row", err)
        self.assertEqual(run(["/nonexistent/page.html"])[:2], (2, []))

    def test_two_saved_pages_dedupe_keep_the_first_count_and_the_last_pager(self):
        later = PAGE.replace('<span class="sayi">262</span>', '<span class="sayi">999</span>')
        later = later.replace('<li class="active"><a>1</a></li><li><a href="https://www.kibristailan.com/29220/'
                              'is-ilanlari/2">', '<li class="active"><a>2</a></li><li><a href="https://www.'
                              'kibristailan.com/29220/is-ilanlari/3">')
        self.assertNotEqual(later, PAGE)
        code, rows, err = run([FIXTURE, one(self, later)])
        self.assertEqual((code, len(rows)), (0, 14))
        self.assertIn("from 2 saved page(s), against 262", err)
        self.assertIn("pager links the next one: https://www.kibristailan.com/29220/is-ilanlari/3", err)
        broken = PAGE.replace('<li class="active"><a>1</a></li><li><a href="https://www.kibristailan.com/29220/'
                              'is-ilanlari/2">', '<li class="active"><a>1</a></li><li><a href="https://www.'
                              'kibristailan.com/29220/is-ilanlari/5">')
        self.assertNotEqual(broken, PAGE)
        self.assertNotIn("pager links", run([one(self, broken)])[2])


if __name__ == "__main__":
    unittest.main()
