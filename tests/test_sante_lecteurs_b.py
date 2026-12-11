"""Seven shipped readers that gave zero adverts on the sweep of 2026-12-10 while their site answered.

One class per board. Every fixture is cut from a page read that day, with names, mailboxes and
numbers replaced. Nothing here touches the network: each module's own fetch is replaced.
"""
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


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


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


class TheHaitianDailyIsReadOnItsRebuiltSiteAndAClosedAdvertIsSetAside(unittest.TestCase):
    """The list moved to `/liste_offres` with other markup, the site's own count, and «Clôturée».
    Mutants: the «Clôturée» badge ignored; the closing date of the advert's page ignored."""

    HOST = "https://emploi.lenouvelliste.com"

    @staticmethod
    def card(slug, title, published, closed=False, place="Pétion-Ville, Ouest"):
        where = f'<span class="inline-flex items-center gap-1.5"><svg><path d="M1"></path></svg>{place}</span>' if place else ""
        badge = '<span class="hidden shrink-0 text-muted-foreground"><svg></svg>Clôturée</span>' if closed else ""
        return (f'<article class="relative flex gap-4 rounded-xl"><span aria-hidden="true">MA</span><div class="min-w-0 flex-1"><h3 class="font-serif"><a class="after:absolute hover:underline" href="/offre/{slug}">{title}</a></h3>'
                f'<p class="news-summary">Ministère de l&#x27;Exemple</p><p class="news-meta mt-3 flex">{where}<span class="inline-flex items-center gap-1.5"><svg></svg>CDD<!-- --> · 5 postes</span></p>'
                f'<div class="mt-3"><span class="rounded-full px-3">Enseignement / Formation</span><span class="rounded-full px-3">Publié<!-- --> <time dateTime="{published}T21:18:40+00:00">il y a 15 jours</time></span></div></div>{badge}</article>')

    def listing(self, stated, *cards):
        return (f'<html><body><main><h1>Offres d&#x27;emploi</h1><p class="news-meta mt-1 text-sm" aria-live="polite">{stated} offres</p>{"".join(cards)}</main>'
                '<script>self.__next_f.push(["<article><h3><a href=\\"/offre/en-double\\">x</a></h3></article>"])</script></body></html>')

    @staticmethod
    def advert(limit=None, prose="", notice=""):
        field = f'<div><dt class="news-meta">Date limite</dt><dd class="mt-1">{limit}</dd></div>' if limit else ""
        return (f'<html><body><main><div><article><a href="/liste_offres?categorie=x">Enseignement / Formation</a><h1 class="mt-4">Spécialiste de l&#x27;exemple</h1><p class="news-summary">Ministère de l&#x27;Exemple</p>{notice}'
                f'<dl><div><dt class="news-meta">Organisation</dt><dd class="mt-1">Ministère de l&#x27;Exemple</dd></div><div><dt>Contrat</dt><dd>CDD</dd></div><div><dt>Référence</dt><dd>#LNV120-000000</dd></div><div><dt>Publiée le</dt><dd>24 novembre 2026</dd></div>{field}</dl>'
                f'<section class="mt-8"><h2 class="border-b">Responsabilités</h2><div class="news-summary"><p><img src="data:image/png;base64,/9j/4AAQ"/>Don DSF No 2000004110.</p><h2>6.2. Expérience</h2><p>{prose}</p></div></section>'
                '<section class="mt-8"><h2 class="border-b">Pièces à fournir</h2><div class="news-summary"><p>.</p></div></section>'
                '<section class="mt-8"><h2 class="border-b">Comment postuler</h2><div><p>Écrire à personne@exemple.ht ou au Tel : +509 0000 0000.</p></div></section></article>'
                '<aside><section><h2>Postuler</h2><a href="mailto:autre@exemple.ht">Envoyer</a><p>autre@exemple.ht</p></section></aside></div></main></body></html>')

    def mod(self):
        m = load("emploilenouvelliste")
        m.today = lambda: datetime.date(2026, 12, 10)
        return m

    def test_closed_past_and_old_adverts_are_set_aside_each_for_its_reason(self):
        served = {self.HOST + "/liste_offres": (200, self.listing(
            6, self.card("ouverte", "Ouverte", "2026-11-24"), self.card("fermee", "Fermée", "2026-11-24", closed=True),
            self.card("champ-passe", "Champ passé", "2026-11-20"), self.card("prose-passee", "Prose passée", "2024-11-06", place=None),
            self.card("sans-date-ancienne", "Ancienne", "2026-10-01"), self.card("sans-date-recente", "Récente", "2026-12-01"))),
            self.HOST + "/offre/ouverte": (200, self.advert("15 décembre 2026")),
            self.HOST + "/offre/champ-passe": (200, self.advert("9 décembre 2026")),
            self.HOST + "/offre/prose-passee": (200, self.advert(prose="déposés au plus tard le 05 novembre 2024 à 16 heures")),
            self.HOST + "/offre/sans-date-ancienne": (200, self.advert().replace("24 novembre 2026", "1 octobre 2026")),
            self.HOST + "/offre/sans-date-recente": (200, self.advert())}
        code, rows, err, asked = play(self.mod(), ["jobs", "--country-code", "ht"], served)
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["ouverte", "sans-date-recente"]), err)
        self.assertNotIn(self.HOST + "/offre/fermee", asked, "an advert the list marks closed needs no second request")
        self.assertIn("6 distinct advert(s) read on the list, the site states 6; 3 set aside as closed", err)
        self.assertIn("1 with no closing date and published over 60 days ago; 2 emitted", err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["employer"], r["location"], r["contract"], r["category"], r["closes"], r["country"]),
                         ("emploilenouvelliste:ouverte", self.HOST + "/offre/ouverte", "Ministère de l'Exemple", "Pétion-Ville, Ouest", "CDD", "Enseignement / Formation", "2026-12-15", "HT"))

    def test_the_advert_keeps_its_references_and_loses_its_contacts(self):
        url = self.HOST + "/offre/ouverte"
        code, rows, err, _ = play(self.mod(), ["ad", "--url", url], {url: (200, self.advert("15 décembre 2026"))})
        self.assertEqual(code, 0, err)
        r, dump = rows[0], json.dumps(rows[0])
        self.assertEqual((r["title"], r["reference"], r["published"], r["closes"], r["closed"]), ("Spécialiste de l'exemple", "#LNV120-000000", "2026-11-24", "2026-12-15", False))
        self.assertIn("2000004110", r["responsabilites"])
        self.assertIn("6.2. Expérience", r["responsabilites"], "a heading inside a section cut it short")
        self.assertIsNone(r["pieces_a_fournir"], "a bare full stop is an empty section")
        for hidden in ("exemple.ht", "0000 0000", "base64"):
            self.assertNotIn(hidden, dump)
        self.assertEqual((r["withheld_fields"], r["contacts_withheld"]), (["email", "telephone"], True))
        code, rows, err, _ = play(self.mod(), ["ad", "--url", url], {url: (200, self.advert("4 décembre 2026", notice='<p role="status">Cette offre est clôturée.</p>'))})
        self.assertIs(rows[0]["closed"], True)

    def test_a_page_this_reader_does_not_know_is_a_fault_and_a_stated_zero_is_not(self):
        code, rows, err, _ = play(self.mod(), ["jobs"], {self.HOST + "/liste_offres": (200, self.listing(5))})
        self.assertEqual((code, rows), (6, []))
        self.assertIn("while the page states 5", err)
        code, rows, err, _ = play(self.mod(), ["jobs"], {self.HOST + "/liste_offres": (200, self.listing(0))})
        self.assertEqual((code, rows), (0, []), err)
        code, _, err, asked = play(self.mod(), ["ad", "--url", self.HOST + "/offre-emploi/7/x"], {})
        self.assertEqual((code, asked), (2, []))

    def test_a_french_day_is_read_whatever_its_case_and_accents(self):
        m = load("emploilenouvelliste")
        self.assertEqual([m.iso_day(x) for x in ("4 décembre 2026", "16 AOÛT 2026", "1er février 2027", "28 Septembre 2024", "31 février 2026", "bientôt", None)],
                         ["2026-12-04", "2026-08-16", "2027-02-01", "2024-09-28", None, None, None])


