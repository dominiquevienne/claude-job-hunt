"""EPAM Careers (#2984): the jobs of one country, by the listing's own pager, from the two pages of 2026-12-29 --
against the listing's own country facet; no filter of the site ever asked; `contact_email` never emitted."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import epam as board  # noqa: E402

FIX = os.path.join(HERE, "fixtures")
P2 = "https://careers.epam.com/en/jobs/page/2"
P3 = "https://careers.epam.com/en/jobs/page/3"


def fixture(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as fh:
        return fh.read()


ONE, TWO = fixture("epam-p1.html"), fixture("epam-p2.html")
LAST = TWO.replace('href="/en/jobs/page/3"', 'href="/en/jobs/page/1"')      # page 2 as the last page


def with_data(page, change):
    """`page` with its `__NEXT_DATA__` changed by `change(data)`."""
    m = re.search(r'(?s)(<script id="__NEXT_DATA__" type="application/json">)(.*?)(</script>)', page)
    d = json.loads(m.group(2))
    change(d)
    return page[:m.start(2)] + json.dumps(d, ensure_ascii=False) + page[m.end(2):]


def facet(page, key, count):
    def change(d):
        for f in d["props"]["pageProps"]["jobs"]["facets"]["country"]:
            if f["key"] == key:
                f["doc_count"] = count
    return with_data(page, change)


def site(**over):
    pages = {board.FIRST: ONE, P2: TWO}
    pages.update(over)
    return pages


def run(pages, country="Ukraine", max_pages=None, query=(), limit=None):
    """(rows, addresses asked, the note, exit code)."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        return (200, pages[url]) if pages.get(url) is not None else (404, "")

    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(country=country, pages=max_pages, query=list(query), limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], asked, err.getvalue(), code


class TheWalkFollowsThePagesOwnPager(unittest.TestCase):
    def test_page_two_is_the_link_page_one_carries_and_a_cap_says_partial(self):
        rows, asked, note, code = run(site(), max_pages=2)
        self.assertEqual((code, asked), (0, [board.FIRST, P2]))
        self.assertEqual(len(rows), 13)
        self.assertIn("PARTIAL — stopped: --pages 2 reached (the page links page 3); 13 found so far, NOT set against "
                      "the facet's 518", note)
        self.assertIn("total 3808 on the first page, 3807 on the last", note)

    def test_the_walk_ends_where_the_pager_ends_and_is_set_against_the_facet(self):
        rows, asked, note, code = run(site(**{P2: LAST}))
        self.assertEqual((code, asked), (0, [board.FIRST, P2]))
        self.assertIn("Ukraine: 2 page(s) read, 20 job(s) seen", note)
        self.assertIn("13 found against the facet's 518 — 505 short", note)
        self.assertNotIn("PARTIAL", note)

    def test_a_page_with_no_job_ends_the_walk_though_it_links_a_next_one(self):
        """Live, 2026-12-29: past page 381 the pager kept linking N+1, to empty lists, up to page 999."""
        def empty(d):
            d["props"]["pageProps"]["jobs"]["jobs"] = []
        three = with_data(TWO, empty).replace('href="/en/jobs/page/3"', 'href="/en/jobs/page/4"')
        rows, asked, note, code = run(site(**{P3: three}))
        self.assertEqual((code, asked), (0, [board.FIRST, P2, P3]))
        self.assertIn("Ukraine: 3 page(s) read, 20 job(s) seen", note)
        self.assertIn("13 found against the facet's 518", note)
        self.assertNotIn("PARTIAL", note)

    def test_equal_when_the_facet_says_what_was_found(self):
        _, _, note, _ = run(site(**{board.FIRST: facet(ONE, "Ukraine", 13), P2: LAST}))
        self.assertIn("13 found against the facet's 13 — equal", note)

    def test_a_page_that_fails_is_partial_and_broken(self):
        rows, asked, note, code = run(site(**{P2: None}))
        self.assertEqual(code, 6, note)
        self.assertEqual(asked, [board.FIRST, P2])
        self.assertIn("PARTIAL — stopped: page 2: HTTP 404, not read", note)

    def test_a_page_without_its_data_is_partial_and_broken(self):
        rows, _, note, code = run(site(**{P2: "<html>no data</html>"}))
        self.assertEqual(code, 6, note)
        self.assertIn("page 2: HTTP 200, no job list that reads", note)

    def test_a_first_page_without_data_is_a_misreading(self):
        _, asked, note, code = run(site(**{board.FIRST: "<html></html>"}))
        self.assertEqual((code, asked), (2, [board.FIRST]))
        self.assertIn("a misreading, not an empty board", note)


