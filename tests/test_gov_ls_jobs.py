"""Government of Lesotho, «Jobs» (#2496): the civil service's vacancy circulars, one row a circular."""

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

import gov_ls_jobs as board  # noqa: E402

TODAY = datetime.date(2026, 12, 19)


def entry(slug, title):
    """The shape of an entry of `/jobs/` on 2026-12-19."""
    return (f'<div class="media-body"><h3 class="media-heading" style="padding-top: 0px;">\n'
            f'<a style="font-weight: 700" href="https://www.gov.ls/download/{slug}/">{title}</a>\n'
            f'<span class="text-muted ml-4">877.32 KB</span></h3></div>')


def page(*entries, last=3, whole=True):
    pager = "".join(f'<a class="page-numbers" href="https://www.gov.ls/jobs/?cp={n}">{n}</a>' for n in range(2, last + 1))
    return "<html><body>" + "".join(entries) + pager + "</body>" + ("\n</html>" if whole else "")


def own(day):
    return f'<html><script type="application/ld+json">{{"datePublished":"{day}T08:02:15+00:00"}}</script></html>'


def run(book, pages_of=None, **kw):
    """`book[n]` answers list page n, `pages_of[slug]` a circular's own page. Returns (rows, asked, exit, note)."""
    asked, pages_of = [], pages_of or {}

    def get(url):
        asked.append(url)
        if "/download/" in url:
            got = pages_of.get(url.rstrip("/").rsplit("/", 1)[1], (404, ""))
        else:
            got = book.get(int(url.rsplit("=", 1)[1]) if "?cp=" in url else 1, "<html><body></body></html>")
        return got if isinstance(got, tuple) else (200, got)

    a = types.SimpleNamespace(query=kw.get("query", []), max_age=kw.get("max_age", 60), pages=kw.get("pages", 10),
                              limit=kw.get("limit"))
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(a, get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], asked, code, err.getvalue()


HEALTH = entry("vacant-posts-at-the-ministry-of-health-18-12-2026", "VACANT POSTS AT THE MINISTRY OF HEALTH - 18/12/2026")
OLD = entry("permanent-secretaries-vacant-posts-07-09-2026", "PERMANENT SECRETARIES VACANT POSTS - 07/09/2026")


class TheEntry(unittest.TestCase):
    def test_a_circular_reads_title_page_date_and_key(self):
        rows, asked, *_ = run({1: page(HEALTH, last=1)})
        r = rows[0]
        self.assertEqual(r["ledger_id"], "gov-ls-jobs:vacant-posts-at-the-ministry-of-health-18-12-2026")
        self.assertEqual((r["title"], r["posted"], r["country"], r["closes"]),
                         ("VACANT POSTS AT THE MINISTRY OF HEALTH - 18/12/2026", "2026-12-18", "LS", None))
        self.assertEqual(r["url"], "https://www.gov.ls/download/vacant-posts-at-the-ministry-of-health-18-12-2026/")
        self.assertEqual(len(asked), 1, "a dated title opens no circular page")

    def test_a_title_without_a_date_opens_its_page_for_one(self):
        rows, asked, *_ = run({1: page(entry("judiciary-6", "JUDICIARY VACANCIES -EXTERNAL CIRCULAR NO.6 OF 2026"),
                                       last=1)}, {"judiciary-6": own("2026-12-01")})
        self.assertEqual((rows[0]["posted"], asked[-1]), ("2026-12-01", "https://www.gov.ls/download/judiciary-6/"))

    def test_an_undated_page_leaves_the_row_undated_and_kept(self):
        rows, _, _, note = run({1: page(entry("dps", "DPS ADVERT"), last=1)}, {"dps": (200, "<html></html>")})
        self.assertEqual((len(rows), rows[0]["posted"]), (1, None))
        self.assertIn("1 without a date", note)

    def test_what_is_not_a_post_is_set_aside_unopened(self):
        rows, asked, _, note = run({1: page(
            entry("eoi", "EOI :EVALUATION AND ASSESSMENT OF LESOTHO NATIONAL BROADCASTING"),
            entry("reoi", "Financial Management Specialist REoI - Published"),
            entry("form", "G.P. 103 - GOVERNMENT APPLICATION FORM FOR FIRST APPOINTMENT."),
            entry("bold", "𝐏𝐮𝐛𝐥𝐢𝐜 𝐈𝐧𝐯𝐢𝐭𝐞𝐝 𝐭𝐨 𝐒𝐡𝐚𝐩𝐞 𝐋𝐞𝐬𝐨𝐭𝐡𝐨'𝐬 𝐏𝐨𝐥𝐢𝐜𝐲"),
            entry("corr", "CORRIGENDUM"), HEALTH, last=1)})
        self.assertEqual(([r["id"][:6] for r in rows], len(asked)), (["vacant"], 1))
        self.assertIn("set aside: 5 that are not a post", note)

    def test_an_eoi_that_names_a_position_is_still_set_aside(self):
        rows, *_ = run({1: page(entry("eoi", "EOI FOR THE POSITION OF M&E CONSULTANT - 10/12/2026"), HEALTH, last=1)})
        self.assertEqual([r["id"][:6] for r in rows], ["vacant"])

    def test_a_refused_circular_page_gives_no_date(self):
        rows, *_ = run({1: page(entry("j", "JUDICIARY VACANCIES"), last=1)}, {"j": (403, own("2026-12-01"))})
        self.assertEqual(rows[0]["posted"], None)

    def test_an_advert_and_a_position_are_posts(self):
        rows, *_ = run({1: page(entry("a", "CIRCULAR NO.2 OF 2026 PS's ADVERT - 01/12/2026"),
                                entry("b", "Corrigendum of DPS Position - 02/12/2026"),
                                entry("c", "VACANT PERMANENT SECRETARY POSITIONS - 03/12/2026"), last=1)})
        self.assertEqual([r["id"] for r in rows], ["a", "b", "c"])

    def test_mathematical_letters_read_as_plain(self):
        self.assertEqual(board.title_of("𝐕𝐀𝐂𝐀𝐍𝐓 𝐏𝐎𝐒𝐓𝐒"), "VACANT POSTS")

    def test_a_date_that_does_not_exist_is_no_date(self):
        self.assertIsNone(board.said_in("VACANT POSTS - 31/02/2026"))

    def test_a_query_reads_the_title(self):
        rows, *_ = run({1: page(HEALTH, entry("j", "JUDICIAL VACANCIES - 10/12/2026"), last=1)}, query=["judicial"])
        self.assertEqual([r["id"] for r in rows], ["j"])

    def test_an_empty_query_dies_before_any_request(self):
        rows, asked, code, _ = run({1: page(HEALTH)}, query=["--"])
        self.assertEqual((rows, asked, code), ([], [], board._adverts.EXIT_BROKEN))


