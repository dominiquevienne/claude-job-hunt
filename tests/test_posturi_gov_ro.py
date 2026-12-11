import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import posturi_gov_ro as P  # noqa: E402

D = datetime.date
TODAY = D(2026, 12, 10)


class TheDayToApplyByIsReadInTheTextNeverInTheSitesTermen(unittest.TestCase):
    """#2245. Every sentence is one the portal served on 2026-12-10 (contacts left out). The site's own
    «Termen» is the end of the contest, so a wrong reading here hides an open advert or shows a closed one."""

    def check(self, s, one, latest="same"):
        self.assertEqual(P.deadline(s), (one, one if latest == "same" else latest), s)

    def test_the_wordings_that_give_one_day(self):
        self.check("<td>Perioada, data-limită şi ora de depunere a dosarelor de înscriere la concurs</td><td>11.12.2026 – 24.12.2026 (07,30 – 11,30);</td><td>Data de selecţie a dosarelor</td><td>28.12.2026</td>", D(2026, 12, 24))
        self.check("Termenul de depunere a dosarelor (10 zile lucrătoare de la afișare): 27.11.2026 – 11.12.2026, orele 10–12", D(2026, 12, 11))
        self.check("Depunerea dosarelor de concurs 10.11-23.11.2026 Intervalul orar 8.00-14.00 2. Selecţia dosarelor de înscriere 24.11.2026", D(2026, 11, 23))
        self.check("Termenul de depunere a dosarelor: 24 noiembrie 2026 ora 15:00, la sediul instituţiei. Data concursului: proba scrisă 3 decembrie 2026", D(2026, 11, 24))
        self.check("termenul de depunere a dosarelor pănă în data de 22/12/2026 , ora 12:00, la sediul instituţiei; – selecţia dosarelor 23/12/2026", D(2026, 12, 22))
        self.check("Data limită de transmitere a documentelor în vederea înscrierii la concurs: 17.12.2026 ora 15.30.", D(2026, 12, 17))
        self.check("Publicarea anunțului: 03.12.2026. Termen-limită înscriere: 17.12.2026, ora 14:00.", D(2026, 12, 17))
        self.check("14 decembrie 2026, ora 13:00 : data limită depunere dosare ; 22 decembrie 2026 , ora 10:00 : proba scrisă", D(2026, 12, 14))
        self.check("Înscrierea la concurs se face în termen de 10 zile lucrătoare de la data afișării anunțului, respectiv în perioada 10.12.2026 – 23.12.2026 ora 15:00", D(2026, 12, 23))

    def test_the_end_of_a_period_is_read_after_a_long_postal_address(self):
        # Served 2026-12-10: a window of 160 characters stopped inside «21.12.2026», read 08.12.2026 and hid an open advert.
        self.check("1. Publicarea anuntului 07.12.2026 2. Data limita pentru depunerea dosarelor de participare la concu"
                   "rs la adresa: Școala Gimnazială Nr. 1 Dobroești, cu sediul în Dobroești, Bld. Nicolae Bălcescu nr. 1"
                   "6, jud. Ilfov 08.12.2026 – 21.12.2026, ora 14.00 3. Selecţia dosarelor de către membrii comisiei de "
                   "concurs 23.12.2026", D(2026, 12, 21))

    def test_a_complaint_about_the_files_is_not_the_files(self):
        self.check("depunerea contestațiilor în urma selecției dosarelor de concurs, până la data de 30.12.2026.", None)
        self.check("Termenul de depunere a dosarelor 07.12.2026. Depunerea contestațiilor (selecție dosare): 16.12.2026", D(2026, 12, 7))

    def test_two_readings_give_only_the_latest_day_possible(self):
        # A date on each side: which of them is the file's cannot be told.
        self.check("24.11.2026 – depunere dosar – 08.12.2026 ora 10.00- proba scrisă", None, D(2026, 12, 8))
        # The text gives a last day, then repeats another one further on.
        self.check("data până la care se pot depune dosarele de concurs este data de 4.12.2026; Depunerea dosarelor: 8.12.2026", None, D(2026, 12, 8))

    def test_with_no_such_line_the_sorting_or_the_written_test_bounds_it(self):
        self.check("Etapele concursului: Selecția dosarelor : 08.12.2026-09.12.2026. Afișare rezultate", None, D(2026, 12, 9))
        self.check("calendar concurs: proba scrisă în data de 17.12.2026 ora 10:00", None, D(2026, 12, 17))
        self.check("Se caută un referent. Detalii la sediu.", None)

    def test_a_date_that_does_not_exist_is_not_a_date(self):
        self.check("Depunerea dosarelor: 31.11.2026", None)