class NoFilterOfTheSiteIsEverAsked(unittest.TestCase):
    def test_no_address_asked_carries_a_query_string_or_a_country_path(self):
        for country in ("Ukraine", "USA", "CH"):
            with self.subTest(country=country):
                _, asked, _, _ = run(site(**{P2: LAST}), country=country)
                for url in asked:
                    self.assertNotIn("?", url)
                    self.assertRegex(url, r"^https://careers\.epam\.com/en/jobs(/page/\d+)?$")

    def test_a_pager_link_with_a_filter_is_not_followed(self):
        filtered = TWO.replace('href="/en/jobs/page/3"', 'href="/en/jobs/page/3?search=python"')
        _, asked, note, code = run(site(**{P2: filtered}))
        self.assertEqual((code, asked), (0, [board.FIRST, P2]))

    def test_only_a_bare_page_number_is_a_next_page(self):
        """robots.txt of 2026-12-29 refuses `?search=` and `?country=`: no link carrying them is ever a next page."""
        for link in ('/en/jobs/page/2?search=x', '/en/jobs/page/2?country=CH', '/en/jobs/switzerland', '/en/jobs/page/2/x'):
            with self.subTest(link=link):
                self.assertIsNone(board.next_page(f'<a href="{link}">2</a>', 1))
        self.assertEqual(board.next_page('<a href="/en/jobs/page/2">2</a>', 1), P2)


class TheCountryIsTheFacetsAndMatchedByItsId(unittest.TestCase):
    def test_an_unknown_country_is_reported_and_nothing_more_is_read(self):
        rows, asked, note, code = run(site(), country="Narnia")
        self.assertEqual((rows, code, asked), ([], 2, [board.FIRST]))
        self.assertIn("not among the 64 countries the listing counts", note)
        self.assertIn("the worldwide list is NOT read for it", note)

    def test_a_job_spelled_otherwise_is_matched_by_the_facets_id(self):
        """The facet says «United States of America»; the jobs say «USA»."""
        self.assertNotIn("USA", [f["key"] for f in json.loads(re.search(
            r'(?s)<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', ONE).group(1))
            ["props"]["pageProps"]["jobs"]["facets"]["country"]])
        for asked in ("United States of America", "US", "us"):
            with self.subTest(asked=asked):
                rows, _, note, _ = run(site(), country=asked, max_pages=2)
                self.assertEqual(len(rows), 2)
                self.assertTrue(all(r["country"] == "US" for r in rows))
                self.assertIn("United States of America:", note)

    def test_every_facet_country_has_a_code(self):
        keys = [f["key"] for f in json.loads(re.search(
            r'(?s)<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', ONE).group(1))
            ["props"]["pageProps"]["jobs"]["facets"]["country"]]
        self.assertEqual(len(keys), 64)
        self.assertEqual(sorted(k for k in keys if k not in board.CODES), [])

    def test_a_country_without_a_code_is_reported_not_guessed(self):
        def add(d):
            d["props"]["pageProps"]["jobs"]["facets"]["country"].append({"key": "Atlantis", "doc_count": 1, "id": "9"})
        rows, asked, note, code = run(site(**{board.FIRST: with_data(ONE, add)}), country="Atlantis")
        self.assertEqual((rows, code, asked), ([], 2, [board.FIRST]))
        self.assertIn("no ISO code for", note)


