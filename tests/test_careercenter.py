"""careercenter.py reads only the first page of CareerCenter's list, as the server renders it (#2515).

Measured LIVE 2026-12-20: `/en/jobs?view=list` rendered 23 `<a class="job-single">` with
`data-job-id`, `data-slug`, `data-title` and an «Opening Date», and stated `data-cc-list-count="23"`.
The rest loads by a GET carrying the page's CSRF token, which Q60 forbids. Items below are INVENTED.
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

LIST = "https://careercenter.am/en/jobs?view=list"


def item(n, title=None, date="14 Dec 2026", slug=None):
    slug = slug or f"example-role-{n}"
    title = title or f"Example Role {n}"
    return (f'<a href="https://careercenter.am/en/jobs/{slug}?view=list&amp;job_id={n}"\n   id="job_{n}"\n'
            f'   class="job-single job-item d-flex "\n   data-slug="{slug}" data-title="{title}"\n'
            f'   data-job-id="{n}"\n      data-company-mark-mode="0">\n'
            f'<picture><img src="/storage/images/logos/1/x-logo.png" alt="{slug}"></picture>\n'
            f'<h5><span>{title}</span></h5>\n<span title="Opening Date" class="mt-auto">{date}</span>\n</a>\n')


def page(items, count):
    c = "" if count is None else f'<div id="job-left-part" data-cc-list-count="{count}">'
    return 200, f'<html><head><meta name="csrf-token" content="x"></head><body>{c}{"".join(items)}</div></body></html>'


class CareerCenter(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2515_cc", os.path.join(SCRIPTS, "careercenter.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, resp, limit=None):
        asked = []

        def get(url):
            asked.append(url)
            return resp
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get=get)
            except SystemExit as e:
                rc = e.code
        rows = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
        return rc, rows, err.getvalue(), asked

    def test_one_page_is_read_and_the_sweep_is_said_to_be_partial(self):
        m = self._m()
        rc, rows, err, asked = self._run(m, page([item(1), item(2), item(3)], 3))
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST])
        self.assertEqual(len(rows), 3)
        self.assertIn("FIRST PAGE", err)
        self.assertIn("partial sweep by design", err)
        self.assertIn("`data-cc-list-count` is 3 — all read", err)

    def test_a_record_carries_the_pages_fields(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, page([item(74500, title="Procurement &amp; Logistics Officer", date="18 Dec 2026",
                                                    slug="procurement-officer")], 1))
        self.assertEqual(rows[0], {"source": "careercenter", "country": "AM", "ledger_id": "careercenter:74500",
                                   "id": "74500", "url": "https://careercenter.am/en/jobs/procurement-officer",
                                   "title": "Procurement & Logistics Officer", "employer": None, "opened": "2026-12-18"})

    def test_a_count_that_differs_is_partial(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, page([item(1), item(2)], 5))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(rows), 2)
        self.assertIn("**2 read**", err)

    def test_a_repeated_item_is_read_once(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, page([item(1), item(1), item(2)], 2))
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in rows], ["1", "2"])

    def test_a_page_without_jobs_is_broken_and_a_stated_zero_is_not(self):
        m = self._m()
        self.assertEqual(self._run(m, page([], None))[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, (503, ""))[0], m.EXIT_BROKEN)
        # a refusal page that happens to state zero must still be a broken route, not an empty list
        self.assertEqual(self._run(m, (503, page([], 0)[1]))[0], m.EXIT_BROKEN)
        rc, rows, err, _ = self._run(m, page([], 0))
        self.assertIsNone(rc, err)
        self.assertEqual(rows, [])

    def test_an_unreadable_date_is_none(self):
        m = self._m()
        self.assertEqual(m.day("04 Dec 2026"), "2026-12-04")
        self.assertIsNone(m.day("yesterday"))

    def test_only_the_first_page_is_ever_sent(self):
        m = self._m()
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://careercenter.am/en/jobs?view=list&offset=23",
                    "https://careercenter.am/en/jobs?view=list&page=2",
                    "https://careercenter.am/en/jobs?view=list&status=expired",
                    "https://careercenter.am/en/jobs/example-role-1",
                    "https://careercenter.am/en/jobs"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)

    def test_no_request_carries_a_csrf_token(self):
        m = self._m()
        sent = []
        m.robots_allowed = lambda host, path: {"allowed": True, "certain": True, "reason": ""}
        m._PACE.wait = lambda: None

        class R:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def getcode(self):
                return 200

            def read(self):
                return b"<html></html>"
            headers = {}

        def urlopen(req, timeout=None):
            sent.append(req)
            return R()
        m.decode_body = lambda raw, headers: (raw.decode(), "utf-8")
        with mock.patch.object(m._gated, "urlopen", urlopen):
            m.fetch(LIST)
        self.assertEqual(len(sent), 1)
        self.assertFalse(any("csrf" in k.lower() for k in sent[0].headers), sent[0].headers)

    def test_a_refused_path_is_never_asked(self):
        m = self._m()
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(LIST)
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)


if __name__ == "__main__":
    unittest.main()