class SaintLuciasFirewallChallengeIsNamedAndNotTakenForAMove(unittest.TestCase):
    """`/jobs` answers HTTP 307 with no `Location` and a script that computes a cookie: a challenge, which is
    not worked around. Mutants: the challenge not recognised; the error's body dropped on the way."""

    BODY = ("<html><title>You are being redirected...</title>\n<noscript>Javascript is required. Please enable javascript before you are allowed to see this page.</noscript>\n"
            "<script>var s={},sucuri_cloudproxy_js='',S='AAAA';</script></html>")

    def test_both_commands_stop_on_it_and_say_what_it_is(self):
        for argv in (["jobs"], ["ad", "--url", "https://www.govt.lc/jobs/a-notice"]):
            url = argv[-1] if argv[0] == "ad" else "https://www.govt.lc/jobs"
            code, rows, err, asked = play(load("govtlc"), argv, {url: (307, "Sucuri/Cloudproxy\n" + self.BODY)})
            self.assertEqual((code, rows, asked), (6, [], [url]))
            self.assertIn("JavaScript challenge page", err)
            self.assertIn("nothing about how many vacancies", err)

    def test_the_body_of_an_error_reaches_the_reader(self):
        import email.message
        import urllib.error
        m = load("govtlc")
        m.gate = lambda url: {"allowed": True}
        m._PACES[m.HOST] = type("P", (), {"wait": staticmethod(lambda: None)})
        head = email.message.Message()
        head["Server"], head["Content-Type"] = "Sucuri/Cloudproxy", "text/html"

        def refuse(*_a, **_k):
            raise urllib.error.HTTPError("https://www.govt.lc/jobs", 307, "Temporary Redirect", head, io.BytesIO(self.BODY.encode()))
        m._gated = type("G", (), {"urlopen": staticmethod(refuse)})
        code, body = m.request("https://www.govt.lc/jobs")
        self.assertEqual(code, 307)
        self.assertIn("sucuri_cloudproxy_js", body)
        self.assertIn("Sucuri/Cloudproxy", body)

    def test_another_error_is_not_called_a_challenge(self):
        code, _, err, _ = play(load("govtlc"), ["jobs"], {"https://www.govt.lc/jobs": (502, "Sucuri\n<html>Bad gateway</html>")})
        self.assertEqual(code, 6)
        self.assertIn("HTTP 502", err)
        self.assertNotIn("challenge", err)


