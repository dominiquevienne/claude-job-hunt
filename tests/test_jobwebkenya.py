"""`jobwebkenya.py` (#2210): the list pages of JobWebKenya alone, 60 s a page; no advert is opened.

Standalone: nothing here reaches the network. `get` is a dictionary and `gate` is never reached.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import checked_run  # noqa: E402
import jobwebkenya as jwk  # noqa: E402

TODAY = datetime.date(2026, 12, 11)

# The served markup of 2026-12-11 06:27:24Z, reduced: four cards of 21 and the advertising slot, the logo and
# excerpt blocks cut. No card holds a person's name, an e-mail or a number.
CARD = '''<li class="job {cls}">
<div id="logoso-listing"> </div>
<div id="titlo"><strong><a href="https://jobwebkenya.com/jobs/{slug}/">{title}</a></strong> </div>
<div id="type-tag"><span class="jtype full-time">Full-Time</span></div>
<dt>location</dt>
<div  id="location"><strong>Location: </strong> Kenya </div>
<dt>Date</dt>
<div id="date"><span class="year"> {date}</span></div>
<div id="details-2"><strong><a href="https://jobwebkenya.com/jobs/{slug}/">Details</a> </strong></div>
</li>'''
SLOT = '''<li class="job ">
<div id="logoso-listing"> </div>
<div id="exc-5"><div class="adblock2"><div id='div-gpt-ad-1719760918837-0'><script>googletag.cmd.push(function() {});</script></div></div></div>
</li>'''


def card(slug, title, date, cls=""):
    return CARD.format(slug=slug, title=title, date=date, cls=cls)


def page(items, next_page=None, stated=6216):
    pager = (f'<div class="paging"><div class="pagination-s"><div style="float:left; margin-right:10px">'
             f'<a href="https://jobwebkenya.com/jobs/page/{next_page}/">Next page &raquo;</a></div></div></div>'
             if next_page else "")
    head = f'<div class="today">Today:<span> {stated}</span>  Jobs</div>' if stated is not None else ""
    return f"<html><body>{head}<ol>{''.join(items)}</ol>{pager}</body></html>"


PAGE1 = page([
    card("submit-cvs-new-recruitment-echo-network-africa", "Submit CVs &#8211; New Recruitment at Echo Network Africa",
         "08/Dec/2026", "job-featured job-featured"),
    card("education-emergency-coordinator-moyale-save-children",
         "Education in Emergency Coordinator – Moyale at Save the Children", "10/Dec/2026"),
    SLOT,
    card("warehouse-manager-flexi-personnel", "Warehouse Manager at Flexi-Personnel", "10/Dec/2026", "job-alt"),
    card("finance-intern-uraia-trust", "Finance Intern at Uraia Trust", "10/Dec/2026"),
], next_page=2)


def run(pages, **kw):
    """`(exit code, records, stderr, the URLs asked, the launcher's class)` of one `list`."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        return (200, pages[url]) if url in pages else (404, "")
    ns = argparse.Namespace(max_age=kw.get("max_age", 60), max_pages=kw.get("max_pages"), full=kw.get("full", False))
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            jwk.cmd_list(ns, get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    classe = checked_run.verdict(code, out.getvalue(), err.getvalue(), jwk.RUN_CONTRACT, True)[0]
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), asked, classe


class TheListAlone(unittest.TestCase):

    def test_the_cards_are_read_and_the_slot_is_no_card(self):
        code, recs, err, asked, classe = run({jwk.LIST: PAGE1}, max_pages=1)
        self.assertEqual((code, classe), (0, None), err)
        self.assertEqual(asked, [jwk.LIST], "one page asked, and no advert opened")
        self.assertEqual([r["title"] for r in recs], ["Education in Emergency Coordinator – Moyale", "Warehouse Manager", "Finance Intern"])
        self.assertEqual([r["employer"] for r in recs], ["Save the Children", "Flexi-Personnel", "Uraia Trust"])
        self.assertIn("cards that do not read: 0", err)

    def test_a_record_keeps_only_its_keys_and_never_a_closing_date(self):
        r = run({jwk.LIST: PAGE1}, max_pages=1)[1][1]
        self.assertEqual(set(r), set(jwk.KEEP))
        self.assertEqual((r["ledger_id"], r["location"], r["posted"], r["closes"], r["country"]),
                         ("jobwebkenya:warehouse-manager-flexi-personnel", "Kenya", "2026-12-10", None, "KE"))

    def test_the_employer_is_after_the_last_at_of_the_title(self):
        one = page([card("officer-work-at-height-acme", "Safety Officer &#8211; Work at Height at Acme Kenya", "10/Dec/2026"),
                    card("no-employer", "Driver", "10/Dec/2026")])
        recs = run({jwk.LIST: one}, max_pages=1)[1]
        self.assertEqual([(r["title"], r["employer"]) for r in recs],
                         [("Safety Officer – Work at Height", "Acme Kenya"), ("Driver", None)])

    def test_internships_are_emitted_and_counted_apart(self):
        code, recs, err, _a, _c = run({jwk.LIST: PAGE1}, max_pages=1)
        self.assertEqual([r["internship"] for r in recs], [False, False, True])
        self.assertIn("**emitted 3** (of which internships 1)", err)

    def test_a_cv_call_is_set_aside_and_counted(self):
        err = run({jwk.LIST: PAGE1}, max_pages=1)[2]
        self.assertIn("set aside: CV call 1", err)

    def test_the_run_says_no_closing_date_was_read(self):
        self.assertIn("is emitted as if open", run({jwk.LIST: PAGE1}, max_pages=1)[2])

    def test_the_stated_number_is_the_archive_and_never_compared(self):
        err = run({jwk.LIST: PAGE1}, max_pages=1)[2]
        self.assertIn("«Today: 6216 Jobs»: the published archive", err)
        self.assertNotIn("equal", err)


