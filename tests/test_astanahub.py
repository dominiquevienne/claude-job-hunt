"""astanahub.py reads Astana Hub's vacancy board from the page saved in the user's own browser (#2722).

`fixtures/astanahub-list.html` is CUT from the page the owner saved on 2026-12-24 (299 248 B, md5 9a063d2a…): the count
line, seven cards chosen for their shapes, the next-page marker. SCRUBBED: every `<img>` except the location icon
(normalized to `location.svg`), every excerpt (the publisher's own HTML), the like/share block; no script, style, header,
login form, csrf token or filter was copied. `test_the_fixture_carries_nothing_personal` holds it.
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
FIXTURE = os.path.join(HERE, "fixtures", "astanahub-list.html")


def load():
    spec = importlib.util.spec_from_file_location("_t2722_ah", os.path.join(SCRIPTS, "astanahub.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
PAGE = open(FIXTURE, encoding="utf-8").read()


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
        for pat in (r"csrf", r"token", r"<form", r"<input", r"<script", r"login", r"session", r"user", r"profile",
                    r"paragraph", r"vacancyLikeToggle", r"vacancyCompanyFilter", r"\+7", r"[a-z0-9._-]+@[a-z0-9-]+\."):
            self.assertIsNone(re.search(pat, PAGE, re.I), pat)
        self.assertEqual(set(re.findall(r"<img [^>]*>", PAGE)), {'<img src="location.svg" alt="">'})
        self.assertEqual(set(re.findall(r"vacancyCardStatus\(\d+, '(\w+)'\)", PAGE)), {"new"})


class TheRoute(unittest.TestCase):

    def test_without_saved_pages_nothing_is_sent_and_the_route_is_named(self):
        code, rows, err = run(None)
        self.assertEqual((code, rows), (9, []))
        for said in ("NOT READ", "BROWSER ROUTE: open https://astanahub.com/en/vacancy/", "nothing is clicked",
                     "NOT an empty board", "scroll as far as wanted"):
            self.assertIn(said, err)
        src = open(os.path.join(SCRIPTS, "astanahub.py"), encoding="utf-8").read()
        for client in ("urllib", "_gated", "http.client", "requests", "socket"):
            self.assertNotIn(client, src)                  # no request can leave this script


class TheCards(unittest.TestCase):

    def test_the_saved_page_reads_against_its_count_and_says_what_was_not_scrolled_to(self):
        code, rows, err = run([FIXTURE])
        self.assertEqual(code, 0, err)
        self.assertEqual((len(rows), len({r["id"] for r in rows})), (7, 7))
        self.assertIn("7 vacancy(ies) read from 1 saved page(s), against 312 stated by the page", err)
        self.assertIn("what was not scrolled to is NOT READ", err)
        for r in rows:
            for k in M.RUN_CONTRACT["fields"]:
                self.assertTrue(r[k], (k, r["id"]))
            self.assertEqual(r["url"], "https://astanahub.com/en/vacancy/" + r["id"])

    def test_the_fields(self):
        _, rows, _ = run([FIXTURE])
        first = rows[0]
        self.assertEqual((first["id"], first["title"], first["posted_at"], first["city"], first["schedule"]),
                         ("7890", "IIKO Specialist (restaurants and AI bot)", "2026-12-24", "Astana", ["Full-time"]))
        self.assertEqual((first["salary"], first["salary_min"], first["salary_max"], first["salary_currency"]),
                         ("from 150 000 ₸", 150000, None, "KZT"))
        ranged = [r for r in rows if r["salary_max"]]
        self.assertTrue(ranged and all(r["salary_min"] < r["salary_max"] for r in ranged))
        self.assertTrue(any(r["salary"] is None and r["salary_currency"] is None for r in rows))
        self.assertEqual({r["city"] for r in rows}, {"Astana", "Almaty"})
        remote = [r for r in rows if r["work_mode"] == "remote"]
        self.assertTrue(remote and all("Remote work" in r["schedule"] for r in remote))
        self.assertTrue(all(r["city"] not in r["schedule"] for r in rows))
        blob = json.dumps(rows, ensure_ascii=False)
        for leak in ("[removed]", "viewed", "applied", "like"):
            self.assertNotIn(leak, blob)

    def test_the_dates_and_amounts(self):
        P = M.published
        self.assertEqual(P("Dec. 24, 2026"), "2026-12-24")
        self.assertEqual(P("March 3, 2026"), "2026-03-03")
        self.assertEqual(P("Sept. 30, 2026"), "2026-09-30")
        for bad in ("", "Feb. 30, 2026", "Dec 24, 2026", "24.12.2026", "Today"):
            self.assertIsNone(P(bad), bad)
        self.assertEqual(M.salary(["from", "150&nbsp;000", "to", "400&nbsp;000 ₸"]), (150000, 400000,
                                                                                    "from 150 000 to 400 000 ₸"))
        self.assertEqual(M.salary([]), (None, None, None))


class Broken(unittest.TestCase):

    def test_a_card_whose_address_is_elsewhere_or_whose_ids_disagree_does_not_count(self):
        url = "https://astanahub.com/en/vacancy/7890"
        for bad in ("https://evil.example/en/vacancy/7890", "http://astanahub.com/en/vacancy/7890",
                    "https://astanahub.com/en/vacancy/7891", url + "?x=1"):
            body = PAGE.replace("href='%s'" % url, "href='%s'" % bad, 1)
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 6), bad)
            self.assertIn("1 card(s) did not read", err)
            self.assertNotIn("7890", [r["id"] for r in rows])

    def test_a_card_without_employer_date_or_place_does_not_count(self):
        first = PAGE[M.START.search(PAGE).start():]
        first = first[:M.START.search(first, 1).start()]
        for pat in (M.EMPLOYER, M.PUBLISHED, re.compile(r'<img src="location\.svg" alt="">')):
            body = PAGE.replace(first, pat.sub("", first, count=1), 1)
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 6), pat.pattern)

    def test_a_page_with_no_card_and_a_missing_file(self):
        code, rows, err = run([one(self, "<html><title>Sorry, you have been blocked</title></html>")])
        self.assertEqual((code, rows), (6, []))
        self.assertIn("no vacancy card", err)
        code, rows, err = run(["/nonexistent/page.html"])
        self.assertEqual((code, rows), (2, []))

    def test_two_saved_pages_dedupe_keep_the_first_count_and_a_last_page_says_nothing_more(self):
        later = one(self, re.sub(r'<div id="next-page-url"[^>]*></div>', "", PAGE.replace(">312 <", ">999 <")))
        code, rows, err = run([later, FIXTURE])
        self.assertEqual((code, len(rows)), (0, 7))
        self.assertIn("from 2 saved page(s), against 999", err)
        code, rows, err = run([later])
        self.assertNotIn("scrolled", err)


if __name__ == "__main__":
    unittest.main()
