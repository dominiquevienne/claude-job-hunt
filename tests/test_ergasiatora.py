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
import ergasiatora as P  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
# Article 194353 as the list served it on 2026-12-10, its tags numbered for the test.
POST = {"id": 194353, "date": "2026-12-10T01:10:00", "link": "https://ergasiatora.gr/ypallilos-kouzinas-lantzas-ziteitai-apo-katastima-mikel",
        "title": {"rendered": "Υπάλληλος κουζίνας/λάντζας ζητείται από κατάστημα Mikel"}, "categories": [17], "tags": [1, 2, 3]}
TAGS = {1: "ΘΕΣΕΙΣ ΕΡΓΑΣΙΑΣ ΠΑΤΡΑ", 2: "MIKEL COFFEE", 3: "ΕΣΤΙΑΣΗ &amp; ΤΟΥΡΙΣΜΟΣ", 4: "ΘΕΣΕΙΣ ΕΡΓΑΣΙΑΣ ΑΘΗΝΑ", 5: "ΜΕΤΑΦΟΡΕΣ &amp; ΟΔΗΓΗΣΗ"}


def post(n, title=None, tags=(1,), cats=(17,)):
    return {**POST, "id": n, "title": {"rendered": title or POST["title"]["rendered"]}, "tags": list(tags), "categories": list(cats)}


class TheDeclaredListIsReadAndTheTextIsNeverAsked(unittest.TestCase):
    def run_(self, *pages, tags=TAGS, **k):
        asked, pages = [], list(pages)

        def get(url):
            asked.append(url)
            q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
            if "/tags?" in url:
                return 200, json.dumps([{"id": int(i), "name": tags[int(i)]} for i in q["include"].split(",") if int(i) in tags]), None
            r = pages.pop(0)
            return r if isinstance(r, tuple) else (200, json.dumps(r), None)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                P.cmd_list(argparse.Namespace(**{"days": 30, "place": None, "word": None, **k}), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_record_claims_no_employer_and_no_closing_day(self):
        rows, line, code, _ = self.run_([POST])
        self.assertEqual((rows, code), ([{
            "source": "ergasiatora", "country": "GR", "ledger_id": "ergasiatora:194353", "id": "194353",
            "url": "https://ergasiatora.gr/ypallilos-kouzinas-lantzas-ziteitai-apo-katastima-mikel",
            "title": "Υπάλληλος κουζίνας/λάντζας ζητείται από κατάστημα Mikel", "places": ["ΠΑΤΡΑ"],
            "tags": ["MIKEL COFFEE", "ΕΣΤΙΑΣΗ & ΤΟΥΡΙΣΜΟΣ"], "posted": "2026-12-10", "withheld_fields": []}], 0))
        self.assertIn("No closing date is given", line)

    def test_what_is_asked_for(self):
        _, _, _, asked = self.run_([POST])
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(asked[0]).query)
        self.assertEqual(q, {"categories": ["17"], "per_page": ["100"], "page": ["1"], "after": ["2026-11-10T00:00:00"],
                             "_fields": ["id,date,link,title,categories,tags"]})        # neither the text nor the writer
        self.assertEqual(len(asked), 2)
        self.assertFalse([u for u in asked if "/feed" in u])

    def test_recruitment_news_and_public_contests_are_counted_apart(self):
        rows, line, *_ = self.run_([post(1, "90 προσλήψεις τώρα"), post(2, "Προκήρυξη ΑΣΕΠ για 12 θέσεις"), post(3, cats=(17, 18035)), post(4)])
        self.assertEqual([r["id"] for r in rows], ["4"])
        self.assertIn("3 recruitment news or public contests", line)

    def test_filters_read_greek_without_its_accents_and_final_sigma(self):
        page = [post(1, "Οδηγός ζητείται από εταιρεία", (4, 5)), post(2, "Πωλητής ζητείται", (1,))]
        self.assertEqual([r["id"] for r in self.run_(page, word="οδηγοσ")[0]], ["1"])
        self.assertEqual([r["id"] for r in self.run_(page, word="μεταφορές")[0]], ["1"])
        rows, line, *_ = self.run_(page, place="Πάτρα")
        self.assertEqual([r["id"] for r in rows], ["2"])
        self.assertIn("1 outside the filters asked", line)

    def test_every_page_is_read_and_set_against_the_stated_total(self):
        full = [post(i) for i in range(1, 101)]
        rows, line, code, asked = self.run_((200, json.dumps(full), 103), (200, json.dumps([post(100), post(101, "90 προσλήψεις")]), 103))
        self.assertEqual((len(rows), code), (100, 0))
        self.assertEqual(len([u for u in asked if "/tags?" in u]), 1)       # a tag already named is not asked again
        for s in ("of 103 the list states since 2026-11-10, 101 distinct read over 2 page(s)", "1 repeat(s)", "2 stated but not met"):
            self.assertIn(s, line)
        self.assertEqual(len([u for u in self.run_((200, json.dumps(full), 100))[3] if "/posts?" in u]), 1)

    def test_more_than_a_hundred_tags_take_two_requests(self):
        names = {i: f"T{i}" for i in range(1, 151)}
        rows, _, code, asked = self.run_([post(1, tags=tuple(names))], tags=names)
        self.assertEqual((len(asked), len(rows[0]["tags"]), code), (3, 150, 0))

    def test_what_is_missing_is_said(self):
        _, line, code, _ = self.run_([post(1, tags=(1, 99)), {**post(2), "link": "https://elsewhere.example/x"}])
        self.assertEqual(code, P.EXIT_PARTIAL)
        self.assertIn("1 article(s) unreadable, 1 tag(s) without a name", line)
        for one in (post(1, tags=(99,)), {**post(2), "link": "https://elsewhere.example/x"}):
            self.assertEqual(self.run_([one])[2], P.EXIT_PARTIAL)
        _, line, code, _ = self.run_((200, json.dumps([post(i) for i in range(1, 101)]), 300), (500, "", None))
        self.assertEqual(code, P.EXIT_PARTIAL)
        self.assertIn("every page from 2 on unread", line)

    def test_a_failure_is_not_an_empty_board(self):
        for r in ((200, "<html>", None), (200, "{}", None), (200, "[]", 0), (403, "", None)):
            self.assertEqual(self.run_(r)[2], P.EXIT_PARTIAL, r)

    def test_days_are_bounded_before_any_request(self):
        for d in (0, 61):
            self.assertEqual(self.run_(days=d)[2:], (P.EXIT_BROKEN, []))

    def test_a_contact_typed_in_a_title_is_blanked(self):
        for s in ("Οδηγός 6937 043 450", "Οδηγός +30 2310 123456", "Οδηγός a.b@firm.gr"):
            self.assertRegex(P.text(s), r"^Οδηγός \[(telephone|e-mail) withheld\]$")
        self.assertEqual(P.text("Μισθός 1.200 ευρώ, 24/7, σεζόν 2027"), "Μισθός 1.200 ευρώ, 24/7, σεζόν 2027")


if __name__ == "__main__":
    unittest.main()
