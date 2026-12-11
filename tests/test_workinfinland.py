"""Work in Finland (#2133): a list that owns no advert, each with the board it lives on."""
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
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TODAY = datetime.date(2026, 12, 10)
TMT = "https://tyomarkkinatori.fi/en/personal-customers/vacancies/"
JOBLY = "https://www.jobly.fi/en/job/"
# Three adverts as served on 2026-12-10 19:47:21Z, the logo's address left out.
AALTO = {"title": "Postdoctoral Researcher in Entrepreneurship", "employer": {"name": "Aalto University", "city": "Espoo"},
         "expireDate": "2027-01-15T21:59:59.000Z", "externalUrl": TMT + "c4477fdc-456b-4c83-a3e2-b1bddf9d24d7"}
NOKIA = {"title": "Business Controller", "employer": {"name": "Nokia", "city": "Espoo"},
         "expireDate": "2026-12-11T19:17:24.048Z", "externalUrl": JOBLY + "business-controller-2815709"}
HUB = {"title": "Engineer", "employer": {"name": "Verda", "city": ""}, "expireDate": "2027-06-10T00:00:00.000Z",
       "externalUrl": "https://thehub.fi/jobs/6774858c3982c76f2b1251cd"}


def job(i, **over):
    return dict(AALTO, externalUrl=TMT + f"{i:08d}-456b-4c83-a3e2-b1bddf9d24d7", **over)


def answer(jobs, total=None):
    return json.dumps({"totalJobs": len(jobs) if total is None else total, "totalPages": 1, "jobs": jobs})


