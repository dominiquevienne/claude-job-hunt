"""`bdjobs.py`, under the user's own key (#1816). No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
TODAY = datetime.date(2026, 12, 10)


def load(name):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(fn, *a, **k):
    """(rows, stderr, exit code)"""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **k)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), code


def refusing(mod, hosts):
    """The real `allowed()` over a fixed verdict: the hosts of `hosts` refuse in writing, any other has no rules file."""
    import _robots
    rules = lambda host, path, agents=None: (
        {"allowed": False, "certain": True, "rule": "/", "kind": "host-closed", "host": host, "reason": "Disallow: /"} if host in hosts
        else {"allowed": True, "certain": True, "host": host, "reason": "404, no rules"})
    _robots._BANNERED.clear()
    return mock.patch.object(_robots, "_allowed_by_rules", rules)


def workspace(text):
    """A workspace whose config.yml holds `text`; the key is read through the one door, as in a real run."""
    d = tempfile.TemporaryDirectory()
    with open(os.path.join(d.name, "config.yml"), "w", encoding="utf-8") as fh:
        fh.write(text)
    return d


class Sent(Exception):
    """Raised by the transport: proof that the guard let the request through, without sending it."""


class BdjobsIsReadOnlyUnderTheUsersKey(unittest.TestCase):
    """The answers are BUILT here from the fields a public program names (said in the script): no address of this publisher
    but its robots.txt was ever requested by this project, so there is no live specimen.

    Mutated (`-B`, detached copy): the site's rules no longer asked before the API's -> the key case; `gate` no longer
    called -> the two key cases; the age test removed -> the age case; the sample cap removed -> the sample case; a 403
    read as an empty page -> the stop case; an unknown shape read as zero job -> the shape case; BD stamped -> the record
    case; the unknown keys not printed -> the record case; the scrub removed -> the contact case."""

    def _through_the_gate(self, config):
        """What happens when `fetch` is asked one address: the transport never sends, it raises `Sent`."""
        mod = load("bdjobs")
        with workspace(config) as d, mock.patch.dict(os.environ, {"JOB_HUNT_HOME": d}), refusing(mod, ('bdjobs.com',)), \
                mock.patch.object(mod._gated, "urlopen", side_effect=Sent), mock.patch.object(mod._PACE, "wait", lambda: None):
            err, code = io.StringIO(), None
            with contextlib.redirect_stderr(err):
                try:
                    mod.fetch("https://api.bdjobs.com/Jobs/api/JobSearch/GetJobSearch?pg=1")
                except Sent:
                    code = "sent"
                except SystemExit as e:
                    code = e.code
        return code, err.getvalue()

    def test_without_the_key_nothing_is_requested_and_the_skip_says_why(self):
        for config in ("boards:\n  bdjobs:\n    enabled: true\n", "boards:\n  bdjobs:\n    override_robots: false\n",
                       "boards:\n  governmentjobs:\n    override_robots: true\n"):
            with self.subTest(config=config):
                code, err = self._through_the_gate(config)
                self.assertEqual(code, 7)
                self.assertIn("nothing requested", err)
                self.assertIn("Disallow: /", err)
                self.assertIn("boards.bdjobs.override_robots", err)

    def test_with_the_key_the_request_leaves_and_the_run_says_what_it_crosses(self):
        code, err = self._through_the_gate("boards:\n  bdjobs:\n    override_robots: true\n")
        self.assertEqual(code, "sent")
        self.assertIn("ROBOTS REFUSAL CROSSED", err)
        self.assertIn("the address that gets blocked is yours", err)

    @staticmethod
    def _job(ident, posted="2026-12-09T00:00:00Z", **more):
        return {"Jobid": ident, "publishDate": posted, "WorkPlace": "Office", "location": "Dhaka (Gulshan)", "jobTitle": "Accounts Officer",
                "companyName": "Example Ltd.", "JobType": "FullTime", "Salary": "Tk. 25000 - 30000 (Monthly)", "logoUrl": None, "Vacancies": 3,
                "experience": "At least 2 years", **more}

    @staticmethod
    def _page(jobs, total=1, premium=None):
        return json.dumps({"data": jobs, "premiumData": premium, "common": {"totalpages": total}})

    def _list(self, pages, **k):
        mod = load("bdjobs")
        asked = []

        def get(url):
            asked.append(url)
            got = pages[int(url.split("pg=")[1]) - 1]
            return got if isinstance(got, tuple) else (200, got)
        ns = argparse.Namespace(**{"keyword": None, "max_pages": 4, "full": False, "max_age": 60, "limit": None, **k})
        return (*run(mod.cmd_list, ns, get=get, today=TODAY), asked)

    def test_the_record_and_the_keys_it_does_not_know(self):
        rows, err, code, _ = self._list([self._page([self._job("1", deadlineX="2026-12-31"), self._job("2", location="Doha, Qatar")], premium=[self._job("1")])])
        self.assertEqual(code, 0)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["country"], r["openings"], r["salary_text"], r["posted"], r["closes"]),
                         ("bdjobs:1", "https://bdjobs.com/h/details/1", "Accounts Officer", "Example Ltd.", "BD", 3,
                          "Tk. 25000 - 30000 (Monthly)", "2026-12-09", None))
        self.assertEqual([x["country"] for x in rows], ["BD", None])
        self.assertIn("names only: deadlineX.", err)
        self.assertNotIn("2026-12-31", err)

    def test_sixty_days_is_in_and_sixty_one_is_out(self):
        rows, err, _, _ = self._list([self._page([self._job("1", "2026-10-11T08:00:00"), self._job("2", "2026-10-10T08:00:00")])])
        self.assertEqual([r["id"] for r in rows], ["1"])
        self.assertIn("1 published more than 60 days ago", err)

    def test_the_default_is_a_declared_sample_and_full_reads_every_page(self):
        pages = [self._page([self._job(str(i))], total=3) for i in range(1, 4)]
        rows, err, _, asked = self._list(pages, max_pages=2)
        self.assertEqual((len(rows), len(asked)), (2, 2))
        self.assertIn("2 page(s) of 3 stated, ended at a SAMPLE", err)
        rows, err, _, _ = self._list(pages, max_pages=2, full=True)
        self.assertEqual(len(rows), 3)
        self.assertIn("ended at the last page", err)

    def test_a_refusal_or_a_challenge_is_the_last_request(self):
        for got in ((403, ""), (429, ""), (200, "<title>Just a moment...</title>")):
            with self.subTest(got=got):
                rows, _, code, asked = self._list([self._page([self._job("1")], total=3), got], full=True)
                self.assertEqual((len(rows), code, len(asked)), (1, 7, 2))

    def test_another_shape_stops_the_run_and_is_never_an_empty_board(self):
        for body in ("<html></html>", "[]", '{"data": []}', '{"data": {"1": 2}, "common": {"totalpages": 1}}', self._page([])):
            with self.subTest(body=body):
                rows, _, code, _ = self._list([body])
                self.assertEqual((rows, code), ([], 6))
        rows, err, code, _ = self._list([self._page([self._job("1"), {"id": 2}])])
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("1 without an id, a title or a date", err)

    def test_a_contact_in_a_title_is_withheld_and_declared(self):
        rows, _, _, _ = self._list([self._page([self._job("1", jobTitle="Officer, CV to hr@example.org")])])
        self.assertEqual((rows[0]["title"], rows[0]["contacts_withheld"]), ("Officer, CV to [e-mail withheld]", True))


if __name__ == "__main__":
    unittest.main()
