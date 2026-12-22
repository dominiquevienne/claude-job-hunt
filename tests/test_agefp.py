"""`agefp.py` (#2681): invented pages in the board's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load(day=datetime.date(2026, 12, 21)):
    spec = importlib.util.spec_from_file_location("_t_agefp", os.path.join(SCRIPTS, "agefp.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: day
    return mod


B = "https://agefp.gw"
LIST = f"{B}/vagas-de-emprego/"


def card(lid, title="Anúncio de vaga", due="December 31, 2026", position="Técnico Inventado", link=True):
    date = (f'<div class="directorist-listing-card-date"><i class="directorist-icon-mask"></i>Prazo final : {due}</div>'
            if due is not None else "")
    url = (f'<div class="directorist-listing-card-url"><i></i><a target="_blank" rel="noopener" '
           f'href="https://apply.example/{lid}">https://apply.example/{lid}</a></div>' if link else "")
    return (f'<article class="directorist-listing-single directorist-listing-single--bg directorist-listing-card ">'
            f'<section class="directorist-listing-single__header"><figure class="directorist-listing-single__header__left">'
            f'<div class="directorist-thumb-listing-author"><a href="{B}/author-profile/x/directory/jobs/">'
            f'<img alt="Invented Author" src="x.png"></a></div></figure>'
            f'<header class="directorist-listing-single__header__title">'
            f'<h2 class="directorist-listing-title"><a href="{B}/directório/jobs/vaga-{lid}/">{title}</a></h2></header>'
            f'</section><section class="directorist-listing-single__content"><ul class="directorist-listing-single__info__list">'
            f'<div class="directorist-listing-card-radio"><i></i>Tipo de trabalho : Contract</div>'
            f'<div class="directorist-listing-card-text"><i></i>Posição aberta : {position}</div>'
            f'<div class="directorist-listing-card-select"><i></i>Bissau</div>'
            f'<li class="directorist-listing-card-address"><i></i>  Endereço :   Rua Inventada, Bissau, Guiné-Bissau</li>'
            f'{url}{date}</ul></section><footer class="directorist-listing-single__meta">'
            f'<button class="directorist-mark-as-favorite__btn directorist-fav_{lid}" data-listing_id="{lid}"></button>'
            f'</footer></article>')


def page(cards, total, links=()):
    pager = "".join(f'<a href="{B}/vagas-de-emprego/page/{n}/">{n}</a>' for n in links)
    return (f'<span class="directorist-header-found-title"><span>{total}</span> Itens Encontrados</span>'
            + "".join(f'<div class="directorist-col-4">{c}</div>' for c in cards) + pager)


class TheRecord(unittest.TestCase):
    def test_the_card_s_own_fields_and_never_its_author(self):
        r = load().record(card("11"))
        self.assertEqual(r, {"source": "agefp", "country": "GW", "ledger_id": "agefp:11", "id": "11",
                             "title": "Anúncio de vaga", "employer": None, "position": "Técnico Inventado",
                             "contract": "Contract", "place": "Bissau", "address": "Rua Inventada, Bissau, Guiné-Bissau",
                             "deadline": "2026-12-31", "deadline_raw": "December 31, 2026",
                             "apply_url": "https://apply.example/11", "url": f"{B}/directório/jobs/vaga-11/"})
        self.assertNotIn("Invented Author", json.dumps(r, ensure_ascii=False))

    def test_the_deadline_reads_in_english_portuguese_and_iso_and_nothing_else(self):
        d = load().deadline
        self.assertEqual([d("March 25, 2026"), d("25 de março de 2026"), d("2026-03-25")],
                         [datetime.date(2026, 3, 25)] * 3)
        self.assertEqual([d("Smarch 25, 2026"), d("February 30, 2026"), d(""), d(None)], [None] * 4)

    def test_no_title_or_no_id_cannot_be_named(self):
        m = load()
        self.assertIsNone(m.record(card("12", title=" ")))
        self.assertIsNone(m.record(card("13").replace('data-listing_id="13"', "")))


class ARun(unittest.TestCase):
    def run_list(self, pages, day=datetime.date(2026, 12, 21)):
        m = load(day)
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["id"] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_past_deadlines_are_counted_apart_today_and_undated_are_kept(self):
        cards = [card("1", due="March 17, 2026"), card("2", due="December 21, 2026"), card("3", due=None),
                 card("4", due="January 9, 2027")]
        ids, err, code, _ = self.run_list({LIST: (200, page(cards, 4))})
        self.assertEqual((ids, code), (["2", "3", "4"], 0))
        self.assertIn("3 emitted, 1 past their «Prazo final» (2026-12-21), 1 without one", err)

    def test_the_pages_the_list_links_are_read_lowest_first_once_and_the_total_is_met(self):
        p2, p3 = f"{LIST}page/2/", f"{LIST}page/3/"
        pages = {LIST: (200, page([card("1"), card("2")], 5, links=(2, 3))),
                 p2: (200, page([card("3"), card("1")], 5, links=(3,))),
                 p3: (200, page([card("4"), card("5")], 5, links=(2,)))}
        ids, _, code, asked = self.run_list(pages)
        self.assertEqual((ids, code, asked), (["1", "2", "3", "4", "5"], 0, [LIST, p2, p3]))

    def test_a_shortfall_against_the_stated_total_is_a_partial_run(self):
        self.assertEqual(self.run_list({LIST: (200, page([card("1")], 2))})[2], 6)

    def test_a_list_without_its_count_is_a_partial_run(self):
        self.assertEqual(self.run_list({LIST: (200, card("1"))})[2], 6)

    def test_an_unreadable_card_or_deadline_is_a_partial_run(self):
        self.assertEqual(self.run_list({LIST: (200, page([card("1"), card("2", title="")], 1))})[2], 6)
        ids, _, code, _ = self.run_list({LIST: (200, page([card("1", due="soon")], 1))})
        self.assertEqual((ids, code), (["1"], 6))

    def test_an_http_error_is_a_partial_run(self):
        self.assertEqual(self.run_list({LIST: (503, "")})[2], 6)


class TheRequest(unittest.TestCase):
    def test_another_host_a_path_outside_the_list_or_a_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/vagas-de-emprego/", f"{B}/directório/jobs/vaga-1/", f"{B}/wp-json/",
                    "http://agefp.gw/vagas-de-emprego/", f"{LIST}?add-to-cart=1"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
