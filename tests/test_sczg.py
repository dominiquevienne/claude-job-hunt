import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import sczg as P  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
# Advert 64854 as the list served it on 2026-12-10, VERBATIM.
AD = {"id": 64854, "date_gmt": "2026-12-10T14:17:06", "slug": "administrator-z-m-d-u-sektoru-malih-i-srednjih-klijenata",
      "title": {"rendered": "Administrator (ž/m/d) u Sektoru malih i srednjih klijenata"},
      "meta": {"company_name": "Erste & Steiermärkische Bank d.d.", "city": "Ivana Lučića 2, Zagreb ", "work_start": "2.1.2027.",
               "work_end": "Na duži vremenski period", "payment_rate": "7,06 €/h", "payment_other": "", "work_hours": "u smjenama",
               "positions": "1", "active_until": "2026-12-17T23:00:00.000Z"}, "categories": [238]}


def ad(n, title=None, **meta):
    return {**AD, "id": n, "slug": f"a-{n}", "title": {"rendered": title or AD["title"]["rendered"]}, "meta": {**AD["meta"], **meta}}


class ThePublicListIsReadWholeAndOnlyTheNeededFieldsAreAsked(unittest.TestCase):
    def run_(self, pages, **k):
        asked, pages = [], list(pages)

        def get(url):
            asked.append(url)
            r = pages.pop(0)
            return r if isinstance(r, tuple) else (200, json.dumps(r), None)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                P.cmd_list(argparse.Namespace(**{"category": None, "word": None, **k}), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_record(self):
        rows, _, code, _ = self.run_([[AD]])
        self.assertEqual((rows, code), ([{
            "source": "sczg", "country": "HR", "ledger_id": "sczg:64854", "id": "64854",
            "url": "https://www.sczg.unizg.hr/poslovi/administrator-z-m-d-u-sektoru-malih-i-srednjih-klijenata",
            "title": "Administrator (ž/m/d) u Sektoru malih i srednjih klijenata", "employer": "Erste & Steiermärkische Bank d.d.",
            "place": "Ivana Lučića 2, Zagreb", "categories": ["Administrativni poslovi"], "contract": "student", "pay": "7,06 €/h",
            "hours": "u smjenama", "starts": "2.1.2027.", "ends": "Na duži vremenski period", "positions": "1",
            "posted": "2026-12-10", "closes": "2026-12-17", "withheld_fields": []}], 0))

    def test_no_contact_and_no_text_is_ever_asked_for(self):
        _, _, _, asked = self.run_([[AD]])
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(asked[0]).query)
        f = q["_fields"][0].split(",")
        self.assertEqual((q["per_page"], q["page"]), (["100"], ["1"]))
        self.assertNotIn("meta", f)                # the whole `meta` would bring the contacts
        self.assertFalse([x for x in f if any(w in x for w in ("contact", "description", "content", "company.", "author"))])

    def test_a_contact_typed_in_a_free_field_is_blanked_and_a_price_is_not(self):
        rows, *_ = self.run_([[ad(1, city="Ilica 20, Zagreb, 091 234 5678", payment_other="javiti na ana.p@firma.hr", work_hours="+385 1 234 5678"),
                               ad(2, payment_rate="6,56 EUR ZA 2026, 7,06 EUR ZA 2027.", city="Radnička cesta 180, 10000 Zagreb")]])
        self.assertEqual((rows[0]["place"], rows[0]["pay"], rows[0]["hours"]), ("Ilica 20, Zagreb, [telephone withheld]", "7,06 €/h · javiti na [e-mail withheld]", "[telephone withheld]"))
        self.assertEqual((rows[0]["withheld_fields"], rows[0]["contacts_withheld"]), (["e-mail", "telephone"], True), "what left the row is said on the row")
        self.assertEqual((rows[1]["pay"], rows[1]["place"]), ("6,56 EUR ZA 2026, 7,06 EUR ZA 2027.", "Radnička cesta 180, 10000 Zagreb"))

    def test_a_date_or_a_timetable_is_not_a_telephone(self):
        for s in ("01.01.2027.", "09:00 - 17:00, 01.12.2026.-31.12.2026.", "od 01. 01. 2027 do 30.06.2027",
                  "pon - pet, 8.00-16.00", "9.00-21.00; smjenski rad", "08:00 – 24:00", "JURIŠIĆEVA 18 10 000 ZAGREB"):
            self.assertEqual(P.text(s), s)
        self.assertEqual(P.text("od 01.01.2027. javiti na 01 2345 678"), "od 01.01.2027. javiti na [telephone withheld]")

    def test_past_and_undated_adverts_are_counted_apart(self):
        rows, line, *_ = self.run_([[ad(1, active_until="2026-12-09T23:00:00.000Z"), ad(2, active_until="2026-12-10T23:00:00.000Z"),
                                     {**ad(3, active_until=""), "date_gmt": "2026-10-01T10:00:00"}, ad(4, active_until="")]])
        self.assertEqual([r["id"] for r in rows], ["2", "4"])
        for s in ("1 past their last day", "1 undated and older", "1 emitted without a last day"):
            self.assertIn(s, line)

    def test_every_page_is_read_and_set_against_the_stated_total(self):
        full = [ad(i) for i in range(1, 101)]
        rows, line, code, asked = self.run_([(200, json.dumps(full), 103), (200, json.dumps([ad(100), ad(101, active_until="2026-12-01")]), 103)])
        self.assertEqual((len(rows), len(asked), code), (100, 2, 0))
        self.assertIn("of 103 the list states, 101 distinct read over 2 page(s)", line)
        self.assertIn("1 repeat(s)", line)
        self.assertIn("2 stated but not met", line)

    def test_a_full_last_page_is_not_followed_by_a_request_past_the_end(self):
        self.assertEqual(len(self.run_([(200, json.dumps([ad(i) for i in range(100)]), 100)])[3]), 1)

    def test_a_page_that_fails_is_named(self):
        _, line, code, _ = self.run_([(200, json.dumps([ad(i) for i in range(1, 101)]), 300), (500, "", None)])
        self.assertEqual(code, P.EXIT_PARTIAL)
        self.assertIn("every page from 2 on unread", line)

    def test_an_answer_that_is_not_the_list_is_not_an_empty_board(self):
        for r in ((200, "<html>", None), (200, "{}", None), (200, "[]", 0), (403, "", None)):
            self.assertEqual(self.run_([r])[2], P.EXIT_PARTIAL, r)

    def test_filters(self):
        pages = [[ad(1, "Konobar"), {**ad(2, "Prodavač", company_name="Đakovo d.o.o."), "categories": [245]}]]
        self.assertEqual([r["id"] for r in self.run_(pages, word="konobar")[0]], ["1"])
        self.assertEqual([r["id"] for r in self.run_(pages, word="dakovo")[0]], ["2"])
        rows, line, *_ = self.run_(pages, category="trgovina; prodaja")
        self.assertEqual([r["id"] for r in rows], ["2"])
        self.assertIn("1 outside the filter asked", line)
        _, _, code, asked = self.run_([], category="Pravo")
        self.assertEqual((code, asked), (P.EXIT_BROKEN, []))


if __name__ == "__main__":
    unittest.main()
