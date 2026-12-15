"""jobs that make sense (#2181): the French address of each advert, and the kind read from the page."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import makesense_jobs as board  # noqa: E402

TODAY = datetime.date(2026, 12, 14)
_EXIT_REFUSED = board._refusal.EXIT_REFUSED


def run(table, acknowledged=True, **over):
    """`(code, rows, stderr, addresses asked)`; `table` maps an address to its page or its HTTP code."""
    sent = []

    def get(url):
        sent.append(url)
        v = table.get(url, 404)
        return (v, "") if isinstance(v, int) else (200, v)

    args = dict(query=[], max_ads=board.MAX_ADS, full=False, max_age=60, limit=None)
    args.update(over)
    said = (True, "config.yml (a test)") if acknowledged else (False, "config.yml (a test)")
    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.object(board._refusal, "acknowledged", lambda _b: said), mock.patch.object(board._refusal, "_said", set()):
            board.cmd_list(argparse.Namespace(**args), get=get, today=TODAY)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def address(lang, slug, ident):
    return f"https://jobs.makesense.org/{lang}/jobs/{slug}-{ident}"


def sitemap(*entries):
    """`entries`: `(slug, id, lastmod)`; each advert is listed in French then in English, as on 2026-12-14."""
    out = []
    for slug, ident, mod in entries:
        for lang in ("fr", "en"):
            out.append(f"<url><loc>{address(lang, slug, ident)}</loc><lastmod>{mod}</lastmod></url>")
    return "<urlset>" + "".join(out) + "</urlset>"


# The shape of advert rnuJsBquAAQPcAsctm1L, read on 2026-12-14: the tag, then the `JobPosting`.
TAG = ('<div role="button" class="tag meta__tag tag--color-neutral tag--size-medium tag--not-cliquable '
       'tag--style-full" style="--color:var(--color-neutral);" data-v-35194318><!----> \n          {}\n'
       '         <!----></div>')


def page(kind, title="Responsable régional", posted="2026-12-07", closes="2027-01-06", employment="FULL_TIME"):
    ld = {"@context": "https://schema.org/", "@type": "JobPosting", "title": title, "datePosted": posted,
          "validThrough": closes, "employmentType": [employment],
          "hiringOrganization": {"@type": "Organization", "name": "SC2S Service Civique Solidarité Seniors"},
          "jobLocation": [{"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Paris",
                                                         "addressRegion": "Île-de-France"}}]}
    return (f'<html><body>{TAG.format(kind) if kind else ""}'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></body></html>')


A = ("sc2s-responsable-regional", "rnuJsBquAAQPcAsctm1L", "2026-12-13")
B = ("refaire-surface-candidature-spontanee", "03peh2Y4ai622msA4NWD", "2026-10-27")
C = ("jobirl-benevolat-chargee-danimation", "1ciD5YXDFrZYK9cakD2r", "2026-12-12")


class TheWrittenRefusalComesFirst(unittest.TestCase):

    def test_without_the_users_line_no_request_is_made(self):
        code, rows, err, sent = run({board.SITEMAP: sitemap(A)}, acknowledged=False)
        self.assertEqual((code, rows, sent), (_EXIT_REFUSED, [], []))
        self.assertIn("boards.makesense-jobs.terms_acknowledged: true", err)

    def test_with_it_the_board_is_read_and_the_refusal_is_said(self):
        code, rows, err, sent = run({board.SITEMAP: sitemap(A), address("fr", *A[:2]): page("CDI")})
        self.assertEqual((code, len(rows), len(sent)), (0, 1, 2))
        self.assertIn("récupérer ou d'indexer", err)


class OnlyTheFrenchAddressIsOpened(unittest.TestCase):

    def test_each_advert_is_opened_once_in_french_the_newest_lastmod_first(self):
        table = {board.SITEMAP: sitemap(B, A),
                 address("fr", *A[:2]): page("CDI"), address("fr", *B[:2]): page("CDI", title="Chargé")}
        code, rows, err, sent = run(table)
        self.assertEqual(code, 0)
        self.assertEqual(sent[1:], [address("fr", *A[:2]), address("fr", *B[:2])])
        self.assertFalse(any("/en/jobs/" in u for u in sent))
        self.assertEqual([r["id"] for r in rows], [A[1], B[1]])
        self.assertIn("2 advert(s) in the sitemap", err)

    def test_a_sitemap_with_no_french_advert_is_a_misreading(self):
        only_en = "<urlset><url><loc>" + address("en", *A[:2]) + "</loc></url></urlset>"
        code, rows, err, _ = run({board.SITEMAP: only_en})
        self.assertNotEqual(code, 0)
        self.assertEqual(rows, [])
        self.assertIn("not an empty board", err)


class TheKindComesFromThePageNotTheJobPosting(unittest.TestCase):

    def test_the_tag_is_the_kind_and_a_volunteering_advert_is_counted_apart(self):
        table = {board.SITEMAP: sitemap(A, C),
                 address("fr", *A[:2]): page("CDI"),
                 address("fr", *C[:2]): page("Bénévolat", title="Chargée d'animation")}
        code, rows, err, _ = run(table)
        self.assertEqual(code, 0)
        self.assertEqual({r["id"]: r["kind"] for r in rows}, {A[1]: "CDI", C[1]: "Bénévolat"})
        self.assertEqual({r["employment_type"][0] for r in rows}, {"FULL_TIME"})
        self.assertIn("1 of them unpaid", err)

    def test_an_internship_tag_marks_the_row_as_training(self):
        table = {board.SITEMAP: sitemap(A), address("fr", *A[:2]): page("Stage", title="Chargé de projet")}
        _, rows, _, _ = run(table)
        self.assertEqual((rows[0]["kind"], rows[0]["training"]), ("Stage", True))

    def test_a_page_without_the_tag_still_gives_its_row(self):
        table = {board.SITEMAP: sitemap(A), address("fr", *A[:2]): page(None)}
        code, rows, err, _ = run(table)
        self.assertEqual((code, rows[0]["kind"]), (0, None))
        self.assertIn("(no tag) 1", err)


class TheClosingDateOfThePublisherDecides(unittest.TestCase):

    def test_an_advert_past_its_validthrough_is_set_aside_though_the_sitemap_lists_it(self):
        # Two of the three read on 2026-12-14 were past `validThrough` (datePosted + 30 days) yet listed.
        table = {board.SITEMAP: sitemap(A, B),
                 address("fr", *A[:2]): page("CDI", posted="2026-11-09", closes="2026-12-09"),
                 address("fr", *B[:2]): page("CDI")}
        code, rows, err, _ = run(table)
        self.assertEqual((code, [r["id"] for r in rows]), (0, [B[1]]))
        self.assertIn("1 past their closing date", err)


class TheDefaultIsASample(unittest.TestCase):

    def test_max_ads_bounds_the_requests_and_the_run_says_how_many_are_not_opened(self):
        many = [(f"slug-{n}", f"{n:020d}", "2026-12-13") for n in range(5)]
        table = dict({address("fr", s, i): page("CDI") for s, i, _ in many}, **{board.SITEMAP: sitemap(*many)})
        code, rows, err, sent = run(table, max_ads=2)
        self.assertEqual((code, len(rows), len(sent)), (0, 2, 3))
        self.assertIn("3 NOT opened", err)


if __name__ == "__main__":
    unittest.main()