class TheRecord(unittest.TestCase):
    def test_the_first_ukrainian_job(self):
        rows, _, _, _ = run(site(), max_pages=1)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["country"], r["employer"], r["posted"]),
                         ("epam:blt01515545adbc33bb", "UA", "EPAM Systems", "2026-09-29"))
        self.assertEqual(r["url"], "https://careers.epam.com/en/vacancy/"
                                   "data-devops-engineer-with-azure-databricks-senior-lead-blt01515545adbc33bb_en")
        self.assertEqual(r["title"], "Data DevOps Engineer with Azure, Databricks [Senior/Lead]")
        self.assertEqual(r["tags"], ["Remote", "Senior", "Data DevOps"])
        self.assertIsNone(r["place"])
        self.assertEqual(rows[1]["place"], "Lviv")

    def test_the_recruiters_addresses_are_never_emitted(self):
        self.assertIn("recruiter0@example.invalid", ONE)
        rows, _, note, _ = run(site(**{P2: LAST}))
        raw = json.dumps(rows)
        self.assertNotIn("@", raw)
        self.assertNotIn("contact_email\": [", raw)
        self.assertTrue(all(r["withheld_fields"] == ["contact_email"] and r["contacts_withheld"] for r in rows))
        self.assertIn("`contact_email` (the recruiters' addresses) is never emitted", note)

    def test_a_city_of_another_country_is_not_the_place(self):
        def move(d):
            j = d["props"]["pageProps"]["jobs"]["jobs"][1]          # Lviv, Ukraine
            j["country"].append({"id": "1", "name": "Poland"})
            j["city"].append({"id": "2", "name": "Krakow", "country": {"id": "1", "name": "Poland"}})
        rows, _, _, _ = run(site(**{board.FIRST: with_data(ONE, move)}), max_pages=1)
        self.assertEqual(rows[1]["place"], "Lviv")

    def test_a_job_met_on_two_pages_is_counted_once(self):
        def dup(d):
            first = json.loads(re.search(r'(?s)<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',
                                         ONE).group(1))["props"]["pageProps"]["jobs"]["jobs"][0]
            d["props"]["pageProps"]["jobs"]["jobs"].append(first)
        two = with_data(LAST, dup).replace('href="/en/jobs/page/1"', 'href="/en/jobs/page/1"><a href="/en/vacancy/'
                                           'data-devops-engineer-with-azure-databricks-senior-lead-blt01515545adbc33bb_en"')
        rows, _, note, _ = run(site(**{P2: two}))
        self.assertEqual(len(rows), 13)
        self.assertIn("1 met twice", note)

    def test_an_expired_job_is_counted_not_emitted(self):
        def expire(d):
            d["props"]["pageProps"]["jobs"]["jobs"][0]["is_expired"] = True
        rows, _, note, _ = run(site(**{board.FIRST: with_data(ONE, expire)}), max_pages=1)
        self.assertNotIn("epam:blt01515545adbc33bb", [r["ledger_id"] for r in rows])
        self.assertIn("1 expired", note)

    def test_a_job_without_its_own_link_does_not_read(self):
        unlinked = ONE.replace('href="/en/vacancy/data-devops-engineer-with-azure-databricks-senior-lead-'
                               'blt01515545adbc33bb_en"', 'href="/elsewhere"')
        self.assertNotEqual(unlinked, ONE)
        rows, _, note, code = run(site(**{board.FIRST: unlinked}), max_pages=1)
        self.assertEqual(code, 6, note)
        self.assertIn("1 that do not read", note)

    def test_query_and_limit(self):
        rows, _, note, _ = run(site(), max_pages=1, query=["python"])
        self.assertTrue(rows and all("python" in json.dumps(r).casefold() for r in rows))
        self.assertIn("not carrying the words asked for", note)
        self.assertEqual(len(run(site(), max_pages=1, limit=1)[0]), 1)


if __name__ == "__main__":
    unittest.main()
