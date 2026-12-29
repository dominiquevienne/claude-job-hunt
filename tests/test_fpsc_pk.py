"""FPSC, Pakistan (#2513): the advertisements its two sections send in their own page data, from the bodies of
2026-12-29 -- where both sections RENDER «No active Jobs» and their data holds one advertisement."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import fpsc_pk as board  # noqa: E402

FIX = os.path.join(HERE, "fixtures")
GR = "https://www.fpsc.gov.pk/Jobs?section=GR"
CSS = "https://www.fpsc.gov.pk/Jobs?section=CSS"
PDF = ("https://www.fpsc.gov.pk/uploads/content/"
       "1797595110073_PUBLISHED-Project-Staff-Situation-Vacant-Readvertisement-18-12-2026.pdf")


def fixture(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as fh:
        return fh.read()


ROOT, PGR, PCSS = (fixture(f"fpsc-pk-{n}.html") for n in ("root", "gr", "css"))


def site(**over):
    pages = {board.ROOT: ROOT, GR: PGR, CSS: PCSS}
    pages.update(over)
    return pages


def run(pages, query=(), limit=None, everything=False, today="2026-12-29"):
    """(rows, addresses asked, the note, exit code)."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        return (200, pages[url]) if pages.get(url) is not None else (404, "")

    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(query=list(query), limit=limit, all=everything), get=get, today=today)
        except SystemExit as e:
            code = e.code
    return [json.loads(line) for line in out.getvalue().splitlines()], asked, err.getvalue(), code


class TheTwoSectionsAreReadFromTheRootAndTheirOwnData(unittest.TestCase):
    def test_one_advertisement_in_three_requests(self):
        rows, asked, note, code = run(site())
        self.assertEqual(code, 0, note)
        self.assertEqual(asked, [board.ROOT, GR, CSS])
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual(r["ledger_id"], "fpsc-pk:105")
        self.assertEqual(r["title"], "Situation Vacant for the posts of QA Manager and Procurement / Inventory Officer")
        self.assertEqual((r["posted"], r["closes"], r["country"]), ("2026-12-18", "2027-01-01", "PK"))
        self.assertEqual(r["url"], PDF)
        self.assertIsNone(r["employer"])
        self.assertEqual(r["tags"], ["Others", "section GR"])

    def test_the_note_says_what_the_page_renders_and_what_its_data_holds(self):
        _, _, note, _ = run(site())
        for name in ("GR", "CSS"):
            self.assertIn(f"section {name}: the page renders «No active Jobs» and its data holds 1 item(s)", note)
        self.assertIn("1 met in both sections", note)
        self.assertIn("**1 advertisement(s) emitted**", note)
        self.assertIn("Consolidated Advertisement PDFs are NOT read", note)

    def test_a_page_that_renders_its_list_is_not_said_to_render_none(self):
        shown = PGR.replace(board.NONE_RENDERED, "Situation Vacant")
        _, _, note, _ = run(site(**{GR: shown}))
        self.assertIn("section GR: the page renders its list and its data holds 1 item(s)", note)

    def test_the_sentence_inside_the_pages_data_is_not_what_it_renders(self):
        """The flight payload may carry the sentence too: only what is outside the scripts is the render."""
        shown = PGR.replace(board.NONE_RENDERED, "Situation Vacant").replace(
            '\\"title\\":\\"Situation Vacant', '\\"note\\":\\"' + board.NONE_RENDERED + '\\",\\"title\\":\\"Situation Vacant')
        self.assertIn(board.NONE_RENDERED, shown)
        _, _, note, _ = run(site(**{GR: shown}))
        self.assertIn("section GR: the page renders its list and its data holds 1 item(s)", note)

    def test_the_section_links_are_read_from_the_root_never_composed(self):
        self.assertEqual(board.sections(ROOT), {"GR": GR, "CSS": CSS})
        rows, asked, note, code = run(site(**{board.ROOT: ROOT.replace("section=CSS", "section=XYZ")}))
        self.assertEqual(asked, [board.ROOT, GR])
        self.assertEqual(code, 6, note)
        self.assertIn("section CSS: not linked by the root", note)

    def test_a_root_without_either_section_is_a_misreading(self):
        _, asked, note, code = run(site(**{board.ROOT: "<html></html>"}))
        self.assertEqual((code, asked), (2, [board.ROOT]))
        self.assertIn("a misreading, not an empty board", note)


