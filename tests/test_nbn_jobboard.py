"""Nefesh B'Nefesh Job Board (#2502): the WP Job Manager feed, ten dated jobs a page."""

import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime
import io
import json
import os
import sys
import types
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import nbn_jobboard as board  # noqa: E402

TODAY = datetime.date(2026, 12, 19)


def item(slug, title="CA Attorney", day="Thu, 17 Dec 2026 19:44:23 +0000", company="NBN Recruitment",
         place="Central Region, Israel, Tel Aviv", kind="From Home, Part Time"):
    """The shape of an `<item>` of `/jobboard/?feed=job_feed` on 2026-12-19 (`None` drops a field)."""
    f = lambda tag, v: f"<{tag}><![CDATA[{v}]]></{tag}>" if v is not None else ""
    return (f"\n\t<item>\n\t\t<title>{title}</title>\n\t\t<link>https://www.nbn.org.il/jobboard/job/{slug}/</link>\n"
            f"\t\t<dc:creator><![CDATA[Rachel Tavdi]]></dc:creator>\n\t\t<pubDate>{day}</pubDate>\n"
            f"\t\t<description><![CDATA[Secret text of the advert]]></description>\n"
            f"{f('job_listing:job_type', kind)}{f('job_listing:company', company)}{f('job_listing:location', place)}"
            f"\n\t</item>")


def feed(*items, whole=True):
    return ('<?xml version="1.0"?><rss version="2.0"><channel><title>Feed</title>' + "".join(items)
            + "</channel>" + ("\n</rss>" if whole else ""))


def run(book, **kw):
    """`book[n]` answers feed page n; a page not given answers an empty feed. Returns (rows, asked, exit, note)."""
    asked = []

    def get(url):
        asked.append(url)
        n = int(url.rsplit("=", 1)[1]) if "paged=" in url else 1
        got = book.get(n, feed())
        return got if isinstance(got, tuple) else (200, got)

    a = types.SimpleNamespace(query=kw.get("query", []), max_age=kw.get("max_age", 60), pages=kw.get("pages", 40),
                              limit=kw.get("limit"))
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(a, get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], asked, code, err.getvalue()


OLD = dict(day="Mon, 01 Sep 2026 09:00:00 +0000")


class TheJob(unittest.TestCase):
    def test_a_job_reads_title_company_place_type_date_and_key(self):
        rows, *_ = run({1: feed(item("ca-attorney"))})
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["country"]),
                         ("nbn-jobboard:ca-attorney", "https://www.nbn.org.il/jobboard/job/ca-attorney/", "IL"))
        self.assertEqual((r["title"], r["employer"], r["place"], r["employment_type"], r["posted"]),
                         ("CA Attorney", "NBN Recruitment", "Central Region, Israel, Tel Aviv", "From Home, Part Time",
                          "2026-12-17"))
        self.assertNotIn("Secret text", json.dumps(rows))

    def test_a_missing_field_is_none(self):
        rows, *_ = run({1: feed(item("a", company=None, place=None))})
        self.assertEqual((rows[0]["employer"], rows[0]["place"]), (None, None))

    def test_an_untitled_job_is_counted_apart_not_as_a_misreading(self):
        rows, _, code, note = run({1: feed(item("100040436", title=""), item("b"))})
        self.assertEqual(([r["id"] for r in rows], code), (["b"], 0))
        self.assertIn("1 published with an empty title", note)

    def test_an_item_outside_the_job_board_does_not_read(self):
        stray = item("x").replace("/jobboard/job/x/", "/aliyah/x/")
        rows, _, code, note = run({1: feed(stray, item("b"))})
        self.assertEqual(([r["id"] for r in rows], code), (["b"], board._adverts.EXIT_PARTIAL))
        self.assertIn("does not read as a job", note)

    def test_an_old_job_is_set_aside(self):
        rows, *_ = run({1: feed(item("a"), item("o", **OLD))})
        self.assertEqual([r["id"] for r in rows], ["a"])

    def test_a_query_reads_title_company_and_place(self):
        rows, *_ = run({1: feed(item("a"), item("b", place="Jerusalem, Jerusalem Area"))}, query=["jerusalem"])
        self.assertEqual([r["id"] for r in rows], ["b"])

    def test_an_empty_query_dies_before_any_request(self):
        rows, asked, code, _ = run({1: feed(item("a"))}, query=["--"])
        self.assertEqual((rows, asked, code), ([], [], board._adverts.EXIT_BROKEN))

    def test_a_date_that_does_not_parse_is_no_date(self):
        self.assertIsNone(board.day_of("yesterday"))
        self.assertIsNone(board.day_of(None))


