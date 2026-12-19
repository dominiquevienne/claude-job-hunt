"""Jobs4BW (#2490): the «All Jobs» list, fifteen cards a page, no advert opened."""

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

import jobs4bw as board  # noqa: E402

TODAY = datetime.date(2026, 12, 19)


def card(slug, title, employer="Exploration Investment Company Botswana (EICB)",
         firm="exploration-investment-company-botswana-eicb", town="Gaborone",
         published="2026-12-19T10:05:17+02:00", deadline="31-12-2026"):
    """The shape of a card of `/jobs/` on 2026-12-19 (`deadline=None`: no «Deadline»)."""
    said = f"<span>Deadline {deadline}</span>" if deadline else ""
    when = f'<span>Published <time datetime="{published}">19-12-2026</time></span>' if published else ""
    return f'''<article class="trj-card">
<a class="trj-card__logo" href="https://jobs4bw.com/job/{slug}/" tabindex="-1" aria-hidden="true"><img class="trj-logo" alt="{employer}"></a><div class="trj-card__body"><h3 class="trj-card__title"><a href="https://jobs4bw.com/job/{slug}/">{title}</a>
<span class="trj-badge trj-badge--n">New</span></h3><p class="trj-card__meta">
<span class="trj-emp"><a href="https://jobs4bw.com/employer/{firm}/">{employer}</a></span>			<span class="trj-loc">{town}</span>			{when}
{said}</p><p class="trj-card__tags">
<span class="trj-badge">Jobs</span></p></div></article>'''


def page(*cards, last=6, whole=True):
    pager = "".join(f'<a href="https://jobs4bw.com/jobs/page/{n}/">{n}</a>' for n in range(2, last + 1))
    return "<html><body>" + "".join(cards) + pager + "</body>" + ("\n</html>" if whole else "")


def run(book, **kw):
    """`book[n]` answers page n; a page not given answers a page with no card. Returns (rows, asked, exit, note)."""
    asked = []

    def get(url):
        asked.append(url)
        n = int(url.rstrip("/").rsplit("/", 1)[1]) if "/page/" in url else 1
        got = book.get(n, "<html><body></body></html>")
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


OLD = dict(published="2026-09-01T09:00:00+02:00", deadline="15-09-2026")


class TheCard(unittest.TestCase):
    def test_a_card_reads_title_employer_town_dates_and_key(self):
        rows, *_ = run({1: page(card("business-analyst", "Business Analyst"), last=1)})
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["id"]), ("jobs4bw:business-analyst", "business-analyst"))
        self.assertEqual((r["title"], r["employer"], r["place"]),
                         ("Business Analyst", "Exploration Investment Company Botswana (EICB)", "Gaborone"))
        self.assertEqual((r["posted"], r["closes"]), ("2026-12-19", "2026-12-31"))
        self.assertEqual((r["url"], r["country"]), ("https://jobs4bw.com/job/business-analyst/", "BW"))

    def test_a_card_past_its_deadline_is_set_aside(self):
        rows, *_ = run({1: page(card("a", "A"), card("b", "B", deadline="18-12-2026"), last=1)})
        self.assertEqual([r["id"] for r in rows], ["a"])

    def test_a_card_without_a_deadline_is_kept_while_young(self):
        rows, *_ = run({1: page(card("a", "A", deadline=None),
                                card("b", "B", deadline=None, published="2026-09-01T09:00:00+02:00"), last=1)})
        self.assertEqual([r["id"] for r in rows], ["a"])

    def test_an_employer_card_is_not_a_job(self):
        employer = ('<article class="trj-card trj-ecard" data-label="New Jobs"><div class="trj-card__body">'
                    '<h3 class="trj-card__title"><a href="https://jobs4bw.com/employer/kansai-plascon/">New Jobs '
                    '(1 Position) at Kansai Plascon</a></h3></div></article>')
        rows, _, code, note = run({1: page(card("a", "A"), employer, last=1)})
        self.assertEqual(([r["id"] for r in rows], code), (["a"], board._adverts.EXIT_PARTIAL))
        self.assertIn("1 card(s) or page(s) that do not read", note)

    def test_a_query_reads_title_employer_and_town(self):
        rows, *_ = run({1: page(card("a", "Secretary"), card("b", "Driver", town="Maun"), last=1)}, query=["maun"])
        self.assertEqual([r["id"] for r in rows], ["b"])

    def test_an_empty_query_dies_before_any_request(self):
        rows, asked, code, _ = run({1: page(card("a", "A"))}, query=["--"])
        self.assertEqual((rows, asked, code), ([], [], board._adverts.EXIT_BROKEN))


