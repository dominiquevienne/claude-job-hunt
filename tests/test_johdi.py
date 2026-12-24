"""johdi.py reads an employer's open offers through its JOHDI Suite widget (#2773).

Measured LIVE 2026-12-23 on HOTELA: the careers page carries `div#ats-offers` with
`data-company-hash-key`, `data-flow`, `data-locale`; the widget bundle calls
`/api/company/<key>/publicationFlows/<flow>/offers/<locale>`, a JSON list of 6. Pages, keys and
offers below are INVENTED in that shape.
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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t2773_johdi", os.path.join(SCRIPTS, "johdi.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


J = load()
PAGE = "https://emploi.example.ch/carriere/"
KEY = "eyJpdiI6IkFBQUEiLCJ2YWx1ZSI6IkJCQkIiLCJtYWMiOiJDQ0NDIn0="
API = f"https://ats.johdisuite.ch/api/company/{KEY}/publicationFlows/web/offers/fr"


def page(key=KEY, flow="web", locale="fr", widget=True):
    tag = (f'<div id="ats-offers"\n\ndata-locale="{locale}"\n\ndata-company-hash-key="{key}" data-flow="{flow}"></p>'
           if widget else "<div id='other'></div>")
    return 200, f'<html><body><section>{tag}<script type="module" src="https://ats.johdisuite.ch/widget/js/ats-widget.js"></script></section></body></html>'


def offer(ident, slug=None, title=None, day="2026-12-22", lo="100", hi="100", **kw):
    o = {"id": ident, "slug": slug or f"poste-{ident}", "title": title if title is not None else f"Poste {ident}",
         "publication_date": day, "contract_type": "CDI", "activity_from": lo, "activity_to": hi,
         "city": "Lausanne", "canton": "Vaud", "work_place": "Lausanne", "sector": "Assurances",
         "introduction": "<p>Dix lettres</p>", "logo_name": None, "logo_path": ""}
    o.update(kw)
    return o


def run(answers, page_url=PAGE, limit=None):
    asked = []

    def get(url, accept="text/html"):
        asked.append(url)
        return answers[url]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            J.cmd_list(argparse.Namespace(page=page_url, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


class List(unittest.TestCase):

    def test_the_key_is_read_from_the_page_and_the_route_is_asked(self):
        code, rows, err, asked = run({PAGE: page(), API: (200, json.dumps([offer(1), offer(2)]))})
        self.assertEqual(code, 0, err)
        self.assertEqual(asked, [PAGE, API])
        self.assertEqual([r["id"] for r in rows], ["1", "2"])
        self.assertIn("emploi.example.ch: 2 offer(s) read; the route states no count", err)

    def test_the_route_follows_the_widgets_own_flow_and_locale(self):
        api = f"https://ats.johdisuite.ch/api/company/{KEY}/publicationFlows/intranet/offers/de"
        code, rows, err, asked = run({PAGE: page(flow="intranet", locale="de"), api: (200, "[]")})
        self.assertEqual((code, asked), (0, [PAGE, api]), err)

    def test_the_record_keeps_the_length_of_the_introduction_never_its_text(self):
        code, rows, err, _ = run({PAGE: page(), API: (200, json.dumps([offer(5086, slug="cheffe-de-projets",
                                                                             title=" Chef.fe  de projets ", lo="80",
                                                                             work_place="Montreux ou Berne")]))})
        self.assertEqual(code, 0, err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["posted"], r["rate"], r["place"], r["canton"],
                          r["introduction_chars"]),
                         ("johdi:5086", PAGE + "#/offer/5086/cheffe-de-projets", "Chef.fe de projets", "2026-12-22",
                          "80-100%", "Montreux ou Berne", "Vaud", 11))
        self.assertNotIn("Dix lettres", json.dumps(r))
        for k in J.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_a_fragment_on_the_page_address_is_not_carried_into_the_offers(self):
        code, rows, err, asked = run({PAGE + "#/list": page(), API: (200, json.dumps([offer(1)]))}, page_url=PAGE + "#/list")
        self.assertEqual((code, rows[0]["url"], rows[0]["employer_page"]), (0, PAGE + "#/offer/1/poste-1", PAGE), err)

    def test_the_rate(self):
        self.assertEqual([J.rate("100", "100"), J.rate("80", "100"), J.rate("50", None), J.rate(None, "60"),
                          J.rate(None, None), J.rate("", "")], ["100%", "80-100%", "50%", "60%", None, None])

    def test_the_place_falls_back_on_the_city(self):
        _, rows, _, _ = run({PAGE: page(), API: (200, json.dumps([offer(1, work_place="", city="Sion")]))})
        self.assertEqual(rows[0]["place"], "Sion")

    def test_an_offer_that_does_not_read_is_partial_and_a_repeat_is_read_once(self):
        for bad in (offer(2, title=""), offer(2, slug="Bad Slug"), offer(2, day="22.12.2026"), {"title": "x"}, "x"):
            code, rows, err, _ = run({PAGE: page(), API: (200, json.dumps([offer(1), offer(1), bad]))})
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]), repr(bad)[:50])
            self.assertIn("1 offer(s) did not read", err)

    def test_no_offer_is_a_zero_not_a_failure(self):
        code, rows, err, _ = run({PAGE: page(), API: (200, "[]")})
        self.assertEqual((code, rows), (0, []))

    def test_a_page_without_the_widget_stops_before_the_route(self):
        code, rows, err, asked = run({PAGE: page(widget=False)})
        self.assertEqual((code, asked), (2, [PAGE]))
        self.assertIn("no JOHDI widget", err)

    def test_a_key_flow_or_locale_of_another_shape_is_refused_before_sending(self):
        for kw in ({"key": "short"}, {"key": KEY + "/../x?y"}, {"key": ""}, {"flow": "Web"}, {"flow": "w/b"},
                   {"locale": "fra"}, {"locale": "F"}):
            code, rows, err, asked = run({PAGE: page(**kw)})
            self.assertEqual((code, asked), (7, [PAGE]), kw)

    def test_a_changed_route_or_page_is_broken(self):
        for got in ((503, ""), (200, "<html>"), (200, json.dumps({"offers": []}))):
            code, rows, err, _ = run({PAGE: page(), API: got})
            self.assertEqual((code, rows), (2, []), got)
        code, rows, err, asked = run({PAGE: (404, "")})
        self.assertEqual((code, asked), (2, [PAGE]))
        self.assertIn("HTTP 404", err)
        code, _, err, _ = run({PAGE: page(), API: (503, "[]")})
        self.assertIn("HTTP 503", err)

    def test_only_an_employers_https_page_is_taken(self):
        for bad in ("http://emploi.example.ch/carriere/", "https://ats.johdisuite.ch/recruitments/1", "", "emploi.example.ch"):
            code, rows, err, asked = run({}, page_url=bad)
            self.assertEqual((code, asked), (7, []), bad)

    def test_limit_prints_fewer_and_says_so(self):
        code, rows, err, _ = run({PAGE: page(), API: (200, json.dumps([offer(1), offer(2)]))}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
