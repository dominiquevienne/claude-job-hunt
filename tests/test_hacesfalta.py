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

# VERBATIM from the host, read 2026-12-10 as Claude-User: CARD and HIDDEN are two cards of page 2 (13:17:51Z), each cut
# before its teaser text; HIDDEN leaves the organisation blank. PAGER and TOTAL are that page's own. LD, LIMIT and LABELS
# come from the advert of HIDDEN (280656, 13:22:19Z), the description cut;
# PROVINCE from advert 280404 (the same walk), read on its last day. No person is named in them.
CARD = '''<div id="cphContenido_ListaOportunidades_rptOportunidades_marcoItem_2" class="card mb-4 card-oportunidad card-empleo">
            <a href="/oportunidades/remuneradas/detalle/tecnicoa-de-comunicacion-y-sensibilizacion-social-barcelona/280655" id="cphContenido_ListaOportunidades_rptOportunidades_aMeInteresaCover_2" class="cover-link"></a>
            <div class="row g-0">
                <div class="col-lg-4">
                    <div class="align-items-md-end card-body row pb-0 pb-lg-3">
                        <div class="col-6 col-lg-12">
                            <a href="/oportunidades/remuneradas/detalle/tecnicoa-de-comunicacion-y-sensibilizacion-social-barcelona/280655" id="cphContenido_ListaOportunidades_rptOportunidades_aOpor_2">
                                <div class="ratio ratio-4x3 mb-2">
                                    <img src="/IO/Ong/Logos/79562a834d5-f1a6-4ded-a3a8-452e920572a9.png" id="cphContenido_ListaOportunidades_rptOportunidades_iOpor_2" class="fit-cover" alt="Técnico/a de comunicación y sensibilización social barcelona." />
                                </div>
                            </a>
                            
                        </div>
                        <div class="rate-info col-6 col-lg-12 ps-0 ps-lg-3 small">
                            
                                <p class="card-text mb-1 mb-lg-2">
                                    <span class="fs-5 fw-semibold text-success material-symbols-rounded">
                                        checkcheck</span>
                                    <small class="small color-gray-600 d-block">Información de transparencia</small>
                                </p>
                            
                            <br />
                            
                        </div>
                    </div>
                </div>
                <div class="col-lg-8">
                    <div class="card-body ps-lg-0 pt-0 pt-lg-3">
                        
                        <div class="badges-oportunidades mb-2">

                            

                            <span class="badge bg-primary fw-normal me-2 border border-primary text-truncate" style="max-width: 150px;">
                                Comunicación y Marketing </span>
                            <span class="badge bg-primary fw-normal bg-transparent text-primary border border-primary text-truncate" style="max-width: 150px;">
                                Empleo</span>
                        </div>
                        <h2 class="fs-5 fw-semibold card-title">
                            <a href="/oportunidades/remuneradas/detalle/tecnicoa-de-comunicacion-y-sensibilizacion-social-barcelona/280655" id="cphContenido_ListaOportunidades_rptOportunidades_lkTitulo_2">Técnico/a de comunicación y sensibilización social barcelona.</a></h2>
                        <p class="color-gray-400 pb-0 mb-2 mb-lg-4">
                            <a href="/transparencia-ong/accem-asociacion/delegacion/detalle/2028" id="cphContenido_ListaOportunidades_rptOportunidades_aOng_2">ACCEM, Asociación</a>
                            |
                            España(Barcelona)
                        </p>'''
