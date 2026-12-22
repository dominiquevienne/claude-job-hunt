"""jobtopgun.py: the open positions of JOBTOPGUN, OFF BY DEFAULT (#2191).

Read ONCE under Q56 on 2026-12-22 (11:28:50–11:29:04Z): `/th/jobs` and `/th/jobs?page=2` held 30
`<article>` posts each, «งานทั้งหมด 7,586 ตำแหน่ง» on both. The terms (§ 3.3) refuse robots and
scraping in writing. Pages below are INVENTED in that shape.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

L1 = "https://www.jobtopgun.com/th/jobs"


def url(n):
    return L1 if n == 1 else f"{L1}?page={n}"


def post(jid, title="Key Account Manager", employer="MAKESENSE CO., LTD.", place=("in-bangkok", "กรุงเทพมหานคร"),
         kind="งานประจำ", salary="80,000 - 100,000 บาท/เดือน", when="2026-12-22"):
    svg = '<svg class="w-4 h-4"><path d="M1"></path></svg>'
    t = (f'<h2 class="text-base font-medium"><a href="/th/jobs/{jid}" class="relative text-inherit">{title}</a></h2>'
         if jid else "")
    e = f'<p class="text-sm"><a href="/th/companies/company-c1" class="relative">{employer}</a></p>' if employer else ""
    p = f'{svg}<a href="/th/jobs/{place[0]}" class="relative text-inherit te">{place[1]}</a>' if place else ""
    k = f'{svg}<span class="text-sm font-normal text-gray-700 leading-[22px] break-words">{kind}</span>' if kind else ""
    s = f'{svg}<span class="text-sm font-normal text-gray-700 leading-[22px] truncate">{salary}</span>' if salary else ""
    w = f'<p><time dateTime="{when}">วันนี้</time></p>' if when else ""
    return (f'<div><article aria-label="{title} at {employer}" class="relative block">'
            f'<a href="/th/jobs/{jid}" aria-hidden="true" class="absolute"></a>{t}{e}<div>{p}{k}{s}</div>{w}</article></div>')


def page(items, stated=7586, nxt=None):
    count = f'<h1>หางาน สมัครงาน งานทั้งหมด {stated:,} ตำแหน่ง</h1>' if stated is not None else ""
    pager = f'<a href="/th/jobs?page={nxt}">{nxt}</a>' if nxt else ""
    return 200, f'<html><body>{count}{"".join(items)}{pager}</body></html>'


def load():
    spec = importlib.util.spec_from_file_location("_t2191_jobtopgun", os.path.join(SCRIPTS, "jobtopgun.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(m, pages, limit=None, n=20):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
            mock.patch.object(m._refusal, "stop", lambda r, host=None: None):
        try:
            m.cmd_list(argparse.Namespace(limit=limit, pages=n), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


class Workspace:
    def __init__(self, acknowledged):
        self.d = tempfile.TemporaryDirectory()
        with open(os.path.join(self.d.name, "config.yml"), "w", encoding="utf-8") as fh:
            fh.write("boards:\n" + ("  jobtopgun:\n    terms_acknowledged: true\n" if acknowledged else ""))

    def __enter__(self):
        self.p = mock.patch.dict(os.environ, {"JOB_HUNT_HOME": self.d.name})
        self.p.start()
        return self

    def __exit__(self, *exc):
        self.p.stop()
        self.d.cleanup()


class OffByDefault(unittest.TestCase):

    def test_without_the_key_nothing_is_sent_and_the_clause_is_said(self):
        m = load()
        sent = []
        with Workspace(False), mock.patch.object(m._gated, "urlopen", lambda *a, **k: sent.append(a)):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
                m.cmd_list(argparse.Namespace(limit=None, pages=20))
        self.assertEqual((e.exception.code, sent), (m._refusal.EXIT_REFUSED, []))
        self.assertIn("boards.jobtopgun.terms_acknowledged: true", err.getvalue())
        self.assertIn("Screen Scraping", err.getvalue())

    def test_the_list_stops_before_its_reader_is_even_called(self):
        m = load()
        called = []
        with Workspace(False), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.cmd_list(argparse.Namespace(limit=None, pages=20), get=lambda u: called.append(u) or (200, ""))
        self.assertEqual((e.exception.code, called), (m._refusal.EXIT_REFUSED, []))

    def test_the_guard_itself_stops_without_the_key(self):
        m = load()
        m.robots_allowed = lambda host, path: self.fail("the rules must not be asked before the user's line")
        with Workspace(False), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.gate(L1)
        self.assertEqual(e.exception.code, m._refusal.EXIT_REFUSED)

    def test_with_the_key_the_rules_are_asked(self):
        m = load()
        asked = []
        m.robots_allowed = lambda host, path: asked.append((host, path)) or {"allowed": True, "reason": ""}
        with Workspace(True), contextlib.redirect_stderr(io.StringIO()):
            m.gate(url(2))
        self.assertEqual(asked, [("www.jobtopgun.com", "/th/jobs?page=2")])

    def test_the_fetch_asks_the_rules_and_sends_nothing_when_they_refuse(self):
        m = load()
        sent = []
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with Workspace(True), mock.patch.object(m._gated, "urlopen", lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(L1)
        self.assertEqual((e.exception.code, sent), (m.EXIT_REFUSED, []))

    def test_an_unreadable_rule_is_unknown(self):
        m = load()
        m.robots_allowed = lambda host, path: {"allowed": None, "reason": "timeout"}
        with Workspace(True), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.gate(L1)
        self.assertEqual(e.exception.code, m.EXIT_UNKNOWN)


class TheList(unittest.TestCase):

    def test_a_record_carries_the_posts_fields(self):
        m = load()
        code, rows, err, _ = run(m, {L1: page([post("j303273-2")], stated=1)})
        self.assertEqual(code, 0)
        self.assertEqual(rows, [{
            "source": "jobtopgun", "country": "TH", "ledger_id": "jobtopgun:j303273-2", "id": "j303273-2",
            "url": "https://www.jobtopgun.com/th/jobs/j303273-2", "title": "Key Account Manager",
            "employer": "MAKESENSE CO., LTD.", "place": "กรุงเทพมหานคร", "type": "งานประจำ",
            "salary": "80,000 - 100,000 บาท/เดือน", "posted": "2026-12-22"}])
        self.assertIn("1 post(s) read on 1 page(s), against the 1 the list states", err)

    def test_absent_optional_fields_are_none(self):
        m = load()
        _, rows, _, _ = run(m, {L1: page([post("j1-1", employer=None, place=None, kind=None, salary=None)], stated=1)})
        r = rows[0]
        self.assertEqual((r["employer"], r["place"], r["type"], r["salary"]), (None, None, None, None))

    def test_a_post_without_address_title_or_date_is_counted_and_partial(self):
        m = load()
        for bad in (post(None), post("j2-1", title=""), post("j2-2", when=None)):
            with self.subTest(bad=bad[:50]):
                code, rows, err, _ = run(m, {L1: page([post("j1-1"), bad], stated=2)})
                self.assertEqual(code, m.EXIT_PARTIAL)
                self.assertEqual([r["id"] for r in rows], ["j1-1"])
                self.assertIn("1 post(s) did not read", err)

    def test_a_post_that_does_not_read_is_partial_even_when_the_total_is_met(self):
        m = load()
        code, rows, err, _ = run(m, {L1: page([post("j1-1"), post("j2-2", when=None)], stated=1)})
        self.assertEqual((code, [r["id"] for r in rows]), (m.EXIT_PARTIAL, ["j1-1"]))
        self.assertNotIn("ended at page", err)

    def test_pages_are_followed_while_the_next_is_linked_up_to_pages(self):
        m = load()
        pages = {url(1): page([post("j1-1")], nxt=2), url(2): page([post("j2-1")], nxt=3),
                 url(3): page([post("j3-1")], nxt=4)}
        code, rows, err, asked = run(m, pages, n=2)
        self.assertEqual(code, 0)
        self.assertEqual(asked, [url(1), url(2)])
        self.assertEqual([r["id"] for r in rows], ["j1-1", "j2-1"])
        self.assertIn("partial by design: 2 page(s) read of about 253", err)

    def test_the_walk_ends_when_no_next_page_is_linked(self):
        m = load()
        code, rows, err, asked = run(m, {url(1): page([post("j1-1")], stated=2, nxt=2),
                                         url(2): page([post("j2-1")], stated=2)})
        self.assertEqual((code, asked), (0, [url(1), url(2)]))
        self.assertNotIn("partial by design", err)

    def test_a_list_that_ends_short_of_its_total_is_partial(self):
        m = load()
        code, _, err, _ = run(m, {url(1): page([post("j1-1")], stated=5)})
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertIn("ended at page 1 with 1 of the 5", err)

    def test_an_empty_later_page_ends_the_walk(self):
        m = load()
        code, rows, _, asked = run(m, {url(1): page([post("j1-1")], stated=1, nxt=2), url(2): page([], stated=1)})
        self.assertEqual((code, asked, len(rows)), (0, [url(1), url(2)], 1))

    def test_a_repeat_is_read_once(self):
        m = load()
        _, rows, _, _ = run(m, {url(1): page([post("j1-1"), post("j1-1")], stated=1)})
        self.assertEqual(len(rows), 1)

    def test_a_total_stated_on_page_one_still_counts_when_page_two_omits_it(self):
        m = load()
        code, _, err, _ = run(m, {url(1): page([post("j1-1")], stated=3, nxt=2), url(2): page([post("j2-1")], stated=None)})
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertIn("against the 3 the list states", err)

    def test_a_first_page_without_a_total_or_without_posts_stops_the_run(self):
        m = load()
        for body, said in ((page([post("j1-1")], stated=None), "no stated total"),
                           (page([]), "shows no post"), ((503, ""), "HTTP 503")):
            with self.subTest(said=said):
                code, rows, err, _ = run(m, {L1: body})
                self.assertEqual((code, rows), (m.EXIT_BROKEN, []))
                self.assertIn(said, err)

    def test_limit_prints_fewer_and_says_so(self):
        m = load()
        _, rows, err, _ = run(m, {L1: page([post("j1-1"), post("j1-2")], stated=2)}, limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("2 post(s) read", err)
        self.assertIn("(1 printed under --limit)", err)

    def test_the_walk_has_a_ceiling(self):
        m = load()
        pages = {url(n): page([post(f"j{n}-1")], nxt=n + 1) for n in range(1, 5)}
        with mock.patch.object(m, "MAX_PAGES", 3):
            _, _, _, asked = run(m, pages, n=50)
        self.assertEqual(asked, [url(1), url(2), url(3)])

    def test_only_the_list_pages_are_ever_asked(self):
        m = load()
        for bad in ("https://www.jobtopgun.com/th/jobs/j1-1", "https://www.jobtopgun.com/th/jobs?page=1",
                    "https://www.jobtopgun.com/api/jobs", "https://www.jobtopgun.com/th/jobs?page=2&x=1",
                    "https://www.jobtopgun.com/th/jobs?page=1000", "https://evil.example/th/jobs"):
            with self.subTest(bad=bad), mock.patch.object(m, "gate", side_effect=AssertionError("gated")), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(bad)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED)
        for n in (1, 2, 9, 10, 253, 300):
            self.assertTrue(m.PAGE_URL.fullmatch(m.page_url(n)), n)


if __name__ == "__main__":
    unittest.main()
