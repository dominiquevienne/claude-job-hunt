"""HSE jobs, Ireland (#2655): the list, ten a page, until the total it states."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import hse_ie as board  # noqa: E402

L = "https://about.hse.ie/jobs/job-search/"


def item(slug="senior-cardiacphysiologist-107982", title="Senior CardiacPhysiologist 107982",
         cat="Health and Social Care Professionals", county="Dublin South", when="2026-12-18T15:47:43.967571Z"):
    """One item as the site writes it (2026-12-21)."""
    c = f'<p class="hse-u-margin-bottom-2 hse-body-s">Category: {cat}</p>' if cat is not None else ""
    k = f'<p class="hse-u-margin-bottom-2 hse-body-s">County: {county}</p>' if county is not None else ""
    t = (f'<li data-testid="hse-publication-date-updated">Date posted<!-- -->:<!-- --> <time dateTime="{when}">'
         f'18 December 2026</time></li>') if when is not None else ""
    return (f'<li class="hse-listing__item hse-u-padding-bottom-3" data-testid="hse-listing__item"><article>'
            f'<h3 class="hse-listing__item__heading" id="{title}"><a class="hse-listing__link hse-heading-xs '
            f'hse-u-margin-bottom-0" data-testid="hse-listing__link" href="/jobs/job-search/{slug}/">{title}</a></h3>'
            f'{c}{k}<ul class="hse-list-inline hse-body-s hse-u-text-color_hse-grey-700">{t}<li data-testid='
            f'"hse-publication-topics"><span class="hse-u-visually-hidden">: </span></li></ul></article></li>')


def page(*items, first=1, of=None):
    of = len(items) if of is None else of
    return 200, (f'<html><h2 data-testid="hse-listing__title" class="x">Showing {first} to {first + len(items) - 1} '
                 f'of {of} results</h2><ol class="hse-listing__list">' + "".join(items) + '</ol></html>')


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], pages=25, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


def many(prefix, n):
    return [item(slug=f"{prefix}-{i}", title=f"Staff Nurse {prefix} {i}") for i in range(n)]


class TheItems(unittest.TestCase):
    def test_an_item_reads_whole(self):
        (r,) = board.items(page(item())[1])
        self.assertEqual(r, {"source": "hse-ie", "country": "IE", "ledger_id": "hse-ie:senior-cardiacphysiologist-107982",
                             "id": "senior-cardiacphysiologist-107982", "url": f"{L}senior-cardiacphysiologist-107982/",
                             "title": "Senior CardiacPhysiologist 107982", "employer": None, "place": "Dublin South",
                             "tags": ["Health and Social Care Professionals"], "posted": "2026-12-18"})

    def test_an_irish_slug_reads(self):
        (r,) = board.items(page(item(slug="social-worker-principal-oibrí-sóisialta-príomhaí-chw123sw26"))[1])
        self.assertEqual(r["id"], "social-worker-principal-oibrí-sóisialta-príomhaí-chw123sw26")

    def test_what_is_missing_is_none(self):
        (r,) = board.items(page(item(cat=None, county=None, when=None))[1])
        self.assertEqual((r["tags"], r["place"], r["posted"]), (None, None, None))
        (r,) = board.items(page(item(when="2026-13-40T00:00:00Z"))[1])
        self.assertIsNone(r["posted"])

    def test_an_item_without_a_link_or_a_title_is_counted(self):
        self.assertEqual(board.items(page(item(title=" "), item(slug="Bad Slug"))[1]), [None, None])

    def test_the_total(self):
        self.assertEqual(board.total(page(item(), of=180)[1]), 180)
        self.assertIsNone(board.total("<html></html>"))


class TheWalk(unittest.TestCase):
    def test_pages_until_the_stated_total(self):
        code, rows, err, sent = run({f"{L}?page=1": page(*many("a", 10), of=15),
                                     f"{L}?page=2": page(*many("b", 5), first=11, of=15)})
        self.assertEqual((code, len(rows), sent), (0, 15, [f"{L}?page=1", f"{L}?page=2"]))
        self.assertIn("the stated total, 15", err)

    def test_the_first_page_misread(self):
        for ans in ((200, "<html></html>"), (503, ""), (200, "<html>" + item() + "</html>"),
                    (404, page(item())[1])):
            code, rows, err, _ = run({f"{L}?page=1": ans})
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("a misreading, not an empty board", err)

    def test_a_later_page_lost_is_partial(self):
        code, rows, err, _ = run({f"{L}?page=1": page(*many("a", 10), of=20), f"{L}?page=2": (502, "")})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 10))
        self.assertIn("page 2, HTTP 502", err)

    def test_an_empty_page_short_of_the_total_is_partial(self):
        code, rows, err, _ = run({f"{L}?page=1": page(*many("a", 10), of=20), f"{L}?page=2": page(first=11, of=20)})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 10))
        self.assertIn("page 2, which holds no item", err)

    def test_the_page_cap_is_not_partial(self):
        code, rows, err, sent = run({f"{L}?page=1": page(*many("a", 10), of=20)}, pages=1)
        self.assertEqual((code, len(rows), len(sent)), (0, 10, 1))
        self.assertIn("the page cap", err)

    def test_an_item_that_does_not_read_is_partial(self):
        code, rows, _, _ = run({f"{L}?page=1": page(item(), item(slug="x", title=""))})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))

    def test_met_twice(self):
        code, rows, err, _ = run({f"{L}?page=1": page(item(), item())})
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 met twice", err)

    def test_the_query_reads_county_and_category(self):
        p = page(item(slug="a", title="Staff Nurse", county="Mayo", cat="Nursing and Midwifery"),
                 item(slug="b", title="Clerk", county="Cork", cat="Management/Admin/ICT"),
                 item(slug="c", title="Porter", county="Sligo", cat="General Support"))
        for words, ids in ((["mayo"], ["a"]), (["admin"], ["b"]), (["porter"], ["c"])):
            code, rows, err, _ = run({f"{L}?page=1": p}, query=words)
            self.assertEqual([r["id"] for r in rows], ids, words)
        self.assertIn("2 not carrying the words asked for", err)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, _, sent = run({}, query=["-"])
        self.assertEqual((code, sent), (2, []))

    def test_the_limit(self):
        code, rows, _, _ = run({f"{L}?page=1": page(*many("a", 5))}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))

    def test_the_host(self):
        self.assertEqual((board.READER.host, board.page_url(3)), ("about.hse.ie", f"{L}?page=3"))


if __name__ == "__main__":
    unittest.main()