class WorkInFinlandNamesTheBoardOfEachAdvertAndNeverAsksIt(unittest.TestCase):
    def _mod(self, rules=True):
        spec = importlib.util.spec_from_file_location("_t2133", os.path.join(SCRIPTS, "workinfinland.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.asked, self.left = [], []
        mod.robots_allowed = lambda host, path, agents=None: (
            self.asked.append((host, path, agents)) or {"allowed": rules, "reason": "synthetic rules"})
        held = mock.patch.object(mod._gated, "urlopen", side_effect=lambda *a, **k: self.left.append(a) or self.fail("a request left"))
        held.start()
        self.addCleanup(held.stop)
        return mod

    def run_list(self, pages, limit=None):
        mod, self.sent = self._mod(), []

        def get(url):
            self.sent.append(url)
            got = pages[int(url.rpartition("page=")[2]) - 1]
            return got if isinstance(got, tuple) else (200, got)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(limit=limit), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue()

    def test_the_served_adverts_read_exactly_and_keep_their_provenance(self):
        code, recs, err = self.run_list([answer([AALTO, NOKIA, HUB])])
        self.assertEqual(code, 0, err)
        uuid = "c4477fdc-456b-4c83-a3e2-b1bddf9d24d7"
        self.assertEqual(recs, [
            {"source": "workinfinland", "country": "FI", "ledger_id": "workinfinland:tyomarkkinatori.fi:" + uuid, "id": "tyomarkkinatori.fi:" + uuid,
             "url": TMT + uuid, "listed_on": "tyomarkkinatori.fi", "title": "Postdoctoral Researcher in Entrepreneurship",
             "employer": "Aalto University", "employer_city": "Espoo", "closes": "2027-01-15"},
            {"source": "workinfinland", "country": "FI", "ledger_id": "workinfinland:jobly.fi:2815709", "id": "jobly.fi:2815709",
             "url": JOBLY + "business-controller-2815709", "listed_on": "jobly.fi", "open_by_hand": True, "title": "Business Controller",
             "employer": "Nokia", "employer_city": "Espoo", "closes": None},
            {"source": "workinfinland", "country": "FI", "ledger_id": "workinfinland:thehub.fi:6774858c3982c76f2b1251cd",
             "id": "thehub.fi:6774858c3982c76f2b1251cd", "url": "https://thehub.fi/jobs/6774858c3982c76f2b1251cd", "listed_on": "thehub.fi",
             "title": "Engineer", "employer": "Verda", "employer_city": None, "closes": "2027-06-10"}])
        self.assertIn("Where they live: jobly.fi 1, thehub.fi 1, tyomarkkinatori.fi 1.", err)

    def test_no_address_but_the_list_s_is_ever_asked(self):
        self.run_list([answer([NOKIA, AALTO])])
        self.assertEqual(self.sent, ["https://www.workinfinland.com/api/jobs/?limit=100&page=1"])
        mod = self._mod()
        for url in (NOKIA["externalUrl"], AALTO["externalUrl"], "https://www.workinfinland.com.example.org/api/jobs/"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(url)
            self.assertEqual((e.exception.code, self.asked, self.left), (7, [], []))

    def test_the_hour_of_the_import_is_not_a_closing_date_and_a_date_of_tomorrow_is(self):
        mod = self._mod()
        for v, want in (("2026-12-11T19:17:24.048Z", (None, True)), ("2026-12-11T21:59:59.000Z", ("2026-12-11", False)),
                        ("2027-01-15T10:38:29.123Z", ("2027-01-15", False)), (None, (None, False)), ("", (None, False))):
            self.assertEqual(mod.closing(v, TODAY), want, v)
        _code, _recs, err = self.run_list([answer([NOKIA, AALTO])])
        self.assertIn(" 1 carry the hour of the import instead of a closing date", err)

    def test_a_closed_advert_is_counted_and_one_closing_today_leaves(self):
        code, recs, err = self.run_list([answer([job(1, expireDate="2026-12-09T21:59:59.000Z"), job(2, expireDate="2026-12-10T21:59:59.000Z")])])
        self.assertEqual((code, [r["closes"] for r in recs]), (0, ["2026-12-10"]), err)
        self.assertIn("1 closed by the advert's own date", err)

    def test_the_pages_are_walked_to_the_stated_total_and_a_repeat_leaves_once(self):
        many = [job(i) for i in range(100)]
        code, recs, err = self.run_list([answer(many, 102), answer([job(99), job(100)], 102)])
        self.assertEqual((code, len(recs), len(self.sent)), (0, 101, 2), err)
        self.assertIn("**101 emitted** from 102 advert(s) read over 2 page(s); the site states 102. ", err)
        self.assertIn(" 1 repeat(s)", err)

    def test_an_unknown_source_gets_a_fingerprint_of_its_whole_address(self):
        mod = self._mod()
        a, b = (mod.ident(f"https://apply.example.com/careers/apply?job={n}") for n in (1, 2))
        self.assertNotEqual(a, b)
        self.assertRegex(a, r"^apply\.example\.com:[0-9a-f]{12}$")
        self.assertRegex(mod.ident("https://jobly.fi.example.org/en/job/x-2815709"), r"^jobly\.fi\.example\.org:[0-9a-f]{12}$")

    def test_an_answer_that_is_not_the_list_is_a_misreading_and_never_an_empty_board(self):
        for bad in ("", "<html></html>", "[]", "{}", '{"totalJobs": 5}', answer([], 5), (500, ""), (403, ""), (None, "")):
            code, recs, err = self.run_list([bad])
            self.assertEqual((code, recs), (6, []), err)
            self.assertIn("not an empty board", err)
        code, recs, err = self.run_list([answer([], 0)])
        self.assertEqual((code, recs), (0, []), err)

    def test_an_unread_page_is_named_and_a_refusal_stops_the_walk(self):
        many = [job(i) for i in range(100)]
        tail = answer([job(200)], 201)
        code, recs, err = self.run_list([answer(many, 201), (500, ""), tail])
        self.assertEqual((code, len(recs), len(self.sent)), (6, 101, 3), err)
        self.assertIn("no advert of page 2 -- not read", err)
        self.assertIn("the site states 201, 100 more than read", err)
        # the page is unread even when the first one held as many adverts as the site states
        code, recs, err = self.run_list([answer(many + [job(200)], 101), (500, "")])
        self.assertEqual((code, len(recs)), (6, 101), err)
        code, _recs, _err = self.run_list([answer(many, 201), (429, ""), tail])
        self.assertEqual((code, len(self.sent)), (6, 2))

    def test_an_advert_without_a_title_or_an_address_is_a_partial_run(self):
        code, recs, err = self.run_list([answer([AALTO, dict(NOKIA, title=" "), dict(HUB, externalUrl=None), None])])
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("3 without a title or an address", err)

    def test_a_contact_in_a_title_is_struck_and_declared(self):
        _code, recs, _err = self.run_list([answer([job(1, title="Cook, call 040 555 0000 or proba@example.fi"), job(2, title="Engineer 2026-2027, 12 posts")])])   # SYNTHETIC
        self.assertEqual([(r["title"], r.get("withheld_fields"), r.get("contacts_withheld")) for r in recs], [
            ("Cook, call [telephone withheld] or [e-mail withheld]", ["title:e-mail", "title:telephone"], True),
            ("Engineer 2026-2027, 12 posts", None, None)])

    def test_a_limit_is_printed_as_a_stop(self):
        code, recs, err = self.run_list([answer([AALTO, NOKIA], 300)], limit=1)
        self.assertEqual((code, len(recs), len(self.sent)), (0, 1, 1))
        self.assertIn("Stopped by --limit 1", err)

    def test_the_rules_are_asked_on_the_exact_address_and_a_refusal_lets_nothing_leave(self):
        for rules, exit_code in ((False, 7), (None, 8)):
            mod = self._mod(rules)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(mod.address(2))
            self.assertEqual((e.exception.code, self.left), (exit_code, []))
            self.assertEqual(self.asked, [("www.workinfinland.com", "/api/jobs/?limit=100&page=2", ("claude-user",))])


if __name__ == "__main__":
    unittest.main()
