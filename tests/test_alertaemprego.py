import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TODAY = datetime.date(2026, 12, 10)

# VERBATIM from `/ver-ofertas-empregos`, read 2026-12-10 13:14:47Z as Claude-User: one card, the count, the
# filter by type of company, the pager; END is the listing of `&p=200` (13:17:16Z), which holds no card,
# and OG the `og:url` of `&p=158` (the live walk of 13:20:43Z), the first page past the last card: it repeats `p=`.
# No person is named in them. Every other card of these tests is made from CARD by substitution.
CARD = '''<li class="job-listing" data-public-job-id="1348029" data-public-impression="results">
  <div class="job-img">
      <a href="/ofertas/pharmacist-relocation-to-ireland-1348029?job_searcher%5Bquery%5D=&amp;n=true">
            <img alt="Pharmacist - Relocation to Ireland" class="t-w-75p@xs" src="https://alertaemprego-prod.s3.amazonaws.com/companies/logos/000/025/742/thumb/CaraHR_logo.png?1795521286" />

</a>  </div>
  <div class="job-content">
      <a class="job-title" href="/ofertas/pharmacist-relocation-to-ireland-1348029?job_searcher%5Bquery%5D=&amp;n=true">
        <h4>Pharmacist - Relocation to Ireland</h4>
</a>      <div class="job-meta">
        <span class="job-company">
            <a class="u-text-gray" href="/empresas/carahr">CaraHr </a>
        </span>
        &middot; <span class="job-region">Irlanda</span>
        &middot; Expira em 26 dias
      </div>
      <div class="job-short">Are you a qualified Pharmacist looking for a new career opportunity in Ireland? </div>
  </div>
    <div class="job-favorite-indicator" data-candidate-control>
      <a class="guest-modal" data-remote="true" data-toggle-favorite="true" data-public-favorite-id="1348029" data-type="json" data-origin="favorite-toggle" data-requires-login="true" data-trackevent-click="Toggle Favorite" href="/me/favorite/toggle_job?job_id=1348029">
        <i class="fa fa-star"></i><span class="descriptor">GUARDAR</span>
</a>    </div>
</li>'''
COUNT = '''<div class="results_topbar">
    <span class="result_count">
      4247 Emprego.
    </span>

    '''
COMPANY = '''<div class="c-multi-select--cropped filter-group check_boxes required job_searcher_company_type"><label class="control-label check_boxes required">Tipo de empresa: <abbr title="necessário">*</abbr></label><div class="c-multi-select__options form-control form-control--lightest"><input type="hidden" name="job_searcher[company_type][]" value="" /><span class="checkbox"><label for="job_searcher_company_type_5"><input class="js-slugged-form__val" data-order="3" data-val="multinacional" type="checkbox" value="5" name="job_searcher[company_type][]" id="job_searcher_company_type_5" />Multinacional <a href=/ver-ofertas-empregos/multinacional>(1547)</a></label></span><span class="checkbox"><label for="job_searcher_company_type_2"><input class="js-slugged-form__val" data-order="3" data-val="pme" type="checkbox" value="2" name="job_searcher[company_type][]" id="job_searcher_company_type_2" />PME <a href=/ver-ofertas-empregos/pme>(181)</a></label></span><span class="checkbox"><label for="job_searcher_company_type_3"><input class="js-slugged-form__val" data-order="3" data-val="grande-empresa" type="checkbox" value="3" name="job_searcher[company_type][]" id="job_searcher_company_type_3" />Grande Empresa <a href=/ver-ofertas-empregos/grande-empresa>(123)</a></label></span><span class="checkbox"><label for="job_searcher_company_type_6"><input class="js-slugged-form__val" data-order="3" data-val="recrutadora" type="checkbox" value="6" name="job_searcher[company_type][]" id="job_searcher_company_type_6" />Recrutadora <a href=/ver-ofertas-empregos/recrutadora>(28)</a></label></span></div></div>'''
PAGER = '''<ul class="pagination ">
  
  
      <li class="page active">
  <a href="/ver-ofertas-empregos?job_searcher%5Bcompany%5D=">1</a>
</li>

      <li class="page">
  <a rel="next" href="/ver-ofertas-empregos?job_searcher%5Bcompany%5D=&amp;p=2">2</a>
</li>

      <li class="page">
  <a href="/ver-ofertas-empregos?job_searcher%5Bcompany%5D=&amp;p=3">3</a>
</li>

      <li class="page">
  <a href="/ver-ofertas-empregos?job_searcher%5Bcompany%5D=&amp;p=4">4</a>
</li>

      <li class="page">
  <a href="/ver-ofertas-empregos?job_searcher%5Bcompany%5D=&amp;p=5">5</a>
</li>

      <li class="page gap disabled"><a href="#" onclick="return false;">&hellip;</a></li>
  <li class="next_page">
  <a rel="next" href="/ver-ofertas-empregos?job_searcher%5Bcompany%5D=&amp;p=2">&rsaquo;</a>
</li>

  <li class="last next">
  <a href="/ver-ofertas-empregos?job_searcher%5Bcompany%5D=&amp;p=354">&raquo;</a>
</li>

</ul>'''
OG = '''<meta property="og:url" content="https://www.alertaemprego.pt/ver-ofertas-empregos?job_searcher%5Bcompany%5D=&amp;p=158">'''
END = '''<div class="results_listing">

    </div>'''