HIDDEN = '''<div id="cphContenido_ListaOportunidades_rptOportunidades_marcoItem_1" class="card mb-4 card-oportunidad card-empleo">
            <a href="/oportunidades/remuneradas/detalle/cuidador-sociosanitario-turno-noches-sustitucion-paternidad/280656" id="cphContenido_ListaOportunidades_rptOportunidades_aMeInteresaCover_1" class="cover-link"></a>
            <div class="row g-0">
                <div class="col-lg-4">
                    <div class="align-items-md-end card-body row pb-0 pb-lg-3">
                        <div class="col-6 col-lg-12">
                            <a href="/oportunidades/remuneradas/detalle/cuidador-sociosanitario-turno-noches-sustitucion-paternidad/280656" id="cphContenido_ListaOportunidades_rptOportunidades_aOpor_1">
                                <div class="ratio ratio-4x3 mb-2">
                                    <img src="/images/foto-ong-300.png" id="cphContenido_ListaOportunidades_rptOportunidades_iOpor_1" class="fit-cover" alt="Cuidador sociosanitario turno noches sustitucion paternidad" />
                                </div>
                            </a>
                            
                        </div>
                        <div class="rate-info col-6 col-lg-12 ps-0 ps-lg-3 small">
                            
                            <br />
                            
                        </div>
                    </div>
                </div>
                <div class="col-lg-8">
                    <div class="card-body ps-lg-0 pt-0 pt-lg-3">
                        
                        <div class="badges-oportunidades mb-2">

                            

                            <span class="badge bg-primary fw-normal me-2 border border-primary text-truncate" style="max-width: 150px;">
                                Atención Directa </span>
                            <span class="badge bg-primary fw-normal bg-transparent text-primary border border-primary text-truncate" style="max-width: 150px;">
                                Empleo</span>
                        </div>
                        <h2 class="fs-5 fw-semibold card-title">
                            <a href="/oportunidades/remuneradas/detalle/cuidador-sociosanitario-turno-noches-sustitucion-paternidad/280656" id="cphContenido_ListaOportunidades_rptOportunidades_lkTitulo_1">Cuidador sociosanitario turno noches sustitucion paternidad</a></h2>
                        <p class="color-gray-400 pb-0 mb-2 mb-lg-4">
                            
                            |
                            España(Madrid)
                        </p>'''
PAGER = '''<ul class="pagination">
            
            
            
            <li id="cphContenido_rptPag_lkIndice_0" class="page-item"><a href="/oportunidades/remuneradas/Default.aspx?pageIndex=1&volver=&fOrden=FechaPubli&fOrdenDir=Desc" id="cphContenido_rptPag_lkIndice2_0" class="page-link">1</a></li>
            
                
            
            <li id="cphContenido_rptPag_litIndice_1" class="page-item active"><a class="page-link" href="#">2</a></li>
            
            
                
            
            
            <li id="cphContenido_rptPag_lkIndice_2" class="page-item"><a href="/oportunidades/remuneradas/Default.aspx?pageIndex=3&volver=&fOrden=FechaPubli&fOrdenDir=Desc" id="cphContenido_rptPag_lkIndice2_2" class="page-link">3</a></li>
            
                
            
            
            <li id="cphContenido_rptPag_lkIndice_3" class="page-item"><a href="/oportunidades/remuneradas/Default.aspx?pageIndex=4&volver=&fOrden=FechaPubli&fOrdenDir=Desc" id="cphContenido_rptPag_lkIndice2_3" class="page-link">4</a></li>
            
                
            
            
            <li id="cphContenido_rptPag_lkIndice_4" class="page-item"><a href="/oportunidades/remuneradas/Default.aspx?pageIndex=5&volver=&fOrden=FechaPubli&fOrdenDir=Desc" id="cphContenido_rptPag_lkIndice2_4" class="page-link">5</a></li>
            
                
            
            
            
            <li id="cphContenido_rptPag_litNext_5" class="page-item page-item-next"><a class="page-link page-item-next" aria-label="Next" href="/oportunidades/remuneradas/Default.aspx?pageIndex=6&volver=&fOrden=FechaPubli&fOrdenDir=Desc"><span aria-hidden="true" class="material-symbols-rounded fs-4">keyboard_arrow_right</span></a></li>
                
        </ul>'''
