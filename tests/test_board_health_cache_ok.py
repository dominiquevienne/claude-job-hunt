"""The owner, 2026-12-31 (Q106, « 1.a. », #3000): a list served from cache past 24 h, the warning shown, is not an
outage when the same board's tab read it on the report day. jobs-ch, whose stale runs name no browser route, stays.
The run shapes are those `checked_run.py` wrote on 2026-12-31 (`runs.jsonl`, 12:12–12:13Z)."""
import _offline  # noqa: F401 — first: no test leaves the machine

import datetime
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import board_health  # noqa: E402

TODAY = datetime.date(2026, 12, 31)
ROUTE = "shared/boards/jobup.md § «When the list is stale: read it in the browser»"


def stale(site, at, age=326126, route=ROUTE, exit_=5, cls="partial_degradation", cached=True):
    return {"at": at, "adapter": "jobup", "site": site, "command": "search", "child_exit": exit_, "class": cls,
            "records": 41, "verified": False,
            "page_ages": [{"host": f"www.{site.replace('-', '.')}.ch" if site == "jobs-ch" else "www.jobup.ch",
                           "pages": [{"age_s": age, "cached": cached, "page": 1}]}],
            "fresh_route": {"site": site, "browser": route}}


def held(site, at):
    return {"at": at, "adapter": "jobup", "site": site, "command": "search", "child_exit": 0, "class": None,
            "records": 60, "verified": True}


def tab(card, at, cls=None):
    return {"at": at, "adapter": f"{card}.browser", "site": None, "route": "browser", "command": "first-ad",
            "class": cls, "verified": cls is None}


JOBUP = [held("jobup", "2026-12-28T12:00:00Z"), stale("jobup", "2026-12-29T12:12:47Z"),
         stale("jobup", "2026-12-31T12:12:47Z")]
TAB_TODAY = tab("jobup", "2026-12-31T12:20:00Z")


def report(runs):
    return board_health.render(*board_health.build(runs, [], TODAY), TODAY,
                               browser_ok_ones=board_health.browser_ok(runs, TODAY),
                               cache_ok_ones=board_health.cache_ok(runs, TODAY))


def outages(runs):
    transient, others, _delayed = board_health.build(runs, [], TODAY)
    return [i["adapter"] for i in transient + others]


