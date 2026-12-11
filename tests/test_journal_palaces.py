"""Le Journal des Palaces (#2182): the feed gives the posting date, so the age decides."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import journal_palaces as board  # noqa: E402


def run(fn, table, **args):
    """`(code, rows, stderr, addresses asked)`; `table` maps an address to its page or its HTTP code."""
    sent = []

    def get(url):
        sent.append(url)
        v = table.get(url, 404)
        return (v, "") if isinstance(v, int) else (200, v)

    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            fn(argparse.Namespace(**args), get=get, today=datetime.date(2026, 12, 10))
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def item(n, title="Mercure recrute Chef de rang", when="Thu, 10 Dec 2026 09:34:17 +0100", kind="CDI", country="France"):
    return (f"<item>\n<title>{title}</title>\n<contract-type>{kind}</contract-type>\n<society>Mercure</society>\n"
            f"<locality>Nice</locality>\n<country-name>{country}</country-name>\n"
            f"<link>https://www.journaldespalaces.com/carriere/offre-{n}-Chef-de-rang-Mercure.html</link>\n<pubDate>{when}</pubDate>\n</item>")


def lst(*items, page="<p>2.167 offres à pourvoir</p>", **kw):
    return run(board.cmd_list, {board.FEED: "<rss><channel><title>x</title>" + "".join(items) + "</channel></rss>", board.PAGE: page},
               **dict(dict(max_age=60, limit=None), **kw))


class TheFeedIsTheRoute(unittest.TestCase):

    def test_a_row_and_the_stated_total(self):
        code, rows, err, sent = lst(item(5), item(5), item(6, country="Saint-Barthélemy", kind="Stage"))
        self.assertEqual((code, [r["id"] for r in rows], len(sent)), (0, ["5", "6"], 2))
        self.assertEqual((rows[0]["title"], rows[0]["employer"], rows[0]["place"], rows[0]["posted"], rows[0]["country"], rows[0]["training"]),
                         ("Chef de rang", "Mercure", "Nice", "2026-12-10", "FR", False))
        self.assertEqual((rows[1]["country"], rows[1]["training"]), ("BL", True))
        self.assertIn("2 distinct offers in the feed; the career page states 2167", err)

    def test_an_old_offer_is_counted_and_not_emitted(self):
        _c, rows, err, _ = lst(item(5, when="Fri, 19 Dec 2025 09:00:00 +0100"), item(6))
        self.assertEqual([r["id"] for r in rows], ["6"])
        self.assertIn("1 posted more than 60 days ago", err)

    def test_an_item_that_does_not_read_makes_the_run_partial(self):
        code, rows, err, _ = lst(item(5), "<item><title>x</title></item>")
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("1 item(s) that do not read", err)

    def test_an_unreadable_total_is_said_and_an_empty_feed_is_not_an_empty_board(self):
        code, rows, err, _ = lst(item(5), page=503)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("could not be read (HTTP 503)", err)
        self.assertEqual(lst()[0], 2)


if __name__ == "__main__":
    unittest.main()