TOTAL = '''var filtroData = {"NumResultados":562,"Localidades":[{"Nombre":"Ámbito Provincial","Valor":0,"ValorTexto":null,"ValoresTextoAgrupados":[],"Total":22,"Seleccionado":false,"ReferenciaId":-1,"Tipo":"localidades","TipoEnum":null}]};'''
LD = '''<script type="application/ld+json">{
  "@context": "https://schema.org",
  "@type": "JobPosting",
  "title": "Cuidador/a  | Auxiliar enfermería",
  "datePosted": "2026-12-10",
  "validThrough": "2026-12-31T00:00:00.0000000",
  "description": "<p>(text cut)</p>",
  "hiringOrganization": {
    "@type": "Organization",
    "name": "Fundación Hazloposible",
    "sameAs": "https://www.hacesfalta.org/transparencia-ong/fundacion-hazloposible/detalle/87"
  },
  "identifier": {
    "@type": "PropertyValue",
    "name": "Fundación Hazloposible",
    "value": "87"
  },
  "jobLocation": [
    {
      "@type": "Place",
      "address": {
        "@type": "PostalAddress",
        "addressLocality": "Madrid",
        "addressRegion": "Madrid - Madrid",
        "addressCountry": "España"
      }
    }
  ],
  "directApply": true,
  "employmentType": "FULL_TIME"
}</script>'''
PROVINCE = '''<div id="cphContenido_filaProvEsp" class="row fila-resumen mb-2 mb-md-3">
                                <div class="col-6 col-md-auto fila-resumen-nombre fw-500"><span>Provincia</span></div>
                                <div class="col fila-resumen-detalle color-gray-400 ps-0">
                                    <span>
                                        Siero. - Asturias</span>
                                </div>'''
LIMIT = '''<div class="row fila-resumen mb-2 mb-md-3">
                                <div class="col-6 col-md-auto fila-resumen-nombre fw-500"><span>Fecha límite Inscripción</span></div>
                                <div class="col fila-resumen-detalle color-gray-400 ps-0">
                                    <span>
                                        31/12/2026</span>
                                </div>'''
LABELS = '''<p class="fs-6 fw-bold mt-4 mb-1">Nivel:</p>
                                    Empleado

                                <p class="fs-6 fw-bold mt-4 mb-1">Tipo de contrato:</p>
                                Jornada completa

                                <p class="fs-6 fw-bold mt-4 mb-1">Duración:</p>
                                Hasta 6 meses

                                <p class="fs-6 fw-bold mt-4 mb-1">Salario:</p>
                                Entre 12.000  y 18.000 € bruto/anual'''

SLUG = "tecnicoa-de-comunicacion-y-sensibilizacion-social-barcelona/280655"
NO_PAGER = '<ul class="pagination"><li class="page-item active"><a class="page-link" href="#">1</a></li></ul>'


def made(ident, title="Trabajador/a social", where="España(Barcelona)", category="Atención Directa"):
    return (CARD.replace(SLUG, f"oferta/{ident}").replace("Técnico/a de comunicación y sensibilización social barcelona.", title)
            .replace("España(Barcelona)", where).replace("Comunicación y Marketing", category))


def at(n, last):
    """PAGER as page `n` would write it when its window goes to `last`, the arrow to the next five only with `last` 5."""
    p = PAGER.replace('<li id="cphContenido_rptPag_litIndice_1" class="page-item active"><a class="page-link" href="#">2</a></li>', "")
    out = [li + "</li>" for li in p.split("</li>") if "pageIndex=" in li]
    keep = [li for li in out if any(f"pageIndex={k}&" in li for k in range(1, last + 1) if k != n)]
    return f'<ul class="pagination"><li class="page-item active"><a class="page-link" href="#">{n}</a></li>' + "".join(keep) + "</ul>"


def listing(*cards, pager=NO_PAGER, total=None):
    return "<form>" + "\n".join(cards) + pager + "</form>" + TOTAL.replace("562", str(len(cards) if total is None else total))


def advert(posted="2026-12-10", closes="2026-12-31T00:00:00.0000000", level="Empleado", contract="Jornada completa", salary="Entre 12.000  y 18.000 € bruto/anual"):
    return (LIMIT + LABELS.replace("Empleado", level).replace("Jornada completa", contract).replace("Entre 12.000  y 18.000 € bruto/anual", salary)
            + LD.replace('"2026-12-10"', f'"{posted}"').replace("2026-12-31T00:00:00.0000000", closes))


