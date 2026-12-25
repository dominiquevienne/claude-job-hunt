"""lakodoposla.py reads Lako Do Posla's newest adverts from the page saved in the user's own browser (#2189).

`fixtures/lakodoposla-list.html` is CUT from the page the owner saved on 2026-12-24 (170 370 B, md5 7ada147d…): the count
block, six cards (each from its employer link to its «SAZNAJTE VIŠE» link), the pager. SCRUBBED: every `<img>` except the
location and clock icons (normalized), logos, the save button; no script, nav, search form or footer was copied.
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
FIXTURE = os.path.join(HERE, "fixtures", "lakodoposla-list.html")


def load():
    spec = importlib.util.spec_from_file_location("_t2189_lk", os.path.join(SCRIPTS, "lakodoposla.py"))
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
        for pat in (r"<script", r"<form", r"<input", r"<button", r"token", r"csrf", r"@", r"prijava", r"profil",
                    r"lozinka", r"session", r"\+381", r"\b06\d[ /-]?\d{3}", r"uploads/logo"):
            self.assertIsNone(re.search(pat, PAGE, re.I), pat)
        self.assertEqual(set(re.findall(r"<img [^>]*>", PAGE)), {'<img alt="location.svg">', '<img alt="clock.svg">'})


class TheRoute(unittest.TestCase):

    def test_without_saved_pages_nothing_is_sent_and_the_route_is_named(self):
        code, rows, err = run(None)
        self.assertEqual((code, rows), (9, []))
        for said in ("NOT READ", "BROWSER ROUTE: open https://www.lakodoposla.com/oglasi", "nothing is clicked",
                     "NOT an empty board", "refused by the site's rules: page 1 only"):
            self.assertIn(said, err)
        src = open(os.path.join(SCRIPTS, "lakodoposla.py"), encoding="utf-8").read()
        for client in ("urllib", "_gated", "http.client", "requests", "socket"):
            self.assertNotIn(client, src)                  # no request can leave this script


class TheCards(unittest.TestCase):

    def test_page_one_reads_against_its_count_and_the_refused_pages_are_said(self):
        code, rows, err = run([FIXTURE])
        self.assertEqual(code, 0, err)
        self.assertEqual((len(rows), len({r["id"] for r in rows})), (6, 6))
        self.assertIn("6 of 131 read from 1 saved page(s)", err)
        self.assertIn("pages 2+ (the pager links up to 7) are refused by the site's rules (`Disallow: /*?`): NOT READ",
                      err)
        for r in rows:
            for k in M.RUN_CONTRACT["fields"]:
                self.assertTrue(r[k], (k, r["id"]))
            self.assertRegex(r["url"], r"^https://www\.lakodoposla\.com/oglasi/[a-z0-9-]+-%s$" % r["id"])

    def test_the_fields(self):
        _, rows, _ = run([FIXTURE])
        first = rows[0]
        self.assertEqual((first["id"], first["title"], first["employer"], first["city"], first["posted_at"],
                          first["closes_at"], first["more_places"]),
                         ("85640", "Tehnolog kontrole kvaliteta", "9. Septembar MEDICAL doo", "Gornji Milanovac",
                          "2026-12-24", "2027-01-23", 0))
        self.assertTrue(any(r["more_places"] >= 1 for r in rows))
        self.assertTrue(all(r["closes_at"] >= r["posted_at"] for r in rows))

    def test_the_dates_and_places_from_their_icons_only(self):
        self.assertEqual(M.day("24", "12", "2026"), "2026-12-24")
        self.assertIsNone(M.day("31", "02", "2026"))
        swapped = PAGE.replace('<img alt="clock.svg"><span>24.12.2026 - 23.01.2027', '<img alt="clock.svg"><span>'
                               '24.12.2026 - 23.01.2025', 1)
        self.assertNotEqual(swapped, PAGE)
        self.assertIsNone(M.cards(swapped)[0]["closes_at"])   # a closing day before the publication is not kept
        more = PAGE.replace("<strong></strong>", "<strong>+x</strong>", 1)
        self.assertEqual(M.cards(more)[0]["more_places"], 0)


class Survivors(unittest.TestCase):

    def _second(self):
        ts = list(M.TITLE.finditer(PAGE))
        return ts[0].end(), ts[1].start(), M.cards(PAGE)[1]

    def test_a_card_without_its_employer_does_not_borrow_the_previous_one(self):
        lo, hi, second = self._second()
        body = PAGE[:lo] + M.EMPLOYER.sub("", PAGE[lo:hi]) + PAGE[hi:]
        self.assertNotEqual(body, PAGE)
        self.assertIsNone(M.cards(body)[1]["employer"])

    def test_a_stray_employer_link_before_a_card_does_not_win(self):
        lo, hi, second = self._second()
        stray = '<a class="x" href="https://www.lakodoposla.com/poslodavci/1">Stray</a>'
        body = PAGE[:lo] + stray + PAGE[lo:]
        self.assertEqual(M.cards(body)[1]["employer"], second["employer"])

    def test_other_icons_are_not_the_place_or_the_dates(self):
        star = '<img alt="star.svg"><span>Istaknuto <strong>+9</strong></span><img alt="star.svg"><span>01.01.2020 - 02.01.2020</span>'
        i = PAGE.index('<img alt="location.svg">')
        row = M.cards(PAGE[:i] + star + PAGE[i:])[0]
        self.assertEqual((row["city"], row["more_places"], row["posted_at"]), ("Gornji Milanovac", 0, "2026-12-24"))

    def test_more_places_needs_its_plus(self):
        self.assertEqual(M.cards(PAGE.replace("<strong></strong>", "<strong>x5</strong>", 1))[0]["more_places"], 0)
        self.assertEqual(M.cards(PAGE.replace("<strong></strong>", "<strong>+5</strong>", 1))[0]["more_places"], 5)

    def test_a_pager_naming_only_page_one_refuses_nothing(self):
        body = re.sub(r'href="https://www\.lakodoposla\.com/oglasi\?page=([2-9])"', 'href="#"', PAGE)
        self.assertIn("oglasi?page=1", body)
        _, _, err = run([one(self, body)])
        self.assertNotIn("refused", err)


class Broken(unittest.TestCase):

    def test_a_card_without_employer_place_or_date_does_not_count(self):
        first_end = M.TITLE.search(PAGE).end()
        head, tail = PAGE[:first_end], PAGE[first_end:]
        nxt = M.TITLE.search(tail).start()
        for which, pat in (("head", M.EMPLOYER), ("tail", M.PLACE), ("tail", M.DATES)):
            if which == "head":
                body = pat.sub("", head) + tail
            else:
                body = head + pat.sub("", tail[:nxt], count=1) + tail[nxt:]
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 5), pat.pattern)
            self.assertIn("1 card(s) did not read", err)

    def test_a_link_off_the_host_is_not_a_card(self):
        body = PAGE.replace('href="https://www.lakodoposla.com/oglasi/tehnolog-kontrole-kvaliteta-85640"><h3',
                            'href="https://evil.example/oglasi/tehnolog-kontrole-kvaliteta-85640"><h3', 1)
        self.assertNotEqual(body, PAGE)
        _, rows, _ = run([one(self, body)])
        self.assertNotIn("85640", [r["id"] for r in rows])

    def test_a_page_with_no_card_and_a_missing_file(self):
        code, rows, err = run([one(self, "<html><title>Lako Do Posla</title></html>")])
        self.assertEqual((code, rows), (6, []))
        self.assertIn("no advert card", err)
        code, rows, err = run(["/nonexistent/page.html"])
        self.assertEqual((code, rows), (2, []))

    def test_two_saved_pages_dedupe_keep_the_first_count_and_a_page_without_pager_says_nothing_of_it(self):
        later = one(self, re.sub(r'href="https://www\.lakodoposla\.com/oglasi\?page=\d+"', 'href="#"',
                                 PAGE.replace("<p>131 rezultata", "<p>999 rezultata")))
        code, rows, err = run([later, FIXTURE])
        self.assertEqual((code, len(rows)), (0, 6))
        self.assertIn("6 of 999 read from 2 saved page(s)", err)
        _, _, err = run([later])
        self.assertNotIn("refused", err)
        _, _, err = run([one(self, re.sub(r"<p>\d+ rezultata vaše pretrage</p>", "", PAGE))])
        self.assertIn("6 of an unstated number read", err)


if __name__ == "__main__":
    unittest.main()
