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


if __name__ == "__main__":
    unittest.main()