class SepesOutagePageIsNotBlamedOnOurQuery(unittest.TestCase):
    """SEPE serves one page, with HTTP 200, in place of every address of the host when its service does not
    answer; the old message said our filter was rejected. Mutants: the outage not recognised; the title
    alone taken for it."""

    PAGE = ("<html>\n            <head>\n                <title>SEPE</title>\n                <META NAME='Author' CONTENT='SEPE'>\n</head><body><div class='contenido3a'>"
            "<p> En este momento no ha sido posible procesar la operaci&oacute;n solicitada. Por favor, int&eacute;ntelo de nuevo m&aacute;s tarde</p></div></body></html>")

    def run_with(self, body):
        m = load("empleate")
        m.fetch = lambda url, retries=2: body
        err = io.StringIO()
        with self.assertRaises(SystemExit) as cm, contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            m.solr(m.BASE_FQ)
        return cm.exception.code, err.getvalue()

    def test_the_outage_is_named(self):
        code, err = self.run_with(self.PAGE)
        self.assertEqual(code, 2)
        self.assertIn("SEPE's own outage page", err)
        self.assertIn("not an empty board", err)
        self.assertNotIn("rejects an fq", err)

    def test_a_rejected_filter_and_another_page_of_the_house_keep_the_old_message(self):
        for body in ("FAIL!", "<html><head><title>SEPE</title></head><body>Aviso legal</body></html>"):
            code, err = self.run_with(body)
            self.assertEqual(code, 2)
            self.assertIn("rejects an fq", err)
            self.assertNotIn("outage", err)


