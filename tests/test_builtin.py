"""builtin.py reads a declared sample of Built In's public jobs list (#2910), off by default.

Measured 2026-12-26 on the one page: 21 `<div id="job-card-<id>">` with a company, a title link
`/job/<slug>/<id>`, an age and facts after Font Awesome icons (workplace, location — or «N
Locations» with a tooltip —, salary, seniority); an `ItemList` with `numberOfItems` 21; pager
links `/jobs?page=N`. The fixtures are INVENTED on that shape: no company, title or id is copied.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

LIST = "https://builtin.com/jobs"


def fact(icon, value, attrs='class="font-barlow text-gray-04"'):
    return (f'<div class="d-flex"><div class="d-flex"><i class="fa-regular {icon} fs-xs text-pretty-blue"></i></div> '
            f'<div><span {attrs}>{value}</span></div></div>')


def card(jid, title="Example Analyst", company="Example Co", place="Springfield, IL, USA", tooltip=None,
         salary="50K-60K Annually", link=True):
    head = (f'<a href="/job/example-analyst/{jid}" target="_blank" data-id="job-card-title" '
            f'data-alias="/job/example-analyst/{jid}" class="x">{title}</a>' if link else f"<span>{title}</span>")
    loc = (fact("fa-location-dot", place) if tooltip is None else
           fact("fa-location-dot", f"{len(tooltip)} Locations ",
                'class="font-barlow text-gray-04 text-decoration-underline" data-bs-toggle="tooltip" data-bs-title="'
                + "".join(f"&lt;div class=&#x27;text-truncate&#x27;&gt;{p}&lt;/div&gt;" for p in tooltip) + '"'))
    sal = fact("fa-sack-dollar", salary) if salary else ""
    return (f'<div id="job-card-{jid}" data-id="job-card" class="x"><div id="main" class="row">'
            f'<a href="/company/x" data-id="company-title" class="x"><span>{company}</span></a>'
            f'<h2 class="x">{head}</h2><span class="fs-xs"><i class="fa-regular fa-clock"></i>Reposted 2 Hours Ago</span>'
            f'{fact("fa-house-building", "Hybrid")}{loc}{sal}{fact("fa-trophy", "Mid level")}'
            # The collapsed detail (measured: it repeats the face's salary and seniority, then a summary)
            # is cut off; here it carries a title-shaped link, which must never stand in for the card's.
            f'<div id="drop-data-{jid}" class="collapse">{fact("fa-trophy", "Mid level")}'
            f'<a href="/job/other/999" data-id="job-card-title" class="x">not this card</a></div></div></div>')


def page(cards, items=None, next_n=None):
    n = len(cards) if items is None else items
    nxt = f'<a href="/jobs?page={next_n}">{next_n}</a>' if next_n else ""
    return (f'<html><head><script type="application/ld&#x2B;json">{{"@context":"https://schema.org","@graph":'
            f'[{{"@type":"CollectionPage","name":"x"}},{{"@type":"ItemList","name":"x","numberOfItems":{n},'
            f'"itemListElement":[]}}]}}</script></head><body>{"".join(cards)}<nav>{nxt}</nav></body></html>')


class BuiltIn(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2910_builtin", os.path.join(SCRIPTS, "builtin.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, n=3, limit=None):
        out, err, asked = io.StringIO(), io.StringIO(), []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(pages=n, limit=limit), get)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_every_card_becomes_a_record(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([card(101), card(102, salary=None)]))})
        self.assertIsNone(rc, err)
        r = recs[0]
        self.assertEqual((r["ledger_id"], r["url"], r["employer"], r["location"], r["country"], r["workplace"],
                          r["salary_as_shown"], r["seniority"], r["age_as_shown"]),
                         ("builtin:101", "https://builtin.com/job/example-analyst/101", "Example Co",
                          "Springfield, IL, USA", "US", "Hybrid", "50K-60K Annually", "Mid level", "Reposted 2 Hours Ago"))
        self.assertIsNone(recs[1]["salary_as_shown"])

    def test_the_card_detail_does_not_lend_its_link(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([card(101, link=False), card(102)]))})
        self.assertEqual([r["id"] for r in recs], ["102"])

    def test_several_locations_come_from_the_tooltip(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([card(101, tooltip=["Austin, TX, USA", "Toronto, ON, Canada"])]))})
        self.assertEqual(recs[0]["locations"], ["Austin, TX, USA", "Toronto, ON, Canada"])
        self.assertIsNone(recs[0]["country"])

    def test_the_sample_stops_at_pages_and_says_more_is_linked(self):
        m = self._m()
        p2 = f"{LIST}?page=2"
        rc, recs, err, asked = self._run(m, {LIST: (200, page([card(101)], next_n=2)),
                                             p2: (200, page([card(102)], next_n=3))}, n=2)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST, p2])
        self.assertIn("read on 2 page(s), a declared sample of at most 2 — more pages are linked", err)

    def test_a_page_is_followed_only_when_linked(self):
        m = self._m()
        rc, recs, err, asked = self._run(m, {LIST: (200, page([card(101)]))}, n=3)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST])

    def test_fewer_cards_than_the_page_lists_is_partial(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {LIST: (200, page([card(101)], items=21))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("1 card(s) against its own 21 items", err)

    def test_a_linked_page_that_fails_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([card(101)], next_n=2))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("page 2", err)

    def test_a_card_with_no_title_link_is_partial(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {LIST: (200, page([card(101, link=False)], items=0))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("1 card(s) with no title link", err)

    def test_a_first_page_with_no_card_is_a_misreading(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {LIST: (200, "<html><body>Nothing</body></html>")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_first_page_that_fails_is_broken(self):
        m = self._m()
        rc, _, _, _ = self._run(m, {LIST: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([card(101, title="Driver — write hr@example.org")]))})
        self.assertNotIn("hr@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([card(101)]))})
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([card(101), card(102)]))}, limit=1)
        self.assertEqual(len(recs), 1)


class OffByDefault(unittest.TestCase):

    def test_no_request_leaves_unless_the_user_has_written_the_line(self):
        spec = importlib.util.spec_from_file_location("_t2910_builtin_off", os.path.join(SCRIPTS, "builtin.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        sent = []
        with mock.patch.object(m._refusal, "answer", return_value=(False, "builtin: off")), \
                mock.patch.object(m._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                m.fetch(LIST)
        self.assertEqual((e.exception.code, sent), (m.EXIT_REFUSED, []))
        self.assertIn("builtin: off", err.getvalue())


if __name__ == "__main__":
    unittest.main()
