"""opleht.py: the employers' side of Õpetajate Leht's posts, OFF BY DEFAULT (#2280).

Read ONCE under Q56 on 2026-12-22 (10:35:11–10:35:13Z): `/tookuulutused/` held 20 `div.post-item`
and `/tookuulutused/page/2/` 13 more, «Leiti 33 tulemust» on both, «Pakun Tööd» as the heading.
The terms refuse «sisu kraapimist» in writing. Pages below are INVENTED in that shape.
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

L1 = "https://www.opleht.ee/tookuulutused/"
L2 = "https://www.opleht.ee/tookuulutused/page/2/"


def terms(kind, *names):
    links = "".join(f'<li class="taxonomy-terms-filter-item">\n <a href="#"\n class="taxonomy-terms-filter-link "\n'
                    f' data-slug="x" role="button">\n {n} </a>\n</li>\n' for n in names)
    return (f'<div id="b" class="taxonomy-terms-filter-block terms-{kind} style-minimal has-separator">\n'
            f'<ul class="taxonomy-terms-filter-list">\n{links}</ul>\n</div>\n')


def post(slug, school="Näidiskool", roles=("klassiõpetaja",), county=("Harjumaa",), when="2026-12-20T12:43:14+02:00"):
    t = f'<time datetime="{when}">x</time>' if when else ""
    return (f'<div class="post-item amet-x maakond-y">\n<div class="wp-block-group"><h2 style="x" '
            f'class="wp-block-post-title has-x-large-font-size"><a href="https://www.opleht.ee/work/{slug}/" '
            f'target="_self" >{school}</a></h2>\n<div class="wp-block-post-date">{t}</div></div>\n'
            f'{terms("maakond", *county)}{terms("amet", *roles)}<hr/>\n</div>')


def page(items, stated=33, nxt=None, side="Pakun Tööd"):
    pager = f'<div class="pagination"><a class="page-numbers" href="/tookuulutused/page/{nxt}/">{nxt}</a></div>' if nxt else ""
    count = f'<p class="results-count">Leiti\n   <strong>{stated}</strong> tulemust </p>' if stated is not None else ""
    return 200, (f'<html><body><h1 class="wp-block-heading upper-header" style="x">{side}</h1>\n{count}'
                 f'<div class="post-grid">{"".join(items)}</div>{pager}</body></html>')


def load():
    spec = importlib.util.spec_from_file_location("_t2280_opleht", os.path.join(SCRIPTS, "opleht.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(m, pages, limit=None):
    asked = []

    def get(url):
        asked.append(url)
        return pages[url]
    out, err, code = io.StringIO(), io.StringIO(), None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
            mock.patch.object(m._refusal, "stop", lambda r, host=None: None):
        try:
            m.cmd_list(argparse.Namespace(limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


class Workspace:
    def __init__(self, acknowledged):
        self.d = tempfile.TemporaryDirectory()
        with open(os.path.join(self.d.name, "config.yml"), "w", encoding="utf-8") as fh:
            fh.write("boards:\n" + ("  opleht:\n    terms_acknowledged: true\n" if acknowledged else ""))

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
                m.cmd_list(argparse.Namespace(limit=None))
        self.assertEqual((e.exception.code, sent), (m._refusal.EXIT_REFUSED, []))
        self.assertIn("boards.opleht.terms_acknowledged: true", err.getvalue())
        self.assertIn("sisu kraapimist", err.getvalue())

    def test_the_list_stops_before_its_reader_is_even_called(self):
        m = load()
        called = []
        with Workspace(False), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.cmd_list(argparse.Namespace(limit=None), get=lambda url: called.append(url) or (200, ""))
        self.assertEqual((e.exception.code, called), (m._refusal.EXIT_REFUSED, []))

    def test_the_fetch_asks_the_rules_and_sends_nothing_when_they_refuse(self):
        m = load()
        sent = []
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with Workspace(True), mock.patch.object(m._gated, "urlopen", lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(L1)
        self.assertEqual((e.exception.code, sent), (m.EXIT_REFUSED, []))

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
            m.gate(L2)
        self.assertEqual(asked, [("www.opleht.ee", "/tookuulutused/page/2/")])


class TheList(unittest.TestCase):

    def test_pages_are_followed_while_the_next_is_linked(self):
        m = load()
        code, rows, err, asked = run(m, {L1: page([post("a-kool"), post("b-kool")], 3, nxt=2),
                                         L2: page([post("c-kool")], 3)})
        self.assertIsNone(code, err)
        self.assertEqual(asked, [L1, L2])
        self.assertEqual([r["id"] for r in rows], ["a-kool", "b-kool", "c-kool"])
        self.assertIn("3 post(s) read on 2 page(s), against the 3 the list states.", err)

    def test_a_record_carries_the_posts_fields(self):
        m = load()
        _code, rows, _err, _ = run(m, {L1: page([post("loksa-gumnaasium-6", school="Loksa &amp; Gümnaasium",
                                                      roles=("klassiõpetaja", "muusikaõpetaja"),
                                                      county=("Harjumaa", "Tartumaa"))], 1)})
        self.assertEqual(rows, [{"source": "opleht", "country": "EE", "ledger_id": "opleht:loksa-gumnaasium-6",
                                 "id": "loksa-gumnaasium-6", "url": "https://www.opleht.ee/work/loksa-gumnaasium-6/",
                                 "title": "klassiõpetaja, muusikaõpetaja", "employer": "Loksa & Gümnaasium",
                                 "place": "Harjumaa, Tartumaa", "posted": "2026-12-20"}])

    def test_a_post_naming_no_role_is_titled_by_its_school_and_absent_fields_are_none(self):
        m = load()
        _code, rows, _err, _ = run(m, {L1: page([post("x", school="Kool", roles=(), county=(), when=None)], 1)})
        self.assertEqual((rows[0]["title"], rows[0]["place"], rows[0]["posted"]), ("Kool", None, None))

    def test_a_block_that_does_not_read_is_counted_and_a_repeat_read_once(self):
        m = load()
        bad = '<div class="post-item amet-x"><h2>no link</h2></div>'
        code, rows, err, _ = run(m, {L1: page([post("a"), bad, post("a"), post("b")], 2)})
        self.assertIsNone(code, err)
        self.assertEqual([r["id"] for r in rows], ["a", "b"])
        self.assertIn("1 post block(s) did not read", err)

    def test_fewer_than_stated_is_partial_and_no_total_is_said(self):
        m = load()
        code, rows, err, _ = run(m, {L1: page([post("a")], 5)})
        self.assertEqual(code, m.EXIT_PARTIAL)
        code, rows, err, _ = run(m, {L1: page([post("a")], None)})
        self.assertIsNone(code, err)
        self.assertIn("the list stated no total", err)

    def test_the_seekers_side_or_a_broken_page_stops_the_run(self):
        m = load()
        code, _rows, err, _ = run(m, {L1: page([post("a")], 1, side="Otsin Tööd")})
        self.assertEqual(code, m.EXIT_BROKEN)
        self.assertIn("job-seekers' side is never read", err)
        self.assertEqual(run(m, {L1: (503, "")})[0], m.EXIT_BROKEN)
        code, _rows, err, _ = run(m, {L1: page([], 4)})
        self.assertEqual(code, m.EXIT_BROKEN)
        self.assertIn("no post read", err)
        code, rows, err, _ = run(m, {L1: page([], 0)})
        self.assertIsNone(code, err)
        code, _rows, err, _ = run(m, {L1: page([post("a")], 3, nxt=2), L2: (404, "")})
        self.assertEqual(code, m.EXIT_BROKEN)
        self.assertIn("page/2/: HTTP 404", err)

    def test_a_total_stated_on_page_one_still_counts_when_page_two_omits_it(self):
        m = load()
        code, rows, err, _ = run(m, {L1: page([post("a")], 3, nxt=2), L2: page([post("b")], None)})
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertIn("against the 3 the list states", err)

    def test_limit_prints_fewer_and_says_so(self):
        m = load()
        _code, rows, err, _ = run(m, {L1: page([post("a"), post("b")], 2)}, limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("(1 printed under --limit)", err)

    def test_the_walk_has_a_ceiling(self):
        m = load()
        m.MAX_PAGES = 2
        pages = {L1: page([post("a")], 99, nxt=2), L2: page([post("b")], 99, nxt=3)}
        code, _rows, _err, asked = run(m, pages)
        self.assertEqual(asked, [L1, L2])
        self.assertEqual(code, m.EXIT_PARTIAL)

    def test_only_the_list_pages_are_ever_asked(self):
        m = load()
        p = mock.patch.object(m._refusal, "stop", lambda r, host=None: None)
        p.start()
        self.addCleanup(p.stop)
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://www.opleht.ee/work/loksa-gumnaasium-6/", "https://www.opleht.ee/tookuulutused/page/1/",
                    "https://www.opleht.ee/tookuulutused/?joboffers=otsin-tood", "https://www.opleht.ee/kasutustingimused/",
                    "https://opleht.ee/tookuulutused/", "https://www.opleht.ee/tookuulutused/page/2"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)
        self.assertEqual(m.page_url(1), L1)
        self.assertEqual(m.page_url(12), "https://www.opleht.ee/tookuulutused/page/12/")
        self.assertTrue(m.PAGE_URL.fullmatch(m.page_url(12)))

    def test_a_refused_or_unread_rule_stops(self):
        m = load()
        p = mock.patch.object(m._refusal, "stop", lambda r, host=None: None)
        p.start()
        self.addCleanup(p.stop)
        for verdict, code in (({"allowed": False, "reason": "Disallow"}, m.EXIT_REFUSED),
                              ({"allowed": None, "reason": "unread"}, m.EXIT_UNKNOWN)):
            m.robots_allowed = lambda host, path, v=verdict: v
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.gate(L1)
            self.assertEqual(e.exception.code, code)


if __name__ == "__main__":
    unittest.main()