class TheWalk(unittest.TestCase):
    def test_pages_are_asked_by_paged(self):
        _, asked, *_ = run({1: feed(item("a")), 2: feed(item("b"))})
        self.assertEqual(asked, ["https://www.nbn.org.il/jobboard/?feed=job_feed",
                                 "https://www.nbn.org.il/jobboard/?feed=job_feed&paged=2",
                                 "https://www.nbn.org.il/jobboard/?feed=job_feed&paged=3"])

    def test_an_empty_page_is_the_end_of_the_feed(self):
        _, _, code, note = run({1: feed(item("a"))})
        self.assertEqual(code, 0)
        self.assertIn("page 2, which holds no job: the end of the feed", note)

    def test_the_walk_stops_at_a_page_of_old_jobs(self):
        rows, asked, _, note = run({1: feed(item("a")), 2: feed(item("o", **OLD)), 3: feed(item("c"))})
        self.assertEqual((len(asked), [r["id"] for r in rows]), (2, ["a"]))
        self.assertIn("every job was published more than 60 days ago", note)

    def test_an_undated_job_keeps_the_walk_going(self):
        _, asked, *_ = run({1: feed(item("a")), 2: feed(item("o", **OLD), item("u", day="soon")),
                            3: feed(item("o2", **OLD))})
        self.assertEqual(len(asked), 3)

    def test_the_page_cap_bounds_the_walk(self):
        _, asked, _, note = run({n: feed(item(str(n))) for n in range(1, 7)}, pages=3)
        self.assertEqual(len(asked), 3)
        self.assertIn("stopped at the page cap", note)

    def test_a_job_seen_twice_is_emitted_once(self):
        rows, *_ = run({1: feed(item("a")), 2: feed(item("a"))})
        self.assertEqual(len(rows), 1)

    def test_limit_stops_emitting(self):
        rows, *_ = run({1: feed(item("a"), item("b"), item("c"))}, limit=2)
        self.assertEqual(len(rows), 2)


class TheMisreading(unittest.TestCase):
    def test_a_first_page_without_a_job_dies(self):
        rows, _, code, note = run({1: feed()})
        self.assertEqual((rows, code), ([], board._adverts.EXIT_BROKEN))
        self.assertIn("no job read", note)

    def test_a_cut_first_page_dies(self):
        _, _, code, _ = run({1: feed(item("a"), whole=False)})
        self.assertEqual(code, board._adverts.EXIT_BROKEN)

    def test_a_refused_first_page_dies_even_with_a_whole_body(self):
        rows, _, code, _ = run({1: (403, feed(item("a")))})
        self.assertEqual((rows, code), ([], board._adverts.EXIT_BROKEN))

    def test_a_later_page_that_does_not_read_ends_the_walk_as_partial(self):
        rows, asked, code, note = run({1: feed(item("a")), 2: (500, "")})
        self.assertEqual((len(rows), len(asked), code), (1, 2, board._adverts.EXIT_PARTIAL))
        self.assertIn("page 2, which did not read", note)

    def test_a_cut_later_page_is_not_the_end_of_the_feed(self):
        _, _, code, note = run({1: feed(item("a")), 2: feed(item("b"), whole=False)})
        self.assertEqual(code, board._adverts.EXIT_PARTIAL)
        self.assertIn("page 2, which did not read", note)


if __name__ == "__main__":
    unittest.main()
