"""wanted.py reads the first 20 cards of Wanted's /wdlist, a sample, off by default (#1473).

Shape read 2026-12-24 (Q56: 20 server-rendered cards, no count, no pager; the rest loads from /api/, refused in writing);
cards below are INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t1473_wt", os.path.join(SCRIPTS, "wanted.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(pid, title="백엔드 개발자", company="원티드랩", where="서울 송파구 · 경력 3-7년", kind="regular", reward="합격보상금 100만원",
         href=None, attrs=True):
    a = (f'data-job-category-id="518" data-company-id="79" data-company-name="{company}" data-position-id="{pid}" '
         f'data-position-name="{title}" data-kind="add" data-position-employment-type="{kind}"') if attrs else ""
    r = f'<div class="MKiT4W_JobCard__thumb__reward"><span class="MKiT4W_JobCard__thumb__reward__text montage-pxo8bh">{reward}</span></div>' if reward else ""
    w = f'<span class="_6IBPeG_CompanyNameWithLocationPeriod__location montage-1err02v">{where}</span>' if where is not None else ""
    return (f'<li class="montage-0"><div data-cy="job-card" class="MKiT4W_JobCard"><a href="/wd/{href or pid}">'
            f'<div class="MKiT4W_JobCard__thumb">{r}<button type="button" {a}><svg/></button></div>'
            f'<div class="MKiT4W_JobCard__body montage-51juc9"><span class="MKiT4W_JobCard__body__position montage-1prdyft">{title}</span>'
            f'<span class="_6IBPeG_CompanyNameWithLocationPeriod__company montage-1err02v">{company}</span>{w}</div></a></div></li>')


def page(*cards_):
    return 200, f'<ul data-cy="job-list" class="montage-4ddjrr">{"".join(cards_)}</ul>'


def run(got, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return got
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


ON = (True, "x: on")


class OffByDefault(unittest.TestCase):

    def test_nothing_leaves_before_the_answer(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(False, "x: off")), \
                mock.patch.object(M, "robots_allowed", side_effect=lambda *a, **k: sent.append(a)), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.fetch(M.LIST)
        self.assertEqual((e.exception.code, sent), (7, []))


class Parts(unittest.TestCase):

    def test_api_and_search_are_never_sent_even_when_acknowledged_and_allowed(self):
        """The pilot's condition of 2026-12-24: a test pins both refusals."""
        for url in ("https://www.wanted.co.kr/api/v4/jobs?offset=20", "https://www.wanted.co.kr/api/chaos/navigation/v1/results",
                    "https://www.wanted.co.kr/search", "https://www.wanted.co.kr/search?query=python"):
            sent = []
            with mock.patch.object(M._refusal, "answer", return_value=ON), \
                    mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                    mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                    contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
                M.fetch(url)
            self.assertEqual((e.exception.code, sent), (7, []), url)
            self.assertIn("refused in writing by robots.txt", err.getvalue())
        self.assertFalse(M.never(M.LIST))
        self.assertTrue(M.never("https://www.wanted.co.kr/searchlight"))   # `Disallow: /search` is a prefix, as robots reads it
        self.assertFalse(M.never("https://www.wanted.co.kr/apis"))           # `/api/` is not

    def test_only_wdlist_is_asked(self):
        for url in (M.LIST + "?offset=20", M.LIST + "/518", "https://www.wanted.co.kr/wd/404715", "https://wanted.co.kr/wdlist",
                    "http://www.wanted.co.kr/wdlist"):
            sent = []
            with mock.patch.object(M._refusal, "answer", return_value=ON), \
                    mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                    mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.fetch(url)
            self.assertEqual((e.exception.code, sent), (7, []), url)

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(M._refusal, "answer", return_value=ON), \
                    mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.gate(M.LIST)
            self.assertEqual(e.exception.code, code)


class Cards(unittest.TestCase):

    def test_the_record(self):
        (i, r), = M.cards(page(card("404715"))[1])
        self.assertEqual(r, {"source": "wanted", "ledger_id": "wanted:404715", "id": "404715",
                             "url": "https://www.wanted.co.kr/wd/404715", "title": "백엔드 개발자", "employer": "원티드랩",
                             "company_id": "79", "category_id": "518", "employment_type": "regular", "place": "서울 송파구",
                             "experience": "경력 3-7년", "reward": "합격보상금 100만원", "country": "KR"})

    def test_without_the_attributes_the_spans_still_read(self):
        (_, r), = M.cards(page(card("7", attrs=False))[1])
        self.assertIsNone(r)     # the position id is the attribute; a card without it is not trusted
        (_, r), = M.cards(page(card("8", reward=None, where="서울"))[1])
        self.assertEqual((r["reward"], r["place"], r["experience"]), (None, "서울", None))
        (_, r), = M.cards(page(card("9", where=None))[1])
        self.assertEqual((r["place"], r["experience"]), (None, None))

    def test_an_empty_name_attribute_falls_back_to_the_visible_text(self):
        b = page(card("5"))[1].replace('data-position-name="백엔드 개발자"', 'data-position-name=""').replace(
            'data-company-name="원티드랩"', 'data-company-name=""')
        (_, r), = M.cards(b)
        self.assertEqual((r["title"], r["employer"]), ("백엔드 개발자", "원티드랩"))

    def test_an_id_that_disagrees_with_its_address_is_not_read(self):
        (i, r), = M.cards(page(card("1", href="2"))[1])
        self.assertEqual((i, r), ("2", None))

    def test_a_card_without_title_or_employer(self):
        for bad in (card("3", title=""), card("4", company="")):
            (_, r), = M.cards(page(bad)[1])
            self.assertIsNone(r)


class List(unittest.TestCase):

    def test_every_run_says_it_read_the_first_of_a_list_it_cannot_page(self):
        code, rows, err, asked = run(page(card("1"), card("2"), card("1")))
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2"], [M.LIST]))
        self.assertIn("2 advert(s): the first 3 of a list it can't page — the rest loads from /api/, which robots.txt refuses", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(rows[0][k], k)

    def test_a_card_that_does_not_read_is_partial(self):
        code, rows, err, _ = run(page(card("1"), card("2", title="")))
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((403, ""), "HTTP 403"), ((200, "<html></html>"), "no job card")):
            code, rows, err, _ = run(got)
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run(page(card("1"), card("2")), limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
