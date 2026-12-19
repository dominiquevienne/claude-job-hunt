"""gjob.py reads the open posts of Det Grønlandske Sundhedsvæsen from gjob.dk (#2495).

Measured LIVE 2026-12-19: `/api/mindkey/getjoblistvacancies` (the call in the page's own
`app.bundle.js`) answered `{"success": true, "data": {"vacancies": [...]}}` with 100 rows; the
filter `?fieldsOfWork=SYGE/RAD` answered the 44 nurses of that list. The fixtures are INVENTED on
that shape: no row, title or id is copied.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest
import urllib.parse

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

API = "https://gjob.dk/api/mindkey/getjoblistvacancies"
FILTERS = "https://gjob.dk/api/mindkey/getjoblistfilters"


def vac(i, title="Sygeplejerske søges", end="2027-01-15", fields=("SYGE/RAD",), place="Eksempel Sundhedscenter",
        teaser="En faglig udfordring i en ny kultur"):
    vid = f"99-{i}"
    return {"id": vid, "title": title, "vacancyTypeId": "X", "vacancyTypeDescription": "Sygeplejerske/Radiograf",
            "startDate": "2026-12-01T00:00:00", "startDateFormatted": "01-12-2026",
            "endDate": f"{end}T00:00:00", "endDateFormatted": "x", "teaserText": teaser,
            "linkQueryParam": f"?page=details&VID={vid}", "location": place,
            "vacancyLocationIds": ["Eks"], "vacancyFieldOfWorkIds": list(fields),
            "internalAccess": "1", "externalAccess": "1"}


def answer(rows, success=True):
    return json.dumps({"success": success, "message": None, "data": {"vacancies": rows}}, ensure_ascii=False)


def filters(*ids):
    return json.dumps({"success": True, "message": None,
                       "data": {"fieldsOfWork": [{"id": i, "name": i} for i in ids], "locations": []}})


class Gjob(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2495_gjob", os.path.join(SCRIPTS, "gjob.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, today="2026-12-19"):
        """`pages` maps a URL to its body; a missing URL answers 404."""
        asked = []

        def get(url):
            asked.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=None), get, today=today)
            except SystemExit as e:
                rc = e.code
        return rc, out.getvalue(), [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    @staticmethod
    def field_url(f):
        return f"{API}?{urllib.parse.urlencode({'fieldsOfWork': f})}"

    def test_one_request_one_record_per_post_with_the_pages_own_link(self):
        m = self._m()
        rc, _, recs, err, asked = self._run(m, {API: answer([vac(1), vac(2, title="Læge søges", place="")])})
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [API])
        self.assertEqual([(r["id"], r["title"], r["url"]) for r in recs], [
            ("99-1", "Sygeplejerske søges", "https://gjob.dk/sog-job/?page=details&VID=99-1"),
            ("99-2", "Læge søges", "https://gjob.dk/sog-job/?page=details&VID=99-2")])
        self.assertEqual((recs[0]["location"], recs[1]["location"], recs[0]["posted"], recs[0]["closes"],
                          recs[0]["employer"], recs[0]["country"], recs[0]["ledger_id"]),
                         ("Eksempel Sundhedscenter, Greenland", "Greenland", "2026-12-01", "2027-01-15",
                          "Det Grønlandske Sundhedsvæsen", "GL", "gjob:99-1"))
        self.assertIn("2 post(s) emitted", err)

    def test_a_post_past_its_deadline_is_not_emitted_and_today_is_nuuks(self):
        m = self._m()
        rc, _, recs, err, _ = self._run(m, {API: answer([vac(1, end="2026-12-18"), vac(2, end="2026-12-19")])})
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], ["99-2"])
        self.assertIn("1 past their deadline", err)
        utc = datetime.timezone.utc
        self.assertEqual(m.nuuk_today(datetime.datetime(2026, 12, 20, 1, 59, tzinfo=utc)), "2026-12-19")
        self.assertEqual(m.nuuk_today(datetime.datetime(2026, 12, 20, 2, 0, tzinfo=utc)), "2026-12-20")

    def test_a_contact_inside_an_emitted_field_is_withheld_and_declared(self):
        m = self._m()
        _, out, recs, _, _ = self._run(m, {API: answer([vac(1, teaser="Ring +299 34 12 34 eller skriv job@x.example")])})
        self.assertEqual(recs[0]["teaser"], "Ring [telephone withheld] eller skriv [e-mail withheld]")
        self.assertEqual(recs[0].get("contacts_withheld"), True)
        self.assertNotIn("34 12 34", out)
        _, out, recs, _, _ = self._run(m, {API: answer([vac(1, title="Læge søges, kontakt chef@x.example")])})
        self.assertEqual(recs[0]["title"], "Læge søges, kontakt [e-mail withheld]")
        self.assertNotIn("chef@x.example", out)

    def test_a_duplicate_id_or_an_unreadable_row_is_partial(self):
        m = self._m()
        rc, _, recs, err, _ = self._run(m, {API: answer([vac(1), vac(1), vac(2)])})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("1 duplicate id(s)", err)
        rc, _, recs, err, _ = self._run(m, {API: answer([vac(1), vac(2, title="")])})
        self.assertEqual((rc, len(recs)), (m.EXIT_PARTIAL, 1))
        self.assertIn("1 unreadable", err)

    def test_a_changed_answer_is_a_misreading_not_an_empty_list(self):
        m = self._m()
        for body in ("<html>", json.dumps({"vacancies": []}), answer([vac(1)], success=False), answer([])):
            rc, _, recs, _, _ = self._run(m, {API: body})
            self.assertEqual((rc, recs), (m.EXIT_PARTIAL, []), body)
        rc, _, _, _, _ = self._run(m, {})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_under_the_cap_no_field_is_asked(self):
        m = self._m()
        rows = [vac(i) for i in range(m.CAP - 1)]
        rc, _, recs, err, asked = self._run(m, {API: answer(rows)})
        self.assertEqual((rc, len(recs), asked), (None, m.CAP - 1, [API]), err)

    def test_at_the_cap_every_field_is_asked_and_the_union_is_emitted(self):
        m = self._m()
        rows = [vac(i, fields=("SYGE/RAD",) if i % 2 else ("LÆG",)) for i in range(m.CAP)]
        hidden = vac(500, fields=("LÆG",))
        pages = {API: answer(rows), FILTERS: filters("SYGE/RAD", "LÆG"),
                 self.field_url("SYGE/RAD"): answer([r for r in rows if r["vacancyFieldOfWorkIds"] == ["SYGE/RAD"]]),
                 self.field_url("LÆG"): answer([r for r in rows if r["vacancyFieldOfWorkIds"] == ["LÆG"]] + [hidden])}
        rc, _, recs, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [API, FILTERS, self.field_url("SYGE/RAD"), self.field_url("LÆG")])
        self.assertEqual(len(recs), m.CAP + 1)
        self.assertIn("99-500", {r["id"] for r in recs})
        self.assertIn("1 post(s) added by them", err)

    def test_a_field_at_the_cap_or_a_post_with_no_known_field_is_partial(self):
        m = self._m()
        rows = [vac(i) for i in range(m.CAP)]
        pages = {API: answer(rows), FILTERS: filters("SYGE/RAD", "LÆG"),
                 self.field_url("SYGE/RAD"): answer(rows), self.field_url("LÆG"): answer([])}
        rc, _, recs, err, _ = self._run(m, pages)
        self.assertEqual((rc, len(recs)), (m.EXIT_PARTIAL, m.CAP))
        self.assertIn("field SYGE/RAD answered 100 row(s), at the cap", err)
        rows = [vac(i) for i in range(m.CAP - 1)] + [vac(999, fields=("PÆD",))]
        pages = {API: answer(rows), FILTERS: filters("SYGE/RAD"),
                 self.field_url("SYGE/RAD"): answer(rows[:-1])}
        rc, _, recs, err, _ = self._run(m, pages)
        self.assertEqual((rc, len(recs)), (m.EXIT_PARTIAL, m.CAP))
        self.assertIn("1 post(s) carry no field the page offers", err)

    def test_unreadable_filters_are_a_misreading(self):
        m = self._m()
        rows = [vac(i) for i in range(m.CAP)]
        for body in (json.dumps({"data": {}}), filters()):
            rc, _, recs, _, _ = self._run(m, {API: answer(rows), FILTERS: body})
            self.assertEqual((rc, recs), (m.EXIT_PARTIAL, []), body)


if __name__ == "__main__":
    unittest.main()