class TheWalk(unittest.TestCase):
    def test_pages_are_asked_by_cp(self):
        _, asked, *_ = run({1: page(HEALTH), 2: page(entry("b", "VACANT POST - 10/12/2026")),
                            3: page(entry("c", "VACANT POST - 11/12/2026"))})
        self.assertEqual(asked, ["https://www.gov.ls/jobs/", "https://www.gov.ls/jobs/?cp=2",
                                 "https://www.gov.ls/jobs/?cp=3"])

    def test_the_walk_stops_at_the_last_page_the_pager_names(self):
        _, asked, code, note = run({1: page(HEALTH, last=2), 2: page(entry("b", "VACANT POST - 10/12/2026"), last=2),
                                    3: page(entry("c", "VACANT POST - 11/12/2026"))})
        self.assertEqual((len(asked), code), (2, 0))
        self.assertIn("page 2, the last the pager names", note)

    def test_the_walk_stops_at_a_page_of_old_circulars(self):
        rows, asked, _, note = run({1: page(HEALTH), 2: page(OLD), 3: page(entry("c", "VACANT POST - 11/12/2026"))})
        self.assertEqual((len(asked), [r["id"][:6] for r in rows]), (2, ["vacant"]))
        self.assertIn("every vacancy was published more than 60 days ago", note)

    def test_a_page_of_only_other_entries_does_not_end_the_walk(self):
        _, asked, *_ = run({1: page(HEALTH), 2: page(entry("eoi", "EOI :EVALUATION")),
                            3: page(entry("c", "VACANT POST - 11/12/2026"))})
        self.assertEqual(len(asked), 2, "a page with no fresh vacancy ends the walk, whatever else it holds")

    def test_an_undated_circular_keeps_the_walk_going(self):
        _, asked, *_ = run({1: page(HEALTH), 2: page(OLD, entry("u", "DPS ADVERT")), 3: page(OLD)},
                           {"u": (200, "<html></html>")})
        self.assertEqual([u for u in asked if "/jobs/" in u][-1], "https://www.gov.ls/jobs/?cp=3")

    def test_the_page_cap_bounds_the_walk(self):
        _, asked, _, note = run({n: page(entry(str(n), "VACANT POST - 18/12/2026"), last=6) for n in range(1, 7)},
                                pages=2)
        self.assertEqual(len(asked), 2)
        self.assertIn("stopped at the page cap", note)

    def test_a_circular_seen_twice_is_emitted_once(self):
        rows, *_ = run({1: page(HEALTH, last=2), 2: page(HEALTH, last=2)})
        self.assertEqual(len(rows), 1)

    def test_limit_stops_emitting(self):
        rows, *_ = run({1: page(*(entry(c, f"VACANT POST {c} - 18/12/2026") for c in "abc"), last=1)}, limit=2)
        self.assertEqual(len(rows), 2)


class TheMisreading(unittest.TestCase):
    def test_a_first_page_without_an_entry_dies(self):
        rows, _, code, note = run({1: "<html><body>Maintenance</body></html>"})
        self.assertEqual((rows, code), ([], board._adverts.EXIT_BROKEN))
        self.assertIn("no circular read", note)

    def test_a_cut_first_page_dies(self):
        _, _, code, _ = run({1: page(HEALTH, whole=False)})
        self.assertEqual(code, board._adverts.EXIT_BROKEN)

    def test_a_refused_first_page_dies_even_with_a_whole_body(self):
        rows, _, code, _ = run({1: (403, page(HEALTH))})
        self.assertEqual((rows, code), ([], board._adverts.EXIT_BROKEN))

    def test_a_later_page_that_does_not_read_ends_the_walk_as_partial(self):
        rows, asked, code, note = run({1: page(HEALTH), 2: (500, "")})
        self.assertEqual((len(rows), len(asked), code), (1, 2, board._adverts.EXIT_PARTIAL))
        self.assertIn("page 2, which did not read", note)


if __name__ == "__main__":
    unittest.main()