class GuyanasJobBankIsReadThroughThePublicCallsItsNewPageMakes(unittest.TestCase):
    """The PHP board is gone; the new page draws its list from a public GET that answers JSON. Mutants: the
    walk advancing by what was asked instead of what came back (the server caps at 50 in silence); a
    listing past `closes_on` emitted."""

    API = "https://jobs.gov.gy/api/method/job_bank_website.portal."

    @staticmethod
    def job(n, closes="2027-01-31 14:26:00", posted="2026-12-09 14:27:26.107183", **kw):
        return {"name": f"JOB-2026-{n:05d}", "title": "Inventory Clerk", "employer": "LEGACY-EMP-000", "employer_name": "Example Engineering (Guyana) Inc",
                "employer_logo": "/files/logo-exemple.png", "employer_banner": None, "job_type": "Full-time", "working_hours": "",
                "location": "East Bank Demerara", "area": "LAND OF CANAAN", "state": "Demerara-Mahaica", "country": "Guyana",
                "salary": "0.0", "salary_amount": 0.0, "currency": "GYD", "industry_category": "Oil and Gas",
                "short_description": "Description:\n\nReceive items. Write to hr@example.gy or call 592 555 1234.",
                "advertised_on": posted, "closes_on": closes, "categories": ["Drivers"], **kw}

    def url(self, start, **kw):
        import urllib.parse
        return self.API + "search_jobs?" + urllib.parse.urlencode({**kw, "start": start, "page_length": 50})

    @staticmethod
    def page(jobs, total):
        return 200, json.dumps({"message": {"jobs": jobs, "total": total, "page_length": 50, "has_more": True}})

    def mod(self):
        m = load("jobsgovgy")
        m.now = lambda: datetime.datetime(2026, 12, 10, 4, 24, tzinfo=m.TZ_GY)
        return m

    def test_the_walk_advances_by_what_came_back_and_closed_listings_are_set_aside(self):
        served = {self.url(0): self.page([self.job(1), self.job(2, closes="2026-12-10 04:00:00"), self.job(3, closes="2026-12-10 12:00:00", salary_amount=130000.0)], 6),
                  self.url(3): self.page([self.job(3), self.job(4, closes=None), self.job(5, closes=None, posted="2022-05-02 00:00:00")], 6),
                  self.url(6): self.page([], 6)}
        code, rows, err, asked = play(self.mod(), ["list"], served)
        self.assertEqual(code, 0, err)
        self.assertEqual(asked, [self.url(0), self.url(3)])
        self.assertEqual([r["id"] for r in rows], ["JOB-2026-00001", "JOB-2026-00003", "JOB-2026-00004"])
        self.assertIn("5 read — the site states 6: 1 short; 1 set aside past their closing date, 1 with no closing date and posted over 60 days ago; 3 emitted", err)
        r, dump = rows[0], json.dumps(rows)
        self.assertEqual((r["ledger_id"], r["url"], r["company"], r["place"], r["salary"], r["salary_currency"], r["posted"], r["closes"], r["country"]),
                         ("jobsgovgy:JOB-2026-00001", "https://jobs.gov.gy/job?job=JOB-2026-00001", "Example Engineering (Guyana) Inc",
                          "East Bank Demerara, LAND OF CANAAN, Demerara-Mahaica", None, None, "2026-12-09", "2027-01-31T14:26:00-04:00", "GY"))
        self.assertEqual((rows[1]["salary"], rows[1]["salary_currency"]), (130000.0, "GYD"))
        for hidden in ("hr@example", "592 555", "logo-exemple"):
            self.assertNotIn(hidden, dump)
        self.assertEqual((r["contacts_withheld"], r["withheld_fields"]), (True, ["e-mail", "telephone"]))

    def test_an_equal_count_a_filter_and_a_limit_each_say_what_they_are(self):
        one = self.page([self.job(1), self.job(2)], 2)
        code, rows, err, _ = play(self.mod(), ["list"], {self.url(0): one})
        self.assertIn("2 read — the site states 2: equal", err)
        code, rows, err, _ = play(self.mod(), ["list", "--category", "Drivers"], {self.url(0, category="Drivers"): one})
        self.assertIn("the site states 2 for this filter: equal", err)
        code, rows, err, _ = play(self.mod(), ["list", "--limit", "1"], {self.url(0): one})
        self.assertEqual(len(rows), 1)
        self.assertIn("walk bounded by request", err)
        code, rows, err, _ = play(self.mod(), ["list"], {self.url(0): self.page([], 0)})
        self.assertEqual((code, rows), (0, []), err)

    def test_an_answer_of_another_shape_is_a_fault_and_a_missing_page_is_gone(self):
        for answer, want in (((200, "<html>National Job Bank</html>"), 6), ((200, '{"message": {"jobs": null}}'), 6), ((404, ""), 3), ((403, ""), 7)):
            code, rows, err, _ = play(self.mod(), ["list"], {self.url(0): answer})
            self.assertEqual((code, rows), (want, []), err)

    def test_the_advert_is_the_one_asked_for_scrubbed_and_without_the_postal_address(self):
        api = self.API + "get_public_job?job_posting=JOB-2026-00001"
        ad = self.job(1, description="Receive items.\n\nWrite to hr@example.gy.", company_address="Lot 0 Example Street", status="Active", min_experience="2")
        code, rows, err, asked = play(self.mod(), ["ad", "--url", "https://jobs.gov.gy/job?job=JOB-2026-00001"], {api: (200, json.dumps({"message": ad}))})
        self.assertEqual((code, asked), (0, [api]), err)
        self.assertEqual((rows[0]["description"], rows[0]["closed"], rows[0]["experience_min"], rows[0]["status"]), ("Receive items.\nWrite to [e-mail withheld].", False, "2", "Active"))
        self.assertNotIn("Example Street", json.dumps(rows))
        code, _, err, _ = play(self.mod(), ["ad", "--url", "https://jobs.gov.gy/job?job=JOB-2026-00002"],
                               {self.API + "get_public_job?job_posting=JOB-2026-00002": (200, json.dumps({"message": ad}))})
        self.assertEqual(code, 6, "another advert was taken for the one asked")
        for bad in ("https://jobs.gov.gy/2591/Assistant.html", "https://jobs.gov.gy/job?job=x", "https://evil.example/job?job=JOB-2026-00001"):
            code, _, _, asked = play(self.mod(), ["ad", "--url", bad], {})
            self.assertEqual((code, asked), (2, []), bad)

    def test_another_host_is_never_asked(self):
        with self.assertRaises(SystemExit) as cm, contextlib.redirect_stderr(io.StringIO()):
            load("jobsgovgy").request("https://labour.gov.gy/x")
        self.assertEqual(cm.exception.code, 7)


if __name__ == "__main__":
    unittest.main()
