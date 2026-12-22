"""olx_uz.py: the job offers of OLX.uz to the API's cap, OFF BY DEFAULT (#2300).

Read ONCE under Q56 on 2026-12-22 (16:05:37–16:06:01Z): `/api/v1/offers/?category_id=6&offset=0|50&limit=50`
answered 65 rows each (50 organic, 15 promoted), 129 distinct, `visible_total_count` 1000 =
`total_elements`. The rules refuse automated access in writing. Rows below are INVENTED in that shape.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

API = "https://www.olx.uz/api/v1/offers/"


def call(offset):
    return f"{API}?category_id=6&offset={offset}&limit=50"


def offer(i, title="Кассир", company="", kind="offer", cat="job", region="Ташкентская область", city="Ташкент",
          created="2026-12-22T10:00:00+05:00", url=None, salary=(4000000, 5000000)):
    params = [{"key": "job_type", "value": {"key": "perm", "label": "Постоянная работа"}},
              {"key": "job_timing", "value": {"key": "full", "label": "Работа на полную ставку"}}]
    if salary:
        params.append({"key": "salary", "value": {"from": salary[0], "to": salary[1], "currency": "UZS", "arranged": False}})
    return {"id": i, "offer_type": kind, "category": {"id": 1586, "type": cat}, "status": "active",
            "title": title, "url": f"https://www.olx.uz/obyavlenie/rabota/kassir-ID{i}.html" if url is None else url,
            "created_time": created, "last_refresh_time": "2026-12-22T11:00:00+05:00",
            "valid_to_time": "2027-01-21T10:00:00+05:00",
            "location": {"city": {"name": city}, "region": {"name": region} if region else None},
            "params": params, "user": {"name": "Азиз", "company_name": company},
            "contact": {"phone": True, "name": "Азиз"}, "description": "Звоните +998 90 123 45 67",
            "map": {"lat": 41.3, "lon": 69.2}, "photos": [{"link": "https://x/1.jpg"}]}


def answer(rows, stated=1000):
    return 200, json.dumps({"data": rows, "metadata": {"visible_total_count": stated, "total_elements": 1000}})


def load():
    spec = importlib.util.spec_from_file_location("_t2300_olx_uz", os.path.join(SCRIPTS, "olx_uz.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(m, answers, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return answers.get(u, answer([]))
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
            mock.patch.object(m._refusal, "stop", lambda r, host=None: None):
        try:
            m.cmd_list(argparse.Namespace(limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


def full(per=50):
    """Twenty calls of `per` distinct offers each: the cap read whole."""
    return {call(o): answer([offer(o * 10 + k) for k in range(per)]) for o in range(0, 1000, 50)}


class TheRecord(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_an_offer_reads_and_its_contacts_do_not(self):
        code, rows, err, _a = run(self.m, {call(0): answer([offer(7)], stated=1)})
        self.assertEqual(code, 0, err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["id"], r["country"]), ("olx_uz:7", "7", "UZ"))
        self.assertEqual(r["url"], "https://www.olx.uz/obyavlenie/rabota/kassir-ID7.html")
        self.assertEqual((r["title"], r["region"], r["city"], r["created"]), ("Кассир", "Ташкентская область", "Ташкент", "2026-12-22"))
        self.assertEqual((r["refreshed"], r["valid_to"]), ("2026-12-22", "2027-01-21"))
        self.assertEqual(r["salary"], {"from": 4000000, "to": 5000000, "currency": "UZS"})
        self.assertEqual((r["job_type"], r["job_timing"]), ("Постоянная работа", "Работа на полную ставку"))
        self.assertIsNone(r["employer"])
        flat = json.dumps(r, ensure_ascii=False)
        for gone in ("Азиз", "998", "41.3", "1.jpg", "contact", "description"):
            self.assertNotIn(gone, flat)

    def test_the_employer_is_the_company_name_only_and_never_a_number(self):
        self.assertEqual(self.m.record(offer(1, company="  ООО «Компасс» "))["employer"], "ООО «Компасс»")
        self.assertIsNone(self.m.record(offer(1, company="+998 90 123 45 67"))["employer"])
        self.assertEqual(self.m.record(offer(1, company="Компасс 90 123 45 67"))["employer"], "Компасс")
        self.assertEqual(self.m.record(offer(1, company="Kia K5 2020-2024"))["employer"], "Kia K5 2020-2024")
        self.assertIsNone(self.m.record(offer(1, company="12345"))["employer"])   # no letter, no employer

    def test_the_title_is_one_line(self):
        self.assertEqual(self.m.record(offer(1, title="  Кассир \n  повар "))["title"], "Кассир повар")

    def test_no_salary_is_none(self):
        self.assertIsNone(self.m.record(offer(1, salary=None))["salary"])

    def test_why_a_row_does_not_read_is_named(self):
        u = self.m.unread
        self.assertIsNone(u(offer(1)))
        self.assertEqual(u(None), "no id")
        self.assertEqual(u(dict(offer(1), id="1")), "no id")
        self.assertTrue(u(offer(1, kind="seek")).startswith(self.m.NOT_A_JOB))
        self.assertTrue(u(offer(1, cat="goods")).startswith(self.m.NOT_A_JOB))
        self.assertEqual(u(offer(1, title=" ")), "no title")
        self.assertEqual(u(offer(1, url="https://evil.example/x.html")), "url 'https://evil.example/x.html'")
        self.assertEqual(u(offer(1, url="https://www.olx.uz/obyavlenie/uslugi/x.html")), "url 'https://www.olx.uz/obyavlenie/uslugi/x.html'")
        self.assertEqual(u(offer(1, created="")), "no created_time")
        self.assertEqual(u(offer(1, region=None)), "no region")


class TheWalk(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_it_walks_by_offset_to_the_cap_and_says_why_it_stops(self):
        code, rows, err, asked = run(self.m, full())
        self.assertEqual(code, 0, err)
        self.assertEqual(asked, [call(o) for o in range(0, 1000, 50)])
        self.assertEqual(len(rows), 1000)
        self.assertIn("partial by design: the API pages no query past 1000", err)

    def test_a_promoted_row_seen_again_is_kept_once(self):
        a = {call(0): answer([offer(1), offer(2)], stated=3), call(50): answer([offer(2), offer(3)], stated=3)}
        code, rows, err, _a = run(self.m, a)
        self.assertEqual([r["id"] for r in rows], ["1", "2", "3"])
        self.assertEqual(code, 0, err)

    def test_a_list_that_ends_short_of_what_it_states_is_partial(self):
        a = {call(0): answer([offer(1), offer(2)], stated=5)}
        code, _r, err, _a = run(self.m, a)
        self.assertEqual(code, 6)
        self.assertIn("2 of the 5", err)

    def test_a_list_that_ends_at_what_it_states_is_complete(self):
        a = {call(0): answer([offer(1), offer(2)], stated=2)}
        code, _r, err, _a = run(self.m, a)
        self.assertEqual(code, 0, err)
        self.assertNotIn("partial", err)

    def test_a_row_that_does_not_read_makes_the_run_partial_and_is_named(self):
        code, rows, err, _a = run(self.m, {call(0): answer([offer(1), offer(2, title="")], stated=2)})
        self.assertEqual(code, 6)
        self.assertEqual([r["id"] for r in rows], ["1"])
        self.assertIn("1 row(s) did not read, NOT emitted: ['2: no title']", err)

    def test_a_row_of_another_kind_is_counted_and_not_partial(self):
        code, rows, err, _a = run(self.m, {call(0): answer([offer(1), offer(2, kind="seek")], stated=2)})
        self.assertEqual(code, 0, err)
        self.assertEqual([r["id"] for r in rows], ["1"])
        self.assertIn("1 row(s) of another kind than a job offer, not emitted.", err)

    def test_limit_prints_fewer_and_says_so(self):
        _c, rows, err, _a = run(self.m, {call(0): answer([offer(1), offer(2), offer(3)], stated=3)}, limit=2)
        self.assertEqual(len(rows), 2)
        self.assertIn("2 printed under --limit", err)

    def test_a_refused_call_is_broken(self):
        code, _r, err, _a = run(self.m, {call(0): (403, "")})
        self.assertEqual(code, 2)
        self.assertIn("HTTP 403", err)

    def test_an_answer_of_another_shape_is_broken(self):
        for body in ("<html>", json.dumps({"data": []}), json.dumps({"metadata": {"visible_total_count": 1}}),
                     json.dumps({"data": {}, "metadata": {"visible_total_count": 1}})):
            code, _r, err, _a = run(self.m, {call(0): (200, body)})
            self.assertEqual(code, 2, body)
            self.assertIn("shape changed", err)

    def test_a_first_call_with_no_row_against_a_total_is_broken(self):
        code, _r, err, _a = run(self.m, {call(0): answer([], stated=1000)})
        self.assertEqual(code, 2)
        self.assertIn("holds no row", err)


class TheGuards(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_fetch_asks_for_nothing_but_the_jobs_list(self):
        sent = []
        with mock.patch.object(self.m._refusal, "stop", lambda r, host=None: None), \
                mock.patch.object(self.m, "robots_allowed", lambda h, p: {"allowed": True, "reason": ""}), \
                mock.patch.object(self.m._gated, "urlopen", lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            self.m.fetch(f"{API}?category_id=7&offset=0&limit=50")
        self.assertEqual(e.exception.code, 7)
        self.assertEqual(sent, [])
        self.assertIn("not a call of the jobs list", err.getvalue())

    def test_fetch_itself_asks_for_the_users_line_before_sending(self):
        sent = []
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "config.yml"), "w", encoding="utf-8") as fh:
                fh.write("boards:\n")
            with mock.patch.dict(os.environ, {"JOB_HUNT_HOME": d}), \
                    mock.patch.object(self.m, "robots_allowed", lambda h, p: {"allowed": True, "reason": ""}), \
                    mock.patch.object(self.m._gated, "urlopen", lambda *a, **k: sent.append(a)), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                self.m.fetch(call(0))
        self.assertEqual(e.exception.code, 7)
        self.assertEqual(sent, [])

    def test_the_call_url_is_the_one_fetch_accepts(self):
        self.assertEqual(self.m.call_url(50), call(50))

    def test_rules_that_refuse_stop_with_7_and_unknown_with_8(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(self.m._refusal, "stop", lambda r, host=None: None), \
                    mock.patch.object(self.m, "robots_allowed", lambda h, p, a=allowed: {"allowed": a, "reason": "x"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                self.m.fetch(call(0))
            self.assertEqual(e.exception.code, code)

    def test_without_the_users_line_nothing_is_asked(self):
        asked = []
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "config.yml"), "w", encoding="utf-8") as fh:
                fh.write("boards:\n")
            with mock.patch.dict(os.environ, {"JOB_HUNT_HOME": d}), contextlib.redirect_stderr(io.StringIO()) as err, \
                    self.assertRaises(SystemExit) as e:
                self.m.cmd_list(argparse.Namespace(limit=None), get=lambda u: asked.append(u))
        self.assertEqual(e.exception.code, 7)
        self.assertEqual(asked, [])
        self.assertIn("terms_acknowledged", err.getvalue())

    def test_with_the_users_line_the_list_is_read(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "config.yml"), "w", encoding="utf-8") as fh:
                fh.write("boards:\n  olx-uz:\n    terms_acknowledged: true\n")
            out, err = io.StringIO(), io.StringIO()
            with mock.patch.dict(os.environ, {"JOB_HUNT_HOME": d}), contextlib.redirect_stdout(out), \
                    contextlib.redirect_stderr(err):
                self.m.cmd_list(argparse.Namespace(limit=None), get=lambda u: answer([offer(1)], stated=1))
        self.assertEqual(len(out.getvalue().splitlines()), 1, err.getvalue())


if __name__ == "__main__":
    unittest.main()
