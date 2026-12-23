"""thaijob.py: the vacancies of ThaiJob, OFF BY DEFAULT (#2193).

Read ONCE under Q56 on 2026-12-22 (11:55:04–11:55:33Z): `/search.php` and its page 2 held 20
`div.item` each, «ตำแหน่งว่าง 529 ตำแหน่ง» on both, dated «22 ธ.ค. 69» back to «18 ธ.ค. 69».
The terms (9) name web spiders and data collection. Pages below are INVENTED in that shape.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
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

L1 = "https://www.thaijob.com/search.php"
Q = "?q=&s_jobtype=&s_province=&s_keyword=&s_amphur=&s_jobgr=&s_bns=&page="
TODAY = datetime.date(2026, 12, 22)


def url(n):
    return L1 if n == 1 else f"{L1}{Q}{n}"


def ad(jid, title="ช่างไฟฟ้า", employer="บริษัท ตัวอย่าง จำกัด", when="22 ธ.ค. 69", place="นนทบุรี</a> , บางบัวทอง"):
    t = (f'<h3 class="title"> <a href="https://www.thaijob.com/job/{jid}">{title}</a> </h3>' if jid else "")
    e = f'<a class="co" href="https://www.thaijob.com/company/1">{employer}</a>' if employer else ""
    w = f'<p class="date">{when}</p>' if when else ""
    p = f'<div class="loc"><a href="https://www.thaijob.com/nonthaburi" style="x">{place} </div>' if place else ""
    return (f'<div class="item" onclick="x"> <section class="logo-wrapper"></section> <div class="item-content">'
            f'{t} {e} {w} {p} </div></div>')


def page(items, stated=529, nxt=None):
    count = f'<span>ตำแหน่งว่าง {stated:,} ตำแหน่ง</span>' if stated is not None else ""
    pager = f'<a href="/search.php{Q}{nxt}">{nxt}</a>' if nxt else ""
    return 200, f'<html><body>{count}{"".join(items)}{pager}</body></html>'


def load():
    spec = importlib.util.spec_from_file_location("_t2193_thaijob", os.path.join(SCRIPTS, "thaijob.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(m, pages, limit=None, days=60):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
            mock.patch.object(m._refusal, "stop", lambda r, host=None: None):
        try:
            m.cmd_list(argparse.Namespace(limit=limit, days=days), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


class Workspace:
    def __init__(self, acknowledged):
        self.d = tempfile.TemporaryDirectory()
        with open(os.path.join(self.d.name, "config.yml"), "w", encoding="utf-8") as fh:
            fh.write("boards:\n" + ("  thaijob:\n    terms_acknowledged: true\n" if acknowledged else ""))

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
                m.cmd_list(argparse.Namespace(limit=None, days=60))
        self.assertEqual((e.exception.code, sent), (m._refusal.EXIT_REFUSED, []))
        self.assertIn("boards.thaijob.terms_acknowledged: true", err.getvalue())
        self.assertIn("เว็บสไปเบอร์", err.getvalue())

    def test_the_list_stops_before_its_reader_is_even_called(self):
        m = load()
        called = []
        with Workspace(False), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.cmd_list(argparse.Namespace(limit=None, days=60), get=lambda u: called.append(u) or (200, ""))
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
        self.assertEqual(asked, [("www.thaijob.com", "/search.php" + Q + "2")])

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

    def test_a_record_carries_the_adverts_fields(self):
        m = load()
        code, rows, err, _ = run(m, {L1: page([ad("23549")])})
        self.assertEqual(code, 0)
        self.assertEqual(rows, [{
            "source": "thaijob", "country": "TH", "ledger_id": "thaijob:23549", "id": "23549",
            "url": "https://www.thaijob.com/job/23549", "title": "ช่างไฟฟ้า",
            "employer": "บริษัท ตัวอย่าง จำกัด", "place": "นนทบุรี, บางบัวทอง", "posted": "2026-12-22"}])
        self.assertIn("1 advert(s) of the last 60 days (since 2026-10-23) read on 1 page(s); the list states 529", err)

    def test_the_verified_badge_is_not_part_of_the_employer(self):
        m = load()
        _, rows, _, _ = run(m, {L1: page([ad("1", employer="ผู้ประกอบการยืนยันตัวตนแล้ว บริษัท พี จำกัด")])})
        self.assertEqual(rows[0]["employer"], "บริษัท พี จำกัด")

    def test_absent_employer_or_place_is_none(self):
        m = load()
        _, rows, _, _ = run(m, {L1: page([ad("1", employer=None, place=None)])})
        self.assertEqual((rows[0]["employer"], rows[0]["place"]), (None, None))

    def test_thai_days_read_in_every_month_and_the_buddhist_year(self):
        m = load()
        for when, iso in (("1 ม.ค. 69", "2026-01-01"), ("29 ก.พ. 67", "2024-02-29"), ("15 มิ.ย. 70", "2027-06-15"),
                          ("31 ธ.ค. 69", "2026-12-31")):
            with self.subTest(when=when):
                _, rows, _, _ = run(m, {L1: page([ad("1", when=when)])}, days=10000)
                self.assertEqual(rows[0]["posted"], iso)

    def test_an_advert_without_address_title_or_a_readable_day_is_counted_and_partial(self):
        m = load()
        for bad in (ad(None), ad("2", title=""), ad("3", when=None), ad("4", when="22 Dec 69"), ad("5", when="31 ก.พ. 69")):
            with self.subTest(bad=bad[60:140]):
                code, rows, err, _ = run(m, {L1: page([ad("1"), bad])})
                self.assertEqual(code, m.EXIT_PARTIAL)
                self.assertEqual([r["id"] for r in rows], ["1"])
                self.assertIn("1 advert(s) did not read", err)

    def test_older_adverts_are_set_aside_and_counted(self):
        m = load()
        code, rows, err, _ = run(m, {L1: page([ad("1"), ad("2", when="1 ส.ค. 69")])})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["1"]))
        self.assertIn("1 older advert(s) set aside", err)

    def test_the_walk_follows_the_pages_and_stops_at_the_first_all_old_page(self):
        m = load()
        old = "1 ส.ค. 69"
        code, rows, err, asked = run(m, {url(1): page([ad("1")], nxt=2), url(2): page([ad("2", when=old), ad("3")], nxt=3),
                                         url(3): page([ad("4", when=old)], nxt=4)})
        self.assertEqual((code, asked), (0, [url(1), url(2), url(3)]))
        self.assertEqual([r["id"] for r in rows], ["1", "3"])
        self.assertIn("2 older advert(s) set aside", err)

    def test_days_moves_the_window(self):
        m = load()
        _, rows, err, asked = run(m, {url(1): page([ad("1", when="20 ธ.ค. 69")], nxt=2), url(2): page([ad("2")])}, days=1)
        self.assertEqual((asked, rows), ([url(1)], []))
        self.assertIn("since 2026-12-21", err)

    def test_the_walk_ends_without_a_next_link_or_on_an_empty_page(self):
        m = load()
        _, _, _, asked = run(m, {url(1): page([ad("1")])})
        self.assertEqual(asked, [url(1)])
        code, rows, _, asked = run(m, {url(1): page([ad("1")], nxt=2), url(2): page([])})
        self.assertEqual((code, asked, len(rows)), (0, [url(1), url(2)], 1))

    def test_a_repeat_is_read_once(self):
        m = load()
        _, rows, _, _ = run(m, {url(1): page([ad("1")], nxt=2), url(2): page([ad("1")])})
        self.assertEqual(len(rows), 1)

    def test_a_count_stated_on_page_one_is_kept_when_page_two_omits_it(self):
        m = load()
        _, _, err, _ = run(m, {url(1): page([ad("1")], stated=7, nxt=2), url(2): page([ad("2")], stated=None)})
        self.assertIn("the list states 7", err)

    def test_a_first_page_without_a_count_or_without_adverts_stops_the_run(self):
        m = load()
        for body, said in ((page([ad("1")], stated=None), "no stated count"), (page([]), "shows no advert"),
                           ((503, ""), "HTTP 503")):
            with self.subTest(said=said):
                code, rows, err, _ = run(m, {L1: body})
                self.assertEqual((code, rows), (m.EXIT_BROKEN, []))
                self.assertIn(said, err)

    def test_limit_prints_fewer_and_says_so(self):
        m = load()
        _, rows, err, _ = run(m, {L1: page([ad("1"), ad("2")])}, limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("2 advert(s)", err)
        self.assertIn("(1 printed under --limit)", err)

    def test_the_page_bound_is_said_and_partial(self):
        m = load()
        pages = {url(n): page([ad(str(n))], nxt=n + 1) for n in range(1, 5)}
        with mock.patch.object(m, "MAX_PAGES", 3):
            code, _, err, asked = run(m, pages)
        self.assertEqual((code, asked), (m.EXIT_PARTIAL, [url(1), url(2), url(3)]))
        self.assertIn("3-page bound", err)

    def test_only_the_list_pages_are_ever_asked(self):
        m = load()
        for bad in ("https://www.thaijob.com/job/1", L1 + Q + "1", L1 + Q + "100", L1 + "?page=2",
                    L1 + Q + "2&x=1", "https://evil.example/search.php"):
            with self.subTest(bad=bad), mock.patch.object(m, "gate", side_effect=AssertionError("gated")), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(bad)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED)
        for n in (1, 2, 9, 10, 27, 60):
            self.assertTrue(m.PAGE_URL.fullmatch(m.page_url(n)), n)


if __name__ == "__main__":
    unittest.main()
