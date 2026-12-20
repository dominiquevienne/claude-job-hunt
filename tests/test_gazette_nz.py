"""Education Gazette (#2566): `/vacancies?q=&page=`, 20 a page to the stated count; dates without a year."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import gazette_nz as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)


def row(ref="1HB2Er", title="Business, Commerce Teacher", school="Taipa Area School", region="Northland",
        details=("Certificated teacher", "Social sciences", "MU dependent on experience"),
        tags=("Full-time · Permanent", "Suitable for beginning teachers"), closes="Tue 19 Jan, 4pm", listed="Fri 18 Dec"):
    """One row as the site writes it (2026-12-20)."""
    reg = f'<span class="KtJM9q_region"> · <!-- -->{region}</span>' if region else ""
    det = "".join(f'<span class="KtJM9q_detail">{d}</span>' for d in details)
    tg = "".join(f'<span class="BAK04G_tag BAK04G_plain">{t}</span>' for t in tags)
    cl = (f'<p class="KtJM9q_closeDate"><span class="KtJM9q_closesWord">Closes </span>{closes}</p>' if closes else "")
    li = f'<p class="KtJM9q_listed">Listed <!-- -->{listed}</p>' if listed else ""
    return (f'<li><article class="KtJM9q_row "><div class="KtJM9q_main"><h3 class="KtJM9q_title"><span class="visually-hidden">'
            f'Vacancy:</span> <a class="KtJM9q_link" data-reference="{ref}" href="/vacancies/{ref}">{title}</a></h3>'
            f'<p class="KtJM9q_org"><strong>{school}</strong>{reg}</p><p class="KtJM9q_details">{det}</p>'
            f'<p class="KtJM9q_tags">{tg}</p></div><div class="KtJM9q_closing"><p class="KtJM9q_closeLabel">Applications '
            f'close</p>{cl}{li}<p class="KtJM9q_ref">Reference: <!-- -->{ref}</p></div></article></li>')


def page(rows, total=None):
    head = "" if total is None else f'<p class="ugKQ2W_intro">{total} open roles across Aotearoa</p>'
    return 200, f"<html>{head}<ol>{''.join(rows)}</ol></html>"


def many(a, b):
    return [row(ref=f"R{i:04d}") for i in range(a, b)]


L = board.LIST


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], pages=40, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class TheDays(unittest.TestCase):

    def test_the_listing_day_is_the_latest_not_after_today(self):
        self.assertEqual(board.listed_day("Fri 18 Dec", TODAY), datetime.date(2026, 12, 18))
        self.assertEqual(board.listed_day("Sun 5 Oct", TODAY), datetime.date(2025, 10, 5))   # a Monday in 2026
        self.assertIsNone(board.listed_day("Tue 5 Oct", TODAY))   # neither year
        self.assertIsNone(board.listed_day("Wed 23 Dec", TODAY))  # a Wednesday in 2026, but after today
        self.assertEqual(board.listed_day("Mon 5 Oct", TODAY), datetime.date(2026, 10, 5))
        self.assertIsNone(board.listed_day("Mon 22 Dec", datetime.date(2027, 1, 3)))   # never two years back
        self.assertEqual(board.listed_day("Tue 22 Dec", datetime.date(2027, 1, 3)), datetime.date(2026, 12, 22))

    def test_the_closing_day_is_the_first_not_before_the_listing(self):
        since = datetime.date(2026, 12, 18)
        self.assertEqual(board.closing_day("Tue 19 Jan, 4pm", since), datetime.date(2027, 1, 19))
        self.assertEqual(board.closing_day("Fri 18 Dec, 5pm", since), datetime.date(2026, 12, 18))
        self.assertEqual(board.closing_day("Sun 14 Nov, 5pm", since), datetime.date(2027, 11, 14))
        self.assertIsNone(board.closing_day("Thu 17 Dec, 5pm", since))  # a Thursday in 2026, but before the listing
        for s in ("Wed 19 Jan, 4pm", "Tue 31 Feb", "19 Jan", "Tuesday 19 Jan", None):
            self.assertIsNone(board.closing_day(s, since), s)

    def test_a_leap_day(self):
        self.assertEqual(board.dated("Thu 29 Feb", 2024), datetime.date(2024, 2, 29))
        self.assertIsNone(board.dated("Thu 29 Feb", 2027))


class TheRow(unittest.TestCase):

    def test_a_full_row(self):
        r = board.row_of(row(), TODAY)
        self.assertEqual((r["id"], r["ledger_id"], r["url"]),
                         ("1HB2Er", "gazette_nz:1HB2Er", "https://gazette.education.govt.nz/vacancies/1HB2Er"))
        self.assertEqual((r["title"], r["employer"], r["place"], r["region"], r["country"]),
                         ("Business, Commerce Teacher", "Taipa Area School", "Northland", "Northland", "NZ"))
        self.assertEqual((r["posted"], r["closes"], r["employment_type"], r["field"]),
                         ("2026-12-18", "2027-01-19", "Full-time · Permanent", "Social sciences"))
        self.assertEqual(r["tags"], ["Certificated teacher", "MU dependent on experience", "Suitable for beginning teachers"])

    def test_a_reference_with_an_underscore_or_a_dash(self):
        self.assertEqual(board.row_of(row(ref="1HB2E_"), TODAY)["id"], "1HB2E_")
        self.assertEqual(board.row_of(row(ref="1H-2E"), TODAY)["id"], "1H-2E")

    def test_a_row_with_one_detail_and_no_region(self):
        r = board.row_of(row(details=("Kaiako",), region=None, tags=("Relief",)), TODAY)
        self.assertEqual((r["field"], r["region"], r["employment_type"], r["tags"]), (None, None, "Relief", ["Kaiako"]))

    def test_a_row_that_does_not_read(self):
        for bad in (row(title=" "), row(closes=None), row(listed=None), row(listed="Sat 18 Dec"),
                    row().replace('href="/vacancies/1HB2Er"', 'href="/vacancies/other"'), row(ref="../x")):
            self.assertIsNone(board.row_of(bad, TODAY))

    def test_the_count_and_the_pages(self):
        self.assertEqual(board.total_of(page([], "1,610")[1]), 1610)
        self.assertEqual(board.total_of('<p class="ugKQ2W_intro">1 open role across Aotearoa</p>'), 1)
        self.assertIsNone(board.total_of("<html/>"))
        self.assertEqual((board.page_url(1), board.page_url(2), board.page_url(3, "maths teacher")),
                         (L, f"{L}?page=2", f"{L}?q=maths+teacher&page=3"))


class TheRun(unittest.TestCase):

    def test_it_reads_to_the_stated_count(self):
        code, rows, err, sent = run({L: page(many(0, 20), 25), f"{L}?page=2": page(many(20, 25), 25)})
        self.assertEqual(code, 0, err)
        self.assertEqual((sent, len(rows)), ([L, f"{L}?page=2"], 25))
        self.assertIn("the site states 25;", err)

    def test_a_count_that_ends_on_a_full_page_asks_no_more(self):
        code, rows, _, sent = run({L: page(many(0, 20), 20)})
        self.assertEqual((code, len(rows), sent), (0, 20, [L]))

    def test_an_empty_page_ends_the_pass(self):
        code, rows, err, _ = run({L: page(many(0, 20), 99), f"{L}?page=2": page([], 99)})
        self.assertEqual((code, len(rows)), (0, 20))
        self.assertIn("a page without a vacancy", err)

    def test_the_page_cap(self):
        code, rows, err, sent = run({L: page(many(0, 20), 900), f"{L}?page=2": page(many(20, 40), 900)}, pages=2)
        self.assertEqual((code, len(rows), len(sent)), (0, 40, 2))
        self.assertIn("the page cap", err)

    def test_a_first_page_unread_dies(self):
        for ans in ((503, ""), (200, "<html>maintenance</html>")):
            code, rows, err, _ = run({L: ans})
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("no page of the list read", err)

    def test_a_stated_zero_is_an_empty_list(self):
        code, rows, err, _ = run({f"{L}?q=zzz": page([], 0)}, query=["zzz"])
        self.assertEqual((code, rows), (0, []), err)

    def test_a_later_page_unread_is_partial(self):
        code, rows, err, _ = run({L: page(many(0, 20), 60), f"{L}?page=2": (500, "")})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 20))
        self.assertIn("page 2, HTTP 500", err)

    def test_a_row_that_does_not_read_is_partial_and_named(self):
        code, rows, err, _ = run({L: page(many(0, 2) + [row(ref="BAD1", closes=None)], 3)})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 2))
        self.assertIn("BAD1", err)

    def test_a_closed_vacancy_is_set_aside(self):
        rows_ = [row(ref="AA1", listed="Fri 18 Dec", closes="Sat 19 Dec, 5pm"), row(ref="BB2", closes="Sun 20 Dec, 5pm")]
        code, rows, err, _ = run({L: page(rows_, 2)})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["BB2"]))
        self.assertIn("1 closed", err)

    def test_each_query_is_a_pass_and_a_vacancy_is_emitted_once(self):
        code, rows, err, sent = run({f"{L}?q=maths": page(many(0, 2), 2), f"{L}?q=science": page(many(1, 3), 2)},
                                    query=["maths", "science"])
        self.assertEqual(code, 0, err)
        self.assertEqual((sent, len(rows)), ([f"{L}?q=maths", f"{L}?q=science"], 3))
        self.assertIn("1 met twice", err)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run({}, query=["  "])
        self.assertEqual((code, sent), (2, []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, rows, _, _ = run({L: page(many(0, 5), 5)}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))


class TheGuard(unittest.TestCase):

    def test_the_reader_is_on_this_host(self):
        self.assertEqual(board.READER.host, "gazette.education.govt.nz")


if __name__ == "__main__":
    unittest.main()