CARD = '''<a class="pg-card pg-card--link {css} " href="https://posturi.gov.ro/{path}" aria-label="x" style="color:inherit;">
 <div class="pg-card-top"><div class="pg-card-s pg-card-city"><svg></svg><span>{place}</span></div>
 <div class="pg-card-ttl"><div class="pg-card-inst">Spitalul &#8211; Cluj</div><div class="pg-card-h" title="t">
    {title}</div></div></div><div class="pg-card-tags"><span class="pg-tag pg-tag-warm">Funcție contractuală</span>
 <span class="pg-tag pg-tag-tip-permanent">Permanent</span></div></a>'''


def card(n, css="", place="CLUJ-NAPOCA, Cluj"):
    return CARD.format(css=css, path=f"joburi/a-{n}/", place=place, title=f"Post {n}")


def listing(cards, total, more=False):
    return (f'<div class="pg-arc-sub">{total} anunțuri — cele mai noi.</div>' + "".join(cards)
            + ('<a class="next page-numbers" href="/toate-posturile/?pg_page=2">»</a>' if more else ""))


def advert(n, description="Depunerea dosarelor: 24.12.2026", ends="2027-01-21", posted="2026-12-09", off=False):
    if off:
        return '<span class="pg-status is-off"></span>'
    return '<span class="pg-status is-live"></span><script type="application/ld+json">' + json.dumps({
        "@type": "JobPosting", "title": f"Post {n}", "description": description, "datePosted": posted,
        "identifier": {"@type": "PropertyValue", "name": "x", "value": str(n)},
        **({"validThrough": ends + "T23:59:59+03:00"} if ends else {})}) + "</script>"