class AWarnedCachedListWhoseTabHeldTheSameDayIsNotAnOutage(unittest.TestCase):
    def test_it_leaves_the_outages_for_its_own_section(self):
        runs = JOBUP + [TAB_TODAY]
        self.assertEqual(board_health.cache_ok(runs, TODAY), {"jobup": (["jobup"], "2026-12-31T12:20:00Z")})
        self.assertEqual(outages(runs), [])
        text = report(runs)
        self.assertIn("## Page en cache avertie, onglet vérifié le jour même — pas une panne (Q106) (1)", text)
        self.assertIn("- **jobup · jobup** — page en cache, onglet OK (2026-12-31)", text)
        self.assertIn("## Autres pannes ouvertes (0)", text)

    def test_without_a_tab_that_day_it_stays_an_outage(self):
        for runs in (JOBUP, JOBUP + [tab("jobup", "2026-12-30T23:59:59Z")],
                     JOBUP + [tab("jobup", "2026-12-31T12:20:00Z", "access_refused")],
                     JOBUP + [tab("jobs-ch", "2026-12-31T12:20:00Z")]):
            with self.subTest(runs=runs[-1]):
                self.assertEqual(board_health.cache_ok(runs, TODAY), {})
                self.assertIn("jobup", outages(runs))          # (a failed tab is an outage of its own as well)
                self.assertIn("pas une panne (Q106) (0)", report(runs))

    def test_a_board_with_no_browser_route_stays_jobs_ch(self):
        """jobs-ch, 2026-12-31 12:13:24Z: exit 5, `fresh_route.browser` None — even with a tab run that day."""
        runs = [held("jobs-ch", "2026-12-31T12:13:20Z"), stale("jobs-ch", "2026-12-31T12:13:24Z", age=113156, route=None),
                tab("jobs-ch", "2026-12-31T12:20:00Z")]
        self.assertEqual(board_health.cache_ok(runs, TODAY), {})
        self.assertEqual(outages(runs), ["jobup"])
        self.assertIn("**jobup · jobs-ch** — `partial_degradation`", report(runs))

    def test_an_episode_that_also_failed_on_jobs_ch_stays(self):
        runs = JOBUP + [stale("jobs-ch", "2026-12-31T12:13:24Z", route=None), TAB_TODAY, tab("jobs-ch", "2026-12-31T12:21:00Z")]
        self.assertEqual(board_health.cache_ok(runs, TODAY), {})
        self.assertEqual(outages(runs), ["jobup"])

    def test_both_sites_covered_need_both_tabs(self):
        two = JOBUP + [stale("jobs-ch", "2026-12-31T12:13:24Z", route="shared/boards/jobup.md § x")]
        self.assertEqual(board_health.cache_ok(two + [TAB_TODAY], TODAY), {})
        both = two + [TAB_TODAY, tab("jobs-ch", "2026-12-31T12:25:00Z")]
        self.assertEqual(board_health.cache_ok(both, TODAY), {"jobup": (["jobs-ch", "jobup"], "2026-12-31T12:25:00Z")})

    def test_any_other_failing_run_in_the_episode_keeps_it(self):
        for other in (dict(stale("jobup", "2026-12-30T06:00:00Z"), child_exit=6),            # partial, not stale
                      dict(stale("jobup", "2026-12-30T06:00:00Z"), **{"class": "structure_changed"}),
                      {"at": "2026-12-30T06:00:00Z", "adapter": "jobup", "site": "jobup", "child_exit": 2,
                       "class": "own_defect", "verified": False}):
            with self.subTest(other=other.get("class"), exit=other.get("child_exit")):
                runs = JOBUP[:2] + [other] + JOBUP[2:] + [TAB_TODAY]
                self.assertEqual(board_health.cache_ok(runs, TODAY), {})
                self.assertEqual(outages(runs), ["jobup"])

    def test_the_warning_must_have_been_printed(self):
        """Q106: « the stale-cache warning was shown » — a cached page older than 24 h in the run's page ages."""
        for bad in (stale("jobup", "2026-12-31T12:12:47Z", age=86400),             # exactly a day: no warning
                    stale("jobup", "2026-12-31T12:12:47Z", age=None),
                    stale("jobup", "2026-12-31T12:12:47Z", cached=False),
                    dict(stale("jobup", "2026-12-31T12:12:47Z"), page_ages=None)):
            with self.subTest(bad=bad.get("page_ages")):
                runs = [held("jobup", "2026-12-28T12:00:00Z"), bad, TAB_TODAY]
                self.assertEqual(board_health.cache_ok(runs, TODAY), {})
        self.assertTrue(board_health.stale_warned(stale("jobup", "x", age=86401)))

    def test_the_route_must_be_this_sites(self):
        other_site = dict(stale("jobup", "2026-12-31T12:12:47Z"), fresh_route={"site": "jobs-ch", "browser": ROUTE})
        self.assertFalse(board_health.stale_warned(other_site))
        self.assertFalse(board_health.stale_warned(dict(stale("jobup", "x"), fresh_route=None)))

    def test_a_held_run_closes_the_episode_and_its_failures(self):
        runs = JOBUP + [held("jobup", "2026-12-31T13:00:00Z"), TAB_TODAY]
        self.assertEqual(board_health.cache_ok(runs, TODAY), {})
        self.assertEqual(outages(runs), [])

    def test_a_failure_of_another_kind_before_a_green_run_does_not_count(self):
        """The episode starts after the last run that held: an `own_defect` closed by a green is not in it."""
        runs = [{"at": "2026-12-27T06:00:00Z", "adapter": "jobup", "site": "jobup", "child_exit": 2,
                 "class": "own_defect", "verified": False}] + JOBUP + [TAB_TODAY]
        self.assertEqual(board_health.cache_ok(runs, TODAY), {"jobup": (["jobup"], "2026-12-31T12:20:00Z")})

    def test_the_command_writes_it_in_the_report(self):
        with tempfile.TemporaryDirectory() as ws:
            os.makedirs(os.path.join(ws, "board-health"))
            with open(os.path.join(ws, "board-health", "runs.jsonl"), "w", encoding="utf-8") as fh:
                for e in JOBUP + [TAB_TODAY]:
                    fh.write(json.dumps(e, ensure_ascii=False) + "\n")
            p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "board_health.py"), "--workspace", ws,
                                "report", "--today", "2026-12-31"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("- **jobup · jobup** — page en cache, onglet OK (2026-12-31)", p.stdout)
        self.assertIn("## Autres pannes ouvertes (0)", p.stdout)


if __name__ == "__main__":
    unittest.main()
