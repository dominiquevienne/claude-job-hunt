"""senjob.py reads Senjob's public list of current offers in Senegal (#2921).

Measured 2026-12-26 on ONE list page: 40 rows `<tr style="height:70px; …">`, each with an offer
link `…_e_<n>.html`, a place, and hidden ISO dates after «Publié:» and before «Expire:»; a pager
linking `?page=N`; no stated total. The fixtures are INVENTED on that shape: no title, place or
number is copied from the page.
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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

LIST = "https://senjob.com/sn/offres-d-emploi.php"


def row(num, title="Agent d'exemple", place="Exempleville", posted="2026-12-20", expires="2027-01-10", link=True):
    a = (f'<a href="https://senjob.com/sn/jobseekers/agent-exemple_e_{num}.html" style="font-size:18px;">\n'
         f'  {title}\n  <img src="images/blank.gif">\n</a>') if link else f"<b>{title}</b>"
    return (f'<tr style="height:70px; border-top:1px dotted #fff;">'
            f'<td style="display:none;"><span class="green_text_normal">{posted}x </span></td>'
            f'<td><div align=left>{a}</div></td>'
            f'<td><span class="green_text_normal"><span class="glyphicon glyphicon-map-marker" style="x"></span>'
            f'   {place} </span></td>'
            f'<td><span class="green_text_normal"><span class="glyphicon glyphicon-calendar"></span>'
            f"  <span style='color:#999;'> Publi&eacute;: </span> <span style=\"display:none;\">{posted}</span>"
            f'20&nbsp;D&eacute;c.</span></td>'
            f'<td><span class="green_text_normal"><span class="glyphicon glyphicon-time"></span>   '
            f'<span style="display:none;">\n  {expires}</span> <span style=\'color:#999;\'> Expire: 10&nbsp;Jan.</span>'
            f'</span></td>\n</tr>')


def listing(rows, next_page=None):
    nav = f'<div class="resultsOffre"><a href="/sn/offres-d-emploi.php?page={next_page}">{next_page}</a></div>' \
        if next_page else ""
    return f"<html><body><table>{''.join(rows)}</table>{nav}</body></html>"


class Senjob(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2921_senjob", os.path.join(SCRIPTS, "senjob.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, today="2026-12-26", limit=None, max_pages=None):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit, max_pages=max_pages), get, today=today)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_two_pages_then_stop_when_no_next_page_is_linked(self):
        m = self._m()
        pages = {LIST: (200, listing([row(11), row(12, place="Autreville")], next_page=2)),
                 LIST + "?page=2": (200, listing([row(13, posted="2026-12-01", expires="2026-12-31")]))}
        rc, recs, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST, LIST + "?page=2"])
        self.assertEqual([(r["ledger_id"], r["location"], r["posted"], r["closes"], r["country"]) for r in recs], [
            ("senjob:11", "Exempleville", "2026-12-20", "2027-01-10", "SN"),
            ("senjob:12", "Autreville", "2026-12-20", "2027-01-10", "SN"),
            ("senjob:13", "Exempleville", "2026-12-01", "2026-12-31", "SN")])
        self.assertEqual(recs[0]["url"], "https://senjob.com/sn/jobseekers/agent-exemple_e_11.html")
        self.assertEqual(recs[0]["title"], "Agent d'exemple")
        self.assertIn("3 read on 2 list page(s)", err)

    def test_an_offer_past_its_expiry_is_not_emitted_and_today_is(self):
        m = self._m()
        pages = {LIST: (200, listing([row(11, expires="2026-12-25"), row(12, expires="2026-12-26")]))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], ["12"])
        self.assertIn("1 past their expiry", err)

    def test_an_offer_on_two_pages_is_read_once(self):
        m = self._m()
        pages = {LIST: (200, listing([row(11)], next_page=2)), LIST + "?page=2": (200, listing([row(11), row(12)]))}
        _, recs, _, _ = self._run(m, pages)
        self.assertEqual([r["id"] for r in recs], ["11", "12"])

    def test_the_page_cap_is_partial(self):
        m = self._m()
        pages = {m.page_url(n): (200, listing([row(n)], next_page=n + 1)) for n in range(1, 5)}
        rc, recs, err, asked = self._run(m, pages, max_pages=3)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 3)
        self.assertNotIn(m.page_url(4), asked)
        self.assertIn("page cap 3 reached", err)

    def test_a_row_with_no_link_is_partial_and_the_rest_is_emitted(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, listing([row(11, link=False), row(12)]))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["12"])
        self.assertIn("1 row(s) with no link or no title", err)

    def test_a_first_page_with_no_row_is_a_misreading(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, "<html><body>Aucune offre</body></html>")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])
        self.assertIn("misreading", err)

    def test_a_first_page_that_fails_is_broken(self):
        m = self._m()
        rc, recs, _, _ = self._run(m, {LIST: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertEqual(recs, [])

    def test_a_second_page_that_fails_is_partial_and_page_one_is_kept(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, listing([row(11)], next_page=2))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("list page 2 answered 404", err)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, listing([row(11, title="Agent — écrire à rh@example.org")]))})
        self.assertIsNone(rc, err)
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, listing([row(11)]))})
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit_stops_the_walk(self):
        m = self._m()
        pages = {LIST: (200, listing([row(11), row(12)], next_page=2)), LIST + "?page=2": (200, listing([row(13)]))}
        rc, recs, _, asked = self._run(m, pages, limit=1)
        self.assertIsNone(rc)
        self.assertEqual(len(recs), 1)
        self.assertEqual(asked, [LIST])


if __name__ == "__main__":
    unittest.main()
