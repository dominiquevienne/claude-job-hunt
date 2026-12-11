"""Gröna jobb (`gronajobb.py`, #2277): its guard, in its own file (#2096)."""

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
    return mod


def run(mod, site, when, **opts):
    """The exit code, the records, the run line and the addresses asked, in order."""
    sent, out, err, code = [], io.StringIO(), io.StringIO(), 0
    def get(url):
        sent.append(url)
        found = site.get(url, (404, ""))
        return found if isinstance(found, tuple) else (200, found)
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(argparse.Namespace(**opts), get=get, **when)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def swap(s, *pairs):
    for old, new in pairs:
        assert old in s, old
        s = s.replace(old, new)
    return s


ROW = '<a href="/jobb/stockholms-lan/tradganlagg-park-gronytor/skotsel-och-underhall-i-harliga-miljoer__stadstradgarden-ab" class="row hidden-xs ">\n<div class="col-md-2 logo-holder col-sm-2">\n<div>\n<img src="/images/GJ.png" alt="GJ" />\n</div>\n</div>\n<div class="col-md-5 col-sm-7 name-col">\n<div>\n<p>Sk&#246;tsel och underh&#229;ll i h&#228;rliga milj&#246;er.</p>\n<span>Stadstr&#228;dg&#229;rden AB</span>\n</div>\n</div>\n<div class="col-md-4 col-sm-5">\n<div>\n<p>Stockholms l&#228;n</p>\n<span>Tr&#228;dg.anl&#228;gg/park/gr&#246;nytor</span>\n</div>\n</div>\n<div class="col-md-3 hidden-sm">\n<div>\n<p>2027-01-31</p>\n</div>\n</div>\n<div class="col-md-2 col-sm-2">\n<div>\n<span class="red-arrow">Idag</span>\n</div>\n</div>\n</a>'

TITLE, BASE = "Sk&#246;tsel och underh&#229;ll i h&#228;rliga milj&#246;er.", "https://www.gronajobb.se/jobb/"


def row(n, *pairs):
    return swap(ROW, ("harliga-miljoer__", f"nr-{n}__"), *pairs)


def page(rows, total, take):
    """A list page as the site writes it: the larger `take` is there even at the end."""
    return (f'<span class="selectedcount">{total}</span> annonser' + "".join(rows)
            + f'<a href="/jobb/?cat=&amp;lan=&amp;types=&amp;sort=&amp;order=&amp;take={take}">Visa fler</a>')


def more(take):
    return BASE + f"?cat=&lan=&types=&sort=&order=&take={take}"