class TheWalk(unittest.TestCase):
    def test_pages_are_asked_by_path(self):
        _, asked, *_ = run({1: page(card("a", "A"), last=3), 2: page(card("b", "B"), last=3),
                            3: page(card("c", "C"), last=3)})
        self.assertEqual(asked, ["https://jobs4bw.com/jobs/", "https://jobs4bw.com/jobs/page/2/",
                                 "https://jobs4bw.com/jobs/page/3/"])

    def test_the_walk_stops_at_the_last_page_the_pager_names(self):
        _, asked, code, note = run({1: page(card("a", "A"), last=2), 2: page(card("b", "B"), last=2),
                                    3: page(card("c", "C"), last=2)})
        self.assertEqual((len(asked), code), (2, 0))
        self.assertIn("page 2, the last the pager names", note)

    def test_the_walk_stops_at_a_page_older_than_max_age(self):
        rows, asked, _, note = run({1: page(card("a", "A")), 2: page(card("o", "O", **OLD)), 3: page(card("c", "C"))})
        self.assertEqual((len(asked), [r["id"] for r in rows]), (2, ["a"]))
        self.assertIn("every card was published more than 60 days ago", note)

    def test_an_undated_card_keeps_the_walk_going(self):
        _, asked, *_ = run({1: page(card("a", "A")), 2: page(card("o", "O", **OLD), card("u", "U", published=None)),
                            3: page(card("p", "P", **OLD))})
        self.assertEqual(len(asked), 3)

    def test_the_page_cap_bounds_the_walk(self):
        _, asked, _, note = run({n: page(card(str(n), "A")) for n in range(1, 7)}, pages=3)
        self.assertEqual(len(asked), 3)
        self.assertIn("stopped at the page cap", note)

    def test_a_card_seen_on_two_pages_is_emitted_once(self):
        rows, *_ = run({1: page(card("a", "A"), last=2), 2: page(card("a", "A"), last=2)})
        self.assertEqual([r["id"] for r in rows], ["a"])

    def test_limit_stops_emitting(self):
        rows, *_ = run({1: page(card("a", "A"), card("b", "B"), card("c", "C"), last=1)}, limit=2)
        self.assertEqual(len(rows), 2)


class TheMisreading(unittest.TestCase):
    def test_a_first_page_without_a_card_dies(self):
        rows, _, code, note = run({1: "<html><body>Maintenance</body></html>"})
        self.assertEqual((rows, code), ([], board._adverts.EXIT_BROKEN))
        self.assertIn("no job card read", note)

    def test_a_cut_first_page_dies(self):
        _, _, code, _ = run({1: page(card("a", "A"), whole=False)})
        self.assertEqual(code, board._adverts.EXIT_BROKEN)

    def test_a_refused_first_page_dies_even_with_a_whole_body(self):
        rows, _, code, _ = run({1: (403, page(card("a", "A")))})
        self.assertEqual((rows, code), ([], board._adverts.EXIT_BROKEN))

    def test_a_later_page_that_does_not_read_ends_the_walk_as_partial(self):
        rows, asked, code, note = run({1: page(card("a", "A")), 2: (500, "")})
        self.assertEqual(([r["id"] for r in rows], len(asked), code), (["a"], 2, board._adverts.EXIT_PARTIAL))
        self.assertIn("page 2, which did not read", note)


if __name__ == "__main__":
    unittest.main()
