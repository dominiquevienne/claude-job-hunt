"""`governmentjobs.py`, under the user's own key (#2086). No test here reaches the network."""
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


def crossed(config):
    """#2273: the same config with the terms line written, so that what is tested next is the rules file."""
    return config.replace("boards:\n", "boards:\n  governmentjobs-us:\n    terms_acknowledged: true\n", 1)


class Sent(Exception):
    """Raised by the transport: proof that the guard let the request through, without sending it."""


class GovernmentJobsIsReadOnlyUnderTheUsersKey(unittest.TestCase):
    """The pages are BUILT here from the shape two public programs describe (named in the script): no page of this host was
    ever requested by this project, so there is no live specimen.

    Mutated (`-B`, detached copy): `gate` no longer called by `fetch` -> the two key cases; the key read for another
    board -> the key case; the closed test removed or made `<=` -> the dates case; the age test removed -> the dates case;
    a 403 read as a gone advert -> the stop case; the challenge test removed -> the stop case; a page without a card read
    as «no job» -> the shape case; the JobPosting count removed -> the shape case; the scrub removed -> the contact case."""

    def _through_the_gate(self, config):
        """What happens when `fetch` is asked one address: the transport never sends, it raises `Sent`."""
        mod = load("governmentjobs")
        with workspace(config) as d, mock.patch.dict(os.environ, {"JOB_HUNT_HOME": d}), refusing(mod, ('www.governmentjobs.com',)), \
                mock.patch.object(mod._gated, "urlopen", side_effect=Sent), mock.patch.object(mod._PACE, "wait", lambda: None):
            err, code = io.StringIO(), None
            with contextlib.redirect_stderr(err):
                try:
                    mod.fetch("https://www.governmentjobs.com/jobs?keyword=x")
                except Sent:
                    code = "sent"
                except SystemExit as e:
                    code = e.code
        return code, err.getvalue()

    def test_without_the_key_nothing_is_requested_and_the_skip_says_why(self):
        for config in ("boards:\n  governmentjobs:\n    enabled: true\n", "boards:\n  governmentjobs:\n    override_robots: false\n",
                       "boards:\n  bdjobs:\n    override_robots: true\n"):
            with self.subTest(config=config):
                code, err = self._through_the_gate(crossed(config))
                self.assertEqual(code, 7)
                self.assertIn("nothing requested", err)
                self.assertIn("Disallow: /", err)
                self.assertIn("boards.governmentjobs.override_robots", err)

    def test_with_the_key_the_request_leaves_and_the_run_says_what_it_crosses(self):
        code, err = self._through_the_gate(crossed("boards:\n  governmentjobs:\n    override_robots: true\n"))
        self.assertEqual(code, "sent")
        self.assertIn("ROBOTS REFUSAL CROSSED", err)
        self.assertIn("the address that gets blocked is yours", err)

    def test_the_written_refusal_comes_first_and_the_robots_key_alone_does_not_cross_it(self):
        """#2273: NEOGOV's terms forbid robots. Without the terms line nothing leaves, whatever `override_robots` says."""
        for config in ("boards:\n  governmentjobs:\n    override_robots: true\n", "boards:\n  governmentjobs:\n    enabled: true\n"):
            with self.subTest(config=config):
                code, err = self._through_the_gate(config)
                self.assertEqual(code, 7)
                self.assertIn("WRITTEN REFUSAL", err)
                self.assertIn("boards.governmentjobs-us.terms_acknowledged", err)
                self.assertIn("boards.governmentjobs.override_robots: true` are written", err, "the warning names BOTH keys")
                self.assertNotIn("CROSSED", err)

    @staticmethod
    def _card(ident, title="Librarian"):
        return f'<li class="job-item"><h3><a class="job-details-link" href="/jobs/{ident}-0/librarian?x=1">{title}</a></h3></li>'

    @staticmethod
    def _ad(closes="2026-12-31", posted="2026-12-01", title="Librarian &amp; Archivist", **more):
        d = {"@context": "https://schema.org", "@type": "JobPosting", "title": title, "datePosted": posted, "employmentType": "FULL_TIME",
             "description": "<p>Duties.</p>", "hiringOrganization": {"@type": "Organization", "name": "City of Exampleton"},
             "jobLocation": {"address": {"addressLocality": "Exampleton", "addressRegion": "TX", "addressCountry": "US"}},
             "baseSalary": {"currency": "USD", "value": {"minValue": 40000, "maxValue": 50000, "unitText": "YEAR"}}, **more}
        if closes:
            d["validThrough"] = closes
        return '<script type="application/ld+json">' + json.dumps(d) + "</script>"

    def _search(self, pages, ads, n_pages=2, limit=None):
        mod = load("governmentjobs")
        asked = []

        def get(url):
            asked.append(url)
            if "/jobs?" in url:
                got = pages[int(url.split("&page=")[1]) if "&page=" in url else 1]
            else:
                got = ads[url.split("/jobs/")[1].split("-")[0]]
            return got if isinstance(got, tuple) else (200, got)
        return (*run(mod.cmd_search, argparse.Namespace(keyword="librarian aide", pages=n_pages, max_age=60, limit=limit), get=get, today=TODAY), asked)

    def test_a_card_is_opened_once_and_its_posting_gives_the_record(self):
        rows, err, code, asked = self._search({1: self._card("11") + self._card("11"), 2: self._card("11")}, {"11": self._ad()})
        self.assertEqual(code, 0)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["country"], r["region"], r["salary_max"], r["salary_unit"], r["closes"]),
                         ("governmentjobs:11", "https://www.governmentjobs.com/jobs/11-0/librarian", "Librarian & Archivist", "City of Exampleton",
                          "US", "TX", 50000, "YEAR", "2026-12-31"))
        self.assertEqual(asked[:2], ["https://www.governmentjobs.com/jobs?keyword=librarian+aide", "https://www.governmentjobs.com/jobs?keyword=librarian+aide&page=2"])
        self.assertEqual(len(asked), 3)
        self.assertIn("ended at page 2, which adds no new advert", err)

    def test_the_dates_decide(self):
        ads = {"1": self._ad("2026-12-10"), "2": self._ad("2026-12-09"), "3": self._ad(None, "2026-10-11"), "4": self._ad(None, "2026-10-10")}
        rows, err, _, _ = self._search({1: "".join(map(self._card, ads))}, ads, 1)
        self.assertEqual([r["id"] for r in rows], ["1", "3"])
        self.assertIn("**2 emitted**, 1 of them without a closing date; 1 closed", err)
        self.assertIn("1 without a closing date and older than 60 days", err)

    def test_a_refusal_or_a_challenge_is_the_last_request(self):
        for got in ((403, ""), (429, ""), (503, ""), (200, "<title>Just a moment...</title>")):
            with self.subTest(got=got):
                rows, err, code, asked = self._search({1: self._card("1") + self._card("2")}, {"1": got, "2": self._ad()}, 1)
                self.assertEqual((rows, code, len(asked)), ([], 7, 2))
        rows, err, code, _ = self._search({1: self._card("1") + self._card("2")}, {"1": (410, ""), "2": self._ad()}, 1)
        self.assertEqual((len(rows), code), (1, 0))
        self.assertIn("1 gone (404/410)", err)

    def test_another_shape_stops_the_run_and_is_never_no_job(self):
        rows, err, code, _ = self._search({1: "<ul><li>Librarian</li></ul>"}, {}, 1)
        self.assertEqual((rows, code), ([], 6))
        self.assertIn("Not read as «no job»", err)
        ads = {str(i): "<h1>Librarian</h1>" for i in range(1, 6)}
        rows, err, code, asked = self._search({1: "".join(map(self._card, ads))}, ads, 1)
        self.assertEqual((rows, code, len(asked)), ([], 6, 4))          # the search page and three adverts, not five
        self.assertIn("the first 3 adverts carry no JobPosting", err)

    def test_a_contact_in_a_title_is_withheld_and_declared(self):
        rows, _, _, _ = self._search({1: self._card("1")}, {"1": self._ad(title="Librarian, write to hr@example.org")}, 1)
        self.assertEqual((rows[0]["title"], rows[0]["contacts_withheld"]), ("Librarian, write to [e-mail withheld]", True))


if __name__ == "__main__":
    unittest.main()