class HacesfaltaReadsThePaidPostsAndNeverTheVolunteering(unittest.TestCase):
    """#2179."""

    def _mod(self, gate=False):
        spec = importlib.util.spec_from_file_location("_t2179", os.path.join(SCRIPTS, "hacesfalta.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        return mod

    def _run(self, served, today=TODAY, **kw):
        """`served`: {page number or advert id (str): body, (code, body) or an exception}; an advert not given is `advert()`,
        a page not given a 404."""
        mod, sent = self._mod(), []

        def get(url):
            path = url.replace(mod.LIST, "", 1)
            key = path.rsplit("/", 1)[1] if "detalle/" in path else int(path.split("pageIndex=")[1].split("&")[0]) if path else 1
            sent.append(key)
            got = served.get(key, advert() if isinstance(key, str) else (404, ""))
            if isinstance(got, BaseException):
                raise got
            return got if isinstance(got, tuple) else (200, got)
        a = argparse.Namespace(**{"pages": None, "limit": None, "max_age": 60, **kw})
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(a, get=get, today=today)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def test_the_real_card_and_its_advert_read_exactly(self):
        code, recs, err, sent = self._run({1: listing(CARD)})
        self.assertEqual(code, 0, err)
        self.assertEqual(recs, [{
            "source": "hacesfalta", "country": "ES", "ledger_id": "hacesfalta:280655", "id": "280655",
            "url": "https://www.hacesfalta.org/oportunidades/remuneradas/detalle/" + SLUG,
            "title": "Técnico/a de comunicación y sensibilización social barcelona.", "employer": "ACCEM, Asociación",
            "place": "Madrid - Madrid", "category": "Comunicación y Marketing", "level": "Empleado", "contract": "Jornada completa",
            "duration": "Hasta 6 meses", "salary": "Entre 12.000 y 18.000 € bruto/anual", "posted": "2026-12-10", "closes": "2026-12-31",
            "internship": False, "withheld_fields": []}])
        self.assertEqual(set(recs[0]) | {"contacts_withheld"}, set(self._mod().KEEP))
        self.assertEqual(sent, [1, "280655"])
        self.assertIn("**1 emitted**", err)
        self.assertIn("no total is written for the reader; the page's own data says 1, 0 more than read", err)

    def test_a_hidden_organisation_stays_unknown_and_the_board_s_own_name_is_never_the_employer(self):
        """The advert of HIDDEN names «Fundación Hazloposible», the board itself, in its `JobPosting`."""
        self.assertIn('"name": "Fundación Hazloposible"', LD)
        code, recs, err, _ = self._run({1: listing(HIDDEN), "280656": LD + LIMIT + LABELS})
        self.assertEqual((code, recs[0]["employer"], recs[0]["title"]), (0, None, "Cuidador sociosanitario turno noches sustitucion paternidad"))
        self.assertIn("1 whose card names no organisation", err)
        self.assertNotIn("Hazloposible", json.dumps(recs, ensure_ascii=False))

    def test_the_walk_follows_the_pager_through_its_last_window_and_reads_a_repeat_once(self):
        mod = self._mod()
        self.assertEqual([int(x or y) for x, y in mod.PAGES.findall(PAGER)], [1, 3, 4, 5, 6])
        code, recs, err, sent = self._run({1: listing(made("11"), made("12"), pager=at(1, 3), total=4), 2: listing(made("12"), made("13"), pager=at(2, 3), total=4),
                                           3: listing(made("14"), pager=at(3, 3), total=4)})
        self.assertEqual((code, [r["id"] for r in recs], [s for s in sent if isinstance(s, int)]), (0, ["11", "12", "13", "14"], [1, 2, 3]))
        self.assertIn("3 page(s) read, to the end of the pager, 0 unread; 4 distinct advert(s), 1 repeat(s)", err)

    def test_a_walk_far_short_of_the_page_s_own_figure_is_partial(self):
        code, recs, err, _ = self._run({1: listing(made("11"), total=562)})
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("the page's own data says 562, 561 more than read", err)

    def test_closed_old_and_undated_adverts_are_counted_apart(self):
        undated = advert(posted="", closes="").replace("31/12/2026", "")
        code, recs, err, _ = self._run({1: listing(*[made(str(i)) for i in range(11, 16)]), "11": advert(closes="2026-12-09T00:00"),
                                        "12": advert(closes="2026-12-10T00:00"), "13": advert(posted="2026-10-10", closes="").replace("31/12/2026", ""),
                                        "14": undated, "15": advert(posted="2025-01-01")})
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["12", "14", "15"]))
        self.assertIn("1 closed by the advert's own date or word, 1 with no closing date and posted more than 60 days ago (`--max-age`); "
                      "1 emitted with neither date", err)

    def test_the_closing_day_the_page_shows_serves_when_the_jobposting_has_none(self):
        self.assertEqual(self._mod().advert(advert(closes=""))["closes"], "2026-12-31")

    def test_on_its_last_day_an_advert_has_no_jobposting_and_its_labels_are_still_read(self):
        """Adverts 280440, 280404 and 280384 on 2026-12-10: no `JobPosting`, «Fecha límite Inscripción 10/12/2026»."""
        page = PROVINCE + LIMIT.replace("31/12/2026", "10/12/2026") + LABELS
        code, recs, err, _ = self._run({1: listing(made("11")), "11": page})
        self.assertEqual((code, recs[0]["closes"], recs[0]["posted"], recs[0]["contract"], recs[0]["place"]),
                         (0, "2026-12-10", None, "Jornada completa", "Siero. - Asturias"))
        self.assertIn("1 with no posting date", err)
        code, recs, err, _ = self._run({1: listing(made("11")), "11": page}, today=datetime.date(2026, 12, 11))
        self.assertEqual((code, recs), (0, []))
        self.assertIn("0 open today among the 1 read", err)

    def test_internships_are_flagged_on_each_of_the_site_s_labels_or_the_title_and_emitted(self):
        cards = [made("11"), made("12"), made("13", category="Becas / Prácticas"), made("14", "Prácticas en comunicación"),
                 made("15", "Responsable de buenas prácticas"), made("16"),
                 made("17", "Pràctiques d'integració social")]
        code, recs, err, _ = self._run({1: listing(*cards), "11": advert(level="Becario /prácticas"), "12": advert(contract="Prácticas"),
                                        "16": advert(salary="No remunerada")})
        self.assertEqual((code, [r["internship"] for r in recs]), (0, [True, True, True, True, False, False, True]))
        self.assertEqual(recs[-2]["salary"], "No remunerada")
        self.assertIn("**7 emitted**, 5 of them internships, 1 labelled «No remunerada»", err)

    def test_the_site_s_own_internship_addresses_are_read_like_the_others(self):
        """4 cards of 562 on 2026-12-10 are under `/remuneradas/becasypracticas/detalle/`, badged «Becas»."""
        card = made("280070", "Prácticas en innovación educativa", category="Personal de servicio Becas / Prácticas").replace(
            "/remuneradas/detalle/", "/remuneradas/becasypracticas/detalle/")
        code, recs, err, sent = self._run({1: listing(card)})
        self.assertEqual((code, sent, recs[0]["internship"]), (0, [1, "280070"], True), err)
        self.assertEqual(recs[0]["url"], "https://www.hacesfalta.org/oportunidades/remuneradas/becasypracticas/detalle/oferta/280070")

    def test_a_provincial_scope_is_not_a_place(self):
        mod = self._mod()
        self.assertIsNone(mod.advert(advert().replace('"Madrid - Madrid"', '"Ámbito Provincial"'))["place"])
        self.assertIsNone(mod.advert(PROVINCE.replace("Siero. - Asturias", "Ámbito Provincial") + LIMIT)["place"])

    def test_what_is_not_a_paid_post_is_set_aside_by_its_title_and_its_page_is_not_opened(self):
        cards = [made("11", "Voluntario/a en comedor"), made("12", "Licitación: obras de reforma"), made("13", "Curso de monitor"),
                 made("14", "Técnico/a de voluntariado"), made("15", "Coordinador/a de cursos"), made("16", "Técnico/a de licitaciones")]
        code, recs, err, sent = self._run({1: listing(*cards)})
        self.assertEqual((code, [r["id"] for r in recs], sent), (0, ["14", "15", "16"], [1, "14", "15", "16"]))
        self.assertIn("set aside by title: 1 volunteering, 1 tender or call, 1 course", err)

    def test_the_country_is_the_card_s_own_and_an_unknown_name_is_counted(self):
        cards = [made("11", where="Senegal"), made("12", where="Jordania(Amman)"), made("13", where="Atlántida(Norte)"), made("14", where="")]
        _, recs, err, _ = self._run({1: listing(*cards)})
        self.assertEqual([r["country"] for r in recs], ["SN", "JO", None, None])
        self.assertIn("2 with no established country", err)

    def test_a_telephone_or_an_email_in_a_title_never_leaves_and_is_declared(self):
        """Synthetic number and address. The slug repeats the title, so the address goes with it."""
        _, recs, err, _ = self._run({1: listing(made("11", "Educador/a 612 345 678"), made("12", "Cocinero/a rrhh@example.es"), made("13", "Auxiliar 2026-2027"))})
        self.assertEqual([r["title"] for r in recs], ["Educador/a [telephone withheld]", "Cocinero/a [e-mail withheld]", "Auxiliar 2026-2027"])
        self.assertEqual([(r["withheld_fields"], r.get("contacts_withheld"), r["url"] is None) for r in recs],
                         [(["title:telephone"], True, True), (["title:e-mail"], True, True), ([], None, False)])
        self.assertIn("2 with a contact withheld", err)

    def test_an_unread_advert_is_emitted_without_its_dates_and_the_run_is_partial(self):
        for bad in ((404, ""), "<html>sin datos</html>"):
            code, recs, err, _ = self._run({1: listing(made("11")), "11": bad})
            self.assertEqual((code, recs[0]["closes"], recs[0]["place"]), (6, None, "Barcelona"))
            self.assertIn("1 advert page(s) unread ['11']", err)

    def test_an_advert_whose_address_the_rules_close_is_named_and_does_not_end_the_run(self):
        code, recs, err, _ = self._run({1: listing(made("11"), made("12")), "11": SystemExit(7)})
        self.assertEqual((code, [r["closes"] for r in recs]), (0, [None, "2026-12-31"]))
        self.assertIn("1 closed to us by the rules", err)
        self.assertEqual(self._run({1: listing(made("11"), made("12")), "11": SystemExit(8)})[0], 8)

    def test_an_unread_page_is_named_and_partial_and_the_walk_goes_on(self):
        served = {1: listing(made("11"), pager=at(1, 3), total=2), 3: listing(made("12"), pager=at(3, 3), total=2)}
        code, recs, err, _ = self._run(served)
        self.assertEqual((code, [r["id"] for r in recs]), (6, ["11", "12"]))
        self.assertIn("1 unread [2]", err)
        # a page that answers for another number is not the page asked
        code, _, err, _ = self._run({**served, 2: listing(made("13"), pager=at(1, 3), total=2)})
        self.assertEqual(code, 6)
        self.assertIn("the pager does not say page 2", err)
        code, _, err, sent = self._run({1: listing(made("11"), pager=at(1, 3)), 2: (429, "")})
        self.assertEqual((code, sent), (6, [1, "11", 2]))
        self.assertIn("the host refused", err)

    def test_a_changed_markup_is_a_misreading_and_never_an_empty_board(self):
        code, recs, _, _ = self._run({1: listing(CARD.replace("marcoItem", "caja"))})
        self.assertEqual((code, recs), (6, []))
        self.assertEqual(self._run({1: (403, "")})[0], 7)
        code, recs, err, _ = self._run({1: listing(made("11"), made("12").replace("_lkTitulo_", "_t_"), total=1)})
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("1 card(s) misread", err)

    def test_a_stop_is_printed(self):
        served = {1: listing(made("11"), made("12"), pager=at(1, 3)), 2: listing(made("13"), pager=at(2, 3))}
        code, recs, err, _ = self._run(served, limit=1)
        self.assertEqual((code, len(recs)), (0, 1))
        self.assertIn("stopped by --limit 1 on page 1", err)
        code, recs, err, _ = self._run(served, pages=1)
        self.assertEqual((code, len(recs)), (0, 2))
        self.assertIn("stopped by --pages 1", err)

    def test_the_gate_refuses_on_the_rules_on_unknown_rules_and_outside_the_paid_posts(self):
        mod = self._mod(gate=True)
        left = []
        mod._PACE = type("P", (), {"wait": staticmethod(lambda: left.append("wait"))})()
        mod._gated = type("G", (), {"urlopen": staticmethod(lambda *a, **k: left.append("sent"))})()
        for verdict, url, want in ((False, mod.LIST, 7), (None, mod.LIST, 8), (True, mod.BASE + "/oportunidades/voluntariado/", 7),
                                   (True, "https://example.es/oportunidades/remuneradas/", 7)):
            mod.robots_allowed = lambda host, path, agents: {"allowed": verdict, "reason": "r"}
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(url)
            self.assertEqual((e.exception.code, left), (want, []), url)
        mod.robots_allowed = lambda host, path, agents: {"allowed": True, "reason": "ok"}
        self.assertTrue(mod.gate(mod.PAGE.format(2))["allowed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
