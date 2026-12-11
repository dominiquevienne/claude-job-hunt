"""What `successfactors.py` learnt on 2026-12-10 from two Canadian provinces (#2219, #2220). No request leaves: each page is the
shape read that day, with invented names, addresses and numbers."""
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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
TODAY = datetime.date(2026, 12, 10)


def load(name):
    spec = importlib.util.spec_from_file_location("_six_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def captured(fn):
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn()
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code


class SuccessFactorsReadsTheTableMarkup(unittest.TestCase):
    """#2219, #2220: rows of a table, a total in `paginationLabel`, a closing date in the advert's text."""

    def setUp(self):
        self.m = load("successfactors")

    def _list(self, n, *jobs):
        return f'<span class="paginationLabel" aria-label="x">Results <b>1 – 2</b> of <b>{n}</b></span><table>' + "".join(
            f'<tr class="data-row"><td><a href="/job/Town-{i}/{i}/" class="jobTitle-link">Job {i}</a><a href="/job/Town-{i}/{i}/">Job {i}</a>'
            f'<span class="jobLocation visible-phone"><span class="jobLocation"> Halifax, NS </span></span>'
            f'<span class="jobDate visible-phone">Dec 9, 2026 </span></td><td><span class="jobFacility">Health</span></td></tr>' for i in jobs) + "</table>"

    def _run(self, listing, adverts=None, **k):
        m, asked = self.m, []
        m.get = lambda url: (200, listing)
        m.gate_path = lambda url: None
        m.today_utc = lambda: TODAY

        def one(url):
            asked.append(url)
            text, until = adverts[url.rstrip("/").rsplit("/", 1)[1]]
            return 200, (f'<div itemscope itemtype="http://schema.org/JobPosting"><meta itemprop="datePosted" content="Wed Dec 09 02:00:00 UTC 2026">'
                         f'<meta itemprop="validThrough" content="{until}"><span itemprop="description">{text}</span></div>'), url
        m.get_with_url = one
        a = argparse.Namespace(host="jobs.example.ca", pages=1, keywords=None, with_description=adverts is not None, max_age=60, **k)
        return (*captured(lambda: m.list_html(a, "stub")), asked)

    def test_the_row_gives_place_date_and_department_and_the_page_its_total(self):
        rows, err, code = self._run(self._list(2, 111111, 222222))[:3]
        self.assertEqual((code, len(rows)), (0, 2))
        self.assertEqual((rows[0]["location_raw"], rows[0]["published"], rows[0]["category_raw"]), ("Halifax, NS", "2026-12-09", "Health"))
        self.assertIn("2 emitted, page states 2;", err)
        self.assertIn("no closing date read", err)
        self.assertEqual(self.m.stated_total(self._list("1,234", 111111)), 1234)

    def test_the_text_decides_before_valid_through(self):
        late = "Fri Jan 08 02:00:00 UTC 2027"
        for text, until, want in (("Closing Date: 23-Dec-26 (until 11:59 PM)", late, "2026-12-23"),
                                  ("Closing Date: ​15-Dec-26 ​ (x)", late, "2026-12-15"),
                                  ("Closing Date: January 7, 2027 Salary. The contract's closing date is August 31, 2028", late, "2027-01-07"),
                                  ("Closing Date: Posted Until Filled", late, None), ("Closing Date: Open until suitable candidate found", late, None),
                                  ("Nothing said", "2026-12-24", "2026-12-24"), ("Nothing said", None, None)):
            self.assertEqual(self.m.closes_of(text, until if until != late else "2027-01-08"), want, text)

    def test_a_closed_advert_is_set_aside(self):
        rows, err, code, asked = self._run(self._list(2, 111111, 222222), {
            "111111": ("Closing Date: 23-Dec-26 Questions: ann@example.ca or 902-555-0199", "x"), "222222": ("Closing Date: 09-Dec-26", "x")})
        self.assertEqual((code, [r["id"] for r in rows], rows[0]["closes"], len(asked)), (0, ["111111"], "2026-12-23", 2))
        self.assertIn("1 emitted, page states 2; 2 tiles read", err)
        self.assertNotIn("short", err)
        self.assertIn("1 closed", err)

    def test_every_vacancy_closed_is_not_a_page_without_vacancy(self):
        rows, err, code = self._run(self._list(1, 111111), {"111111": ("Closing Date: 09-Dec-26", "x")})[:3]
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("0 open today among the 1 read", err)


if __name__ == "__main__":
    unittest.main()
