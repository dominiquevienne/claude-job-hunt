"""`bin/robots-notices.py` (#2263): the refusals written as comments in a robots.txt, and what is not one."""

import _offline  # noqa: F401 — first: no test leaves the machine

import importlib.util
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def tool():
    spec = importlib.util.spec_from_file_location("_robots_notices", os.path.join(ROOT, "bin", "robots-notices.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Copied from the files named, 2026-12-10.
REFUSALS = {
    "www.finn.no": "# Notice: Crawling FINN.no is prohibited unless you have written permission.\nUser-agent: *\nDisallow: /minfinn\n",
    "www.academics.de": "# The use of robots or other automated means to access academics.de or collect or mine data without\n"
                        "# the express permission of academics.de is strictly prohibited.\nUser-agent: *\nDisallow: /a\n",
    "www.subito.it": "# It is expressively forbidden to use search robots or other automatic methods to access Subito.it. Only if\n"
                     "# Subito.it has given such permission can be accepted.\nUser-agent: *\n",
    "betterteam": "# If you are crawling our site for another purpose, please email someone@example.org\nUser-agent: *\nAllow: /\n",
    "german": "# Eine automatisierte Abfrage der Website ist ohne ausdrückliche Einwilligung unzulässig.\nUser-agent: *\n",
    "norwegian": "# Bruk av roboter er ikke tillatt.\nUser-agent: *\n",
    "norwegian, a condition": "# Ingen roboter uten skriftlig samtykke.\nUser-agent: *\n",
    "after a directive": "User-agent: *  # robots are not allowed without permission\nDisallow:\n",
}
NOT_REFUSALS = {
    "the generator's text": "# robots.txt\n# This file is to prevent the crawling and indexing of certain parts\n# of your site by web crawlers and spiders "
                            "run by sites like Yahoo!\n# and Google. By telling these \"robots\" where not to go on your site,\n# you save bandwidth and "
                            "server resources.\nUser-agent: *\n",
    "a heading": "# Block admin and system paths\nUser-agent: *\nDisallow: /admin\n",
    "a directive": "User-agent: forbidden-robot\nDisallow: /without-permission/robots\n",
    "two sentences apart": "# Robots are welcome here. Logging in is prohibited.\nUser-agent: *\n",
}
MANAGED = """# As a condition of accessing this website, you agree to abide by the following
# content signals:

# (b)  If a Content-Signal = no, you may not collect content for the
#      corresponding use.

# ai-train: training or fine-tuning AI models.

# ANY RESTRICTIONS EXPRESSED VIA CONTENT SIGNALS ARE EXPRESS RESERVATIONS OF
# RIGHTS UNDER ARTICLE 4 OF THE EUROPEAN UNION DIRECTIVE 2019/790 ON COPYRIGHT
# AND RELATED RIGHTS IN THE DIGITAL SINGLE MARKET.

# BEGIN Cloudflare Managed content
User-agent: ClaudeBot
Disallow: /
# END Cloudflare Managed content
"""


class ARefusalWrittenInACommentIsFound(unittest.TestCase):
    def test_a_refusal_is_a_candidate_whatever_its_language(self):
        m = tool()
        for name, body in REFUSALS.items():
            with self.subTest(name):
                self.assertEqual(len(m.candidates(body)), 1)
        self.assertIn("is strictly prohibited", m.candidates(REFUSALS["www.academics.de"])[0])     # the whole sentence, across two lines

    def test_an_ordinary_comment_is_not(self):
        m = tool()
        for name, body in NOT_REFUSALS.items():
            with self.subTest(name):
                self.assertEqual(m.candidates(body), [])

    def test_the_managed_text_is_counted_apart_and_hides_nothing(self):
        m = tool()
        runs, managed = m.comments(MANAGED)
        self.assertTrue(managed)
        self.assertEqual((runs, m.candidates(MANAGED)), ([], []))
        self.assertEqual(len(m.candidates(MANAGED + REFUSALS["www.finn.no"])), 1)
        self.assertEqual(m.comments("User-agent: *\n# a note\n"), ([["a note"]], False))

    def test_the_hosts_are_those_of_delivered_cards_only(self):
        m = tool()
        cards = {"a.md": "<!-- hosts: www.a.example, b.example -->\n<!-- script: a.py -->\n",
                 "tab.md": "<!-- hosts: tab.example -->\n<!-- script: none -->\n<!-- route: browser · 60 · 2026-12-10 -->\n",
                 "measured.md": "<!-- hosts: measured.example -->\n<!-- script: none -->\n",
                 "closed.md": "<!-- hosts: closed.example -->\n<!-- script: c.py -->\n<!-- route: none · non faisable · 2026-12-10 -->\n",
                 "many.md": "<!-- hosts: per-tenant, b.example -->\n<!-- script: many.py -->\n"}
        with tempfile.TemporaryDirectory() as d:
            for name, text in cards.items():
                with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                    fh.write(text)
            hosts, odd = m.hosts_of(d)
        self.assertEqual(hosts, {"www.a.example": ["a.md"], "b.example": ["a.md", "many.md"], "tab.example": ["tab.md"]})
        self.assertEqual(odd, {"per-tenant"})

    def test_a_recent_copy_is_not_asked_again_and_offline_asks_nothing(self):
        m = tool()
        asked = []
        m._robots._recall = lambda h: ({"state": "read", "body": REFUSALS["www.finn.no"]}, 60) if h == "kept.example" else None
        m._robots._fetch = lambda h: asked.append(h) or {"state": "read", "body": "# Block admin paths\n"}
        self.assertEqual(len(m.survey("kept.example", ["k.md"])["candidates"]), 1)
        self.assertEqual(m.survey("new.example", ["n.md"], offline=True)["state"], "not asked")
        self.assertEqual(asked, [])
        self.assertEqual(m.survey("new.example", ["n.md"])["candidates"], [])
        self.assertEqual(asked, ["new.example"])

    def test_the_run_line_counts_what_was_read_and_what_was_not(self):
        m = tool()
        m.hosts_of = lambda boards: ({"a.example": ["a.md"], "b.example": ["b.md"]}, set())
        m._robots._recall = lambda h: None
        m._robots._fetch = lambda h: {"state": "read", "body": REFUSALS["www.subito.it"]} if h == "a.example" else {"state": "absent"}
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()) as out:
            m.main(["-o", os.path.join(d, "x.jsonl")])
            with open(os.path.join(d, "x.jsonl"), encoding="utf-8") as fh:
                rows = [json.loads(line) for line in fh]
        self.assertEqual([r["host"] for r in rows], ["a.example", "b.example"])
        self.assertIn("2 host(s)", out.getvalue())
        self.assertIn("1 read", out.getvalue())
        self.assertIn("1 absent", out.getvalue())
        self.assertIn("1 host(s) hold a candidate", out.getvalue())


if __name__ == "__main__":
    unittest.main()
