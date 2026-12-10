"""Seven shipped readers that gave zero adverts on the sweep of 2026-12-10 while their site answered.

One class per board. Every fixture is cut from a page read that day, with names, mailboxes and
numbers replaced. Nothing here touches the network: each module's own fetch is replaced.
"""
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location(f"_{name}_sante_b", os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def play(mod, argv, answers, fetch="request"):
    """Run the adapter's own `main` on `argv`; `answers` is {url: (status, body)}. → (exit code, rows, stderr, urls asked)."""
    asked = []

    def fake(url, *_a):
        asked.append(url)
        if url not in answers:
            raise AssertionError(f"asked for {url}, which this case does not serve")
        return answers[url]
    setattr(mod, fetch, fake)
    out, err, code, kept = io.StringIO(), io.StringIO(), 0, sys.argv
    sys.argv = [mod.__name__] + argv
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.main()
            except SystemExit as e:
                code = e.code or 0
    finally:
        sys.argv = kept
    return code, [json.loads(l) for l in out.getvalue().splitlines() if l.startswith("{")], err.getvalue(), asked


class GreenJapanReadsTheJobFileTheRulesDeclareAndNotTheIndexThatIsGone(unittest.TestCase):
    """`/sitemap.xml` answers 404; `sitemap/jobs.xml` never moved. Mutants: the index asked again first;
    `--limit` reported as the number read."""

    JOBS = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url>\n<loc>https://www.green-japan.com/company/{c}/job/{i}</loc>\n<priority>0.8</priority>\n</url>\n"
                      for c, i in ((467, 2413), (467, 2414), (420, 3086))) + "</urlset>")
    SEARCH = '<meta content="求人を3件掲載。職種・エリア・年収など条件で絞り込んで検索" name="Description"/>'

    def served(self):
        return {"https://www.green-japan.com/sitemap.xml": (404, ""),
                "https://www.green-japan.com/sitemap/jobs.xml": (200, self.JOBS),
                "https://www.green-japan.com/search": (200, self.SEARCH)}

    def test_the_job_file_is_read_although_the_index_is_gone(self):
        code, rows, err, asked = play(load("greenjapan"), ["sitemap"], self.served(), fetch="get")
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["2413", "2414", "3086"]), err)
        self.assertEqual(asked, ["https://www.green-japan.com/sitemap/jobs.xml", "https://www.green-japan.com/search"])
        self.assertIn("3 emitted, site states 3 on", err)

    def test_a_limited_run_does_not_claim_to_have_emitted_what_it_only_read(self):
        code, rows, err, _ = play(load("greenjapan"), ["sitemap", "--limit", "1"], self.served(), fetch="get")
        self.assertEqual((code, len(rows)), (0, 1), err)
        self.assertIn("1 emitted by request (--limit) of 3 read, site states 3", err)
        self.assertNotIn("3 emitted", err)


