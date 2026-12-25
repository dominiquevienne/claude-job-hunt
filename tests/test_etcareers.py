"""`etcareers.py` (#2297): invented cards in the form `/jobs` serves (Jobboardly, 2026-12-23). No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
B = "https://etcareers.com"


def load():
    spec = importlib.util.spec_from_file_location("_t2297_etc", os.path.join(SCRIPTS, "etcareers.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def card(slug, title, employer, kind="Full-time", work="On-site", place="Addis Ababa, Ethiopia",
         day="December 23, 2026", logo=True):
    head = ('<img alt="logo" src="https://cdn.example/x" />' if logo else '<div class="h-12"><span class="x">%s</span></div>' % employer[0])
    kind_p = '<p class="flex"><svg viewBox="0"><path/></svg><span>%s</span></p>' % kind if kind else ""
    place_p = '<div class="flex"><svg/><p class="t">%s</p></div>' % place if place else ""
    return ('<li>\n<a class="block rounded-xl border" style="x" href="/jobs/%s">\n<div>%s</div><div><div><div>'
            '<h3 class="text-lg">%s</h3>\n<p class="text-sm">%s</p></div><div><p class="badge">%s</p></div></div>'
            '<div><div>%s<p class="flex"><svg/><span>\n %s\n</span></p>%s</div><div><svg/><p class="t">%s</p></div></div>'
            '</div>\n</a>  </li>\n' % (slug, head, title, employer, kind or "", kind_p, work, place_p, day))


def page(cards, nxt=None):
    return '<ul role="list">%s</ul>%s' % ("".join(cards), '<a href="/jobs?page=%d">Next</a>' % nxt if nxt else "")


P1 = page([card("finance-assistant-dbf6", "Finance Assistant", "Plan Org"),
           card("cement-officer-0ad2", "Marketing Officer", "Ethio Cement", logo=False),
           card("remote-writer-6a3e", "Writer", "Some Org", work="Remote", place=None)], nxt=2)
P2 = page([card("finance-assistant-dbf6", "Finance Assistant", "Plan Org"),
           card("intern-6f99", "Engineer Intern", "Tech Co", kind="Internship", day="December 9, 2026")], nxt=3)


class ARun(unittest.TestCase):
    def run_list(self, pages, n):
        m = load()
        sent = []

        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(argparse.Namespace(pages=n, limit=None), get=get)
            except SystemExit as e:
                code = e.code or 0
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, sent

    def test_cards_read_with_their_fields_and_the_bound_is_said(self):
        recs, err, code, sent = self.run_list({B + "/jobs": P1, B + "/jobs?page=2": P2}, 2)
        self.assertEqual((code, sent), (0, [B + "/jobs", B + "/jobs?page=2"]))   # never page 3: --pages 2
        self.assertEqual([r["id"] for r in recs], ["finance-assistant-dbf6", "cement-officer-0ad2", "remote-writer-6a3e",
                                                    "intern-6f99"])
        self.assertEqual(recs[0], {"source": "etcareers", "country": "ET", "ledger_id": "etcareers:finance-assistant-dbf6",
                                   "id": "finance-assistant-dbf6", "url": B + "/jobs/finance-assistant-dbf6",
                                   "title": "Finance Assistant", "employer": "Plan Org", "place": "Addis Ababa, Ethiopia",
                                   "type": "Full-time", "workplace": "On-site", "posted": "2026-12-23"})
        self.assertEqual((recs[1]["type"], recs[1]["employer"]), ("Full-time", "Ethio Cement"))   # the logo's initial is no type
        self.assertEqual((recs[2]["workplace"], recs[2]["place"]), ("Remote", None))           # no place: never «Remote»
        self.assertEqual((recs[3]["type"], recs[3]["posted"]), ("Internship", "2026-12-09"))
        self.assertIn("its first 2 page(s), --pages 2; the pager goes on", err)
        self.assertIn("4 advert(s) read, **4 emitted.**", err)

    def test_a_failed_page_or_an_unreadable_card_is_partial(self):
        _, err, code, _ = self.run_list({B + "/jobs": P1, B + "/jobs?page=2": P2}, 0)
        self.assertEqual(code, 6)
        self.assertIn(B + "/jobs?page=3: HTTP 404, no card — not read, named here", err)
        bad = page([card("finance-assistant-dbf6", "Finance Assistant", "Plan Org", day="soon")])
        _, err, code, _ = self.run_list({B + "/jobs": bad}, 0)
        self.assertEqual(code, 6)
        self.assertIn("a card that does not read, named here: " + B + "/jobs/finance-assistant-dbf6", err)


class TheAddressGuard(unittest.TestCase):
    def test_only_the_list_and_its_pager_pass(self):
        m = load()
        for u in (B + "/jobs", B + "/jobs?page=2", B + "/jobs?page=48"):
            self.assertTrue(m.addressed(u), u)
        for u in (B + "/jobs?q=x", B + "/jobs?page=2&sort=new", B + "/jobs/finance-assistant-dbf6", "http://etcareers.com/jobs",
                  "https://etcareers.com.evil.example/jobs", B + "/jobs/new"):
            self.assertFalse(m.addressed(u), u)


if __name__ == "__main__":
    unittest.main()