class TheWalk(unittest.TestCase):
    def run_(self, lists, adverts, **k):
        """`lists`: what each successive list request answers. Returns (rows, run line, exit code, requests)."""
        asked, lists = [], list(lists)

        def get(url):
            asked.append(url)
            r = lists.pop(0) if "pg_page=" in url else adverts[int(url.rstrip("/").rsplit("-", 1)[1])]
            return r if isinstance(r, tuple) else (200, r)
        a = argparse.Namespace(**{"county": None, "search": None, "days": 30, "max_adverts": 150, **k})
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                P.cmd_list(a, get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_closed_cancelled_and_undated_are_told_apart(self):
        rows, line, code, _ = self.run_(
            [listing([card(1), card(2), card(3, css="pg-card--cancelled"), card(4), card(5), card(6), card(7)], 7)],
            {1: advert(1), 2: advert(2, "Depunerea dosarelor: 04.12.2026", posted="2026-11-20"), 4: advert(4, ends="2026-12-09"), 5: advert(5, off=True),
             6: advert(6, "Detalii la sediu", ends=None, posted="2026-10-01"), 7: advert(7, "Detalii la sediu. Tel. 0264 000 000")})
        self.assertEqual([r["id"] for r in rows], ["1", "7"])
        self.assertEqual((rows[0]["apply_by"], rows[0]["apply_by_max"], rows[0]["contest_ends"]), ("2026-12-24", None, "2027-01-21"))
        self.assertIsNone(rows[1]["apply_by"])
        for s in ("2 emitted** of 7", "1 whose last day to hand in the file is past", "1 whose contest is over",
                  "1 undated and older", "2 cancelled", "1 give no readable day"):
            self.assertIn(s, line)
        self.assertEqual(code, 0)

    def test_a_day_too_close_to_the_posting_is_not_believed(self):
        rows, line, *_ = self.run_([listing([card(1)], 1)], {1: advert(1, "Depunerea dosarelor: 08.12.2026", posted="2026-12-07")})
        self.assertEqual([(r["id"], r["apply_by"], r["apply_by_max"]) for r in rows], [("1", None, None)])
        self.assertIn("1 date(s) to apply by fell within 3 days", line)

    def test_the_last_day_itself_is_still_open(self):
        rows, *_ = self.run_([listing([card(1)], 1)], {1: advert(1, "Depunerea dosarelor: 10.12.2026", posted="2026-11-25")})
        self.assertEqual(len(rows), 1)

    def test_the_record_holds_no_text_of_the_advert(self):
        rows, *_ = self.run_([listing([card(1)], 1)], {1: advert(1, "Depunerea dosarelor: 24.12.2026. Tel. 0264 000 000")})
        self.assertEqual(sorted(rows[0]), ["apply_by", "apply_by_max", "city", "contest_ends", "contract", "country", "county",
                                           "description_chars", "employer", "function_type", "id", "ledger_id", "posted",
                                           "source", "title", "url"])
        self.assertNotIn("0264", json.dumps(rows))
        self.assertEqual((rows[0]["employer"], rows[0]["city"], rows[0]["county"], rows[0]["contract"], rows[0]["function_type"]),
                         ("Spitalul – Cluj", "CLUJ-NAPOCA", "Cluj", "Permanent", "Funcție contractuală"))

    def test_the_whole_list_is_read_before_any_advert_and_again_when_some_are_missing(self):
        # Between two pages advert 2 slid out of sight: page 2 repeats 1. The second reading meets it.
        rows, line, code, asked = self.run_(
            [listing([card(1)], 2, more=True), listing([card(1)], 2), listing([card(2)], 2, more=True), listing([card(1)], 2)],
            {1: advert(1), 2: advert(2)})
        self.assertEqual(["pg_page=" in u for u in asked], [True] * 4 + [False] * 2)
        self.assertEqual(sorted(r["id"] for r in rows), ["1", "2"])
        self.assertIn("1 repeat(s)", line)
        self.assertNotIn("not met", line)

    def test_what_is_still_missing_after_three_readings_is_said(self):
        _, line, _, asked = self.run_([listing([card(1)], 3)] * 3, {1: advert(1)})
        self.assertEqual(len(asked), 4)
        self.assertIn("2 stated but not met", line)

    def test_an_advert_not_read_is_never_emitted(self):
        rows, line, code, _ = self.run_([listing([card(1), card(2)], 2)], {1: (500, ""), 2: advert(2)})
        self.assertEqual(([r["id"] for r in rows], code), (["2"], P.EXIT_PARTIAL))
        self.assertIn("1 advert(s) unread", line)

    def test_a_list_page_that_fails_is_named(self):
        _, line, code, _ = self.run_([listing([card(1)], 24, more=True), (503, "")], {1: advert(1)})
        self.assertEqual(code, P.EXIT_PARTIAL)
        self.assertIn("every list page from 2 on unread", line)

    def test_the_ceiling_is_announced(self):
        rows, line, *_ = self.run_([listing([card(1), card(2), card(3)], 3)], {1: advert(1)}, max_adverts=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("Stopped by --max-adverts 1: 2 not opened", line)

    def test_no_result_is_not_a_failure_and_no_card_is(self):
        rows, line, code, _ = self.run_([listing([], 0)], {})
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("0 emitted** of 0", line)
        self.assertEqual(self.run_([listing([], 12)], {})[2], P.EXIT_PARTIAL)

    def test_the_filters_are_the_sites_and_an_unknown_county_is_refused_here(self):
        _, _, _, asked = self.run_([listing([], 0)], {}, county="cluj", search="sofer")
        self.assertIn("pg_search=sofer&pg_city=cluj&pg_date_from=2026-11-10&pg_page=1", asked[0])
        _, line, code, asked = self.run_([], {}, county="Cluj")
        self.assertEqual((code, asked), (P.EXIT_BROKEN, []))
        self.assertIn("counties", line)


if __name__ == "__main__":
    unittest.main()