class WhatDoesNotRead(unittest.TestCase):
    def test_a_section_without_data_is_broken_not_empty(self):
        rows, _, note, code = run(site(**{GR: "<p>No active Jobs available in this section.</p>"}))
        self.assertEqual(code, 6, note)
        self.assertEqual(len(rows), 1)                       # CSS still carries it
        self.assertIn("section GR: HTTP 200, no data that reads", note)

    def test_a_section_that_fails_is_counted(self):
        rows, _, note, code = run(site(**{CSS: None}))
        self.assertEqual(code, 6, note)
        self.assertIn("section CSS: HTTP 404, not read", note)

    def test_an_item_without_a_dated_date_or_a_title_does_not_read(self):
        title = ('\\"title\\":\\"Situation Vacant for the posts of QA Manager and Procurement / Inventory '
                 'Officer\\"')
        for bad, good in (('\\"date\\":\\"2026-12-18\\"', '\\"date\\":\\"soon\\"'),
                          (title, '\\"title\\":\\"  \\"')):
            with self.subTest(bad=bad):
                self.assertEqual(PGR.count(bad), 1)
                broken = PGR.replace(bad, good)
                rows, _, note, code = run(site(**{GR: broken, CSS: broken}))
                self.assertEqual((rows, code), ([], 6), note)
                self.assertIn("2 item(s) or page(s) that do not read", note)

    def test_an_empty_list_is_zero_and_says_so(self):
        empty = PGR[:PGR.index('\\"initialJobs\\":') + len('\\"initialJobs\\":')] + '[]}]]\\n"])</script>\n'
        rows, _, note, code = run(site(**{GR: empty, CSS: empty}))
        self.assertEqual((rows, code), ([], 0), note)
        self.assertIn("its data holds 0 item(s)", note)


class ExpiryQueryAndLimit(unittest.TestCase):
    def test_past_its_expiry_it_is_counted_not_emitted_unless_all(self):
        rows, _, note, _ = run(site(), today="2027-01-02")
        self.assertEqual(rows, [])
        self.assertIn("1 past their expiry", note)
        rows, _, _, _ = run(site(), today="2027-01-02", everything=True)
        self.assertEqual(len(rows), 1)

    def test_on_its_last_day_it_is_still_emitted(self):
        rows, _, _, _ = run(site(), today="2027-01-01")
        self.assertEqual(len(rows), 1)

    def test_a_query_filters_on_the_title(self):
        self.assertEqual(len(run(site(), query=["procurement"])[0]), 1)
        rows, _, note, _ = run(site(), query=["surgeon"])
        self.assertEqual(rows, [])
        self.assertIn("1 not carrying the words asked for", note)

    def test_limit(self):
        self.assertEqual(run(site(), limit=0)[0], run(site())[0])       # 0 = no limit, as elsewhere
        self.assertEqual(len(run(site(), limit=1)[0]), 1)

    def test_limit_stops_at_n_of_two(self):
        other = PCSS.replace('\\"id\\":105', '\\"id\\":106')
        self.assertNotEqual(other, PCSS)
        self.assertEqual(len(run(site(**{CSS: other}))[0]), 2)
        self.assertEqual([r["id"] for r in run(site(**{CSS: other}), limit=1)[0]], ["105"])

    def test_a_pdf_on_another_host_is_not_the_address(self):
        moved = PGR.replace('href=\\\\\\"/uploads/content/', 'href=\\\\\\"https://evil.test/uploads/content/')
        self.assertNotEqual(moved, PGR)
        rows, _, _, _ = run(site(**{GR: moved}))
        self.assertEqual(rows[0]["url"], GR)


class TheHostIsTheOneWithItsOwnChain(unittest.TestCase):
    def test_the_reader_asks_the_host_that_tls_completes(self):
        import _tls
        self.assertEqual(board.HOST, "www.fpsc.gov.pk")
        self.assertIsNotNone(_tls.context_for(board.READER.host))


if __name__ == "__main__":
    unittest.main()
