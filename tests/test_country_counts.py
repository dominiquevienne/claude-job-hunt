"""#3016: a card with several countries and a count in `route:` declares one count per country in `counts:`.

Without it the Atlas gave every country page the card's one total (Tanqeeb: 20 495 on five pages, where Iraq's
own stated count was 1 964). `_cards.country_counts()` reads the line; this file holds it to its shape and to
the card's own `countries:`. Cards below are INVENTED except where a real card is named.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))

import _cards  # noqa: E402

BOARDS = os.path.join(ROOT, "shared", "boards")
COUNTED = re.compile(r"[a-z-]+ · (\d[\d ]*) · .*")


def route_count(d):
    m = COUNTED.fullmatch(d.get("route", ""))
    return int(m.group(1).replace(" ", "")) if m else None


def complaint(name, text):
    """What is wrong with one card's per-country counts, or None."""
    d = _cards.declarations(text)
    countries = d.get("countries", "").split()
    try:
        counts = _cards.country_counts(text)
    except ValueError as e:
        return f"{name}: `counts:` does not read — {e}"
    if counts is None:
        if len(countries) > 1 and "*" not in countries and route_count(d) is not None:
            return (f"{name}: {len(countries)} countries and one count in `route:`, so every country page would show that "
                    f"total as its own. Declare `counts: <CC> <n> · … · YYYY-MM-DD`, or `counts: {_cards.COUNTS_NONE} · "
                    f"YYYY-MM-DD` when no count was measured for one country alone (#3016).")
        return None
    stray = sorted(set(counts) - set(countries))
    if stray:
        return f"{name}: `counts:` names {' '.join(stray)}, which `countries:` does not hold"
    return None


def card(countries="PS OM", route="browser · 20 · 2027-01-01", counts=None):
    return (f"# X\n\n<!-- countries: {countries} -->\n<!-- route: {route} -->\n"
            + (f"<!-- counts: {counts} -->\n" if counts is not None else ""))


class TheReader(unittest.TestCase):

    def test_pairs_a_pair_with_its_own_date_and_the_absence(self):
        self.assertEqual(_cards.country_counts(card(counts="PS 1135 (2026-12-24) · OM 6250 · SOL 0 · 2027-01-01")),
                         {"PS": (1135, "2026-12-24"), "OM": (6250, "2027-01-01"), "SOL": (0, "2027-01-01")})
        self.assertEqual(_cards.country_counts(card(counts="not measured per country · 2027-01-01")), {})
        self.assertIsNone(_cards.country_counts(card()))

    def test_a_line_that_does_not_read_raises_and_never_falls_back(self):
        for bad in ("PS 1135", "PS 1135 · OM", "PS 01135 · 2027-01-01", "PS 1 135 · 2027-01-01", "ps 1135 · 2027-01-01",
                    "PS · 2027-01-01", "PS 1135 · PS 2 · 2027-01-01", "PS 1135 · 2027-02-30", "PS 1135 · 01.01.2027",
                    "PS 1135 (2026-13-01) · 2027-01-01", "PS 1135 (2026-12-24 · 2027-01-01", "PS 20495 OM · 2027-01-01",
                    "not measured per country · PS 3 · 2027-01-01", "not measured · 2027-01-01", "PSX1 3 · 2027-01-01"):
            with self.subTest(bad), self.assertRaises(ValueError):
                _cards.country_counts(card(counts=bad))


class TheRule(unittest.TestCase):

    def test_a_multi_country_card_with_a_count_owes_the_line_and_one_without_owes_nothing(self):
        self.assertIn("every country page would show that total", complaint("x.md", card()))
        for ok in (card(counts="PS 12 · OM 8 · 2027-01-01"), card(counts="not measured per country · 2027-01-01"),
                   card(counts="OM 8 · 2027-01-01"), card(countries="PS"), card(countries="*"),
                   card(route="none · withdrawn · 2027-01-01"), card(route="browser · many · 2027-01-01")):
            with self.subTest(ok):
                self.assertIsNone(complaint("x.md", ok))

    def test_a_country_the_card_does_not_hold_and_a_line_that_does_not_read_are_refused(self):
        self.assertIn("names EG, which `countries:` does not hold", complaint("x.md", card(counts="PS 12 · EG 3 · 2027-01-01")))
        self.assertIn("does not read", complaint("x.md", card(counts="PS twelve · 2027-01-01")))

    def test_every_card_in_the_repository(self):
        bad, n = [], 0
        for f in sorted(os.listdir(BOARDS)):
            if not f.endswith(".md") or f == "README.md":
                continue
            with open(os.path.join(BOARDS, f), encoding="utf-8") as h:
                text = h.read()
            n += "counts" in _cards.declarations(text)
            said = complaint(f, text)
            if said:
                bad.append(said)
        self.assertEqual(bad, [], "\n".join(bad))
        self.assertGreaterEqual(n, 18, "the 18 cards listed on #3016 on 2027-01-01 each carry the line")


class Tanqeeb(unittest.TestCase):
    """The case that opened #3016: six stated counts whose sum is the route's."""

    def test_each_country_has_its_own_count_and_they_sum_to_the_route(self):
        with open(os.path.join(BOARDS, "tanqeeb.md"), encoding="utf-8") as h:
            text = h.read()
        d = _cards.declarations(text)
        counts = _cards.country_counts(text)
        self.assertEqual(sorted(counts), sorted(d["countries"].split()))
        self.assertEqual(counts["IQ"], (1964, "2027-01-01"))
        self.assertEqual(counts["PS"], (1135, "2026-12-24"))
        self.assertEqual(sum(c for c, _ in counts.values()), route_count(d))


if __name__ == "__main__":
    unittest.main()
