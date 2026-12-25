"""bazaraki.py reads Bazaraki's Jobs list from pages saved in the user's own browser (#2845).

`fixtures/bazaraki-list.html` is CUT from the page the owner saved on 2026-12-24 (917 484 B, md5 25b1b0c9…): the h1, ten
cards chosen for their shapes (one promoted card repeated, as the list repeats them), the pager. SCRUBBED: every
`<img>` (the poster's name is its alt), the bold poster span, every description (meta and paragraph), the favourite
button; no script, token or Cloudflare parameter was copied. `test_the_fixture_carries_nothing_personal` holds it.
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
FIXTURE = os.path.join(HERE, "fixtures", "bazaraki-list.html")
AT = dt.datetime(2026, 12, 24, 11, 5, tzinfo=dt.timezone.utc)


def load():
    spec = importlib.util.spec_from_file_location("_t2845_bz", os.path.join(SCRIPTS, "bazaraki.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
PAGE = open(FIXTURE, encoding="utf-8").read()


def run(files, read_at="2026-12-24T11:05Z"):
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(from_files=files, read_at=read_at))
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue()


class TheFixture(unittest.TestCase):

    def test_the_fixture_carries_nothing_personal(self):
        for pat in (r"<img", r"alt=", r"@", r"\+357", r"\b9[4-9]\d{6}\b", r"\b2[2-6]\d{6}\b", r"cf\$cv", r"token",
                    r"__next_f", r"<script", r"profile", r"/user/", r"avatar"):
            self.assertIsNone(re.search(pat, PAGE, re.I), pat)
        self.assertEqual(re.findall(r'leading-5 font-bold">([^<]*)<', PAGE), ["[removed]"] * 6)
        self.assertEqual(set(re.findall(r'itemprop="description" content="([^"]*)"', PAGE)), {"[removed]"})


class TheRoute(unittest.TestCase):

    def test_without_saved_pages_nothing_is_sent_and_the_route_is_named(self):
        code, rows, err = run(None)
        self.assertEqual((code, rows), (9, []))
        for said in ("NOT READ", "BROWSER ROUTE: open https://www.bazaraki.com/jobs-and-services/", "nothing is clicked",
                     "NOT an empty board"):
            self.assertIn(said, err)
        src = open(os.path.join(SCRIPTS, "bazaraki.py"), encoding="utf-8").read()
        for client in ("urllib", "_gated", "http.client", "requests", "socket"):
            self.assertNotIn(client, src)                  # no request can leave this script


class TheCards(unittest.TestCase):

    def test_the_saved_page_reads_against_its_count_and_dedupes_the_promoted(self):
        code, rows, err = run([FIXTURE])
        self.assertEqual(code, 0, err)
        self.assertEqual(len(rows), 9)                     # ten cards, one promoted repeated
        self.assertEqual(len({r["id"] for r in rows}), 9)
        self.assertIn("9 job(s) read from 1 saved page(s)", err)
        self.assertIn("against 842 stated by the page", err)
        self.assertIn("the page's own pager links page 2 (https://www.bazaraki.com/jobs-and-services/?page=2)", err)
        for r in rows:
            for k in M.RUN_CONTRACT["fields"]:
                self.assertTrue(r[k], (k, r["id"]))
            self.assertRegex(r["url"], r"^https://www\.bazaraki\.com/adv/%s_[a-z0-9-]*/$" % r["id"])

    def test_nothing_personal_leaves(self):
        _, rows, _ = run([FIXTURE])
        blob = json.dumps(rows, ensure_ascii=False)
        for leak in ("[removed]", "description", "poster", "alt"):
            self.assertNotIn(leak, blob)

    def test_the_fields_of_one_card(self):
        _, rows, _ = run([FIXTURE])
        vip = next(r for r in rows if r["posted_ago"] == "Yesterday")
        self.assertEqual((vip["promoted"], vip["posted_at"], vip["posted_precision"], vip["country"]),
                         ("VIP", "2026-12-23", "day", "CY"))
        self.assertEqual((vip["salary_currency"], type(vip["salary_amount"])), ("EUR", int))
        self.assertEqual(vip["city"], vip["place"].split(" — ")[0])
        nego = [r for r in rows if r["salary"] == "Salary is negotiable"]
        self.assertTrue(nego)
        self.assertTrue(all(r["salary_amount"] is None and r["salary_currency"] is None for r in nego))
        self.assertEqual({r["job_type"] for r in rows} <= M.JOB_TYPE, True)
        self.assertTrue(all(r["work_mode"] in ("on-site", "remote", "hybrid", None) for r in rows))

    def test_relative_dates_keep_their_precision(self):
        P = M.posted
        self.assertEqual(P("Today", AT), ("2026-12-24", "day"))
        self.assertEqual(P("Yesterday", AT), ("2026-12-23", "day"))
        self.assertEqual(P("2 hours ago", AT), ("2026-12-24T09:00Z", "hour"))
        self.assertEqual(P("1 hour ago", AT), ("2026-12-24T10:00Z", "hour"))
        self.assertEqual(P("3 days ago", AT), ("2026-12-21", "day"))
        self.assertEqual(P("1 week ago", AT), ("2026-12-17", "week"))
        self.assertEqual(P("2 weeks ago", AT), ("2026-12-10", "week"))
        self.assertEqual(P("13 months ago", AT), ("2025-11", "month"))
        self.assertEqual(P("12 months ago", AT), ("2025-12", "month"))
        self.assertEqual(P("2 years ago", AT), ("2024", "year"))
        for unknown in ("", "Just now", "2 decades ago", "Yesterday at 10:00", "1000 days ago"):
            self.assertEqual(P(unknown, AT), (None, None), unknown)

    def test_read_at_is_parsed_or_refused(self):
        self.assertEqual(M.read_at_of("2026-12-24T11:05Z"), AT)
        now = dt.datetime.now(dt.timezone.utc)
        self.assertLess(abs((M.read_at_of(None) - now).total_seconds()), 60)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.read_at_of("24.12.2026")
        self.assertEqual(e.exception.code, 2)


class Broken(unittest.TestCase):

    def _one(self, body):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write(body)
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_a_card_whose_link_is_elsewhere_or_whose_id_disagrees_does_not_count(self):
        good = re.search(r'data-marker="listing-advert_card-advert:(\d+)"[^>]*href="([^"]+)"', PAGE)
        ident, url = good.group(1), good.group(2)
        for bad in (url.replace("https://www.bazaraki.com", "https://evil.example"), url.replace(ident + "_", "1_"),
                    url.replace("https://", "http://"), url + "?utm=x"):
            code, rows, err = run([self._one(PAGE.replace(url, bad, 1))])
            self.assertEqual(code, 6, bad)
            self.assertIn("1 card(s) did not read", err)
            self.assertNotIn(ident, [r["id"] for r in rows])

    def test_a_page_with_no_card_and_a_missing_file(self):
        code, rows, err = run([self._one("<html><title>Just a moment...</title></html>")])
        self.assertEqual((code, rows), (6, []))
        self.assertIn("no job card", err)
        code, rows, err = run(["/nonexistent/page.html"])
        self.assertEqual((code, rows), (2, []))

    def test_a_card_without_its_job_type_says_none_rather_than_the_next_feature(self):
        first = M.CARD.search(PAGE).group(0)
        bare = re.sub(r'(whitespace-nowrap text-base-muted-foreground">)(Full-time|Part-time|Temporary)<', r"\1<", first,
                      count=1)
        self.assertNotEqual(bare, first)
        (row,) = M.cards(bare, AT)
        self.assertIsNone(row["job_type"])
        self.assertTrue(row["experience"])

    def test_the_count_stated_is_the_first_page_s(self):
        later = self._one(PAGE.replace("<!-- -->842</span>", "<!-- -->999</span>"))
        self.assertNotEqual(open(later, encoding="utf-8").read(), PAGE)
        _, _, err = run([FIXTURE, later])
        self.assertIn("against 842 stated", err)

    def test_two_saved_pages_dedupe_across_them(self):
        code, rows, err = run([FIXTURE, FIXTURE])
        self.assertEqual((code, len(rows)), (0, 9))
        self.assertIn("from 2 saved page(s)", err)


if __name__ == "__main__":
    unittest.main()
