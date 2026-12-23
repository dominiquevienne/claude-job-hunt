"""healthfj.py reads Fiji's Ministry of Health vacancies from the route its own board calls (#2790).

Measured LIVE 2026-12-23: `GET /wp-json/moh-vacancies/v1/listings` answers `{"server_time", "jobs": [53]}`.
The jobs below are INVENTED in that shape; addresses are `.invalid`.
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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t2790_healthfj", os.path.join(SCRIPTS, "healthfj.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


H = load()
NOW = 1_800_000_000
DAY = 86400
MAIL = "recruitment@moh.invalid"


def job(ident, **kw):
    j = {"id": str(ident), "title": f"Officer {ident}", "reference": f"MOHMS {ident}/2026", "category": "new",
         "location": "Health Headquarters", "salary": "Band C", "positions": "1",
         "opens": "2026-12-21T11:31", "closes": "2027-01-03T23:59",
         "opens_ts": str(NOW - DAY), "closes_ts": str(NOW + 10 * DAY), "ongoing": "", "manual_closed": "",
         "method": "portal", "application_url": "https://portal.invalid/", "advert_url": "",
         "emails": MAIL, "contact": "", "description": "<p>Twelve chars</p>", "note": "", "status": "open"}
    j.update(kw)
    return j


def answer(jobs, now=NOW):
    return 200, json.dumps({"server_time": now, "jobs": jobs})


def run(got, all_=False, limit=None):
    asked = []

    def get(url):
        asked.append(url)
        return got
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            H.cmd_list(argparse.Namespace(all=all_, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


class TheState(unittest.TestCase):

    def test_the_pages_rule_in_its_order(self):
        cases = ((job(1), "open"),
                 (job(2, closes_ts=str(NOW + 3 * DAY)), "soon"),
                 (job(3, closes_ts=str(NOW - 1)), "closed"),
                 (job(4, closes_ts=str(NOW)), "closed"),
                 (job(5, manual_closed="1"), "closed"),
                 (job(6, opens_ts=str(NOW + 1)), "upcoming"),
                 (job(7, ongoing="1"), "ongoing"),
                 (job(8, ongoing="1", manual_closed="1"), "closed"),
                 (job(9, closes_ts="", closes=""), "open"),
                 (job(10, closes_ts=str(NOW + 604800)), "soon"),
                 (job(11, closes_ts=str(NOW + 604801)), "open"))
        for j, want in cases:
            self.assertEqual(H.state(j, NOW), want, j["id"])


class List(unittest.TestCase):

    def test_current_by_default_and_the_archive_on_request(self):
        jobs = [job(1), job(2, closes_ts=str(NOW - 1)), job(3, ongoing="1"), job(4, opens_ts=str(NOW + 5))]
        code, rows, err, asked, _ = run(answer(jobs))
        self.assertEqual((code, asked, [r["id"] for r in rows]), (0, [H.ROUTE], ["1", "3"]), err)
        self.assertIn("4 job(s) read from the route, 1 closed, 1 ongoing, 1 open, 1 upcoming; 2 emitted (current only", err)
        code, rows, err, _, _ = run(answer(jobs), all_=True)
        self.assertEqual([r["id"] for r in rows], ["1", "2", "3", "4"])

    def test_the_server_time_decides_not_the_machines_clock(self):
        _, rows, _, _, _ = run(answer([job(1)], now=NOW + 20 * DAY))
        self.assertEqual(rows, [])

    def test_the_record(self):
        j = job(23291, title=" Storeman ", advert_url="https://www.health.gov.fj/wp-content/uploads/2026/12/A.pdf")
        _, rows, _, _, _ = run(answer([j]))
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["advert_pdf"], r["title"], r["reference"], r["place"], r["salary"],
                          r["closes"], r["state"], r["method"], r["description_chars"], r["country"]),
                         ("healthfj:23291", j["advert_url"] + "#MOHMS%2023291/2026", True, "Storeman", "MOHMS 23291/2026", "Health Headquarters",
                          "Band C", "2027-01-03T23:59", "open", "portal", 12, "FJ"))
        for k in H.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_a_job_with_no_closing_time_says_so(self):
        _, rows, _, _, _ = run(answer([job(1, closes="", closes_ts="")]))
        self.assertEqual((rows[0]["closes"], rows[0]["state"]), ("open until filled", "open"))

    def test_two_jobs_on_one_advert_keep_two_addresses(self):
        pdf = "https://www.health.gov.fj/wp-content/uploads/2026/12/A.pdf"
        _, rows, _, _, _ = run(answer([job(1, advert_url=pdf), job(2, advert_url=pdf)]))
        self.assertEqual(len({r["url"] for r in rows}), 2)

    def test_an_advert_off_the_host_is_not_the_address(self):
        for bad in ("https://elsewhere.invalid/a.pdf", "http://www.health.gov.fj/a.pdf", ""):
            _, rows, _, _, _ = run(answer([job(7, advert_url=bad)]))
            self.assertEqual((rows[0]["url"], rows[0]["advert_pdf"]), (H.PAGE + "#MOHMS%207/2026", False), bad)
        _, rows, _, _, _ = run(answer([job(7, reference="")]))
        self.assertEqual(rows[0]["url"], H.PAGE + "#7")

    def test_no_contact_leaves_and_the_record_says_which(self):
        for kw, names in (({}, ["contact:e-mail"]),
                          ({"contact": "A Person"}, ["contact:e-mail", "contact:contact_details"]),
                          ({"emails": "", "contact": "A Person"}, ["contact:contact_details"]),
                          ({"emails": ""}, [])):
            _, rows, _, _, raw = run(answer([job(1, **kw)]))
            self.assertNotIn(MAIL, raw)
            self.assertNotIn("A Person", raw)
            self.assertNotIn("Twelve chars", raw)
            self.assertEqual((rows[0]["withheld_fields"], rows[0]["contacts_withheld"]), (names, bool(names)), kw)

    def test_a_job_that_does_not_read_is_partial_and_a_repeat_is_read_once(self):
        for bad in (job(2, title=""), job("x2"), {"title": "x"}, "x"):
            code, rows, err, _, _ = run(answer([job(1), job(1), bad]))
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]), repr(bad)[:40])
            self.assertIn("1 job(s) did not read", err)

    def test_a_changed_route_is_broken(self):
        for got in ((503, ""), (200, "<html>"), (200, json.dumps({"jobs": []})), (200, json.dumps({"server_time": NOW})),
                    (200, json.dumps({"server_time": str(NOW), "jobs": []})), (200, json.dumps([]))):
            code, rows, err, _, _ = run(got)
            self.assertEqual((code, rows), (2, []), got)
        self.assertIn("HTTP 503", run((503, ""))[2])

    def test_none_is_a_zero_not_a_failure(self):
        code, rows, err, _, _ = run(answer([]))
        self.assertEqual((code, rows), (0, []))

    def test_limit(self):
        code, rows, err, _, _ = run(answer([job(1), job(2)]), limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 printed under --limit", err)


if __name__ == "__main__":
    unittest.main()