def made(ident, title="Cozinheiro/a", place="Lisboa", when="Expira em 14 dias"):
    return (CARD.replace("pharmacist-relocation-to-ireland-1348029", f"anuncio-{ident}").replace("1348029", ident)
            .replace("Pharmacist - Relocation to Ireland", title).replace('job-region">Irlanda', f'job-region">{place}')
            .replace("Expira em 26 dias", when))


def listing(*cards, pager=PAGER, count="4247", company="1879"):
    page = COUNT.replace("4247", count) + COMPANY + "<ul class='list-unstyled tight'>" + "\n".join(cards) + "</ul>" + pager
    if company != "1879":
        for old in ("(1547)", "(181)", "(123)"):
            page = page.replace(old, "(0)")
        page = page.replace("(28)", f"({company})")
    return '<div class="results_listing">' + page + "</div>"


NONE_LEFT = OG + COUNT + COMPANY + END
NO_TRAINEE = OG + COUNT.replace("4247", "0") + END


class AlertaEmpregoWalksItsListToTheLastCardAndNotToTheTotalItStates(unittest.TestCase):
    """#2140."""

    def _mod(self, gate=False):
        spec = importlib.util.spec_from_file_location("_t2140", os.path.join(SCRIPTS, "alertaemprego.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        return mod

    def _run(self, served, today=TODAY, **kw):
        """`served`: {page number or 't2'/'t5': body or (code, body)}; a page not given is a 404."""
        mod, sent = self._mod(), []
        served = {"t2": NO_TRAINEE, "t5": NO_TRAINEE, **served}

        def get(url):
            q = dict(x.split("=", 1) for x in url.split("?", 1)[1].split("&"))
            t = q.get("job_searcher%5Bemployment_type%5D%5B%5D")
            key = f"t{t}" + (f"p{q['p']}" if "p" in q else "") if t else int(q.get("p", 1))
            sent.append(key)
            got = served.get(key, (404, ""))
            return got if isinstance(got, tuple) else (200, got)
        a = argparse.Namespace(**{"pages": None, "limit": None, "max_age": 60, **kw})
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(a, get=get, today=today)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def test_the_real_card_reads_exactly(self):
        code, recs, err, sent = self._run({1: listing(CARD, company="1"), 2: NONE_LEFT})
        self.assertEqual(code, 0, err)
        self.assertEqual(recs, [{"source": "alertaemprego", "country": "IE", "ledger_id": "alertaemprego:1348029", "id": "1348029",
                                 "url": "https://www.alertaemprego.pt/ofertas/pharmacist-relocation-to-ireland-1348029",
                                 "title": "Pharmacist - Relocation to Ireland", "employer": "CaraHr", "place": "Irlanda",
                                 "closes": "2027-01-05", "internship": False, "withheld_fields": []}])
        self.assertEqual(set(recs[0]) | {"contacts_withheld"}, set(self._mod().KEEP))
        self.assertEqual(sent, ["t2", "t5", 1, 2])

    def test_the_walk_ends_on_the_first_page_without_a_card_and_says_both_figures(self):
        """The pager names 354 pages; the walk asks three."""
        code, recs, err, sent = self._run({1: listing(made("11"), made("12"), company="3"), 2: listing(made("12"), made("13")),
                                           3: NONE_LEFT})
        self.assertEqual((code, [r["id"] for r in recs], sent[2:]), (0, ["11", "12", "13"], [1, 2, 3]))
        self.assertIn("2 page(s) read, ended at page 3, 0 unread; 3 distinct advert(s), 1 repeat(s), 0 card(s) misread; **3 emitted**", err)
        self.assertIn("the site states 4247, but its own counters by type of company add up to 3", err)
        self.assertIn("pager names 354 pages", err)

    def test_the_counters_by_type_of_company_are_summed_and_a_walk_far_short_of_them_is_partial(self):
        self.assertEqual(self._mod().by_company(COMPANY), 1879)
        self.assertIsNone(self._mod().by_company(COUNT))
        code, recs, err, _ = self._run({1: listing(made("11")), 2: NONE_LEFT})
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("counters by type of company add up to 1879: part of the list was not read", err)

    def test_the_closing_day_is_counted_from_today_and_the_last_day_is_open(self):
        mod = self._mod()
        for shown, day in (("Expira em 1 dia", "2026-12-11"), ("Expira hoje", "2026-12-10"), ("Expira amanhã", "2026-12-11"),
                           ("Expira em 0 dias", "2026-12-10"), ("Expira em 82 dias", "2027-03-02"), ("Expirado", None), ("Lisboa", None)):
            self.assertEqual(mod.closes(f"&middot; {shown}\n", TODAY), day, shown)
        code, recs, err, _ = self._run({1: listing(made("11", when="Expira em 0 dias"), made("12", when=""), made("13", when="Expirado"), company="3"), 2: NONE_LEFT})
        self.assertEqual([r["closes"] for r in recs], ["2026-12-10", None])
        self.assertIn("1 closed by the advert's own date or word", err)
        self.assertIn("1 emitted with neither date", err)

    def test_the_country_is_the_one_the_place_establishes(self):
        mod = self._mod()
        for place, iso in (("Viseu", "PT"), ("Todo o país", "PT"), ("Açores", "PT"), ("Lisboa, Porto", "PT"), ("Países Baixos", "NL"),
                           ("Lisboa, Espanha", None), ("Atlântida", None), (None, None), ("", None)):
            self.assertEqual(mod.country(place), iso, place)
        _, recs, err, _ = self._run({1: listing(made("11", place="Atlântida"), made("12"), company="2"), 2: NONE_LEFT})
        self.assertEqual([r["country"] for r in recs], [None, "PT"])
        self.assertIn("1 with no established country", err)

    def test_internships_come_from_the_site_s_filter_or_the_title_and_are_emitted(self):
        cards = [made("11", "CATEGORY PLANNER"), made("12", "Estágio Profissional"), made("13", "Internal Auditor"),
                 made("14", "Formador de Estagiários")]
        code, recs, err, _ = self._run({"t2": COUNT.replace("4247", "1") + "<ul>" + cards[0] + "</ul>",
                                        1: listing(*cards, company="4"), 2: NONE_LEFT})
        self.assertEqual((code, [r["internship"] for r in recs]), (0, [True, True, False, True]))
        self.assertIn("**4 emitted**, 3 of them internships", err)

    def test_an_internship_filter_that_does_not_read_is_partial(self):
        for bad in ((500, ""), "<html>outra página</html>", COUNT + END):
            code, recs, err, _ = self._run({"t2": bad, 1: listing(made("11"), company="1"), 2: NONE_LEFT})
            self.assertEqual((code, len(recs)), (6, 1))
            self.assertIn("internship filter not read", err)

    def test_what_is_not_a_post_is_set_aside_by_its_title_and_look_alikes_are_not(self):
        cards = [made("11", "Procuro emprego em Lisboa"), made("12", "Concurso público para obras"), made("13", "Bolsa de Investigação"),
                 made("14", "Curso de Cozinha"), made("15", "Técnico de Concursos Públicos"), made("16", "Procuramos Vendedor"),
                 made("17", "Formador de Cursos"), made("18", "Bolseiro/a de Investigação na área de Tecnologia"),
                 made("19", "Bolsa de Formadores (Fiscalidade)")]
        code, recs, err, _ = self._run({1: listing(*cards, company="9"), 2: NONE_LEFT})
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["15", "16", "17", "19"]))
        self.assertIn("set aside by title: 1 looking for work, 3 tender or grant, 1 course", err)

    def test_a_telephone_or_an_email_in_a_title_never_leaves_and_is_declared(self):
        """Synthetic number and address."""
        cards = [made("11", "Motorista 912 345 678"), made("12", "Vendedor rh@example.pt"), made("13", "Armazém 1.200-1.500 € (40h)")]
        _, recs, err, _ = self._run({1: listing(*cards, company="3"), 2: NONE_LEFT})
        self.assertEqual([r["title"] for r in recs], ["Motorista [telephone withheld]", "Vendedor [e-mail withheld]",
                                                      "Armazém 1.200-1.500 € (40h)"])
        self.assertEqual([r["withheld_fields"] for r in recs], [["title:telephone"], ["title:e-mail"], []])
        self.assertEqual([r.get("contacts_withheld") for r in recs], [True, True, None])
        self.assertEqual(recs[0]["url"], "https://www.alertaemprego.pt/ofertas/11")
        self.assertIn("2 with a contact withheld", err)

    def test_an_unread_page_is_named_and_partial_and_the_walk_goes_on(self):
        code, recs, err, sent = self._run({1: listing(made("11"), company="2"), 3: listing(made("12")), 4: NONE_LEFT})
        self.assertEqual((code, [r["id"] for r in recs], sent[2:]), (6, ["11", "12"], [1, 2, 3, 4]))
        self.assertIn("1 unread [2]", err)
        code, _, err, sent = self._run({1: listing(made("11"), company="2"), 2: (429, "")})
        self.assertEqual((code, sent[2:]), (6, [1, 2]))
        self.assertIn("the host refused", err)
        code, _, err, sent = self._run({1: listing(made("11"), company="2")})
        self.assertEqual((code, sent[2:]), (6, [1, 2, 3, 4]))

    def test_a_changed_markup_is_a_misreading_and_never_an_empty_board(self):
        code, recs, _, _ = self._run({1: listing(CARD.replace("job-listing", "job-row"))})
        self.assertEqual((code, recs), (6, []))
        self.assertEqual(self._run({1: (403, "")})[0], 7)
        code, recs, err, _ = self._run({1: listing(made("11"), made("12").replace('class="job-title"', 'class="t"'), company="1"), 2: NONE_LEFT})
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("1 card(s) misread", err)
        # a later page whose cards changed holds a pager: it is unread, not the end
        code, _, err, _ = self._run({1: listing(made("11"), company="1"), 2: listing("<li>novo</li>"), 3: NONE_LEFT})
        self.assertEqual(code, 6)
        self.assertIn("1 unread [2]", err)

    def test_a_stop_is_printed(self):
        pages = {1: listing(made("11"), made("12")), 2: listing(made("13"))}
        code, recs, err, sent = self._run(pages, limit=1)
        self.assertEqual((code, len(recs)), (0, 1))
        self.assertIn("stopped by --limit 1 on page 1", err)
        code, recs, err, sent = self._run(pages, pages=1)
        self.assertEqual((code, len(recs), sent[2:]), (0, 2, [1]))
        self.assertIn("stopped by --pages 1, the pager names 354", err)

    def test_the_gate_refuses_on_the_rules_on_unknown_rules_and_outside_the_list(self):
        mod = self._mod(gate=True)
        left = []
        mod._PACE = type("P", (), {"wait": staticmethod(lambda: left.append("wait"))})()
        mod._gated = type("G", (), {"urlopen": staticmethod(lambda *a, **k: left.append("sent"))})()
        for verdict, url, want in ((False, mod.LIST, 7), (None, mod.LIST, 8), (True, mod.BASE + "/me/favorite", 7),
                                   (True, mod.BASE + "/ofertas/x-1", 7), (True, "https://example.pt/ver-ofertas-empregos", 7)):
            mod.robots_allowed = lambda host, path, agents: {"allowed": verdict, "reason": "r"}
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(url)
            self.assertEqual((e.exception.code, left), (want, []), url)
        mod.robots_allowed = lambda host, path, agents: {"allowed": True, "reason": "ok"}
        self.assertTrue(mod.gate(mod.LIST + "&p=2")["allowed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
