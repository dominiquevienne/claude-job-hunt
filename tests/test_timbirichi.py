"""`timbirichi.py` (#2749): invented pages in the classifieds' «Ofrezco Empleo» form. No test here reaches the network,
and no name or number in it is anyone's."""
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
L = "https://www.timbirichi.com/empleos/ofrezco-empleo"


def load():
    spec = importlib.util.spec_from_file_location("_t_timbirichi", os.path.join(SCRIPTS, "timbirichi.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def card(key, title="Se busca cocinero", age="hace 3 años", price="$ 300"):
    return (f'<a class="anuncio-list" href="{L}/se-busca-{key.lower()}-{key}"> <div class="col-sm-8"> '
            f'<div class="anuncio-detalles"> <h5 class="anuncio-titulo"> {title} </h5> <div class="info-anuncio"> '
            '<p> <small>Texto inventado del anuncio....</small> </p> <p class="date"> <ul class="list-inline"> '
            f'<li> <i class="icon-clock" style="font-size: 11px;"></i>&nbsp;&nbsp;{age} </li> '
            '<li class="hidden-xs"> <i class="icon-location-pin"></i>&nbsp;&nbsp;La Habana </li> '
            '<li class="hidden-xs"> <i class="icon-eye"></i>&nbsp;&nbsp;1,234 </li> '
            '<li class="hidden-xs"> <i class="icon-user"></i>&nbsp;&nbsp;PERSONA INVENTADA </li> </ul> </p> </div> '
            f'</div> </div> <div class="list-price"> <h4> <precio>{price}</precio> </h4> </div> </a>\n')


def page(cards, pages=()):
    nav = "".join(f'<a href="{L}/pagina/{n}">{n}</a>' for n in pages)
    return "<div>" + "".join(cards) + "</div>" + nav


class ARun(unittest.TestCase):
    def run_list(self, pages):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_pager_walked_each_advert_once_and_its_age_said(self):
        p1 = page([card("AAAAAAAA", age="hace 2 días"), card("BBBBBBBB")], pages=(2,))
        p2 = page([card("BBBBBBBB"), card("CCCCCCCC", age="sin fecha")], pages=(2,))
        recs, err, code, asked = self.run_list({L: (200, p1), f"{L}/pagina/2": (200, p2)})
        self.assertEqual((code, asked), (0, [L, f"{L}/pagina/2"]), err)
        self.assertEqual([(r["id"], r["age_days"]) for r in recs], [("AAAAAAAA", 2), ("BBBBBBBB", 1095), ("CCCCCCCC", None)])
        self.assertIn("3 distinct adverts over 2 page(s) (the pager's highest: 2): 3 emitted, 1 older than 60 days "
                      "(likely stale), 1 with no age, 0 card(s) that do not read", err)

    def test_the_poster_s_name_never_leaves_and_a_number_in_the_title_is_withheld(self):
        r = load().record(*load().CARD_RE.findall(page([card("DDDDDDDD", title="Se busca peluquero, llamar al 5 555 0000")]))[0])
        self.assertEqual(r, {"source": "timbirichi", "country": "CU", "ledger_id": "timbirichi:DDDDDDDD", "id": "DDDDDDDD",
                             "url": f"{L}/se-busca-dddddddd-DDDDDDDD",
                             "title": "Se busca peluquero, llamar al [telephone withheld]", "place": "La Habana",
                             "price": "$ 300", "age": "hace 3 años", "age_days": 1095,
                             "withheld_fields": ["advertiser:name", "telephone"], "contacts_withheld": True})
        self.assertNotIn("PERSONA", json.dumps(r))
        self.assertNotIn("Texto inventado", json.dumps(r))
        plain = load().record(*load().CARD_RE.findall(page([card("EEEEEEEE")]))[0])
        self.assertEqual(plain["withheld_fields"], ["advertiser:name"])
        self.assertNotIn("contacts_withheld", plain)

    def test_a_failed_page_an_untitled_card_or_an_empty_list_is_partial(self):
        _, err, code, _ = self.run_list({L: (200, page([card("AAAAAAAA")], pages=(2,)))})
        self.assertEqual(code, 6)
        self.assertIn("page 2 (404)", err)
        self.assertEqual(self.run_list({L: (200, page([card("AAAAAAAA", title=" ")]))})[2], 6)
        recs, err, code, _ = self.run_list({L: (200, "<p>nada</p>")})
        self.assertEqual((recs, code), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)


class TheRequest(unittest.TestCase):
    def test_busco_empleo_and_anything_else_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://www.timbirichi.com/empleos/busco-empleo", "https://www.timbirichi.com/empleos",
                    f"{L}/pagina/1", f"{L}/pagina/0", f"{L}?q=x", f"{L}/se-busca-x-AAAAAAAA",
                    "https://timbirichi.com/empleos/ofrezco-empleo", "http://www.timbirichi.com/empleos/ofrezco-empleo",
                    "https://www.timbirichi.com/buscar/empleo"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
