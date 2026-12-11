"""Two Guyanese public employers: GPL (#2137) writes its closing dates, the Supreme Court (#2138) only says «Open»."""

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

import gpl_gy  # noqa: E402
import supremecourt_gy as court  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
D = datetime.date
FILES = "https://supremecourt.gy/sites/default/files/"


def run(fn, answer, max_age=60, **more):
    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            fn(argparse.Namespace(max_age=max_age), get=lambda url: answer if isinstance(answer, tuple) else (200, answer), today=TODAY, **more)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue()


def gpl_row(slug="driver-operators-11", title="DRIVER/OPERATORS", closes="December 15, 2026", status="Open"):
    """Markup served on 2026-12-10 at 20:05:13Z."""
    return (f'<div class="vacancy row"><div class="title"> <a href="https://gplinc.com/vacancy/{slug}/">{title}</a></div><div class="meta">'
            f'<div class="status open"> <span>Status</span> {status}</div><div class="date"> <span>Closing Date: </span>{closes} </div></div></div>')


def gpl(*rows):
    return "<h2>Current Vacancies</h2><div class=\"vacancies\">" + "".join(rows) + "</div>"


class GplWritesItsClosingDates(unittest.TestCase):

    def test_the_served_rows_read_and_a_closed_one_is_counted(self):
        code, rows, err = run(gpl_gy.cmd_list, gpl(gpl_row(), gpl_row("a", "CLERK", "December 10, 2026"), gpl_row("b", "COOK", "December 9, 2026"),
                                                   gpl_row("c", "GUARD", status="Closed")))
        self.assertEqual((code, [(r["id"], r["title"], r["closes"], r["country"]) for r in rows]),
                         (0, [("driver-operators-11", "DRIVER/OPERATORS", "2026-12-15", "GY"), ("a", "CLERK", "2026-12-10", "GY")]), err)
        self.assertEqual(rows[0]["url"], "https://gplinc.com/vacancy/driver-operators-11/")
        self.assertIn("1 whose status is not «Open»", err)
        self.assertIn("2 closed by the advert's own date or word", err)

    def test_an_empty_list_is_a_zero_only_on_the_page_we_know(self):
        self.assertEqual(run(gpl_gy.cmd_list, gpl())[:2], (0, []))
        for bad in ("<html></html>", (403, ""), (0, ""), gpl(gpl_row().replace('class="title"', "x"))):
            code, rows, err = run(gpl_gy.cmd_list, bad)
            self.assertEqual((code, rows), (6, []), err)
            self.assertIn("not an empty page", err)
        code, rows, _err = run(gpl_gy.cmd_list, gpl(gpl_row(), gpl_row().replace('class="title"', "x")))
        self.assertEqual((code, len(rows)), (6, 1))


def court_row(title="Chief Editor", files=("Chief Editor JD.pdf", "Verbatim Court Reporting Unit Advertisement.pdf"), status="Open"):
    """Markup served on 2026-12-10 at 20:05:20Z."""
    links = ", ".join(f'<span class="file"><img alt="PDF icon" src="/x.png" /> <a href="{FILES}{n.replace(" ", "%20")}" type="application/pdf; length=1">{n}</a></span>'
                      for n in files)
    return (f'<tr class="odd views-row-first">\n<td class="views-field views-field-title" >\n {title} </td>\n<td class="views-field views-field-field-vacancy-document" >\n'
            f' {links} </td>\n<td class="views-field views-field-field-vacancy-status" >\n {status} </td>\n</tr>')


def table(*rows):
    return '<table class="views-table cols-3 table" ><thead><tr><th>Vacancy</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>"


class TheAgeOfTheFileDecidesWhereEveryRowSaysOpen(unittest.TestCase):

    def test_an_open_row_with_an_old_file_is_set_aside_and_a_recent_one_leaves(self):
        asked, dates = [], {"Old%20Advertisement.pdf": D(2026, 5, 20), "New%20Advertisement.pdf": D(2026, 12, 1), "Re%20Advertisement.pdf": D(2026, 10, 11)}

        def dated(url):
            asked.append(url)
            return dates[url[len(FILES):]]
        code, rows, err = run(court.cmd_list, table(court_row("Registrar", ("Registrar JD.pdf", "Old Advertisement.pdf")),
                                                    court_row("Legal Clerk II", ("Old Advertisement.pdf", "New Advertisement.pdf", "Application Form.pdf")),
                                                    court_row("Janitor", ("Re Advertisement.pdf",))), dated=dated)
        self.assertEqual((code, [(r["id"], r["posted"], r["closes"]) for r in rows]), (0, [("legal-clerk-ii", "2026-12-01", None), ("janitor", "2026-10-11", None)]), err)
        self.assertIn("1 with no closing date and posted more than 60 days ago", err)
        self.assertFalse([u for u in asked if "Advertisement" not in u])       # neither the job description nor the form

    def test_all_old_says_zero_open_and_a_closed_row_asks_no_file(self):
        code, rows, err = run(court.cmd_list, table(court_row()), dated=lambda u: D(2026, 5, 20))
        self.assertEqual((code, rows), (0, []))
        self.assertIn("0 open today among the 1 read, the newest posted 2026-05-20", err)
        code, rows, err = run(court.cmd_list, table(court_row(status="Closed")), dated=lambda u: self.fail("a file was asked"))
        self.assertEqual((code, rows), (0, []))

    def test_a_row_without_a_date_is_emitted_and_counted(self):
        _c, rows, err = run(court.cmd_list, table(court_row(files=())), dated=lambda u: None)
        self.assertEqual([(r["url"], r["posted"]) for r in rows], [(court.LIST, None)])
        self.assertIn("1 whose advertisement gives no date", err)

    def test_the_file_is_asked_by_head_and_a_failure_is_no_date(self):
        url = FILES + "Old%20Advertisement.pdf"
        answer = mock.MagicMock()
        for said, want in (("Wed, 20 May 2026 19:17:54 GMT", D(2026, 5, 20)), (None, None), ("soon", None)):
            answer.__enter__.return_value.headers = {"Last-Modified": said} if said else {}
            with mock.patch.object(court, "robots_allowed", return_value={"allowed": True}) as gate, mock.patch.object(court.READER.pace, "wait"), \
                    mock.patch.object(court._gated, "urlopen", return_value=answer) as sent, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(court.file_date(url), want)
            gate.assert_called_once_with("supremecourt.gy", "/sites/default/files/Old%20Advertisement.pdf", agents=("claude-user",))
            self.assertEqual(sent.call_args[0][0].get_method(), "HEAD")

    def test_a_refused_file_is_not_asked(self):
        for rules, exit_code in ((False, 7), (None, 8)):
            with mock.patch.object(court, "robots_allowed", return_value={"allowed": rules, "reason": "synthetic rules"}), \
                    mock.patch.object(court._gated, "urlopen") as sent, contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                court.file_date(FILES + "Old%20Advertisement.pdf")
            self.assertEqual((e.exception.code, sent.called), (exit_code, False))

    def test_a_page_without_the_table_is_a_misreading(self):
        for bad in ("<html></html>", (500, ""), table(court_row(title=""))):
            code, rows, err = run(court.cmd_list, bad, dated=lambda u: None)
            self.assertEqual((code, rows), (6, []), err)
            self.assertIn("not an empty page", err)
        self.assertEqual(run(court.cmd_list, table(), dated=lambda u: None)[:2], (0, []))


if __name__ == "__main__":
    unittest.main()