class HonduTrabajosReadsTheCardWhoseLinkNoLongerCarriesATitleAttribute(unittest.TestCase):
    """The card's link lost `title="…"` and every card was dropped in silence. Mutants: the attribute
    asked for again; the age of «hace N …» never compared."""

    @staticmethod
    def card(n, title, ago, place="San Pedro Sula"):
        return (f'''<div 
    class="job-card group relative hover:z-30 rounded-2xl"
    :class="viewMode === 'list' ? 'p-4' : 'p-5'"
>
    <h3 class="font-bold text-[15px]">
        <span class="relative group/tt block">
            <a href="https://www.hondutrabajos.com/empleo/puesto-{n}-6b1a{n}" class="block truncate hover:underline underline-offset-2">
                {title}
            </a>
            <span class="pointer-events-none absolute"><span class="block">{title}</span><span class="block">Empresa Ejemplo &middot; {place}</span></span>
        </span>
    </h3>
    <a href="https://www.hondutrabajos.com/empresa/empresa-ejemplo-096g8" class="truncate font-medium">
        Empresa Ejemplo
    </a>
    <span class="truncate">{place}</span>
    <span class="text-[11px] font-bold hidden sm:inline">Presencial</span>
    <span class="text-[9.5px] uppercase font-black border tracking-wider">
        Tiempo Completo
    </span>
    <span>{ago}</span>
    <button @click.prevent="toggleSave({n})" title="Guardar empleo"></button>
    <a href="https://www.hondutrabajos.com/empleo/puesto-{n}-6b1a{n}" class="inline-flex"><span>Ver</span></a>
</div>''')

    @staticmethod
    def page(stated, last, *cards):
        return (f"<html><body><span>+{stated:,} ofertas laborales activas en Honduras</span>{''.join(cards)}"
                + "".join(f'<a href="?page={p}">{p}</a>' for p in range(2, last + 1)) + "</body></html>")

    ROOT = "https://www.hondutrabajos.com/"

    def test_the_title_is_the_links_own_text(self):
        served = {self.ROOT: (200, self.page(2, 1, self.card(5929, "CONSERJE &amp; DEPENDIENTE", "hace 8 horas"), self.card(5928, "CAJERO", "hace 1 mes")))}
        code, rows, err, _ = play(load("hondutrabajos"), ["list", "--all"], served)
        self.assertEqual(code, 0, err)
        self.assertEqual([(r["title"], r["employer"], r["location"], r["modality"], r["contract"], r["id"], r["posted_relative"]) for r in rows],
                         [("CONSERJE & DEPENDIENTE", "Empresa Ejemplo", "San Pedro Sula", "Presencial", "Tiempo Completo", "5929", "hace 8 horas"),
                          ("CAJERO", "Empresa Ejemplo", "San Pedro Sula", "Presencial", "Tiempo Completo", "5928", "hace 1 mes")])
        self.assertIn("2 read over 1 page(s), 0 set aside as older than 60 days, 2 emitted; site states 2 — equal", err)

    def test_the_old_ones_are_set_aside_counted_and_end_the_walk(self):
        served = {self.ROOT: (200, self.page(60, 5, self.card(3, "A", "hace 3 días"), self.card(2, "B", "hace 2 meses"))),
                  self.ROOT + "?page=2": (200, self.page(60, 5, self.card(1, "C", "hace 11 meses")))}
        code, rows, err, asked = play(load("hondutrabajos"), ["list", "--all"], served)
        self.assertEqual((code, [r["title"] for r in rows], len(asked)), (0, ["A"], 2), err)
        self.assertIn("3 read over 2 page(s), 2 set aside as older than 60 days, 1 emitted; site states 60", err)
        self.assertIn("stopped at the first page wholly older", err)

    def test_the_phrase_is_aged_at_its_oldest(self):
        m = load("hondutrabajos")
        self.assertEqual([m.age_days(x) for x in ("hace 8 horas", "hace 1 día", "hace 60 días", "hace 1 semana", "hace 1 mes", "hace 2 meses", "Nuevo", None)],
                         [0, 1, 60, 13, 59, 89, None, None])

    def test_a_page_that_states_ads_and_yields_no_card_is_a_fault(self):
        code, rows, err, _ = play(load("hondutrabajos"), ["list"], {self.ROOT: (200, self.page(5377, 449, '<div class="oferta">x</div>'))})
        self.assertEqual((code, rows), (6, []))
        self.assertIn("states 5 377 active ads and carries no card this reader knows", err)


