"""pracaby.py: Praca.by's vacancy sitemap, then the newest cards' JobPosting (#1783). OFF by default (§ 7.7).

Shapes measured 2026-12-23 (sitemap 9 634 cards, one card page); the values below are INVENTED in those shapes.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import gzip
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
    spec = importlib.util.spec_from_file_location("_t1783_pracaby", os.path.join(SCRIPTS, "pracaby.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


P = load()


def sitemap(*cards, other=(), packed=True):
    urls = "".join(f"<url><loc>https://praca.by/vacancy/{i}/</loc><lastmod>{lm}</lastmod></url>" for i, lm in cards)
    urls += "".join(f"<url><loc>{u}</loc><lastmod>2026-12-23</lastmod></url>" for u in other)
    x = f'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'.encode()
    return gzip.compress(x) if packed else x


def page(i, title=None, closes="2027-03-23T18:09:05+03:00", salary=True):
    jp = {"@type": "JobPosting", "@id": f"https://praca.by/vacancy/{i}/", "title": f"Продавец {i}" if title is None else title,
          "description": "<p>never kept</p>", "datePosted": "2026-12-23T18:09:05+03:00", "validThrough": closes,
          "hiringOrganization": {"@id": "https://praca.by/organization/1#organization"},
          "jobLocation": {"@type": "Place", "address": {"addressCountry": "BY", "addressLocality": "Барановичи",
                                                        "addressRegion": "Брестская область"}},
          "employmentType": ["FULL_TIME"]}
    if salary:
        jp["baseSalary"] = {"@type": "MonetaryAmount", "currency": "BYN",
                            "value": {"@type": "QuantitativeValue", "unitText": "MONTH", "minValue": 1000, "maxValue": 1280}}
    g = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": "https://praca.by/organization/1#organization", "name": "ОАО &quot;Книга&quot;"}, jp]}
    return f'<script type="application/ld+json">\n    //<!--\n    {json.dumps(g, ensure_ascii=False)}\n    //-->\n</script>'


def run(answers, ads=40, limit=None, today="2026-12-23"):
    asked = []

    def get(u, raw=False):
        asked.append(u)
        return answers(u)
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            P.cmd_list(argparse.Namespace(ads=ads, limit=limit), get=get, today=today)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


def site(sm, pages=None):
    pages = pages or {}
    return lambda u: (200, sm) if u == P.SITEMAP else pages.get(u, (200, page(u.rstrip("/").rsplit("/", 1)[1])))


class OffByDefault(unittest.TestCase):

    def test_nothing_leaves_before_the_answer(self):
        sent = []
        with mock.patch.object(P._refusal, "answer", return_value=(False, "x: off")), \
                mock.patch.object(P, "robots_allowed", side_effect=lambda *a: sent.append(a)), \
                mock.patch.object(P._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            P.fetch(P.SITEMAP, raw=True)
        self.assertEqual((e.exception.code, sent), (7, []))


class Gate(unittest.TestCase):

    def test_only_the_sitemap_and_a_card_are_ever_sent(self):
        for good in (P.SITEMAP, "https://praca.by/vacancy/749053/"):
            self.assertTrue(P.is_asked(good), good)
        for bad in ("https://praca.by/resume/1/", "https://praca.by/vacancy/1", "https://praca.by/vacancy/1/?x=1",
                    "http://praca.by/vacancy/1/", "https://praca.by/sitemap.xml", "https://praca.by/search/vacancies",
                    "https://evil.example/vacancy/1/", ""):
            self.assertFalse(P.is_asked(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(P._refusal, "stop"), \
                mock.patch.object(P, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(P._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            P.fetch("https://praca.by/resume/1/")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())


class Sitemap(unittest.TestCase):

    def test_newest_first_and_vacancy_cards_only(self):
        got, other = P.cards(sitemap(("1", "2026-01-02"), ("2", "2026-12-23"), ("3", "2026-12-20"),
                                     other=("https://praca.by/resume/9/", "https://praca.by/organization/4/")))
        self.assertEqual(([g[1] for g in got], other), (["2", "3", "1"], 2))
        self.assertEqual(P.cards(sitemap(("7", "2026-12-23"), packed=False))[0][0][2], "https://praca.by/vacancy/7/")

    def test_an_unreadable_file(self):
        for bad in (b"\x1f\x8bbroken", b"<html>Just a moment</html>"):
            self.assertEqual(P.cards(bad), (None, 0))


class List(unittest.TestCase):

    def test_the_bound_the_order_and_the_record(self):
        sm = sitemap(("1", "2026-12-01"), ("2", "2026-12-23"), ("3", "2026-12-22"),
                     other=("https://praca.by/resume/9/",))
        code, rows, err, asked, raw = run(site(sm), ads=2)
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["2", "3"]), err)
        self.assertEqual(asked, [P.SITEMAP, "https://praca.by/vacancy/2/", "https://praca.by/vacancy/3/"])
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["country"], r["posted"],
                          r["closes"], r["employment"], r["salary_min"], r["salary_max"], r["salary_currency"],
                          r["salary_period"]),
                         ("praca-by:2", "https://praca.by/vacancy/2/", "Продавец 2", 'ОАО "Книга"',
                          "Барановичи, Брестская область", "BY", "2026-12-23", "2027-03-23", "FULL_TIME", 1000, 1280,
                          "BYN", "MONTH"))
        self.assertNotIn("never kept", raw)
        self.assertIn("the sitemap lists 3 vacancy card(s); the newest 2 by lastmod were read (--ads 2), 2 emitted; "
                      "1 other address(es) in the file, never asked", err)
        for k in P.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_no_salary_no_currency(self):
        _, rows, _, _, _ = run(site(sitemap(("1", "2026-12-23")), {"https://praca.by/vacancy/1/": (200, page("1", salary=False))}))
        self.assertEqual((rows[0]["salary_min"], rows[0]["salary_currency"]), (None, None))

    def test_a_salary_without_a_number_has_no_currency_and_a_one_sided_one_keeps_its_side(self):
        for value, want in (({"unitText": "MONTH"}, (None, None, None)), ({"value": "договорная"}, (None, None, None)),
                            ({"minValue": 900}, (900, None, "BYN")), ({"maxValue": 1500}, (None, 1500, "BYN"))):
            body = page("1").replace('"minValue": 1000, "maxValue": 1280', json.dumps(value)[1:-1] or '"x": 0')
            self.assertNotIn("1280", body)
            _, rows, _, _, _ = run(site(sitemap(("1", "2026-12-23")), {"https://praca.by/vacancy/1/": (200, body)}))
            r = rows[0]
            self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"]), want, value)

    def test_a_card_past_its_day_is_not_emitted(self):
        pages = {"https://praca.by/vacancy/1/": (200, page("1", closes="2026-12-22T10:00:00+03:00"))}
        code, rows, err, _, _ = run(site(sitemap(("1", "2026-12-23"), ("2", "2026-12-23")), pages))
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["2"]))
        self.assertIn("1 past their closing day", err)

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in ((404, ""), (404, page("1")), (200, "<html>no ld</html>"), (200, page("1", title=" "))):
            code, rows, err, _, _ = run(site(sitemap(("1", "2026-12-23"), ("2", "2026-12-23")),
                                             {"https://praca.by/vacancy/1/": bad}))
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["2"]), bad)
            self.assertIn("1 card(s) did not read", err)

    def test_a_sitemap_that_fails_is_broken(self):
        for got, said in (((503, b""), "HTTP 503"), ((200, b"<html/>"), "no readable sitemap")):
            code, rows, err, asked, _ = run(lambda u, g=got: g)
            self.assertEqual((code, rows, asked), (2, [], [P.SITEMAP]), said)
            self.assertIn(said, err)

    def test_ads_and_limit(self):
        code, _, _, asked, _ = run(site(sitemap()), ads=0)
        self.assertEqual((code, asked), (7, []))
        code, rows, err, _, _ = run(site(sitemap(("1", "2026-12-23"), ("2", "2026-12-23"))), limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