class TheWalk(unittest.TestCase):

    def test_the_default_reads_two_pages_by_the_link_the_page_writes(self):
        p2 = page([card("head-school-brookfield-schools", "Head of School at Brookfield Schools", "09/Dec/2026")], next_page=3)
        code, recs, err, asked, _c = run({jwk.LIST: PAGE1, jwk.BASE + "/jobs/page/2/": p2})
        self.assertEqual(asked, [jwk.LIST, jwk.BASE + "/jobs/page/2/"])
        self.assertEqual(len(recs), 4)
        self.assertIn("a SAMPLE", err)

    def test_the_pager_of_the_pages_after_the_first_is_followed_too(self):
        # page 2's own pager, as served on 2026-12-12 09:21:20Z, reduced
        pager = ('<div class="paging"><a class="prev page-numbers" href="https://jobwebkenya.com/jobs/page/1/">&laquo; Previous</a>'
                 '<a class="page-numbers" href="https://jobwebkenya.com/jobs/page/1/">1</a>'
                 '<span aria-current="page" class="page-numbers current">2</span>'
                 '<a class="page-numbers" href="https://jobwebkenya.com/jobs/page/3/">3</a>'
                 '<a class="next page-numbers" href="https://jobwebkenya.com/jobs/page/3/">Next &raquo;</a></div>')
        p2 = page([card("a-b", "A at B", "09/Dec/2026")]).replace("</ol>", "</ol>" + pager)
        p3 = page([card("c-d", "C at D", "09/Dec/2026")])
        code, recs, err, asked, _c = run({jwk.LIST: PAGE1, jwk.BASE + "/jobs/page/2/": p2, jwk.BASE + "/jobs/page/3/": p3}, max_pages=3)
        self.assertEqual(asked[-1], jwk.BASE + "/jobs/page/3/", err)
        self.assertEqual(len(recs), 5)

    def test_full_stops_at_a_page_wholly_older_than_the_cut(self):
        p2 = page([card("old-post-x", "Accountant at X", "01/Sep/2026")], next_page=3)
        code, recs, err, asked, _c = run({jwk.LIST: PAGE1, jwk.BASE + "/jobs/page/2/": p2}, full=True)
        self.assertEqual(len(asked), 2)
        self.assertIn("page 2 is wholly older than 60 days", err)
        self.assertIn("posted more than 60 days ago: 1", err)

    def test_a_page_that_writes_no_next_page_ends_the_walk(self):
        err = run({jwk.LIST: page([card("a-b", "A at B", "10/Dec/2026")])}, full=True)[2]
        self.assertIn("page 1 writes no next page", err)

    def test_a_later_page_that_does_not_read_is_named_and_the_run_is_partial(self):
        code, recs, err, _a, _c = run({jwk.LIST: PAGE1})
        self.assertEqual((code, len(recs)), (jwk.EXIT_PARTIAL, 3))
        self.assertIn("page/2/: HTTP 404, no card — not read, named here", err)
        self.assertIn("stopped because page 2 did not read", err)


class TheZero(unittest.TestCase):

    def test_a_first_page_with_no_card_is_not_an_empty_board(self):
        code, recs, err, _a, classe = run({jwk.LIST: page([])})
        self.assertEqual((code, recs), (jwk.EXIT_PARTIAL, []))
        self.assertIsNotNone(classe, err)

    def test_every_card_too_old_is_a_zero_with_its_witness(self):
        old = page([card("a-b", "A at B", "01/Aug/2026"), card("c-d", "C at D", "02/Aug/2026")], next_page=2)
        code, recs, err, _a, classe = run({jwk.LIST: old}, full=True)
        self.assertEqual((code, recs, classe), (0, [], None), err)
        self.assertIn("0 kept among the 2 read", err)


class TheGate(unittest.TestCase):

    def test_only_list_pages_of_the_host_are_ever_asked(self):
        for url in ("https://jobwebkenya.com/jobs/warehouse-manager-flexi-personnel/", "https://recruit.jobwebkenya.com/",
                    "https://jobwebkenya.com/submit/", "https://jobwebkenya.com/wp-login.php", "https://jobwebkenya.com/?s=x",
                    "https://jobwebkenya.com.evil.example/"):
            with self.subTest(url), contextlib.redirect_stderr(io.StringIO()) as err:
                with mock.patch.object(jwk, "robots_allowed", lambda h, p: {"allowed": True, "reason": "test"}):
                    with self.assertRaises(SystemExit):
                        jwk.gate(url)
                self.assertIn("never sent", err.getvalue())

    def test_a_list_page_passes(self):
        with mock.patch.object(jwk, "robots_allowed", lambda h, p: {"allowed": True, "reason": "test"}):
            for url in (jwk.LIST, jwk.BASE + "/jobs/page/3/"):
                self.assertTrue(jwk.gate(url)["allowed"])


if __name__ == "__main__":
    unittest.main()