class TheListGrowsAndItsLastPageHoldsItAll(unittest.TestCase):
    """The row is LIVE, 2026-12-10 18:5xZ, but for runs of spaces. The contact is invented."""

    def go(self, site, limit=None, max_age=60):
        return run(load("gronajobb"), site, {"today": datetime.date(2026, 12, 10)}, limit=limit, max_age=max_age)

    def one(self, *rows, **opts):
        return self.go({BASE: page(rows, len(rows), 20), more(20): page(rows, len(rows), 40)}, **opts)

    def test_a_row_leaves_with_both_its_days(self):
        code, (r,), err, _ = self.one(row(1))
        self.assertEqual((code, set(r)), (0, set(load("gronajobb").KEEP) | {"withheld_fields"}))
        tail = "stockholms-lan/tradganlagg-park-gronytor/skotsel-och-underhall-i-nr-1__stadstradgarden-ab"
        self.assertEqual((r["id"], r["url"]), (tail, BASE + tail))
        self.assertEqual((r["title"], r["employer"], r["region"], r["trade"], r["country"], r["posted"], r["closes"]),
                         ("Skötsel och underhåll i härliga miljöer.", "Stadsträdgården AB", "Stockholms län", "Trädg.anlägg/park/grönytor", "SE", "2026-12-10", "2027-01-31"))

    def test_the_walk_follows_the_larger_take_and_stops_when_the_list_does(self):
        rows = [row(n) for n in range(45)]
        site = {BASE: page(rows[:10], 45, 20), more(20): page(rows[:20], 45, 40), more(40): page(rows[:40], 45, 60), more(60): page(rows, 45, 80)}
        code, recs, err, sent = self.go(site)
        self.assertEqual((code, len(recs), sent), (0, 45, [BASE, more(20), more(40), more(60)]))            # never 80
        full = {BASE: page(rows[:10], 20, 20), more(20): page(rows[:20], 20, 40), more(40): page(rows[:20], 20, 60)}
        code, recs, _, sent = self.go(full)                                                                 # a list of exactly 20
        self.assertEqual((code, len(recs), sent[-1]), (0, 20, more(40)))

    def test_a_page_that_fails_is_said_and_what_was_read_is_kept(self):
        rows = [row(n) for n in range(20)]
        code, recs, err, _ = self.go({BASE: page(rows[:10], 20, 20), more(20): (500, "")})
        self.assertEqual((code, len(recs)), (load("gronajobb").EXIT_PARTIAL, 10))
        self.assertIn("NOT THE WHOLE LIST", err)
        near = {BASE: page(rows[:10], 21, 20), more(20): page(rows, 21, 40), more(40): (500, "")}           # a gap too small to tell
        self.assertEqual(self.go(near)[0], load("gronajobb").EXIT_PARTIAL)
        self.assertEqual(self.go({BASE: (200, "<html></html>")})[0], load("gronajobb").EXIT_PARTIAL)

    def test_a_small_gap_with_the_count_is_said_and_a_large_one_is_partial(self):
        rows = [row(n) for n in range(19)]
        site = lambda total: {BASE: page(rows[:10], total, 20), more(20): page(rows, total, 40)}
        code, _, err, _ = self.go(site(20))
        self.assertEqual(code, 0)
        self.assertIn("The site counts 1 more than its list shows", err)
        self.assertEqual(self.go(site(21))[0], load("gronajobb").EXIT_PARTIAL)

    def test_the_last_day_decides_then_the_age(self):
        last = lambda d: ("<p>2027-01-31</p>", f"<p>{d}</p>")
        entered = lambda d: (">Idag<", f">{d}<")
        code, recs, err, _ = self.one(row(1, last("2026-12-10")), row(2, last("2026-12-09")), row(3, last("Snarast"), entered("2026-10-11")),
                                      row(4, last("Snarast"), entered("2026-10-10")), row(5, entered("Ig&#229;r")))
        self.assertEqual([(r["closes"], r["closes_as_written"], r["posted"]) for r in recs],
                         [("2026-12-10", "2026-12-10", "2026-12-10"), (None, "Snarast", "2026-10-11"), ("2027-01-31", "2027-01-31", "2026-12-09")])
        self.assertIn("3 emitted (1 without a closing date) + 1 past the last day + 1 without one and older than 60 days", err)
        self.assertEqual(len(self.one(row(4, last("Snarast"), entered("2026-10-10")), max_age=61)[1]), 1)

    def test_a_county_not_given_names_no_country(self):
        _, (r,), _, _ = self.one(row(1, ("Stockholms l&#228;n", "Ej specifierad")))
        self.assertEqual((r["country"], r["region"]), (None, "Ej specifierad"))

    def test_a_row_of_another_shape_is_unread_and_partial(self):
        code, recs, err, _ = self.one(row(1), row(2, ("<p>2027-01-31</p>", "")))
        self.assertEqual((code, len(recs)), (load("gronajobb").EXIT_PARTIAL, 1))
        self.assertIn("1 unread = 2", err)

    def test_a_contact_in_a_title_is_withheld(self):
        _, (r,), _, _ = self.one(row(1, (TITLE, "Ring 070-000 00 00 eller namn@example.org f&#246;r 2027")))
        self.assertEqual(r["title"], "Ring [telephone withheld] eller [e-mail withheld] för 2027")
        self.assertEqual((r["withheld_fields"], r["contacts_withheld"]), (["e-mail", "telephone"], True))

if __name__ == "__main__":
    unittest.main()
