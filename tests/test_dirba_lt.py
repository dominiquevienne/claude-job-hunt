"""dirba_lt.py reads Dirba.lt's job list page by page, off by default, under Claude-User only (#2294).

Shape read 2026-12-23 (Q56: 60 cards a page, `/siulo-darba/p,N`, 17 pages, no total stated, JSON-LD ItemList per
page); cards below are INVENTED.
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


def load():
    spec = importlib.util.spec_from_file_location("_t2294_dl", os.path.join(SCRIPTS, "dirba_lt.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(i, title=None, emp="Pavyzdys, UAB", place="Kaunas", vip=None, link=True):
    title = f"Vadybininkas {i}" if title is None else title
    cls = "job-card" + (f" job-card--vip-{vip}" if vip else "")
    head = (f'<h3 class="job-card__title"><a href="https://www.dirba.lt/vadybininkas-{i}-{i}.html">{title}</a></h3>' if link
            else f'<h3 class="job-card__title"><span>{title}</span></h3>')
    company = f'<div class="job-card__company">{emp}</div>' if emp is not None else ""
    return (f'<div class="{cls}"> <div class="job-card__content"> {head} {company} <div class="job-card__meta">'
            f'<span class="job-card__salary">1 500 EUR/mėn. <em>prieš mokesčius</em></span> '
            f'<span class="job-card__location"><svg><path/></svg> {place}</span> '
            f'<span class="job-card__type">Pilna darbo diena</span></div></div>'
            f'<div class="job-card__right"><time class="job-card__date">Prieš 2 d.</time></div></div>')


def page(n_page, *cards_, items=None, last=17, end=False):
    items = len(cards_) if items is None else items
    nxt = "" if end else f'<link rel="next" href="{M.page_url(n_page + 1)}" />'
    pager = "".join(f'<a href="siulo-darba/p,{k}" class="listing-pagination__page">{k}</a>' for k in (2, 3, last))
    return 200, (f'<html><head><script type="application/ld+json">{{"@type":"CollectionPage","mainEntity":'
                 f'{{"@type":"ItemList","numberOfItems":{items},"itemListElement":[]}}}}</script>{nxt}</head><body>'
                 f'{"".join(cards_)}<nav class="listing-pagination">{pager}</nav></body></html>')


def run(pages, max_pages=25, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(pages=max_pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


P1, P2, P3 = M.LIST, M.page_url(2), M.page_url(3)


class OffByDefault(unittest.TestCase):

    def test_nothing_leaves_before_the_answer(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(False, "x: off")), \
                mock.patch.object(M, "robots_allowed", side_effect=lambda *a, **k: sent.append(a)), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.fetch(M.LIST)
        self.assertEqual((e.exception.code, sent), (7, []))


class UnderClaudeUserOnly(unittest.TestCase):

    def test_the_rules_are_asked_for_claude_user_and_the_request_says_so(self):
        asked, sent = [], []

        class R:
            def getcode(self):
                return 200

            def read(self):
                return b"<html></html>"

            headers = {}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                mock.patch.object(M, "robots_allowed",
                                  side_effect=lambda h, p, **k: asked.append((h, p, k)) or {"allowed": True, "reason": "s"}), \
                mock.patch.object(M._PACE, "wait", return_value=None), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda req, **k: sent.append(req) or R()):
            M.fetch(P2)
        self.assertEqual(asked, [("www.dirba.lt", "/siulo-darba/p,2", {"agents": ("claude-user",)})])
        ua = sent[0].get_header("User-agent")
        self.assertIn("Claude-User", ua)
        self.assertNotIn("ClaudeBot", ua)


class Parts(unittest.TestCase):

    def test_only_list_pages_are_asked(self):
        self.assertEqual((P1, P2, P3), ("https://www.dirba.lt/siulo-darba", "https://www.dirba.lt/siulo-darba/p,2",
                                        "https://www.dirba.lt/siulo-darba/p,3"))
        for good in (P1, P2, M.page_url(17)):
            self.assertTrue(M.is_list(good), good)
        for bad in (M.LIST + "/p,1", M.LIST + "/p,0", M.LIST + "/p,2?x=1", M.LIST + "/", M.LIST + "-pagegiuose",
                    "https://www.dirba.lt/x-1.html", "http://www.dirba.lt/siulo-darba", ""):
            self.assertFalse(M.is_list(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch(M.LIST + "/p,2?x=1")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                    mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.gate(P2)
            self.assertEqual(e.exception.code, code)

    def test_the_counts_the_arrow_and_the_country(self):
        _, b = page(1, card(1), items=60, last=17)
        self.assertEqual((M.on_page(b), M.last_page(b), M.has_next(b, 1), M.has_next(b, 2)), (60, 17, True, False))
        self.assertEqual((M.on_page("<p>60</p>"), M.last_page("")), (None, None))
        self.assertEqual([M.country_of(p) for p in ("Kaunas", "Vilniaus raj., Skaidiškės", "Belgija", "Švedija",
                                                     "Norvegija", "Darbas užsienyje", "", None)],
                         ["LT", "LT", None, None, None, None, None, None])


class List(unittest.TestCase):

    def test_the_record_and_the_end_of_the_pager(self):
        code, rows, err, asked = run({P1: page(1, card(1, vip=5), card(2, emp=None)),
                                      P2: page(2, card(3, place="Belgija"), end=True)})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2", "3"], [P1, P2]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["salary"], r["contract"],
                          r["age"], r["vip"], r["country"]),
                         ("dirba-lt:1", "https://www.dirba.lt/vadybininkas-1-1.html", "Vadybininkas 1", "Pavyzdys, UAB",
                          "Kaunas", "1 500 EUR/mėn. prieš mokesčius", "Pilna darbo diena", "Prieš 2 d.", 5, "LT"))
        self.assertEqual((rows[1]["employer"], rows[1]["vip"], rows[2]["country"]), (None, None, None))
        self.assertIn("3 advert(s) read on 2 page(s) against a pager of 17 page(s) (the site states no total), "
                      "stopped at the end of the pager", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_a_page_of_cards_already_read_ends(self):
        code, rows, err, asked = run({P1: page(1, card(1)), P2: page(2, card(1))})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("stopped at a page with no card not already read", err)
        code, rows, err, asked = run({P1: page(1, card(1)), P2: page(2)})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))

    def test_the_page_bound_stops(self):
        code, rows, err, asked = run({P1: page(1, card(1)), P2: page(2, card(2))}, max_pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at --pages 2", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card(5, title=" "), card(6, place=""), card(7, link=False)):
            code, rows, err, _ = run({P1: page(1, card(1), bad, end=True)})
            self.assertEqual((code, len(rows)), (6, 1), bad[:200])
            self.assertIn("1 card(s) did not read", err)

    def test_a_card_the_itemlist_names_but_the_page_lacks_is_partial(self):
        code, rows, err, _ = run({P1: page(1, card(1), card(2), items=3, end=True)})
        self.assertEqual((code, len(rows)), (6, 2))
        self.assertIn("1 card(s) named by the pages' own ItemList were not found", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((403, ""), "HTTP 403"),
                          ((200, "<html>Just a moment</html>"), "no card")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run({P1: page(1, card(1), card(2), end=True)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
