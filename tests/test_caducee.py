"""Caducee.net (#2183): dated notices are jobs, undated small ads are not."""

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

import caducee as board  # noqa: E402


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


BASE = "https://www.caducee.net/annonces-medicales/"


def block(n, title, tags=("Aude (11)", "Carcassonne"), kinds=("CDI (Salarié)",)):
    """The markup of a notice on 2026-12-10; the people it names are replaced."""
    return (f'<div id ="ann{n}" class="masonry" data_nb="1"><h2 class="post-title"><a href="/annonces-medicales/contact.php?idann={n}">'
            f'{title} </a></h2><ul class="tag-list">'
            + "".join(f'<li class="tg dpt"><a href="javascript:void(0)">{t}</a></li>' for t in tags)
            + "".join(f'<li class="tg tc"><a href="javascript:void(0)">{k}</a></li>' for k in kinds)
            + "</ul><p>Mme MUSTER, 04 00 00 00 00, boss@example.org</p></div>")


def page(*blocks, pages=()):
    return ("<p>762 résultats ,</p>" + "".join(blocks) + '<div class="pagination-3">'
            + "".join(f'<a href="/annonces-medicales/emploi-infirmier/p{n}.html">{n}</a>' for n in pages) + "</div>")


NEW = "09/12/2026 - Infirmier H/F (Centre hospitalier Carcassonne)"
OLD = "09/09/2026 - Infirmier H/F (Centre hospitalier Carcassonne)"


def lst(table, **kw):
    return run(board.cmd_list, {BASE + "emploi-infirmier/" + k: v for k, v in table.items()},
               **dict(dict(section=["infirmier"], max_age=60, limit=None), **kw))


class OnlyTheDatedNoticesAreJobs(unittest.TestCase):

    def test_a_row_names_no_one(self):
        code, rows, err, sent = lst({"": page(block(7, NEW))})
        r = rows[0]
        self.assertEqual((code, r["title"], r["employer"], r["place"], r["region"], r["posted"], r["kind"], r["url"]),
                         (0, "Infirmier H/F", "Centre hospitalier", "Carcassonne", "Aude (11)", "2026-12-09", "CDI (Salarié)",
                          BASE + "emploi-infirmier/#7"))
        self.assertNotIn("MUSTER", json.dumps(rows))
        self.assertNotIn("example.org", json.dumps(rows))
        self.assertFalse([u for u in sent if "contact.php" in u])
        self.assertIn("infirmier 762", err)

    def test_a_small_ad_is_counted_and_a_notice_seen_twice_leaves_once(self):
        code, rows, err, _ = lst({"": page(block(7, NEW), block(8, "Cession patientèle (retraite)"), pages=(2,)), "p2.html": page(block(7, NEW))})
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 seen again", err)
        self.assertIn("1 small ads without a date", err)

    def test_the_section_stops_once_a_whole_page_is_old(self):
        table = {"": page(block(7, NEW), block(6, OLD), pages=(2, 3)), "p2.html": page(block(5, OLD)), "p3.html": page(block(4, NEW))}
        code, rows, err, sent = lst(table)
        self.assertEqual((code, [r["id"] for r in rows], len(sent)), (0, ["7"], 2))
        self.assertIn("2 posted more than 60 days ago", err)

    def test_an_employer_with_its_own_parenthesis_and_no_town(self):
        _c, rows, _e, _s = lst({"": page(block(7, "09/12/2026 - Cadre (nuit) (GHU (site A))", tags=("Paris (75)",)))})
        self.assertEqual((rows[0]["title"], rows[0]["employer"], rows[0]["place"]), ("Cadre (nuit)", "GHU (site A)", None))

    def test_a_page_that_fails_makes_the_run_partial(self):
        code, rows, err, _ = lst({"": page(block(7, NEW), pages=(2,)), "p2.html": 503})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("p2.html (HTTP 503)", err)


if __name__ == "__main__":
    unittest.main()
