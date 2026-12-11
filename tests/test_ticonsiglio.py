"""`ticonsiglio.py`, TiConsiglio, Italy (#2205). No test here reaches the network."""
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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
TODAY = datetime.date(2026, 12, 10)


def load(name, gated=False):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not gated:
        mod.gate = lambda url: None
    return mod


def run(fn, *a, **k):
    """(rows, stderr, exit code)"""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **k)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), code


class TheRulesComeBeforeAnyRequest(unittest.TestCase):
    def _gate(self, allowed):
        mod = load("ticonsiglio", gated=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": allowed, "reason": "the test's rule"}
        mod._gated.urlopen = lambda *a, **k: self.fail("a request left")
        mod._PACE.wait = lambda: None
        _, err, code = run(mod.fetch, "https://www.ticonsiglio.com/concorsi-pubblici/page/2/")
        self.assertEqual(asked, [("www.ticonsiglio.com", "/concorsi-pubblici/page/2/", ("claude-user",))])
        return code

    def test_a_refusal_stops_with_7_and_unknown_rules_with_8(self):
        saved = load("ticonsiglio")._gated.urlopen
        try:
            self.assertEqual((self._gate(False), self._gate(None)), (7, 8))
        finally:
            load("ticonsiglio")._gated.urlopen = saved


# LIVE bodies of 2026-12-10 13:14Z to 13:24Z, reduced: pictures and summaries cut, articles down to the sentences named.
POLI = r'''<article class="entry-tpl-grid entry-tpl-grid-m post-510341 post type-post status-publish format-standard has-post-thumbnail category-concorsi-lombardia category-concorsi-medici category-concorsi-pubblici category-concorsi-laureati tag-lombardia">
<div class="entry-featured-media " ><a title="Politecnico di Bergamo cerca tutor di orientamento, psicologi e medici" class="g1-frame" href="https://www.ticonsiglio.com/politecnico-bergamo-cerca-tutor-psicologi-medici/"></a></div>
<div class="entry-body">
<header class="entry-header">
<div class="entry-before-title">
</div>
<h3 class="g1-gamma g1-gamma-1st entry-title"><a href="https://www.ticonsiglio.com/politecnico-bergamo-cerca-tutor-psicologi-medici/" rel="bookmark">Politecnico di Bergamo cerca tutor di orientamento, psicologi e medici</a></h3>
</header>
<footer>
<p class="g1-meta entry-meta entry-byline ">
<time class="entry-date" datetime="2026-12-10T07:30:10+01:00">10 Dicembre 2026, 07:30</time>				</p>
</footer>
<div class="entry-todome g1-dropable">
</div>
</div>
</article>'''
NODATE = r'''<article class="entry-tpl-grid entry-tpl-grid-m post-511960 post type-post status-publish format-standard has-post-thumbnail category-concorsi-abruzzo category-concorsi-basilicata category-concorsi-calabria category-concorsi-campania category-concorsi-difesa category-concorsi-emilia-romagna category-concorsi-friuli-venezia-giulia category-concorsi-guardia-di-finanza category-concorsi-lazio category-concorsi-liguria category-concorsi-lombardia category-concorsi-marche category-concorsi-molise category-concorsi-piemonte category-concorsi-pubblici category-concorsi-diplomati category-concorsi-puglia category-concorsi-sardegna category-concorsi-sicilia category-concorsi-toscana category-concorsi-trentino-alto-adige category-concorsi-umbria category-concorsi-valle-daosta category-concorsi-veneto category-maxi-concorsi tag-abruzzo tag-basilicata tag-calabria tag-campania tag-emilia-romagna tag-friuli-venezia-giulia tag-lazio tag-liguria tag-lombardia tag-marche tag-molise tag-piemonte tag-puglia tag-sardegna tag-sicilia tag-toscana tag-trentino-alto-adige tag-umbria tag-valle-daosta tag-veneto">
<div class="entry-featured-media " ><a title="Concorso Guardia di Finanza 2026 per 1640 allievi finanzieri: Bando per diplomati" class="g1-frame" href="https://www.ticonsiglio.com/concorso-guardia-finanza-2026-allievi-finanzieri-bando/"></a></div>
<div class="entry-body">
<header class="entry-header">
<div class="entry-before-title">
</div>
<h3 class="g1-gamma g1-gamma-1st entry-title"><a href="https://www.ticonsiglio.com/concorso-guardia-finanza-2026-allievi-finanzieri-bando/" rel="bookmark">Concorso Guardia di Finanza 2026 per 1640 allievi finanzieri: Bando per diplomati</a></h3>
</header>
<footer>
<p class="g1-meta entry-meta entry-byline ">
<span class="entry-date tc-aggiornato">Aggiornato il <time datetime="2026-12-04T09:10:00+01:00">4 Dicembre 2026, 09:10</time></span>				</p>
</footer>
<div class="entry-todome g1-dropable">
</div>
</div>
</article>'''
MARZANO = r'''<article class="tcca-card" data-tcca-item data-search="comune di marzano di nola campania avellino, comune di marzano di nola assume diplomati, istruttori amministrativi istruttore amministrativo" data-region="CAM" data-deadline="1798884000" data-published="1796369452" data-places="2" data-titolo="diploma">
<div class="tcca-card-main">
<div class="tcca-card-title-row"><h3 class="tcca-card-title"><a href="https://www.ticonsiglio.com/avellino-comune-marzano-nola-assume-diplomati/" data-tcca-action="detail">Comune di Marzano di Nola — Istruttore amministrativo</a></h3><span class="tcca-badges"><span class="tcca-status ">Aperto</span></span></div>
<ul class="tcca-meta" aria-label="Dati del concorso">
<li>Campania</li>
<li>2 posti</li>										<li>Diploma</li>
<li>Scadenza <time datetime="2027-01-02T11:00:00+01:00"><strong>2 Gennaio 2027, 11:00</strong></time></li>
</ul>
</div>
<div class="tcca-actions">
<a class="tcca-button tcca-button-primary" href="https://www.ticonsiglio.com/avellino-comune-marzano-nola-assume-diplomati/" data-tcca-action="detail">Leggi i dettagli</a>
</div>
</article>'''
LUZZI_A = r'''<article class="tcca-card" hidden data-tcca-item data-search="comune di luzzi calabria calabria, comune di luzzi assume autisti e contabili a tempo indeterminato operaio specializzato autista patente c con cqc merci operaio specializzato autista patente d con cqc persone istruttore direttivo contabile" data-region="CAL" data-deadline="1798153140" data-published="1795759226" data-places="3">
<div class="tcca-card-main">
<div class="tcca-card-title-row"><h3 class="tcca-card-title"><a href="https://www.ticonsiglio.com/calabria-comune-luzzi-concorsi-autisti-contabili/" data-tcca-action="detail">Comune di Luzzi</a></h3><span class="tcca-badges"><span class="tcca-status ">Aperto</span></span></div>
<ul class="tcca-profiles">
<li><strong>Operaio specializzato autista patente c con cqc merci</strong> · 1 posto</li>
<li><strong>Operaio specializzato autista patente d con cqc persone</strong> · 1 posto</li>
<li><strong>Istruttore direttivo contabile</strong> · 1 posto</li>
</ul>
<ul class="tcca-meta" aria-label="Dati del concorso">
<li>Calabria</li>
<li>3 posti</li>										<li>Laurea</li>
<li>Scadenza <time datetime="2026-12-24T23:59:00+01:00"><strong>24 Dicembre 2026, 23:59</strong></time></li>
</ul>
</div>
<div class="tcca-actions">
<a class="tcca-button tcca-button-primary" href="https://www.ticonsiglio.com/calabria-comune-luzzi-concorsi-autisti-contabili/" data-tcca-action="detail">Leggi i dettagli</a>
</div>
</article>'''
LUZZI_B = r'''<article class="tcca-card" hidden data-tcca-item data-search="comune di luzzi calabria calabria, comune di luzzi assume autisti e contabili a tempo indeterminato istruttore direttivo contabile operaio specializzato autista patente d con cqc persone operaio specializzato autista patente c con cqc merci concorso " data-region="CAL" data-deadline="1798153140" data-published="1795759226" data-places="3" data-tipo="concorso">
<div class="tcca-card-main">
<div class="tcca-card-title-row"><h3 class="tcca-card-title"><a href="https://www.ticonsiglio.com/calabria-comune-luzzi-concorsi-autisti-contabili/" data-tcca-action="detail">Comune di Luzzi</a></h3><span class="tcca-badges"><span class="tcca-tipo tcca-tipo-concorso">Concorso</span><span class="tcca-status ">Aperto</span></span></div>
<ul class="tcca-profiles">
<li><strong>Istruttore direttivo contabile</strong> · 1 posto</li>
<li><strong>Operaio specializzato autista patente d con cqc persone</strong> · 1 posto</li>
<li><strong>Operaio specializzato autista patente c con cqc merci</strong> · 1 posto</li>
</ul>
<ul class="tcca-meta" aria-label="Dati del concorso">
<li>Calabria</li>
<li>3 posti</li>										<li>Licenza media</li>
<li>Scadenza <time datetime="2026-12-24T23:59:00+01:00"><strong>24 Dicembre 2026, 23:59</strong></time></li>
</ul>
</div>
<div class="tcca-actions">
<a class="tcca-button tcca-button-primary" href="https://www.ticonsiglio.com/calabria-comune-luzzi-concorsi-autisti-contabili/" data-tcca-action="detail">Leggi i dettagli</a>
</div>
</article>'''
CATANZARO_A = r'''<article class="tcca-card" hidden data-tcca-item data-search="comune di catanzaro calabria calabria, comune di catanzaro: concorsi per diplomati e laureati, lavoro a tempo indeterminato funzionario specialista in attivita tecniche funzionario specialista informatico funzionario specialista in attivita amministrative e contabili" data-region="CAL" data-deadline="1797375540" data-published="1794900647" data-places="3">
<div class="tcca-card-main">
<div class="tcca-card-title-row"><h3 class="tcca-card-title"><a href="https://www.ticonsiglio.com/calabria-comune-catanzaro-concorsi-diplomati-laureati-lavoro-tempo-indeterminato/" data-tcca-action="detail">Comune di Catanzaro</a></h3><span class="tcca-badges"><span class="tcca-status is-expiring">In scadenza</span></span></div>
<ul class="tcca-profiles">
<li><strong>Funzionario specialista in attività tecniche</strong> · 1 posto</li>
<li><strong>Funzionario specialista informatico</strong> · 1 posto</li>
<li><strong>Funzionario specialista in attività amministrative e contabili</strong> · 1 posto</li>
</ul>
<ul class="tcca-meta" aria-label="Dati del concorso">
<li>Calabria</li>
<li>3 posti</li>										<li>Laurea</li>
<li>Scadenza <time datetime="2026-12-15T23:59:00+01:00"><strong>15 Dicembre 2026, 23:59</strong></time></li>
</ul>
</div>
<div class="tcca-actions">
<a class="tcca-button tcca-button-primary" href="https://www.ticonsiglio.com/calabria-comune-catanzaro-concorsi-diplomati-laureati-lavoro-tempo-indeterminato/" data-tcca-action="detail">Leggi i dettagli</a>
</div>
</article>'''
CATANZARO_B = r'''<article class="tcca-card" hidden data-tcca-item data-search="comune di catanzaro calabria calabria, comune di catanzaro: concorsi per diplomati e laureati, lavoro a tempo indeterminato istruttore amministrativo istruttore agente di polizia locale istruttore tecnico" data-region="CAL" data-deadline="1797375540" data-published="1794900647" data-places="4">
<div class="tcca-card-main">
<div class="tcca-card-title-row"><h3 class="tcca-card-title"><a href="https://www.ticonsiglio.com/calabria-comune-catanzaro-concorsi-diplomati-laureati-lavoro-tempo-indeterminato/" data-tcca-action="detail">Comune di Catanzaro</a></h3><span class="tcca-badges"><span class="tcca-status is-expiring">In scadenza</span></span></div>
<ul class="tcca-profiles">
<li><strong>Istruttore amministrativo</strong> · 2 posti</li>
<li><strong>Istruttore agente di polizia locale</strong> · 1 posto</li>
<li><strong>Istruttore tecnico</strong> · 1 posto</li>
</ul>
<ul class="tcca-meta" aria-label="Dati del concorso">
<li>Calabria</li>
<li>4 posti</li>										<li>Diploma</li>
<li>Scadenza <time datetime="2026-12-15T23:59:00+01:00"><strong>15 Dicembre 2026, 23:59</strong></time></li>
</ul>
</div>
<div class="tcca-actions">
<a class="tcca-button tcca-button-primary" href="https://www.ticonsiglio.com/calabria-comune-catanzaro-concorsi-diplomati-laureati-lavoro-tempo-indeterminato/" data-tcca-action="detail">Leggi i dettagli</a>
</div>
</article>'''
SEARCH_PAGE = r'''<script>var TCRC_CONFIG = {"restUrl": "https://www.ticonsiglio.com/wp-json/tc-ricerca-concorsi/v1", "nonce": "", "perPage": "30", "preparazioneUrl": "https://www.ticonsiglio.com/preparazione-concorsi", "initial": {"total": 1176, "page": 1, "per_page": 30, "total_pages": 40, "updated_label": "10 Dicembre 2026", "catalog_available": true, "items": [{"id": "cpa_979eafe96b889b681ae958e69354a9221a04ef8cfe4a49a3f4321deef41d8a18", "ref": "cpa_979eafe96b889b681ae958e69354a9221a04ef8cfe4a49a3f4321deef41d8a18", "has_article": true, "article_url": "https://www.ticonsiglio.com/concorso-esercito-volontari-vfi-civili-licenza-media-bando-2026-2027/", "title": "Concorso Esercito per 7000 volontari VFI, civili con licenza media: Bando 2026 2027", "entity": "Ministero della Difesa – SEGREDIFESA – Direzione Generale per il Personale Militare I Reparto", "region_display": "Nazionale / più regioni", "positions": 7000, "education_label": "Diploma", "deadline_ts": 1815515940, "deadline_iso": "2027-07-13T23:59:00+02:00", "deadline_display": "13 Luglio 2027, 23:59", "expiring": false, "is_mobility": false, "reserved": false, "label": ""}, {"id": "tcca_511982", "ref": "cpa_4be315e3f49065920c8977e05bb44054839aa77e7a63250c0c0500469a53e23c", "has_article": true, "article_url": "https://www.ticonsiglio.com/concorso-guardia-finanza-2026-allievi-finanzieri-bando/", "title": "Guardia di Finanza - Centro di Reclutamento Roma — Allievi finanzieri", "entity": "Guardia di Finanza - Centro di Reclutamento Roma", "region_display": "Nazionale / più regioni", "positions": 1640, "education_label": "Diploma", "deadline_ts": 1798887600, "deadline_iso": "2027-01-02T12:00:00+01:00", "deadline_display": "2 Gennaio 2027, 12:00", "expiring": false, "is_mobility": false, "reserved": false, "label": ""}]}};</script>'''
T_POLI = r'''<p>Sono previsti sei incarichi di lavoro autonomo od occasionale, legati al progetto PRO-BEN 3 sul <strong>benessere degli studenti</strong> finanziato dal Ministero dell&#8217;Università e della Ricerca, con durata fino al 31 agosto 2027.</p>
<p>Gli incarichi sono di natura autonoma o occasionale: non si tratta di un&#8217;assunzione come dipendente, ma di una collaborazione professionale che decorre dal conferimento e si conclude entro il 31 agosto 2027. È una formula che si concilia con un altro lavoro o con la libera professione.</p>
<p>Le domande si presentano entro lunedì <strong>28 dicembre 2026</strong>.</p>
<p>La domanda di partecipazione alla selezione deve essere presentata entro le ore 16:00 di lunedì<strong> 28 dicembre 2026</strong>, esclusivamente in via telematica attraverso il portale inPA, collegandosi al link presente in <a href="https://www.inpa.gov.it/bandi-e-avvisi/dettaglio-bando-avviso/?concorso_id=46fc3eade3b0483a93f3a0ee2061e2ca" target="_blank" rel="noopener">questa pagina</a>. In caso di più domande, vale l&#8217;ultima inviata.</p>'''
T_INPS = r'''<p>Gli incarichi sono di lavoro autonomo libero professionale, con un impegno da 15 a 25 ore settimanali, fino al 30 giugno 2027.</p>
<p>Le candidature si inviano tramite PEC entro martedì <strong>22 dicembre 2026</strong> per Milano, entro lunedì <strong>4 gennaio 2027</strong> per la Liguria ed entro venerdì <strong>15 gennaio 2027</strong> per l&#8217;Emilia Romagna.</p>'''
T_MILANO = r'''<p>Le domande vanno inviate sul portale inPA entro le ore 12.00 di martedì<strong> 12 gennaio 2027</strong>.</p>'''
NOTE = r'''<div class="tc-scaduto" role="note" data-tc-scaduto="507696">Le domande per questo bando si sono chiuse il <strong>30 novembre 2026</strong>. <a href="https://www.ticonsiglio.com/concorsi-pubblici/#tcca-title" data-tc-alt="categoria" data-google-vignette="false" data-google-interstitial="false">Scopri altri concorsi ancora aperti.</a></div>'''
T_ENI = r'''<p>Possono candidarsi le persone in possesso di una <strong>Laurea Magistrale</strong>, o di un titolo estero equivalente, con voto finale <strong>non inferiore a 100/110</strong>. Possono partecipare anche i <strong>laureandi</strong> a cui manca solo la prova finale, purché si laureino <strong>entro il 31 dicembre 2026</strong>.</p>
<p>La candidatura al Master EXA Intelligence si presenta in <strong>due passaggi</strong>, da completare entrambi <strong>entro il 10 dicembre 2026</strong>.</p>'''
T_CASERTA = r'''<p>Per il profilo di educatore è richiesta la <strong>laurea in Scienze dell&#8217;educazione e della formazione </strong>(classe L-19), mentre per gli ASACOM è richiesta la relativa qualifica professionale. In alternativa, possono candidarsi anche <strong>gli iscritti a un corso ASACOM</strong> che conseguiranno la qualifica entro il 31 marzo 2027.</p>
<p>Le domande si presentano entro lunedì<strong> 26 ottobre 2026</strong>.</p>'''
T_REBIBBIA = r'''<p>Per <strong>Rebibbia</strong> le indicazioni non coincidono: nelle premesse l&#8217;avviso indica il periodo dal 1° gennaio al 31 dicembre 2027, nella parte successiva parla di incarico per gli anni 2026, 2027 e 2028, mentre il modello di domanda riporta il periodo dal 10 novembre 2026 al 10 novembre 2028. La durata esatta sarà quindi definita nella convenzione.</p>'''


def article(body, when="2026-12-10", h1="Titolo"):
    return (f'<h1 class="entry-title">{h1}</h1><time class="entry-date" datetime="{when}T07:30:10+01:00">x</time>'
            f'<div class="g1-content entry-content" itemprop="articleBody">{body}</div>'
            '<aside>Le domande si presentano entro il 31 dicembre 2030.</aside>')


def grid(slug, title, labels="", when="2026-12-09"):
    """POLI under another address, title, date and set of categories."""
    card = POLI.replace("politecnico-bergamo-cerca-tutor-psicologi-medici", slug).replace(
        "Politecnico di Bergamo cerca tutor di orientamento, psicologi e medici", title).replace("2026-12-10T", when + "T")
    return card.replace("category-concorsi-medici", labels)


class OneRowPerArticle(unittest.TestCase):
    P = "politecnico-bergamo-cerca-tutor-psicologi-medici"
    M = "avellino-comune-marzano-nola-assume-diplomati"

    def _run(self, front, pages=None, section="concorsi", limit=None, n=None, today=TODAY, search=None):
        """`front`: the first archive page; `pages`: {path: body}. The other lists answer with one card, unless given."""
        mod = load("ticonsiglio")
        base = {h: MARZANO for h in mod.HUBS}
        base.update({"/concorsi-pubblici/": front, "/offerte-di-lavoro/": front, mod.SEARCH: SEARCH_PAGE if search is None else search,
                     f"/{self.P}/": article(T_POLI), f"/{self.M}/": article(INPA_TWO, "2026-12-04"),
                     "/concorso-guardia-finanza-2026-allievi-finanzieri-bando/": article("<p>x</p>", "2026-12-03"),
                     "/concorso-esercito-volontari-vfi-civili-licenza-media-bando-2026-2027/": article("<p>x</p>", "2026-12-01", "Concorso Esercito per 7000 volontari: Bando 2026 2027")})
        base.update(pages or {})
        asked = []

        def get(url):
            path = url.replace("https://www.ticonsiglio.com", "")
            asked.append(path)
            return (200, base[path]) if base.get(path) is not None else (404, "")
        return (*run(mod.cmd_list, argparse.Namespace(section=section, limit=limit, pages=n, max_age=60), get=get, today=today), asked, mod)

    def test_the_real_article_reads_exactly(self):
        rows, err, code, _, mod = self._run(POLI, section="offerte")
        self.assertEqual((code, tuple(rows[0])), (0, mod.KEEP))
        self.assertEqual(rows, [{
            "source": "ticonsiglio", "country": "IT", "ledger_id": "ticonsiglio:" + self.P, "id": self.P,
            "url": f"https://www.ticonsiglio.com/{self.P}/", "title": "Politecnico di Bergamo cerca tutor di orientamento, psicologi e medici",
            "kind": "offerte", "employer": None, "regions": ["Lombardia"], "posts": None, "education": None, "posted": "2026-12-10",
            "closes": "2026-12-28", "closes_from": "article", "aggregated_from": "inpa.gov.it",
            "same_as": "inpa:46fc3eade3b0483a93f3a0ee2061e2ca", "inpa_ids": None, "withheld_fields": None, "contacts_withheld": None}])
        self.assertIn("is never to be summed with it. 1 row(s) carry `same_as", err)

    def test_the_cards_give_employer_posts_and_day_and_the_search_only_what_no_list_has(self):
        rows, err, code, *_ = self._run(POLI + MARZANO)
        by = {r["id"]: r for r in rows}
        self.assertEqual((code, len(rows)), (0, 4))
        m = by[self.M]
        self.assertEqual((m["employer"], m["posts"], m["education"], m["regions"], m["closes"], m["closes_from"], m["posted"], m["title"]),
                         ("Comune di Marzano di Nola", 2, "Diploma", ["Campania"], "2027-01-02", "card", "2026-12-04", "Titolo"))
        self.assertEqual((m["same_as"], m["inpa_ids"]), (None, ["0" * 31 + "a", "0" * 31 + "b"]))
        army = by["concorso-esercito-volontari-vfi-civili-licenza-media-bando-2026-2027"]
        self.assertEqual((army["title"], army["posts"], army["closes"], army["contacts_withheld"]),
                         ("Concorso Esercito per 7000 volontari: Bando 2026 2027", 7000, "2027-07-13", None))
        self.assertIn("The site states 1176 open competitions; a row here is an ARTICLE", err)
        self.assertIn("comes from a data address its script calls, not used", err)

    def test_posts_are_neither_doubled_nor_cut(self):
        mod = load("ticonsiglio")

        def posts(*cards):
            return [mod.posts_of(c) for c in mod.merge([mod.hub_cards(x) for x in cards], {}).values()]
        self.assertEqual(posts(LUZZI_A, LUZZI_B), [3])                     # the same three profiles on two lists
        self.assertEqual(posts(CATANZARO_A, CATANZARO_B), [7])             # three for graduates, four for diploma holders
        self.assertEqual(posts(MARZANO, MARZANO), [2])
        self.assertEqual(posts(MARZANO, MARZANO.replace("<li>Diploma</li>", "<li>Laurea</li>")), [None])
        both = mod.merge([mod.hub_cards(MARZANO)], {f"https://www.ticonsiglio.com/{self.M}/": [{"posts": 50}, {"posts": 10}]})
        self.assertEqual([len(c) for c in both.values()], [1])

    def test_the_deadline_is_the_one_for_applying_never_the_end_of_the_contract(self):
        mod = load("ticonsiglio")
        self.assertEqual(mod.deadline(T_POLI), "2026-12-28")                # and not 31 August 2027
        self.assertEqual(mod.deadline(T_INPS), "2027-01-15")                # the latest of three, and not 30 June 2027
        self.assertEqual(mod.deadline(T_MILANO), "2027-01-12")              # «le ore 12.00» does not end the sentence
        self.assertEqual(mod.deadline(T_ENI), "2026-12-10")                 # and not the day to graduate by, 31 December
        self.assertEqual(mod.deadline(T_CASERTA), "2026-10-26")             # and not the day to qualify by, 31 March
        self.assertIsNone(mod.deadline(T_REBIBBIA))                         # the period of the post, to 10 November 2028
        self.assertIsNone(mod.deadline("<p>Il contratto dura fino al 31 ottobre 2027.</p><p>Le domande si presentano online.</p>"))
        self.assertIsNone(mod.deadline("<p>Le domande entro il 31 febbraio 2027.</p>"))

    def test_each_reason_to_set_aside_is_counted_and_no_page_opened(self):
        front = "".join((grid("a", "Concorsi Pubblici Dicembre 2026: bandi e scadenze"), grid("b", "Notizie", "category-concorsi-in-scadenza"),
                         grid("c", "Concorso INPS: bando in arrivo"), grid("d", "INPS, 20 borse di studio"), grid("e", "Corsi gratuiti", "category-corsi"),
                         grid("f", "ACME lavora con noi"), grid("g", "Guida turistica: riconoscimento del titolo estero"), POLI))
        rows, err, code, asked, _ = self._run(front, section="offerte")
        self.assertEqual(([r["id"] for r in rows], code, asked), ([self.P], 0, ["/offerte-di-lavoro/", f"/{self.P}/"]))
        for said in ("2 round-up or news", "1 announced, not open yet", "2 grant or course", "1 guide to an employer", "1 recognition of a diploma"):
            self.assertIn(said, err)

    def test_closed_and_old_are_counted(self):
        rows, err, *_ = self._run(POLI, section="offerte", today=datetime.date(2026, 12, 29))
        self.assertEqual(rows, [])
        self.assertIn("1 closed by the advert's own date", err)
        self.assertEqual(len(self._run(POLI, section="offerte", today=datetime.date(2026, 12, 28))[0]), 1)
        rows, err, code, asked, _ = self._run(POLI + grid("vecchio", "Vecchio", when="2026-09-01"), section="offerte")
        self.assertEqual((len(rows), "/vecchio/" in asked), (1, False))
        self.assertIn("1 with no closing date and posted more than 60 days ago", err)

    def test_the_sites_own_note_closes_an_article_whatever_dates_stand_below(self):
        body = NOTE + "<p>Le candidature vanno inviate entro lunedì 30 novembre 2026.</p><p>Altro concorso: domande entro il 31 dicembre 2026.</p>"
        rows, err, code, *_ = self._run(POLI, {f"/{self.P}/": article(body)}, section="offerte")
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("1 closed by the advert's own date or word", err)
        self.assertIn("1 of the closed ones by the site's own note on the article", err)
        mod = load("ticonsiglio")
        self.assertEqual(mod.closed_note(NOTE + "<p>x</p>"), ("<p>x</p>", True, "2026-11-30"))
        self.assertEqual(mod.closed_note("<p>x</p>"), ("<p>x</p>", False, None))
        self.assertEqual(len(self._run(POLI, {f"/{self.P}/": article(body.replace(NOTE, ""))}, section="offerte")[0]), 1)

    def test_a_sentence_saying_it_is_over_closes_it_unless_a_day_to_come_is_read(self):
        said = "<p>Il concorso INPS per 499 assistenti informatici è in corso di svolgimento: le domande si sono chiuse il <strong>27 luglio 2026</strong>.</p>"
        rows, err, code, *_ = self._run(POLI, {f"/{self.P}/": article(said)}, section="offerte")
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("1 closed by the advert's own date or word", err)
        self.assertEqual(len(self._run(POLI, {f"/{self.P}/": article(said + T_POLI)}, section="offerte")[0]), 1)

    def test_a_hiring_event_closes_on_its_day(self):
        for day_, rows_ in (("9 dicembre 2026", 0), ("10 dicembre 2026", 1)):
            front = grid("evento", f"Alstom assume ingegneri: Recruiting Day a Roma il {day_}")
            rows, err, code, *_ = self._run(front, {"/evento/": article("<p>x</p>")}, section="offerte")
            self.assertEqual((len(rows), code), (rows_, 0), err)
        self.assertEqual((rows[0]["closes"], rows[0]["closes_from"]), ("2026-12-10", "event"))
        rows, *_ = self._run(grid("evento", "Lidl assume: Recruiting Day a gennaio 2027"), {"/evento/": article("<p>x</p>")}, section="offerte")
        self.assertEqual((rows[0]["closes"], rows[0]["closes_from"]), (None, None))

    def test_the_pager_is_followed_to_the_age_limit_and_a_repeat_counted_once(self):
        link = '<a href="https://www.ticonsiglio.com/offerte-di-lavoro/page/%d/">x</a>'
        two = {"/offerte-di-lavoro/page/2/": POLI + grid("x", "Xx") + link % 3, "/x/": article("<p>y</p>"),
               "/offerte-di-lavoro/page/3/": grid("old", "Old", when="2026-09-01") + link % 4}
        rows, err, code, asked, _ = self._run(POLI + link % 2, two, section="offerte")
        self.assertEqual(([r["id"] for r in rows], code), ([self.P, "x"], 0))
        self.assertNotIn("/offerte-di-lavoro/page/4/", asked)
        self.assertIn("3 archive page(s) read, 3 article(s) on them (1 repeat(s)", err)
        self.assertEqual((rows[1]["closes"], rows[1]["closes_from"]), (None, None))
        rows, err, code, *_ = self._run(POLI + link % 2, two, section="offerte", n=1, limit=0 or 1)
        self.assertEqual((len(rows), code), (1, 0))
        self.assertIn("offerte: stopped by --pages at 1, the pager goes on", err)
        rows, err, code, *_ = self._run(POLI + link % 2, section="offerte")
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("stopped at page 2, unreadable", err)

    def test_an_article_shown_without_a_date_takes_it_from_its_page(self):
        rows, *_ = self._run(NODATE, section="offerte")
        self.assertEqual((rows[0]["posted"], len(rows[0]["regions"])), ("2026-12-03", 20))

    def test_work_abroad_has_no_country(self):
        rows, err, *_ = self._run(grid("z", "Lavoro a Berlino", "category-estero"), {"/z/": article("<p>y</p>")}, section="offerte")
        self.assertIsNone(rows[0]["country"])
        self.assertIn("1 filed under work abroad", err)

    def test_an_unread_article_or_a_changed_page_is_partial(self):
        rows, err, code, *_ = self._run(POLI, {f"/{self.P}/": None}, section="offerte")
        self.assertEqual((rows, code), ([], 6))
        self.assertIn("HTTP 404", err)
        rows, err, code, *_ = self._run(POLI, {f"/{self.P}/": "<h1>x</h1>"}, section="offerte")
        self.assertEqual((rows, code), ([], 6))
        self.assertIn("no article text in it", err)
        rows, err, code, *_ = self._run(POLI.replace("entry-tpl-grid", "entry-tpl-x"), section="offerte")
        self.assertEqual((rows, code), ([], 6))
        self.assertIn("a misreading, not an empty board", err)

    def test_changed_cards_or_search_are_said(self):
        mod = load("ticonsiglio")
        _, err, code, *_ = self._run(POLI, {h: POLI for h in mod.HUBS})
        self.assertEqual(code, 6)
        self.assertIn("no structured card on any list", err)
        _, err, code, *_ = self._run(POLI + MARZANO, search="<html></html>")
        self.assertEqual(code, 6)
        self.assertIn("no readable first page in it", err)

    def test_a_limit_is_said_and_a_contact_in_a_title_taken_out(self):
        front = grid("t", "ACME cerca autisti 06 555 01 234 uno@example.it") + POLI
        rows, err, code, *_ = self._run(front, {"/t/": article("<p>y</p>")}, section="offerte", limit=1)
        self.assertEqual((rows[0]["title"], rows[0]["withheld_fields"], rows[0]["contacts_withheld"], code),
                         ("ACME cerca autisti [telephone withheld] [e-mail withheld]", ["title:e-mail", "title:telephone"], True, 0))
        self.assertIn("--limit 1: 1 article(s) not opened", err)


INPA_TWO = "".join('<a href="https://www.inpa.gov.it/bandi-e-avvisi/dettaglio-bando-avviso/?concorso_id=%s">x</a>' % ("0" * 31 + c) for c in "ab")


class ARefusalEndsTheRequests(unittest.TestCase):
    def test_the_first_refusal_is_the_last_request(self):
        for refusal in (401, 403, 429):
            for refused_at, requests, ends in (("/offerte-di-lavoro/", 1, 7), ("/another-article/", 2, 6)):
                mod, asked = load("ticonsiglio"), []

                def get(url):
                    asked.append(url.replace("https://www.ticonsiglio.com", ""))
                    if asked[-1] == refused_at:
                        return refusal, ""
                    return 200, grid("another-article", "Azienda cerca autisti") + POLI if asked[-1] == "/offerte-di-lavoro/" else article(T_POLI)
                rows, err, code = run(mod.cmd_list, argparse.Namespace(section="offerte", limit=None, pages=None, max_age=60), get=get, today=TODAY)
                self.assertEqual((rows, code, len(asked)), ([], ends, requests), refused_at)
                if ends == 6:
                    self.assertIn(f"the host refused (HTTP {refusal}), nothing more was asked of it", err)
                    self.assertIn("2 page(s) not read", err)


if __name__ == "__main__":
    unittest.main()
