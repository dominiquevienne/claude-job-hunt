"""`goafrica.py`: Senegal, and the adverts without a deadline (#2051). No test here reaches the network."""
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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.gate = lambda url: None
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


class AnAdvertWithoutADeadlineIsEmittedUpToSixtyDays(unittest.TestCase):
    """The walk keeps its 180-day window; the 60 days decide only for an advert that writes no deadline.

    Mutated (`-B`, detached copy): the undated never emitted (the rule before 2026-12-10) -> the first case; emitted
    whatever their age -> the first case; the age applied to the dated ones too -> the second case."""

    TODAY = datetime.date(2026, 12, 10)

    def _walk(self, ads, cc="sn", **k):
        m = load("goafrica")
        months = {v: n for n, v in m.MONTHS.items()}
        page = f"<div>4478 résultats</div>" + "".join(
            f'<a href="https://www.goafricaonline.com/{cc}/emploi/job-{i}-poste">P</a> Posté le {d.day} {months[d.month]} {d.year}' for i, (d, _) in ads.items())

        def get(url):
            if url.endswith(f"/{cc}/emploi"):
                return 200, page
            i = url.split("/job-")[1].split("-")[0] if "/job-" in url else None
            if i is None:
                return 200, "<div>4478 résultats</div>"
            d, closes = ads[i]
            jp = {"@type": "JobPosting", "title": "Poste " + i, "datePosted": d.isoformat(), "hiringOrganization": {"name": "ACME"}}
            if closes:
                jp["validThrough"] = closes
            return 200, '<script type="application/ld+json">' + json.dumps(jp) + "</script>"
        return m, get, m.walk(cc, get, self.TODAY, **k)

    def test_sixty_days_is_in_and_sixty_one_is_out_and_the_run_says_how_many(self):
        ago = lambda n: self.TODAY - datetime.timedelta(days=n)
        ads = {"9": (ago(10), None), "8": (ago(60), None), "7": (ago(61), None)}
        m, get, (out, rep) = self._walk(ads)
        self.assertEqual([(r["id"], r["closes"], r["country"]) for r in out], [("9", None, "SN"), ("8", None, "SN")])
        self.assertEqual((rep["undated_open"], rep["undated"], rep["read"]), (2, 1, 3))
        _, _, (out, rep) = self._walk(ads, max_age=61)
        self.assertEqual(len(out), 3)
        m.fetch = get
        rows, err, code = run(m.cmd_jobs, argparse.Namespace(country="sn", limit=None, days=99999, max_age=99999))
        self.assertIn("3 open advert(s) emitted, 3 of them without a deadline", err)

    def test_an_old_advert_with_a_deadline_ahead_is_still_emitted_inside_the_window(self):
        d = self.TODAY - datetime.timedelta(days=170)
        _, _, (out, rep) = self._walk({"5": (d, "2026-12-10"), "4": (d, "2026-12-09"), "3": (self.TODAY - datetime.timedelta(days=181), "2099-01-01")})
        self.assertEqual([r["id"] for r in out], ["5"])
        self.assertEqual((rep["expired"], rep["read"]), (1, 2))          # job-3 is past the 180 days: never opened


if __name__ == "__main__":
    unittest.main()