class ThePuertoRicoRegisterIsWalkedToItsLastNextLinkNowThatNoPageCountIsPrinted(unittest.TestCase):
    """«Page N of M» is gone from the pager. Mutants: the next link looked for on the whole page (the
    agency select's pager answers on the last one); a call past its closing date emitted."""

    KEY = "7a1b2c3d"          # not the live key: it is read, never assumed
    ROOT = "https://www.empleos.pr.gov/"

    @staticmethod
    def item(slug, closing="December 22, 2026", annual="26500.00", monthly=""):
        hide = " w-condition-invisible"
        return (f'''<div id="w-node-x" role="listitem" class="conv-collection-item w-dyn-item"><div class="item-wrapper"><div class="line-block"><div class="item-label">Título del Puesto</div><div fs-list-field="titulo" fs-cmsfilter-field="titulo" con-item="titulo-puesto" class="item-title">Puesto {slug}</div></div>'''
                '''<div class="line-block data-agency"><div class="item-label">Entidad o Municipio</div><div fs-list-field="agency-name" con-item="agency-name" class="item-data agency-name">Administración de Rehabilitación Vocacional (ARV)</div></div>'''
                '''<div class="line-block data-agency w-condition-invisible"><div class="item-label">Región:</div><div fs-list-field="region-name" con-item="region-name" class="item-data agency-name w-dyn-bind-empty"></div></div>'''
                f'''<div fs-list-field="closing-date" data-filter="closing-date" class="item-data fecha-cierre{'' if closing else hide}">{closing}</div><div class="item-data fecha-cierre{hide if closing else ''}">Hasta Nuevo Aviso</div></div>'''
                f'''<div fs-list-field="external-internal" con-item="external-internal" class="item-data">Interna</div><a href="/convocatorias/{slug}" class="link-block-3 w-inline-block">Ver detalles</a></div>'''
                f'''<div id="hiddein-fields" class="hiddein-fields"><div fs-list-field="salario" class="salario-minimo{'' if monthly else ' w-dyn-bind-empty'}">{monthly}</div><div fs-list-field="SalarioMinimoAnual" class="salariominimoanual">{annual}</div><div fs-list-field="closing-date" data-filter="closing-date" class="item-data fecha-cierre">2026-12-22</div></div></div></div>''')

    def page(self, items, following=None):
        nxt = f'<a href="?{self.KEY}_page={following}" aria-label="Next Page" class="w-pagination-next"><div class="w-inline-block">Next</div></a>' if following else ""
        return ('<html><body><div role="list" class="conv-collection-list w-dyn-items">' + "".join(items)
                + f'</div><div role="navigation" aria-label="List" class="w-pagination-wrapper"><a fs-list-element="page-button" href="#">1</a>{nxt}</div>'
                  '<div role="list" class="w-dyn-items"><div role="listitem" class="agency-pr-item w-dyn-item">Junta de Calidad Ambiental (JCA)</div></div>'
                  '<div role="navigation" aria-label="List" class="w-pagination-wrapper"><a href="?5c02fa81_page=2" aria-label="Next Page" class="w-pagination-next">Next</a></div></body></html>')

    def mod(self):
        m = load("empleos_pr")
        m.today = lambda: datetime.date(2026, 12, 10)
        return m

    def test_the_walk_ends_at_the_page_without_a_next_link_of_the_lists_own(self):
        served = {self.ROOT: (200, self.page([self.item("a"), self.item("b", closing="December 9, 2026"), self.item("c", closing="December 10, 2026")], 2)),
                  self.ROOT + "?7a1b2c3d_page=2": (200, self.page([self.item("d", closing="", monthly="1300.00")]))}
        code, rows, err, asked = play(self.mod(), ["list"], served)
        self.assertEqual(code, 0, err)
        self.assertEqual([r["id"] for r in rows], ["a", "c", "d"], "«b» closed the day before; «c» closes today and is open")
        self.assertEqual(asked, [self.ROOT, self.ROOT + "?7a1b2c3d_page=2"])
        self.assertEqual([(r["salary_min"], r["salary_period"]) for r in rows], [(26500.0, "YEAR"), (26500.0, "YEAR"), (1300.0, "MONTH")])
        self.assertEqual(rows[2]["closing"], "Hasta Nuevo Aviso")
        self.assertIn("3 emitted over 2 page(s), the site states no total and no number of pages — every page walked", err)
        self.assertIn("4 read, 1 set aside past their closing date; 1 of the emitted carry no closing date", err)

    def test_a_bounded_walk_says_so(self):
        code, rows, err, _ = play(self.mod(), ["list", "--pages", "1"], {self.ROOT: (200, self.page([self.item("a")], 2))})
        self.assertEqual((code, len(rows)), (0, 1), err)
        self.assertIn("walked by request", err)

    def test_a_page_that_repeats_itself_and_a_page_without_a_call_are_faults(self):
        one = self.page([self.item("a")], 2)
        code, _, err, _ = play(self.mod(), ["list"], {self.ROOT: (200, one), self.ROOT + "?7a1b2c3d_page=2": (200, one)})
        self.assertEqual(code, 6)
        self.assertIn("the page did not turn", err)
        code, rows, err, _ = play(self.mod(), ["list"], {self.ROOT: (200, "<html><body>Convocatorias</body></html>")})
        self.assertEqual((code, rows), (6, []))
        self.assertIn("not read as an empty register", err)


if __name__ == "__main__":
    unittest.main()
