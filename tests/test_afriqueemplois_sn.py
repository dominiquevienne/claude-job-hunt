"""`afriqueemplois_sn.py` (#2619): an invented page in the form the one read of 2026-12-20 showed. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_afriqueemplois_sn", os.path.join(SCRIPTS, "afriqueemplois_sn.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://afriqueemplois.com"


def card(pid, title, level="Niveau BAC+5", date="08 janv. 2027", exclusive=False):
    crown = ('<div class="absolute top-3 right-3 z-10"><div class="bg-amber-500"><i data-lucide="crown" class="w-3 h-3"></i> EXCLUSIF </div></div>'
             if exclusive else "")
    when = (f'<i data-lucide="calendar" class="w-4 h-4 mr-1"></i> {date} </span>' if date
            else '<i data-lucide="calendar" class="w-4 h-4 mr-1"></i> <span class="text-orange-500">Non spécifié</span> </span>')
    return (f'<article class="bg-white rounded-2xl">{crown}<a href="{B}/sn/post/{pid}" class="flex"> <div class="flex-1 p-5"> '
            f'<div class="flex flex-wrap">' + ('<span class="inline-flex items-center sm:hidden"><i data-lucide="crown"></i> EXCLUSIF </span>' if exclusive else "")
            + f'<span class="inline-flex items-center px-2.5"> {level} </span> </div> <h3 class="text-lg"> {title} </h3> '
            f'<div class="flex"><div class="flex"><span class="flex items-center"> {when} <span class="flex items-center">'
            f'<i data-lucide="message-circle"></i> 0 </span></div></div></div></a></article>')


REVIEW = ('<article class="rv-card"><div class="rv-row"><span class="rv-stars">★★★★★</span></div><p class="rv-copy">Invented praise.</p>'
          '<div class="rv-author"><strong>Invented Reviewer</strong> · Nowhere <p class="rv-meta">Candidat · 01/01/2099</p></div></article>')


def page(*cards_, stated="1102", cats=("16", "14")):
    links = "".join(f'<a href="{B}/sn/category/{c}">Niveau {c}</a>' for c in cats)
    return (f'<html><head><script>var x = {{"t":"9 offres d\\u0027emploi"}};</script></head><body>{links}'
            f'<h2>Offres d\'emploi</h2><span>{stated} offres</span><div id="posts-container">' + "".join(cards_) + REVIEW + "</div></body></html>")


class TheCards(unittest.TestCase):
    def test_a_card_reads_its_title_level_deadline_and_exclusive_mark_and_a_review_is_never_read(self):
        got = load().cards(page(card("1", "Invented Co recrute un(e) Comptable", exclusive=True),
                                card("2", "Autre poste inventé", level="Non Précisé", date=None)))
        self.assertEqual(got, [
            {"source": "afriqueemplois-sn", "country": "SN", "ledger_id": "afriqueemplois-sn:1", "id": "1", "url": f"{B}/sn/post/1",
             "title": "Invented Co recrute un(e) Comptable", "level": "Niveau BAC+5", "deadline": "2027-01-08", "exclusive": True, "language": "fr"},
            {"source": "afriqueemplois-sn", "country": "SN", "ledger_id": "afriqueemplois-sn:2", "id": "2", "url": f"{B}/sn/post/2",
             "title": "Autre poste inventé", "level": "Non Précisé", "deadline": None, "exclusive": False, "language": "fr"}])
        self.assertNotIn("Invented Reviewer", json.dumps(got))

    def test_the_stated_count_is_the_page_s_not_a_script_s(self):
        self.assertEqual(load().stated(page(card("1", "x"))), 1102)


class ARun(unittest.TestCase):
    def run_list(self, pages, *extra):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", *extra])
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_front_then_the_category_pages_it_links_merged_and_the_shortfall_said(self):
        pages = {f"{B}/sn": (200, page(card("1", "a", exclusive=True), card("2", "b"))),
                 f"{B}/sn/category/16": (200, page(card("2", "b"), card("3", "c"))),
                 f"{B}/sn/category/14": (200, page(card("4", "d", exclusive=True)))}
        got, err, code, asked = self.run_list(pages)
        self.assertEqual(([r["id"] for r in got], code), (["1", "2", "3", "4"], 0))
        self.assertEqual(asked, [f"{B}/sn", f"{B}/sn/category/16", f"{B}/sn/category/14"])
        self.assertEqual([r.get("category_page") for r in got], [None, None, "16", "14"])
        self.assertIn("4 emitted from 3 page(s) (2 marked «EXCLUSIF», never opened), the site states 1 102 — 1 098 short", err)

    def test_a_front_without_its_count_or_its_cards_is_a_changed_template_not_an_empty_market(self):
        for body in (page(card("1", "a"), stated=""), page()):
            got, err, code, asked = self.run_list({f"{B}/sn": (200, body)})
            self.assertEqual((got, code), ([], 6))
            self.assertIn("the template changed", err)

    def test_a_category_page_that_fails_makes_the_run_partial(self):
        got, err, code, asked = self.run_list({f"{B}/sn": (200, page(card("1", "a"), cats=("16",)))})
        self.assertEqual(code, 6)
        self.assertIn("/sn/category/16: HTTP 404", err)

    def test_limit_stops_before_the_category_pages(self):
        got, err, code, asked = self.run_list({f"{B}/sn": (200, page(card("1", "a"), card("2", "b")))}, "--limit", "1")
        self.assertEqual(([r["id"] for r in got], asked), (["1"], [f"{B}/sn"]))


class WhatIsNeverSent(unittest.TestCase):
    def test_only_the_front_and_its_category_pages_and_never_the_api(self):
        m = load()
        m.gate = lambda url: self.fail(f"{url} reached the gate: the path guard must stop it first")
        for url in (f"{B}/sn/post/1", f"{B}/api/load-more?page=2", f"{B}/", "https://emploisenegal.sn/"):
            with self.subTest(url), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.request(url)
            self.assertEqual(e.exception.code, 7)

    def test_the_written_refusal_is_asked_before_anything_is_sent(self):
        m = load()

        class Stopped(Exception):
            pass
        seen = []
        m._refusal = type("R", (), {"stop": staticmethod(lambda r: (seen.append(r["board"]), (_ for _ in ()).throw(Stopped()))[1])})
        m._gated = type("G", (), {"urlopen": staticmethod(lambda *a, **k: self.fail("sent"))})
        with self.assertRaises(Stopped):
            m.request(f"{B}/sn")
        self.assertEqual(seen, ["afriqueemplois-sn"])


if __name__ == "__main__":
    unittest.main()
