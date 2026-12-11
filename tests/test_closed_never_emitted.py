"""#2168, #2169: an advert past its closing date is never emitted, and one without a closing date stops
at 60 days. Twelve adapters that open each advert's page, driven on the same five adverts: closed
yesterday, closing today, no closing date and 60 days old, the same at 61 days, closing far ahead and
years old. No network: the enumeration, the page and the day are given. Before 2026-12-10 the first of
the five left every one of them unless `--live` was typed."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TODAY = datetime.date(2026, 12, 10)
ADS = {"closed-yesterday": ("2026-12-01", "2026-12-09"), "closes-today": ("2026-12-01", "2026-12-10"),
       "sixty-days": ("2026-10-11", None), "sixty-one-days": ("2026-10-10", None), "old-and-open": ("2020-01-01", "2027-01-31")}
OPEN = {"closes-today", "sixty-days", "old-and-open"}


def rows(url, extra):
    return [dict({"url": url.format(s), "slug": s, "id": s, "ledger_id": s, "posted": None, "sitemap_lastmod": None, "lastmod": None}, **extra) for s in ADS]


def pairs(url):
    return [(url.format(s), None) for s in ADS]


# adapter: (what `entries()` answers, the length of what `get()` answers, of what `posting_on()` answers)
FAMILY = {
    "angolaemprego": (lambda u: (pairs(u), 5), 3, 2), "angoemprego": (lambda u: (pairs(u), 5), 3, 2),
    "burundijobs": (lambda u: (pairs(u), 5), 2, 2), "jobsbotswana": (lambda u: (pairs(u), 5), 2, 2),
    "jobsearchzm": (pairs, 2, 2), "jobzambia": (pairs, 2, 2),
    "gozambiajobs": (lambda u: [x for x, _ in pairs(u)], 2, 2),
    "ejobsfiji": (lambda u: (rows(u, {}), 0), 2, 3), "jobwebrwanda": (lambda u: (rows(u, {}), 0), 2, 3),
    "ihararejobs": (lambda u: (rows(u, {}), {"loc": 5, "category": 0, "duplicate": 0}), 2, 3),
    "careerical_sl": (lambda u: (rows(u, {}), {"a": 5}), 2, 2),
    "kumarijob": (lambda u: [(x, "acme", None) for x, _ in pairs(u)], 2, 2),
}


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


class Args(argparse.Namespace):
    def __getattr__(self, name):          # every option the adapter reads and this test does not set
        if name.startswith("__"):
            raise AttributeError(name)
        return None


class AnAdvertPastItsClosingDateIsNeverEmitted(unittest.TestCase):
    def run_one(self, name, only=None, **options):
        mod = importlib.import_module(name)
        answer, n_get, n_posting = FAMILY[name]
        url = "https://www.kumarijob.com/acme/{}" if name == "kumarijob" else "https://h.example/jobs/{}"
        slugs = list(ADS)
        state = {}

        def get(u, *a, **k):
            state["slug"] = next(s for s in slugs if u.rstrip("/").endswith("/" + s))
            return (200, "page", u)[:n_get]

        def posting_on(page, *a):
            posted, closes = ADS[state["slug"]]
            p = {"@type": "JobPosting", "title": state["slug"], "datePosted": posted, "hiringOrganization": {"name": "Acme"}}
            if closes:
                p["validThrough"] = closes
            return (p, "valid" if name == "careerical_sl" else None, "strict")[:n_posting]

        given = answer(url)
        if only:
            keep = lambda x: (x["slug"] if isinstance(x, dict) else (x if isinstance(x, str) else x[0]).rsplit("/", 1)[-1]) in only
            given = tuple([y for y in g if keep(y)] if isinstance(g, list) else g for g in given) if isinstance(given, tuple) else [y for y in given if keep(y)]
        out, err = io.StringIO(), io.StringIO()
        patches = {"entries": lambda: given, "get": get, "posting_on": posting_on, "today_utc": lambda: TODAY}
        if hasattr(mod, "_PACE"):              # its `source()` reads the host's rules
            patches["_PACE"] = mock.Mock()
        if name == "kumarijob":
            patches["parts_of"] = lambda u: ("acme", u.rsplit("/", 1)[-1], u)
        with mock.patch.multiple(mod, **patches), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(Args(fetch=True, **dict({"max_age": 60}, **options)))
            except SystemExit as e:
                self.fail(f"{name}: exit {e.code}: {err.getvalue()[-400:]}")
        return {r["title"] for r in json.loads(out.getvalue())["ads"]}, err.getvalue()

    def test_both_sides_of_the_closing_date_and_of_the_sixty_days(self):
        for name in FAMILY:
            with self.subTest(name):
                got, err = self.run_one(name)
                self.assertEqual(got, OPEN)
                self.assertIn("1 closed by the advert's own date or word, 1 with no closing date and posted more than 60 days ago", err)

    def test_live_changes_nothing_and_max_age_zero_lifts_the_age_alone(self):
        for name in FAMILY:
            with self.subTest(name):
                if name != "jobzambia":
                    self.assertEqual(self.run_one(name, live=True)[0], OPEN)
                self.assertEqual(self.run_one(name, max_age=0)[0], OPEN | {"sixty-one-days"})

    def test_a_board_read_and_wholly_closed_says_so(self):
        for name in FAMILY:
            with self.subTest(name):
                got, err = self.run_one(name, only={"closed-yesterday"})
                self.assertEqual(got, set())
                self.assertIn("0 open today among the 1 read", err)

    def test_emplois_congo_reads_the_page_s_marker_then_the_deadline_then_the_sitemap_s_date(self):
        mod = importlib.import_module("emploiscongo")
        given = {"marked": ("closed", None, "2026-12-01"), "past": (None, "2026-12-09", "2026-12-01"), "last-day": (None, "2026-12-10", "2026-12-01"),
                 "undated": (None, None, "2026-10-11"), "undated-old": (None, None, "2026-10-10")}
        listed = [{"url": "https://h.example/" + s, "slug": s, "lastmod": v[2]} for s, v in given.items()]

        def read_ad(u):
            state, deadline, _ = given[u.rsplit("/", 1)[-1]]
            return {"state": state, "deadline": deadline}, None
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.multiple(mod, entries=lambda: (listed, {"emploi": 5, "not-an-ad": 0, "unknown": 0}, False, []), read_ad=read_ad, _PACE=mock.Mock(), today_utc=lambda: TODAY), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            mod.cmd_list(Args(fetch=True, max_age=60))
        self.assertEqual({r["slug"] for r in json.loads(out.getvalue())["ads"]}, {"last-day", "undated"})
        self.assertIn("2 closed by the advert's own date or word", err.getvalue())


if __name__ == "__main__":
    unittest.main()
