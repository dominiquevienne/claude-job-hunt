"""dice.py reads the first page of Dice's public «Technology» search (#2911), off by default.

Measured 2026-12-26 on the one page: the React flight data (`self.__next_f.push([1,"…"])`) holds
`"jobList": {"data": [20 offers], "meta": {"totalResults": 57994, …}}`; each offer has `guid`,
`detailsPageUrl` `https://www.dice.com/job-detail/<guid>`, `title`, `companyName`,
`employerType`, `jobLocation`, `postedDate`, `salary`. The fixtures are INVENTED on that shape.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

LIST = "https://www.dice.com/jobs/q-Technology-jobs"


def guid(n):
    return f"{n:08x}-0000-4000-8000-000000000000"


def offer(n, title="Example Engineer", kind="Direct Hire", country="USA", url=None, salary="USD 100,000.00 per year"):
    g = guid(n)
    return {"id": f"{n:032x}", "guid": g, "detailsPageUrl": url or f"https://www.dice.com/job-detail/{g}",
            "companyName": "Example Corp", "employmentType": "Full-time", "employerType": kind,
            "jobLocation": {"city": "Exampleton", "country": country, "displayName": f"Exampleton, {country}"},
            "postedDate": "2026-12-23T16:07:50Z", "salary": salary, "summary": "Example summary.",
            "title": title, "workplaceTypes": ["On-Site"]}


def page(offers, total=57994):
    flight = ('39:["$","$L99",null,{"totalResults":"x","jobList":'
              + json.dumps({"data": offers, "meta": {"currentPage": 1, "totalResults": total}}) + "}]\n")
    half = len(flight) // 2
    push = "".join(f'<script>self.__next_f.push([1,{json.dumps(s)}])</script>' for s in (flight[:half], flight[half:]))
    return f"<html><body>{push}</body></html>"


class Dice(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2911_dice", os.path.join(SCRIPTS, "dice.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, body, code=200, limit=None):
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), lambda url: (code, body))
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue()

    def test_every_offer_of_the_split_flight_data_becomes_a_record(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1), offer(2, kind="Recruiter", country="Canada", salary=None)]))
        self.assertIsNone(rc, err)
        r = recs[0]
        self.assertEqual((r["ledger_id"], r["url"], r["country"], r["employer"], r["agency"], r["posted"],
                          r["salary_as_shown"], r["workplace"]),
                         (f"dice:{guid(1)}", f"https://www.dice.com/job-detail/{guid(1)}", "US", "Example Corp", None,
                          "2026-12-23", "USD 100,000.00 per year", "On-Site"))
        self.assertEqual((recs[1]["country"], recs[1]["employer"], recs[1]["agency"], recs[1]["salary_as_shown"]),
                         ("CA", None, "Example Corp", None))
        self.assertNotIn("summary", r)
        self.assertIn("first page's 2, against 57994 stated", err)

    def test_an_address_that_is_not_its_own_detail_page_is_partial(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1, url=f"https://www.dice.com/job-detail/{guid(9)}"),
                                           offer(2, url="https://elsewhere.example/x"), offer(3)]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], [guid(3)])
        self.assertIn("2 offer(s) with no detail address of their own", err)

    def test_an_address_off_the_host_with_the_right_guid_is_partial(self):
        m = self._m()
        rc, recs, _ = self._run(m, page([offer(1, url=f"https://elsewhere.example/job-detail/{guid(1)}"), offer(2)]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], [guid(2)])

    def test_an_offer_twice_is_emitted_once(self):
        m = self._m()
        _, recs, _ = self._run(m, page([offer(1), offer(1)]))
        self.assertEqual(len(recs), 1)

    def test_a_country_off_the_list_is_null(self):
        m = self._m()
        _, recs, _ = self._run(m, page([offer(1, country="India")]))
        self.assertIsNone(recs[0]["country"])

    def test_a_page_with_no_job_list_is_a_misreading(self):
        m = self._m()
        rc, _, err = self._run(m, "<html><body>Nothing</body></html>")
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_an_empty_job_list_is_a_misreading(self):
        m = self._m()
        rc, _, err = self._run(m, page([]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_page_that_fails_is_broken(self):
        m = self._m()
        rc, _, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _ = self._run(m, page([offer(1, title="Engineer — jobs@example.org"), offer(2)]))
        self.assertNotIn("jobs@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])
        self.assertNotIn("contacts_withheld", recs[1])

    def test_limit(self):
        m = self._m()
        _, recs, _ = self._run(m, page([offer(1), offer(2)]), limit=1)
        self.assertEqual(len(recs), 1)

    def test_off_by_default_nothing_is_sent(self):
        m = self._m()
        sent = []
        with mock.patch.object(m._refusal, "answer", return_value=(False, "dice: off")), \
                mock.patch.object(m._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                m.fetch(LIST)
        self.assertEqual((e.exception.code, sent), (m.EXIT_REFUSED, []))
        self.assertIn("dice: off", err.getvalue())


if __name__ == "__main__":
    unittest.main()
