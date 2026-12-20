"""`magneto365.py` (#2601): invented pages in the board's form. No test here reaches the network."""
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
    spec = importlib.util.spec_from_file_location("_t_magneto365", os.path.join(SCRIPTS, "magneto365.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://www.magneto365.com"
ROOT = (f'<a href="{B}/ve/trabajos/buscar">Venezuela</a><a href="{B}/co">Colombia</a>'
        f'<a href="{B}/co/politicas?content=terminos">Términos</a><a href="{B}/us/works/search">US</a>')


def row(rid, title="Analista Inventado", slug=None, **kw):
    r = {"id": rid, "title": title, "jobSlug": slug if slug is not None else f"analista-inventado-{rid}",
         "companyName": "EMPRESA INVENTADA C.A", "confidential": False, "cities": ["Caracas"], "departments": ["Distrito Capital"],
         "publishDate": "2099-12-17T21:45:18.767Z", "expirationDate": "2099-01-30T04:00:00.000Z", "toAgree": True,
         "contractOrder": {"id": 2, "name": "Término indefinido"}, "isRemote": False,
         "description": "$26", "recruiterName": "Persona Inventada", "recruiterPhone": "+58 212 555 0199"}
    r.update(kw)
    return r


def list_page(cc, rows, total):
    chunk = '5:["$","$L25",null,{"context":' + json.dumps({"searchResponse": {"totalRows": len(rows), "totalHits": total, "rows": rows}}) + "}]"
    cards = "".join(f'<article><h2><a href="{B}/{cc}/empleos/{r["jobSlug"]}" title="{r["title"]}">{r["title"]}</a></h2></article>' for r in rows if r.get("jobSlug"))
    return f"<html>{cards}<script>self.__next_f.push([1,{json.dumps(chunk)}])</script></html>"


class TheRecord(unittest.TestCase):
    def test_the_advert_s_own_fields_and_no_person(self):
        m = load()
        r = m.record("ve", row(31001))
        self.assertEqual(r, {"source": "magneto365", "country": "VE", "ledger_id": "magneto365:31001", "id": "31001",
                             "title": "Analista Inventado", "employer": "EMPRESA INVENTADA C.A", "employer_confidential": False,
                             "place": "Caracas", "region": "Distrito Capital", "remote": False, "contract": "Término indefinido",
                             "salary": "a convenir", "posted": "2099-12-17", "closes": "2099-01-30",
                             "url": f"{B}/ve/empleos/analista-inventado-31001"})
        self.assertNotIn("Persona Inventada", json.dumps(r))
        self.assertNotIn("555 0199", json.dumps(r))

    def test_a_confidential_employer_is_not_named(self):
        r = load().record("ve", row(31002, confidential=True))
        self.assertEqual((r["employer"], r["employer_confidential"]), (None, True))

    def test_a_range_is_written_with_its_currency(self):
        m = load()
        self.assertEqual(m.salary_of({"toAgree": False, "minSalary": 100, "maxSalary": 200, "currencyCode": "USD"}), "100–200 USD")
        self.assertEqual(m.salary_of({"toAgree": False, "minSalary": 0, "maxSalary": 0}), None)

    def test_a_row_with_no_id_title_or_slug_cannot_be_named(self):
        m = load()
        for bad in (row(None), row(31003, title=""), row(31004, slug="")):
            self.assertIsNone(m.record("ve", bad))


class ThePages(unittest.TestCase):
    def test_root_writes_the_lists_and_colombia_s_landing_and_nothing_is_composed(self):
        lists, landings = load().lists_of(ROOT)
        self.assertEqual((lists, landings), ({"ve": f"{B}/ve/trabajos/buscar"}, {"co": f"{B}/co"}))

    def test_the_search_response_is_read_from_the_payload(self):
        sr = load().search_response(list_page("ve", [row(31001)], 36))
        self.assertEqual((sr["totalHits"], [r["id"] for r in sr["rows"]]), (36, [31001]))


class ARun(unittest.TestCase):
    def run_list(self, pages, country=None):
        m = load()
        asked, agents = [], []
        m.request = lambda url: (asked.append(url), pages[url])[1]
        real_gate = m.gate
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"] + (["--country", country] if country else []))
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_every_instance_from_root_then_colombia_through_its_landing_and_a_past_advert_set_aside(self):
        pages = {B + "/": (200, ROOT), f"{B}/ve/trabajos/buscar": (200, list_page("ve", [row(31001), row(31009, expirationDate="2001-01-01T00:00:00Z")], 36)),
                 f"{B}/co": (200, f'<a href="{B}/co/trabajos/buscar">Empleos</a>'), f"{B}/co/trabajos/buscar": (200, list_page("co", [row(41001)], 327718))}
        got, err, code, asked = self.run_list(pages)
        self.assertEqual(([(r["country"], r["id"]) for r in got], code), ([("CO", "41001"), ("VE", "31001")], 0))
        self.assertIn("VE: 1 emitted of the 2 on the first page (2 cards shown), of the 36 stated; 1 past their expiry date", err)
        self.assertIn("of the 327718 stated", err)
        self.assertFalse([u for u in asked if "?" in u or "paginator" in u])

    def test_a_card_of_another_instance_on_the_page_is_not_counted_as_this_one_s(self):
        page = list_page("ve", [row(31001)], 36).replace("</html>", f'<h2><a href="{B}/co/empleos/otro-41002">Otro</a></h2></html>')
        got, err, code, asked = self.run_list({B + "/": (200, ROOT), f"{B}/ve/trabajos/buscar": (200, page)}, country="VE")
        self.assertIn("VE: 1 emitted of the 1 on the first page (1 cards shown)", err)

    def test_an_unreadable_row_makes_the_run_partial_after_the_others(self):
        pages = {B + "/": (200, ROOT), f"{B}/ve/trabajos/buscar": (200, list_page("ve", [row(31001), row(None)], 2))}
        got, err, code, asked = self.run_list(pages, country="VE")
        self.assertEqual(([r["id"] for r in got], code), (["31001"], 6))

    def test_every_url_is_guarded_for_claudebot_and_sent_under_it(self):
        m = load()
        self.assertEqual(m.AGENTS, ("claudebot",))
        self.assertIn("ClaudeBot", m.ua_for(m.BOT_TOKEN))
        seen = {}
        m.robots_allowed = lambda host, path, agents=None: seen.setdefault("agents", agents) and {"allowed": True, "reason": ""} or {"allowed": True, "reason": ""}
        m.gate(f"{B}/ve/trabajos/buscar")
        self.assertEqual(seen["agents"], ("claudebot",))


if __name__ == "__main__":
    unittest.main()
