"""One row per card and country in «Which boards are available» (#2897).

A merge resolver that keeps the rows of both sides doubles any row that both sides MODIFIED; the suite stayed green
with 18 cards listed twice (measured 2026-12-24/25 on `origin/main`), each pair saying different things about the same
board in the same country. A multi-country board may be listed once per country on purpose: two rows of one card are
tolerated only when both name their countries and those countries do not meet.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import collections
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
README = os.path.join(HERE, "..", "shared", "boards", "README.md")
SECTION = "## Which boards are available"
ROW = re.compile(r"^\| ([^|]*) \| `([a-z0-9_.-]+\.md)` \|")


def section(text):
    lines = text.split("\n")
    start = lines.index(SECTION)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return [(i + 1, lines[i]) for i in range(start, end)]


def countries(name):
    """The countries a row's first cell names in its LAST parenthesis: «SociumJob (Senegal, Côte d'Ivoire, Congo)»
    → {Senegal, Côte d'Ivoire, Congo}; a host in backticks is not a country. None when the cell names none."""
    m = re.search(r"\(([^()]*)\)\s*$", name.strip())
    if not m:
        return None
    got = {re.sub(r"\s+", " ", c).strip() for c in m.group(1).split(",")}
    got = {c for c in got if c and "`" not in c}
    return got or None


def doubled(text):
    """`[(card, [line, …])]`: a card listed twice for one country, or twice where a row names no country."""
    rows = collections.defaultdict(list)
    for n, line in section(text):
        m = ROW.match(line)
        if m:
            rows[m.group(2)].append((n, countries(m.group(1))))
    out = []
    for card, got in sorted(rows.items()):
        for k, (n1, c1) in enumerate(got):
            for n2, c2 in got[k + 1:]:
                if c1 is None or c2 is None or c1 & c2:
                    out.append((card, [n1, n2]))
    return out


class OneRowPerCardAndCountry(unittest.TestCase):

    def test_no_card_is_listed_twice_for_one_country(self):
        with open(README, encoding="utf-8") as fh:
            got = doubled(fh.read())
        self.assertEqual(got, [], "two rows for one card and one country in «Which boards are available» "
                                  "— merge them, keeping the newer fact (#2897): %s" % got)

    def test_the_reader_sees_a_double_and_tolerates_one_row_per_country(self):
        head = "%s\n\n| Board | File | Status |\n|---|---|---|\n" % SECTION
        same = head + "| A (Niger) | `a.md` | x |\n| A, Niger (Niger) | `a.md` | y |\n"
        self.assertEqual(doubled(same), [("a.md", [5, 6])])
        overlap = head + "| S (Senegal, Côte d'Ivoire) | `s.md` | x |\n| S (Senegal) | `s.md` | y |\n"
        self.assertEqual(doubled(overlap), [("s.md", [5, 6])])
        unnamed = head + "| B | `b.md` | x |\n| B (Mali) | `b.md` | y |\n"
        self.assertEqual(doubled(unnamed), [("b.md", [5, 6])])
        per_country = head + "| M (Nigeria) | `m.md` | x |\n| M (Kenya, Ghana) | `m.md` | y |\n"
        self.assertEqual(doubled(per_country), [])
        hosted = head + "| G (`g.com/ne`, Niger) | `g.md` | x |\n| G (`g.com/ga`, Gabon) | `g.md` | y |\n"
        self.assertEqual(doubled(hosted), [])
        outside = head + "| C (Chad) | `c.md` | x |\n\n## Later\n\n| C (Chad) | `c.md` | y |\n"
        self.assertEqual(doubled(outside), [])                 # another section is the cross-section question

    def test_countries(self):
        self.assertEqual(countries("GoAfrica, emploi (`www.goafricaonline.com/ne/emploi`, Niger)"), {"Niger"})
        self.assertEqual(countries("Emploi.ci (Côte d'Ivoire)"), {"Côte d'Ivoire"})
        self.assertIsNone(countries("Glassdoor"))
        self.assertIsNone(countries("X (`x.com`)"))



CLOSED = "## Investigated and closed — eight national public employment services"


def repeated_in_closed(text):
    """Cards listed in the closed-services table AND in «Which boards are available» (#2897, pilot's ruling (b),
    2026-12-25): a shipped board is listed in the main table alone, never again under a heading that calls it closed."""
    lines = text.split("\n")
    main = {m.group(2) for _n, line in section(text) for m in [ROW.match(line)] if m}
    start = lines.index(CLOSED)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return sorted(m.group(2) for line in lines[start:end] for m in [ROW.match(line)] if m and m.group(2) in main)


class NoShippedBoardUnderTheClosedHeading(unittest.TestCase):

    def test_the_closed_table_repeats_no_card_of_the_main_table(self):
        with open(README, encoding="utf-8") as fh:
            got = repeated_in_closed(fh.read())
        self.assertEqual(got, [], "listed again under «%s»: %s" % (CLOSED, got))

    def test_the_reader_sees_a_repeat(self):
        text = ("%s\n\n| Board | File | Status |\n|---|---|---|\n| A (Chad) | `a.md` | x |\n\n%s\n\n"
                "| Country | Service | What was measured |\n| :-- | :-- | :-- |\n| Chad | ONEFOP | x |\n"
                "| A (Chad) | `a.md` | see above |\n| B (Mali) | `b.md` | measured |\n" % (SECTION, CLOSED))
        self.assertEqual(repeated_in_closed(text), ["a.md"])


def closed_rows(text):
    """The rows of the services table under CLOSED: every `|` line after its `| Country | Service |` header."""
    lines = text.split("\n")
    start = lines.index(CLOSED)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    head = next(i for i in range(start, end) if lines[i].startswith("| Country | Service |"))
    rows = []
    for line in lines[head + 2:end]:
        if not line.startswith("|"):
            break
        rows.append(line)
    return rows


class TheClosedTableHoldsItsEightServices(unittest.TestCase):
    """The heading says eight, and so must the table (#2897, the pilot's ruling (a) on Q2, 2026-12-25): the boards
    measured during that pass are listed under their country in «Which boards are available», not here."""

    def test_exactly_eight_rows_and_no_card_among_them(self):
        with open(README, encoding="utf-8") as fh:
            rows = closed_rows(fh.read())
        self.assertEqual(len(rows), 8, rows)
        self.assertEqual([r for r in rows if ROW.match(r)], [])
        self.assertEqual([r.split("|")[1].strip() for r in rows],
                         ["Portugal", "Netherlands", "Denmark", "United Kingdom", "Poland", "Finland", "Norway", "Italy"])

if __name__ == "__main__":
    unittest.main()
