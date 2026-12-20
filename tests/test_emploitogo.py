"""emploitogo.py reads the RSS feed EmploiTogo.info's home page links, from one GET (#2590).

Measured LIVE 2026-12-20: `/feed/` held 10 items, the newest of 19 Dec 2026 17:35, all jobs. The items
below are INVENTED on that markup: no title or employer is copied.
"""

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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

FEED = "https://www.emploitogo.info/feed/"
TODAY = datetime.date(2026, 12, 20)


def item(slug, title, when="Sat, 19 Dec 2026 17:35:36 +0000", cats=("emploi-lome", "Exemple SA"), link=None):
    link = link if link is not None else f"https://www.emploitogo.info/{slug}/"
    c = "".join(f"<category><![CDATA[{x}]]></category>" for x in cats)
    return (f"<item><title>{title}</title><link>{link}</link><dc:creator><![CDATA[admin]]></dc:creator>"
            f"<pubDate>{when}</pubDate>{c}<guid isPermaLink=\"false\">https://www.emploitogo.info/?p=1</guid>"
            f"<description><![CDATA[SENTINELLE-DESCRIPTION de l'annonce]]></description></item>")


def feed(*items):
    return 200, ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>EMPLOI TOGO</title>'
                 + "".join(items) + "</channel></rss>")


class EmploiTogo(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2590_emploitogo", os.path.join(SCRIPTS, "emploitogo.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, resp, today=TODAY, limit=None):
        asked = []

        def get(url):
            asked.append(url)
            return resp
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get=get, today=today)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked

    def test_one_get_and_a_full_record(self):
        m = self._m()
        rc, rows, err, asked = self._run(m, feed(item("exemple-recrute-26-12-2026", "EXEMPLE SA recrute-26/12/2026")))
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [FEED])
        self.assertEqual(rows, [{"source": "emploitogo", "country": "TG", "ledger_id": "emploitogo:exemple-recrute-26-12-2026",
                                 "id": "exemple-recrute-26-12-2026", "url": "https://www.emploitogo.info/exemple-recrute-26-12-2026/",
                                 "title": "EXEMPLE SA recrute-26/12/2026", "employer": None, "posted": "2026-12-19T17:35:36Z",
                                 "deadline": "2026-12-26", "categories": ["emploi-lome", "Exemple SA"]}])
        self.assertNotIn("SENTINELLE", json.dumps(rows))
        self.assertIn("**1 emitted**, 0 past their written deadline, 0 not a job (scholarship or tender), 0 unread", err)

    def test_a_past_deadline_is_set_aside_and_today_is_still_open(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, feed(item("a", "Un comptable-19/12/2026"), item("b", "Un chauffeur-20/12/2026"),
                                             item("c", "Une caissière")))
        self.assertEqual([r["id"] for r in rows], ["b", "c"])
        self.assertIn("1 past their written deadline", err)

    def test_scholarships_and_tenders_are_never_emitted(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, feed(item("a", "Bourse d'études 2026-2027"), item("b", "Appel d’offres pour des plants"),
                                             item("c", "Avis d'appels d'offres"), item("d", "Un ingénieur recrute")))
        self.assertEqual([r["id"] for r in rows], ["d"])
        self.assertIn("3 not a job", err)

    def test_deadlines(self):
        m = self._m()
        self.assertEqual(m.deadline("X recrute-26/12/2026"), datetime.date(2026, 12, 26))
        self.assertEqual(m.deadline("X - 3/1/2027 (2 postes)"), datetime.date(2027, 1, 3))
        self.assertEqual(m.deadline("X-01/12/2026 puis-05/01/2027"), datetime.date(2027, 1, 5))
        self.assertIsNone(m.deadline("X recrute"))
        self.assertIsNone(m.deadline("X recrute-31/02/2027"))
        self.assertIsNone(m.deadline("Stage 2026/2027"))

    def test_the_post_date_is_turned_to_utc(self):
        m = self._m()
        rows = self._run(m, feed(item("a", "A", when="Sat, 19 Dec 2026 18:35:36 +0100")))[1]
        self.assertEqual(rows[0]["posted"], "2026-12-19T17:35:36Z")

    def test_an_unreadable_item_is_partial(self):
        m = self._m()
        for bad in (item("x", ""), item("x", "X", when=""), item("x", "X", when="demain"),
                    item("x", "X", link="https://evil.example/x/"), item("x", "X", link="https://www.emploitogo.info/a/b/")):
            rc, rows, err, _ = self._run(m, feed(item("ok", "Un poste"), bad))
            self.assertEqual((rc, [r["id"] for r in rows]), (m.EXIT_PARTIAL, ["ok"]), bad)
            self.assertIn("1 unread", err)

    def test_a_broken_or_empty_feed(self):
        m = self._m()
        self.assertEqual(self._run(m, (200, "<rss><channel></channel></rss>"))[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, (503, ""))[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, (403, feed(item("a", "A"))[1]))[0], m.EXIT_BROKEN)

    def test_limit_prints_fewer_and_counts_all(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, feed(item("a", "A"), item("b", "B")), limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("**2 emitted**", err)

    def test_only_the_feed_is_ever_sent(self):
        m = self._m()
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://www.emploitogo.info/", "https://www.emploitogo.info/sitemap_index.xml",
                    "https://www.emploitogo.info/resume-sitemap1.xml", "http://www.emploitogo.info/feed/",
                    "https://emploitogo.info/feed/", "https://www.emploitogo.info/feed/?paged=2"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)

    def test_a_refused_path_is_never_asked(self):
        m = self._m()
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(FEED)
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)


if __name__ == "__main__":
    unittest.main()
