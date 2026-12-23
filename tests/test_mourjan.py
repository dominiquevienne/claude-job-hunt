"""`mourjan.py` (#2505): invented adverts in the form `/ye/jobs/vacancies/` serves (2026-12-23). No network."""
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
B = "https://www.mourjan.com"
L = B + "/ye/jobs/vacancies/"


def load():
    spec = importlib.util.spec_from_file_location("_t2505_mourjan", os.path.join(SCRIPTS, "mourjan.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ad(wid, title, category="drivers", place="aden", when="2026-12-20T10:00:00Z", snippet="call 700 000 000"):
    return ('<article class="al" data-uid="1%s"><div class="widget" id="%s"><div dir="auto" class="content ar"><h3>'
            '<a class="link card-stretch" href="/ye/%s/%s/vacancies/%s/"><span class="title-clamp">%s</span></a></h3>'
            '<p class="ad-snippet">%s</p></div><div class=ad-meta><time datetime="%s">x</time></div></div>'
            '<div class="tail"><ul><li><a href="/ye/%s/vacancies/">y</a></li></ul></div></article>'
            % (wid, wid, place, category, wid, title, snippet, when, category))


def partnership(wid):
    return ('<article class="al" data-uid="9"><div class="widget" id="%s"><div class="content ar"><p class="ad-snippet">'
            'invest</p></div><div class=ad-meta><time datetime="2026-11-15T06:27:53Z">x</time></div></div>'
            '<div class="tail"><ul><li><a href="/ye/partnership/vacancies/">z</a></li></ul></div></article>' % wid)


def page(arts, stated, nxt=None):
    return ('<header>x</header><ul><li><span><img class=se src=a.svg><b>فرص عمل<small>&nbsp;(%d)</small></b></span>'
            '</li></ul>%s%s' % (stated, "".join(arts), '<a href="/ye/jobs/vacancies/%d/">2</a>' % nxt if nxt else ""))


class ARun(unittest.TestCase):
    def run_list(self, pages, n=5):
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
        return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, sent

    def test_the_offers_are_emitted_and_a_partnership_counted_apart(self):
        recs, err, code, sent = self.run_list({L: page([ad("31", "سائق"), ad("32", "محاسب", "accounting", "sanaa"),
                                                        partnership("33")], 3)})
        self.assertEqual(code, 0, err)
        self.assertEqual([r["ledger_id"] for r in recs], ["mourjan:31", "mourjan:32"])
        self.assertEqual(recs[1], {"source": "mourjan", "country": "YE", "ledger_id": "mourjan:32", "id": "32",
                                   "url": B + "/ye/sanaa/accounting/vacancies/32/", "title": "محاسب",
                                   "place": "sanaa", "category": "accounting", "posted": "2026-12-20"})
        self.assertIn("1 partnership", err)
        self.assertEqual(sent, [L])

    def test_no_snippet_and_no_account_number_leave_the_page(self):
        recs, _err, _code, _sent = self.run_list({L: page([ad("41", "عامل")], 1)})
        self.assertNotIn("700 000 000", json.dumps(recs, ensure_ascii=False))
        self.assertNotIn("141", json.dumps(recs))

    def test_the_second_page_is_read_from_its_link_and_a_short_read_is_partial(self):
        recs, err, code, sent = self.run_list({L: page([ad("51", "أ")], 3, nxt=2), L + "2/": page([ad("52", "ب")], 3)})
        self.assertEqual(sent, [L, L + "2/"])
        self.assertEqual(len(recs), 2)
        self.assertEqual(code, 6, err)
        self.assertIn("1 NOT READ", err)

    def test_the_address_guard_refuses_cvs_searches_and_adverts(self):
        m = load()
        for url in (L, L + "2/"):
            self.assertTrue(m.addressed(url), url)
        for url in (B + "/ye/jobs/seeking-work/", L + "?q=x", B + "/ye/sanaa/drivers/vacancies/31/",
                    "http://www.mourjan.com/ye/jobs/vacancies/", B + "/api/ye/jobs"):
            self.assertFalse(m.addressed(url), url)


if __name__ == "__main__":
    unittest.main()
