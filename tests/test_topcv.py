"""topcv.py reads TopCV's job list from pages saved in the user's own browser (#2746).

`fixtures/topcv-list.html` is CUT from the page the owner saved on 2026-12-24 (1 625 366 B, md5 7d27ab7a…): the count
heading, twelve cards chosen for their shapes (both address forms, every salary form, one and two places), the pager.
SCRUBBED: every `<img>` (logos), every query on an address (`?ta_source=…`), the apply button and the save control, the
relevance stars, the address tooltip's HTML, the `data-u-sr-id`; no script, search form, account menu, auth object or
tracking was copied. `test_the_fixture_carries_nothing_personal` holds it.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime as dt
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
FIXTURE = os.path.join(HERE, "fixtures", "topcv-list.html")
AT = dt.datetime(2026, 12, 24, 13, 5, tzinfo=dt.timezone.utc)


def load():
    spec = importlib.util.spec_from_file_location("_t2746_tc", os.path.join(SCRIPTS, "topcv.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
PAGE = open(FIXTURE, encoding="utf-8").read()


def run(files, read_at="2026-12-24T13:05Z"):
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(from_files=files, read_at=read_at))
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
        for pat in (r"ta_source", r"csrf", r"token", r"userId", r"isAuth", r"<script", r"<form", r"<input", r"<img",
                    r"<button", r"showLoginPopup", r"[a-z0-9._-]+@[a-z0-9-]+\.", r"\+84", r"\b0\d{9}\b", r"tai-khoan",
                    r"u-sr-id"):
            self.assertIsNone(re.search(pat, PAGE, re.I), pat)
        self.assertTrue(all(q.startswith("page=") for q in re.findall(r'href="https://www\.topcv\.vn/[^"]*\?([^"]*)"',
                                                                        PAGE)))


class TheRoute(unittest.TestCase):

    def test_without_saved_pages_nothing_is_sent_and_the_route_is_named(self):
        code, rows, err = run(None)
        self.assertEqual((code, rows), (9, []))
        for said in ("NOT READ", "BROWSER ROUTE: open https://www.topcv.vn/viec-lam-tot-nhat",
                     "the user passes its check by hand, nothing is clicked", "NOT an empty board"):
            self.assertIn(said, err)
        src = open(os.path.join(SCRIPTS, "topcv.py"), encoding="utf-8").read()
        for client in ("urllib", "_gated", "http.client", "requests", "socket"):
            self.assertNotIn(client, src)                  # no request can leave this script


class TheCards(unittest.TestCase):

    def test_the_saved_page_reads_against_its_count_and_names_the_next(self):
        code, rows, err = run([FIXTURE])
        self.assertEqual(code, 0, err)
        self.assertEqual((len(rows), len({r["id"] for r in rows})), (12, 12))
        self.assertIn("12 job(s) read from 1 saved page(s), against 802 stated by the page", err)
        self.assertIn("pager links the next one: https://www.topcv.vn/viec-lam-tot-nhat?page=2", err)
        for r in rows:
            for k in M.RUN_CONTRACT["fields"]:
                self.assertTrue(r[k], (k, r["id"]))
            self.assertNotIn("?", r["url"])
            self.assertTrue(r["url"].endswith("/%s.html" % r["id"]) or r["url"].endswith("-j%s.html" % r["id"]))
        self.assertTrue(any("/brand/" in r["url"] for r in rows))

    def test_the_fields(self):
        _, rows, _ = run([FIXTURE])
        first = rows[0]
        self.assertEqual((first["id"], first["employer"], first["places"], first["salary"], first["salary_min"],
                          first["closes_at"], first["updated_at"], first["updated_precision"]),
                         ("2305294", "Công ty TNHH TK Elevator Việt Nam", ["Hà Nội"], "Thoả thuận", None,
                          "2027-01-21", "2026-12-24T13:00Z", "hour"))
        self.assertTrue(any(len(r["places"]) == 2 for r in rows))
        usd = [r for r in rows if r["salary_currency"] == "USD"]
        self.assertEqual([(r["salary_min"], r["salary_max"]) for r in usd], [(5000, 7000)])
        self.assertTrue(any(r["salary_min"] and r["salary_max"] is None for r in rows))   # «Từ …»

    def test_salaries(self):
        S = M.salary
        self.assertEqual(S("15 - 25 triệu"), (15_000_000, 25_000_000, "VND"))
        self.assertEqual(S("2.5 - 10.5 triệu"), (2_500_000, 10_500_000, "VND"))
        self.assertEqual(S("Từ 12 triệu"), (12_000_000, None, "VND"))
        self.assertEqual(S("Tới 20 triệu"), (None, 20_000_000, "VND"))
        self.assertEqual(S("1,000 - 2,000 USD"), (1000, 2000, "USD"))
        self.assertEqual(S("<i></i> 15 - 25 triệu "), (15_000_000, 25_000_000, "VND"))
        self.assertEqual(S("1,5 - 2 triệu"), (None, 2_000_000, "VND"))   # a comma is not a triệu decimal
        for bad in ("Thoả thuận", "", "15 - 25 trieu", "1.000 - 2.000 USD", "Từ x triệu"):
            self.assertEqual(S(bad)[:2], (None, None), bad)

    def test_updated(self):
        U = M.updated
        self.assertEqual(U("Cập nhật 16 giây trước", AT), ("2026-12-24T13:00Z", "hour"))
        self.assertEqual(U("Cập nhật 10 phút trước", AT), ("2026-12-24T12:00Z", "hour"))
        self.assertEqual(U("Cập nhật 2 giờ trước", AT), ("2026-12-24T11:00Z", "hour"))
        self.assertEqual(U("Cập nhật 3 ngày trước", AT), ("2026-12-21", "day"))
        self.assertEqual(U("Cập nhật 2 tuần trước", AT), ("2026-12-10", "week"))
        self.assertEqual(U("Cập nhật 13 tháng trước", AT), ("2025-11", "month"))
        self.assertEqual(U("Cập nhật 12 tháng trước", AT), ("2025-12", "month"))
        for bad in ("", "Cập nhật hôm qua", "Cập nhật 1000 ngày trước", "16 giây trước"):
            self.assertEqual(U(bad, AT), (None, None), bad)

    def test_read_at_is_parsed_or_refused(self):
        self.assertEqual(M.read_at_of("2026-12-24T13:05Z"), AT)
        now = dt.datetime.now(dt.timezone.utc)
        self.assertLess(abs((M.read_at_of(None) - now).total_seconds()), 60)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.read_at_of("24.12.2026")
        self.assertEqual(e.exception.code, 2)


class Broken(unittest.TestCase):

    def test_a_card_whose_link_is_elsewhere_or_whose_id_disagrees_does_not_count(self):
        url = re.search(r'<h3 class="title[^"]*">\s*<a [^>]*href="([^"]+)"', PAGE).group(1)
        for bad in (url.replace("https://www.topcv.vn", "https://evil.example"), url.replace("https://", "http://"),
                    url.replace("2305294.html", "2305295.html"), url.replace(".html", ".htm")):
            body = PAGE.replace('href="%s"' % url, 'href="%s"' % bad)
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 11), bad)
            self.assertIn("1 card(s) did not read", err)

    def test_a_query_on_the_link_is_dropped_not_kept(self):
        url = re.search(r'<h3 class="title[^"]*">\s*<a [^>]*href="([^"]+)"', PAGE).group(1)
        _, rows, _ = run([one(self, PAGE.replace('href="%s"' % url, 'href="%s?ta_source=x"' % url))])
        self.assertEqual(rows[0]["url"], url)

    def test_a_card_without_employer_place_or_salary_does_not_count(self):
        first = PAGE[M.START.search(PAGE).start():]
        first = first[:M.START.search(first, 1).start()]
        for pat in (M.EMPLOYER, M.PLACE, M.SALARY):
            body = PAGE.replace(first, pat.sub("", first, count=1), 1)
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 11), pat.pattern)

    def test_the_updated_label_is_never_read_as_a_place(self):
        first = PAGE[M.START.search(PAGE).start():]
        first = first[:M.START.search(first, 1).start()]
        body = PAGE.replace(first, M.PLACE.sub("", first, count=1), 1)
        row = M.cards(body, AT)[0]
        self.assertEqual((row["places"], row["updated_at"]), ([], "2026-12-24T13:00Z"))

    def test_a_page_with_no_card_and_a_missing_file(self):
        code, rows, err = run([one(self, "<html><title>Just a moment...</title></html>")])
        self.assertEqual((code, rows), (6, []))
        self.assertIn("no job card", err)
        code, rows, err = run(["/nonexistent/page.html"])
        self.assertEqual((code, rows), (2, []))

    def test_two_saved_pages_dedupe_keep_the_first_count_and_the_last_pager(self):
        later = PAGE.replace('<b class="text-highlight">802</b>', '<b class="text-highlight">999</b>')
        later = later.replace('<li class="active" aria-current="page"><span>1</span></li>',
                              '<li class="active" aria-current="page"><span>2</span></li>')
        later = re.sub(r'(<span>2</span></li>\s*<li><a href="https://www\.topcv\.vn/viec-lam-tot-nhat\?page=)2(">)',
                       r"\g<1>3\2", later)
        self.assertNotEqual(later, PAGE)
        code, rows, err = run([FIXTURE, one(self, later)])
        self.assertEqual((code, len(rows)), (0, 12))
        self.assertIn("from 2 saved page(s), against 802", err)
        self.assertIn("pager links the next one: https://www.topcv.vn/viec-lam-tot-nhat?page=3", err)
        broken = re.sub(r'(<span>1</span></li>\s*<li><a href="https://www\.topcv\.vn/viec-lam-tot-nhat\?page=)2(">)',
                        r"\g<1>5\2", PAGE)
        self.assertNotEqual(broken, PAGE)
        _, _, err = run([one(self, broken)])
        self.assertNotIn("pager links", err)            # a pager that does not name the next page names nothing


if __name__ == "__main__":
    unittest.main()
