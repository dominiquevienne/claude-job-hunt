"""Sri Lanka Gazette, «Posts - Vacant» (#2654): the issue dates, the English section, the notices of its PDF.

Every PDF here is built by the test, around invented notices; no real issue is kept in the repository."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
import zlib

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import gazette_lk as board  # noqa: E402

TODAY = datetime.date(2026, 12, 21)
H = "https://documents.gov.lk"


def obj(num, body):
    return b"%d 0 obj\n%s\nendobj\n" % (num, body)


def pdf(*pages):
    """Each page: [(x, y, text)] in page points, set as the Gazette sets them (a ten-point scaled matrix)."""
    out, kids, num = [b"%PDF-1.4\n"], [], 10
    out.append(obj(5, b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"))
    for runs in pages:
        ops = b"".join(b"BT /F1 1 Tf 10 0 0 10 %.1f %.1f Tm (%s) Tj ET\n" % (x, y, t.encode("cp1252")) for x, y, t in runs)
        z = zlib.compress(ops)
        out.append(obj(num, b"<</Type/Page/Resources<</Font<</F1 5 0 R>>>>/Contents %d 0 R>>" % (num + 1)))
        out.append(obj(num + 1, b"<</Filter/FlateDecode/Length %d>>\nstream\n" % len(z) + z + b"\nendstream"))
        num += 2
    return b"".join(out) + b"%%EOF"


def column(x, y, *lines):
    return [(x, y - 12 * i, t) for i, t in enumerate(lines)]


COVER = column(55, 760, "Posts \u2013 Vacant", "4246", "Examinations, Results of Examinations &c.", "4253")   # the index
NOTICE_A = column(55, 700, "Posts – Vacant", "MINISTRY OF INVENTED AFFAIRS", "Recruitment to Grade III of the",
                  "Invented Service", "APPLICATIONS are invited from citizens to fill", "the posts, to be received on",
                  "or before 05.01.2027. Late ones are rejected.")
NOTICE_B = column(310, 700, "DEPARTMENT OF MADE-UP REVENUE", "Recruitment on contract basis to the post of Keeper",
                  "01. Applications must reach the Department on or", "before 18.12.2026.")
END = column(55, 300, "Examinations, Results of Examinations &c.", "DEPARTMENT OF EXAMINATIONS", "Open Competitive Exam",
             "01. Applications close on or before 30.01.2027.")


def page_with(*cols):
    return [r for c in cols for r in c]


ISSUE_PDF = pdf(COVER, page_with(NOTICE_A, NOTICE_B), END)


def dates_page(*days):
    d = ",".join(f'\\"{x}T00:00:00.000Z\\"' for x in days)
    return 200, f'<script>self.__next_f.push([1,"{{\\"initialData\\":{{\\"dates\\":[{d}],\\"total\\":1070}}}}"])</script>'


def issue_page(uploaded="gazette-content/I-II(A) - (27.11.2026) - Press (E)_1796377539.pdf", language="ENGLISH"):
    entries = (f'{{\\"partNo\\":1,\\"sectionId\\":2,\\"section\\":\\"SECTION (IIA) – ADVERTISING\\",\\"language\\":\\"SINHALA\\",'
               f'\\"uploadedFile\\":\\"gazette-content/x (S)_1.pdf\\",\\"uploadedFileFormat\\":\\"PDF\\"}},'
               f'{{\\"partNo\\":1,\\"sectionId\\":1,\\"section\\":\\"SECTION (I) – GENERAL\\",\\"language\\":\\"ENGLISH\\",'
               f'\\"uploadedFile\\":\\"gazette-content/general (E)_2.pdf\\",\\"uploadedFileFormat\\":\\"PDF\\"}}')
    if uploaded:
        entries += (f',{{\\"partNo\\":1,\\"sectionId\\":2,\\"section\\":\\"SECTION (IIA) – ADVERTISING\\",'
                    f'\\"language\\":\\"{language}\\",\\"uploadedFile\\":\\"{uploaded}\\",\\"uploadedFileFormat\\":\\"PDF\\"}}')
    return 200, f'<script>self.__next_f.push([1,"{{\\"partContentArray\\":{{\\"1\\":{{\\"2\\":[{entries}]}}}}}}"])</script>'


F = H + "/api/content-file-proxy?file=/gazette-content/"


def run(pages, files, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return pages.get(url, (404, ""))

    def fetch(url):
        sent.append(url)
        return files.get(url, (404, b""))

    a = dict(query=[], issues=4, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, fetch=fetch, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


URL = F + "I-II(A)%20-%20(27.11.2026)%20-%20Press%20(E)_1796377539.pdf"


class TheSite(unittest.TestCase):
    def test_the_dates(self):
        self.assertEqual(board.dates(dates_page("2026-12-18", "2026-12-11")[1]), ["2026-12-18", "2026-12-11"])
        self.assertEqual(board.dates("<html></html>"), [])

    def test_the_english_section_only(self):
        self.assertEqual(board.english_section(issue_page()[1]),
                         "gazette-content/I-II(A) - (27.11.2026) - Press (E)_1796377539.pdf")
        self.assertIsNone(board.english_section(issue_page(uploaded=None)[1]))
        self.assertIsNone(board.english_section(issue_page(language="TAMIL")[1]))

    def test_the_file_address_is_the_one_the_page_shows(self):
        self.assertEqual(board.file_url("gazette-content/I-II(A) - (27.11.2026) - Press (E)_1796377539.pdf"), URL)


class ThePdf(unittest.TestCase):
    def test_the_columns_read_one_after_the_other(self):
        lines = board.lines_of(pdf(page_with(NOTICE_A, NOTICE_B)))
        self.assertEqual(lines[:3], ["Posts – Vacant", "MINISTRY OF INVENTED AFFAIRS", "Recruitment to Grade III of the"])
        self.assertEqual(lines[7], "DEPARTMENT OF MADE-UP REVENUE")

    def test_page_numbers_are_not_lines(self):
        self.assertEqual(board.lines_of(pdf([(527, 750, "4247"), (55, 700, "TEXT")])), ["TEXT"])

    def test_the_notices_of_the_section_and_not_of_the_index(self):
        found = board.notices(board.lines_of(ISSUE_PDF))
        self.assertEqual(found, [("MINISTRY OF INVENTED AFFAIRS", "Recruitment to Grade III of the Invented Service",
                                  datetime.date(2027, 1, 5)),
                                 ("DEPARTMENT OF MADE-UP REVENUE", "Recruitment on contract basis to the post of Keeper",
                                  datetime.date(2026, 12, 18))])

    def test_two_runs_on_one_baseline_keep_their_space(self):
        self.assertEqual(board.lines_of(pdf([(55, 700, "ONE"), (85, 700, "TWO")])), ["ONE TWO"])

    def test_a_long_title_stops_at_four_lines(self):
        found = board.notices(["Posts \u2013 Vacant", "MINISTRY OF LONG TITLES", "a", "b", "c", "d", "e", "f"])
        self.assertEqual(found, [("MINISTRY OF LONG TITLES", "a b c d", None)])

    def test_no_section_is_none(self):
        self.assertIsNone(board.notices(["MINISTRY OF NOTHING", "a line"]))

    def test_closing_dates(self):
        self.assertEqual(board.closing("closing date for applications is 02.03.2027 at noon"), datetime.date(2027, 3, 2))
        self.assertIsNone(board.closing("on or before 31.02.2027"))
        self.assertIsNone(board.closing("no date here"))


class TheWalk(unittest.TestCase):
    PAGES = {H + "/web/gazettes": dates_page("2026-12-18", "2026-11-27"),
             H + "/web/Gazette?date=2026-12-18": issue_page(uploaded=None),
             H + "/web/Gazette?date=2026-11-27": issue_page()}

    def test_an_issue_read_its_closed_notice_set_aside(self):
        code, rows, err, sent = run(self.PAGES, {URL: (200, ISSUE_PDF)})
        self.assertEqual(code, 0, err)
        (r,) = rows
        self.assertEqual({k: r[k] for k in ("source", "country", "title", "employer", "posted", "closes", "url")},
                         {"source": "gazette-lk", "country": "LK", "title": "Recruitment to Grade III of the Invented Service",
                          "employer": "MINISTRY OF INVENTED AFFAIRS", "posted": "2026-11-27", "closes": "2027-01-05",
                          "url": URL})
        self.assertEqual(r["ledger_id"], "gazette-lk:2026-11-27-ministry-of-invented-affairs-recruitment-to-grade-iii-of-the-invented")
        self.assertIn("1 without their English section yet; 2 notice(s), 1 past their closing date", err)
        self.assertEqual(sent, [H + "/web/gazettes", H + "/web/Gazette?date=2026-12-18", H + "/web/Gazette?date=2026-11-27", URL])

    def test_a_notice_closing_today_is_kept(self):
        today = pdf(COVER, page_with(column(55, 700, "Posts \u2013 Vacant", "MINISTRY OF TODAY", "Post of Clerk",
                                            "01. Applications on or before 21.12.2026.")), END)
        code, rows, _, _ = run(self.PAGES, {URL: (200, today)})
        self.assertEqual((code, [r["closes"] for r in rows]), (0, ["2026-12-21"]))

    def test_the_same_notice_twice_is_one_row(self):
        twice = pdf(COVER, page_with(column(55, 700, "Posts \u2013 Vacant", "MINISTRY OF ECHOES", "Post of Clerk",
                                            "01. Applications on or before 05.01.2027."),
                                     column(310, 700, "MINISTRY OF ECHOES", "Post of Clerk",
                                            "01. Applications on or before 05.01.2027.")), END)
        code, rows, err, _ = run(self.PAGES, {URL: (200, twice)})
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 met twice", err)

    def test_the_issue_cap(self):
        code, rows, _, sent = run(self.PAGES, {URL: (200, ISSUE_PDF)}, issues=1)
        self.assertEqual((code, rows, len(sent)), (0, [], 2))

    def test_the_dates_misread(self):
        for ans in ((200, "<html></html>"), (503, ""), (404, dates_page("2026-12-18")[1])):
            code, rows, err, _ = run({H + "/web/gazettes": ans}, {})
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("a misreading, not an empty board", err)

    def test_an_issue_page_lost_is_partial(self):
        pages = dict(self.PAGES); pages[H + "/web/Gazette?date=2026-12-18"] = (502, "")
        code, rows, err, _ = run(pages, {URL: (200, ISSUE_PDF)})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("issue 2026-12-18: HTTP 502", err)

    def test_a_pdf_that_does_not_read_is_partial(self):
        for ans in ((500, b""), (200, b"<html>not a pdf</html>"), (200, pdf([(55, 700, "NO SECTION HERE")])), (404, ISSUE_PDF)):
            code, rows, err, _ = run(self.PAGES, {URL: ans})
            self.assertEqual((code, rows), (board._adverts.EXIT_PARTIAL, []), ans[0])
            self.assertIn("no «Posts – Vacant» section read", err)

    def test_the_query_reads_the_ministry_too(self):
        open_b = pdf(COVER, page_with(NOTICE_A, column(310, 700, "DEPARTMENT OF MADE-UP REVENUE", "Post of Keeper",
                                                      "01. Applications on or before 18.01.2027.")), END)
        code, rows, err, _ = run(self.PAGES, {URL: (200, open_b)}, query=["revenue"])
        self.assertEqual([r["employer"] for r in rows], ["DEPARTMENT OF MADE-UP REVENUE"])
        self.assertIn("1 not carrying the words asked for", err)

    def test_the_limit(self):
        open_b = pdf(COVER, page_with(NOTICE_A, column(310, 700, "DEPARTMENT OF MADE-UP REVENUE", "Post of Keeper",
                                                      "01. Applications on or before 18.01.2027.")), END)
        code, rows, _, _ = run(self.PAGES, {URL: (200, open_b)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))

    def test_an_empty_query_dies_before_any_request(self):
        code, _, _, sent = run(self.PAGES, {}, query=["?"])
        self.assertEqual((code, sent), (2, []))

    def test_the_rules_are_read_and_only_this_host_is_sent(self):
        from unittest import mock
        for verdict, code in (({"allowed": False, "reason": "Disallow"}, board._adverts.EXIT_REFUSED),
                              ({"allowed": None, "reason": "unread"}, board._adverts.EXIT_UNKNOWN)):
            with mock.patch.object(board, "robots_allowed", lambda h, p, agents: verdict), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                board.gate(URL)
            self.assertEqual(e.exception.code, code)
        with mock.patch.object(board, "robots_allowed", lambda h, p, agents: {"allowed": True}), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            board.gate("https://www.documents.gov.lk/web/gazettes")
        self.assertEqual(e.exception.code, board._adverts.EXIT_REFUSED)

    def test_the_pdf_passes_the_guard_first(self):
        from unittest import mock
        seen = []

        def refuse(url):
            seen.append(url)
            raise SystemExit(7)
        with mock.patch.object(board, "gate", refuse), self.assertRaises(SystemExit):
            board.fetch_pdf(URL)
        self.assertEqual(seen, [URL])

    def test_the_day_is_colombo_s(self):
        self.assertEqual(board.COLOMBO.utcoffset(None), datetime.timedelta(hours=5, minutes=30))


if __name__ == "__main__":
    unittest.main()
