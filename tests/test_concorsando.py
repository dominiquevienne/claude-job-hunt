"""`concorsando.py`, Concorsando, Italy (#2206). No test here reaches the network."""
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
        mod = load("concorsando", gated=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": allowed, "reason": "the test's rule"}
        mod._gated.urlopen = lambda *a, **k: self.fail("a request left")
        mod._PACE.wait = lambda: None
        _, err, code = run(mod.fetch, "https://www.concorsando.it/blog/concorsi-pubblici-non-scaduti/")
        self.assertEqual(asked, [("www.concorsando.it", "/blog/concorsi-pubblici-non-scaduti/", ("claude-user",))])
        return code

    def test_a_refusal_stops_with_7_and_unknown_rules_with_8(self):
        saved = load("concorsando")._gated.urlopen
        try:
            self.assertEqual((self._gate(False), self._gate(None)), (7, 8))
        finally:
            load("concorsando")._gated.urlopen = saved


# LIVE bodies of 2026-12-10 13:14Z and 13:23Z, reduced: pictures and the descriptions cut.
FILTERS = r'''<div class="filtribandi-toolbar"><select class="filtribandi-toolbar-select" data-filtro="regione"><option value="0">Tutte le aree geografiche</option><option value="12387">Abruzzo</option><option value="12388">Basilicata</option><option value="12389">Calabria</option><option value="12390">Campania</option><option value="12391">Emilia-Romagna</option><option value="12392">Friuli-Venezia Giulia</option><option value="12393">Lazio</option><option value="12394">Liguria</option><option value="12395">Lombardia</option><option value="12396">Marche</option><option value="12397">Molise</option><option value="12514">Nazionale</option><option value="12366">Piemonte</option><option value="12398">Puglia</option><option value="12399">Sardegna</option><option value="12400">Sicilia</option><option value="12401">Toscana</option><option value="12402">Trentino-Alto-Adige</option><option value="12403">Umbria</option><option value="12404">Valle d&#039;Aosta</option><option value="12405">Veneto</option></select><select class="filtribandi-toolbar-select" data-filtro="settore"><option value="0">Tutti i settori</option><option value="12214">Scuola</option><option value="12211">Settore Amministrativo – Contabile – Giuridico</option><option value="12215">Settore Forze Armate e di Polizia</option><option value="12216">Settore Sanitario</option><option value="12546">Settore Socio Assistenziale</option><option value="12212">Settore Tecnico Scientifico</option><option value="13456">Settore Turismo e Cultura</option></select></div>'''
VITERBO = r'''<a class="filtribandi-card filtribandi-countdown" style="--filtribandi-bordo:#e93c36" data-id="8394" aria-expanded="false" data-inizio-ts="1794351600" data-fine-ts="1796943540" data-cerca="22 posti di infermiere presso asl viterbo asl viterbo" data-regione="12393" data-settore="12216" data-titolostudio="12210" href="https://www.concorsando.it/blog/concorsi/22-posti-di-infermiere-presso-asl-viterbo/" data-wpel-link="internal"><div class="filtribandi-main"><div class="filtribandi-top"><span class="filtribandi-pill">Primo piano</span></div><h3 class="filtribandi-titolo">22 posti di infermiere presso ASL Viterbo</h3><div class="filtribandi-studio"><em>Titolo di Studio</em><span>Laurea</span></div><div class="filtribandi-scad"><span class="filtribandi-scad-data">Scade il <b>10 Dicembre 2026</b> alle 23:59</span><span class="filtribandi-scad-resta">tra 0 giorni</span></div><div class="filtribandi-barra"><i style="width:98.6%"></i></div></div></a>'''
TRAINEES = r'''<a class="filtribandi-card filtribandi-countdown" style="--filtribandi-bordo:#4db561" data-id="1537" aria-expanded="false" data-inizio-ts="1804806000" data-fine-ts="1807480740" data-cerca="100 posti di tirocinanti presso la corte dei conti corte dei conti" data-regione="12514" data-settore="12211" data-titolostudio="12210" href="https://www.concorsando.it/blog/concorsi/100-posti-di-tirocinanti-presso-la-corte-dei-conti/" data-wpel-link="internal"><div class="filtribandi-main"><div class="filtribandi-top"><span class="filtribandi-pill">Primo piano</span></div><h3 class="filtribandi-titolo">100 posti di tirocinanti presso la Corte dei Conti</h3><div class="filtribandi-studio"><em>Titolo di Studio</em><span>Laurea</span></div><div class="filtribandi-scad"><span class="filtribandi-scad-data">Scade il <b>11 Aprile 2027</b> alle 23:59</span><span class="filtribandi-scad-resta">tra 122 giorni</span></div><div class="filtribandi-barra"><i style="width:0%"></i></div></div></a>'''
P_VITERBO = r'''<div class="filtribandi-dettaglio"><div class="filtribandi-dett-header"><div class="filtribandi-dett-riga-alta"><span class="filtribandi-pill">&#9679; Primo piano</span><span class="filtribandi-dett-meta-voce filtribandi-dett-meta-studio"><em>Titolo di Studio</em><span class="filtribandi-dett-studio-badges"><span class="filtribandi-dett-studio-badge">Laurea</span></span></span></div><h1 class="filtribandi-dett-titolo">22 posti di infermiere presso ASL Viterbo</h1><div class="filtribandi-dett-scadenza filtribandi-countdown" style="--filtribandi-bordo:#e93c36" data-inizio-ts="1794351600" data-fine-ts="1796943540"><div class="filtribandi-scad"><span class="filtribandi-scad-data">Scade il <b>10 Dicembre 2026</b> alle 23:59</span><span class="filtribandi-scad-resta">tra 0 giorni</span></div><div class="filtribandi-barra"><i style="width:98.7%"></i></div><div class="filtribandi-dett-meta"><span class="filtribandi-dett-meta-voce"><span class="dashicons dashicons-clock"></span>Aperto dal 11/11/2026</span></div></div></div><div class="filtribandi-dett-box"><h3>Dettagli concorso</h3></div><div class="filtribandi-dett-box filtribandi-dett-box-ente"><div class="filtribandi-dett-ente">
<div class="filtribandi-dett-ente-testo"><h3>Ente</h3><strong class="filtribandi-dett-ente-nome">ASL Viterbo</strong><span class="filtribandi-dett-ente-sede">Via Enrico Fermi, 15, 01100 Viterbo VT</span><a class="filtribandi-dett-link-ente" href="https://www.concorsando.it/blog/concorsi-pubblici-non-scaduti/?filtro-ente=105#filtribandi-risultati" data-lista="https://www.concorsando.it/blog/wp-json/filtribandi/v1/enti/105/lista" data-wpel-link="internal">Vedi tutti i concorsi dello stesso ente <span aria-hidden="true">&rarr;</span></a></div></div></div><div class="filtribandi-dett-box"><h3>Link utili</h3><div class="filtribandi-dett-link-griglia"><a class="filtribandi-dett-link" href="https://www.asl.vt.it/storage/uploads/contests/c3d6d187b79f20d7d54a9676d2a70bce.pdf" target="_blank" rel="noopener nofollow external" data-wpel-link="external">Bando di concorso<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://www.gazzettaufficiale.it/atto/concorsi/caricaDettaglioAtto/originario?atto.dataPubblicazioneGazzetta=2026-11-10&#038;atto.codiceRedazionale=26E06154" target="_blank" rel="noopener" data-wpel-link="exclude">Pagina ufficiale<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://www.concorsando.it/blog/concorso-asl-viterbo-infermieri-2026/" target="_blank" rel="noopener" data-wpel-link="internal">Guida alla partecipazione<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://www.concorsando.it/blog/concorso-asl-viterbo-infermieri-2026/" target="_blank" rel="noopener" data-wpel-link="internal">Guida allo studio<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://academy.concorsando.it/" target="_blank" rel="noopener" data-wpel-link="internal">Corso online<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://www.concorsando.it/blog/manuali-per-concorsi-pubblicitag/infermieri/" target="_blank" rel="noopener" data-wpel-link="internal">Manuali<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://www.facebook.com/groups/concorsiinfermiericoncorsando" target="_blank" rel="noopener nofollow external" data-wpel-link="external">Gruppo di Studio FB<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://t.me/+-PRpJufrktg1YzU0" target="_blank" rel="noopener nofollow external" data-wpel-link="external">Gruppo Telegram<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a></div>'''
P_TRAINEES = r'''<div class="filtribandi-dettaglio"><div class="filtribandi-dett-header"><div class="filtribandi-dett-riga-alta"><span class="filtribandi-pill">&#9679; Primo piano</span><span class="filtribandi-dett-meta-voce filtribandi-dett-meta-studio"><em>Titolo di Studio</em><span class="filtribandi-dett-studio-badges"><span class="filtribandi-dett-studio-badge">Laurea</span></span></span></div><h1 class="filtribandi-dett-titolo">100 posti di tirocinanti presso la Corte dei Conti</h1><div class="filtribandi-dett-scadenza filtribandi-countdown" style="--filtribandi-bordo:#4db561" data-inizio-ts="1804806000" data-fine-ts="1807480740"><div class="filtribandi-scad"><span class="filtribandi-scad-data">Scade il <b>11 Aprile 2027</b> alle 23:59</span><span class="filtribandi-scad-resta">tra 122 giorni</span></div><div class="filtribandi-barra"><i style="width:0%"></i></div><div class="filtribandi-dett-meta"><span class="filtribandi-dett-meta-voce"><span class="dashicons dashicons-clock"></span>Aperto dal 12/03/2027</span></div></div></div><div class="filtribandi-dett-box"><h3>Dettagli concorso</h3></div><div class="filtribandi-dett-box filtribandi-dett-box-ente"><div class="filtribandi-dett-ente">
<div class="filtribandi-dett-ente-testo"><h3>Ente</h3><strong class="filtribandi-dett-ente-nome">Corte dei Conti</strong><span class="filtribandi-dett-ente-sede">Viale Giuseppe Mazzini, n. 105 - 00195 Roma</span><a class="filtribandi-dett-link-ente" href="https://www.concorsando.it/blog/concorsi-pubblici-non-scaduti/?filtro-ente=758#filtribandi-risultati" data-lista="https://www.concorsando.it/blog/wp-json/filtribandi/v1/enti/758/lista" data-wpel-link="internal">Vedi tutti i concorsi dello stesso ente <span aria-hidden="true">&rarr;</span></a></div></div></div><div class="filtribandi-dett-box"><h3>Link utili</h3><div class="filtribandi-dett-link-griglia"><a class="filtribandi-dett-link" href="https://portale.inpa.gov.it/api/media/06758e3b-3222-4eb4-b420-64d0368cadb3" target="_blank" rel="noopener nofollow external" data-wpel-link="external">Bando di concorso<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://www.inpa.gov.it/bandi-e-avvisi/dettaglio-bando-avviso/?concorso_id=73646f7e4f3845b8a6224d09dbf960eb" target="_blank" rel="noopener nofollow external" data-wpel-link="external">Pagina ufficiale<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://www.concorsando.it/blog/selezione-corte-dei-conti-laureati-tirocinanti-2026/" target="_blank" rel="noopener" data-wpel-link="internal">Guida alla partecipazione<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a><a class="filtribandi-dett-link" href="https://www.concorsando.it/blog/selezione-corte-dei-conti-laureati-tirocinanti-2026/" target="_blank" rel="noopener" data-wpel-link="internal">Guida allo studio<span class="filtribandi-dett-link-freccia" aria-hidden="true">&rarr;</span></a></div>'''


class TheSelectionGivesItsNoticesAndTheirOfficialPage(unittest.TestCase):
    V, T = "22-posti-di-infermiere-presso-asl-viterbo", "100-posti-di-tirocinanti-presso-la-corte-dei-conti"

    def _run(self, cards, pages=None, limit=None, today=TODAY, code=200):
        mod = load("concorsando")
        pages = {self.V: P_VITERBO, self.T: P_TRAINEES} if pages is None else pages
        asked = []

        def get(url):
            if url == mod.LIST:
                return code, FILTERS + "".join(cards)
            asked.append(url.split("/")[-2])
            return (200, pages[asked[-1]]) if asked[-1] in pages else (404, "")
        return (*run(mod.cmd_list, argparse.Namespace(limit=limit, max_age=60), get=get, today=today), asked, mod)

    def test_the_real_cards_read_exactly(self):
        rows, err, code, asked, mod = self._run([VITERBO, TRAINEES])
        self.assertEqual(code, 0)
        self.assertEqual([tuple(r) for r in rows], [mod.KEEP, mod.KEEP])
        self.assertEqual(rows[0], {
            "source": "concorsando", "country": "IT", "ledger_id": "concorsando:" + self.V, "id": self.V,
            "url": "https://www.concorsando.it/blog/concorsi/" + self.V + "/", "title": "22 posti di infermiere presso ASL Viterbo",
            "employer": "ASL Viterbo", "regions": ["Lazio"], "sector": "Settore Sanitario", "posts": 22, "education": "Laurea",
            "opens": "2026-11-11", "closes": "2026-12-10", "aggregated_from": "www.gazzettaufficiale.it", "same_as": None,
            "official_url": "https://www.gazzettaufficiale.it/atto/concorsi/caricaDettaglioAtto/originario?atto.dataPubblicazioneGazzetta=2026-11-10&atto.codiceRedazionale=26E06154",
            "withheld_fields": None, "contacts_withheld": None})
        self.assertEqual((rows[1]["same_as"], rows[1]["aggregated_from"], rows[1]["opens"], rows[1]["closes"], rows[1]["regions"]),
                         ("inpa:73646f7e4f3845b8a6224d09dbf960eb", "www.inpa.gov.it", "2027-03-12", "2027-04-11", ["Nazionale"]))
        self.assertIn("**2 emitted**", err)
        self.assertIn("A SELECTION", err)
        self.assertIn("never to be summed with the adapter `inpa`", err)
        self.assertIn("1 not open for applications yet", err)

    def test_an_inpa_document_that_is_not_a_notice_is_no_same_as(self):
        page = P_TRAINEES.replace("https://www.inpa.gov.it/bandi-e-avvisi/dettaglio-bando-avviso/?concorso_id=73646f7e4f3845b8a6224d09dbf960eb",
                                  "https://www.inpa.gov.it/bandi-e-avvisi/")
        self.assertNotEqual(page, P_TRAINEES)
        rows, *_ = self._run([TRAINEES], {self.T: page})
        self.assertEqual((rows[0]["same_as"], rows[0]["aggregated_from"]), (None, "www.inpa.gov.it"))

    def test_the_last_day_is_open_and_the_next_one_closed_without_a_request(self):
        rows, err, code, asked, _ = self._run([VITERBO], today=datetime.date(2026, 12, 11))
        self.assertEqual((rows, code, asked), ([], 0, []))
        self.assertIn("1 closed by the advert's own date", err)
        self.assertIn("0 open today among the 1 read", err)

    def test_a_repeat_is_counted_once_and_a_limit_is_said(self):
        rows, err, code, asked, _ = self._run([VITERBO, VITERBO, TRAINEES], limit=1)
        self.assertEqual((len(rows), asked, code), (1, [self.V], 0))
        self.assertIn("1 repeat(s) counted once", err)
        self.assertIn("STOPPED by --limit 1: 1 notice(s) not opened", err)

    def test_an_unread_notice_is_emitted_from_its_card_and_the_run_is_partial(self):
        for pages in ({}, {self.V: "<html><h1>altro</h1></html>"}):
            rows, err, code, *_ = self._run([VITERBO], pages)
            self.assertEqual((code, rows[0]["employer"], rows[0]["closes"], rows[0]["posts"]), (6, None, "2026-12-10", 22))
            self.assertIn("no notice read on it", err)

    def test_a_changed_page_is_a_misreading_never_an_empty_board(self):
        rows, err, code, *_ = self._run([VITERBO.replace("filtribandi-card", "altra-card")])
        self.assertEqual((rows, code), ([], 6))
        self.assertIn("a misreading, not an empty board", err)
        self.assertEqual(self._run([VITERBO], code=503)[2], 6)
        rows, err, code, *_ = self._run([VITERBO, TRAINEES.replace("filtribandi-titolo", "t")])
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("1 card(s) not readable", err)

    def test_a_contact_in_a_title_is_taken_out_and_said(self):
        card = VITERBO.replace("presso ASL Viterbo</h3>", "tel. 0761 555 0123 o uno@example.it</h3>")
        rows, *_ = self._run([card])
        self.assertEqual(rows[0]["title"], "22 posti di infermiere tel. [telephone withheld] o [e-mail withheld]")
        self.assertEqual((rows[0]["withheld_fields"], rows[0]["contacts_withheld"]), (["title:e-mail", "title:telephone"], True))
        rows, *_ = self._run([VITERBO.replace("presso ASL Viterbo</h3>", "Bando 2026 2027</h3>")])
        self.assertEqual((rows[0]["title"], rows[0]["contacts_withheld"]), ("22 posti di infermiere Bando 2026 2027", None))



class ARefusalEndsTheRequests(unittest.TestCase):
    def test_the_first_refusal_is_the_last_request_and_nothing_undated_is_invented(self):
        for refusal in (401, 403, 429):
            mod, asked = load("concorsando"), []

            def get(url):
                asked.append(url)
                return (200, FILTERS + VITERBO + TRAINEES) if url == mod.LIST else (refusal, "")
            rows, err, code = run(mod.cmd_list, argparse.Namespace(limit=None, max_age=60), get=get, today=TODAY)
            self.assertEqual((rows, code, len(asked)), ([], 6, 2))
            self.assertIn(f"the host refused (HTTP {refusal}). 2 notice(s) not read", err)

    def test_a_refusal_of_the_page_itself_is_a_refusal_not_a_changed_markup(self):
        mod = load("concorsando")
        self.assertEqual(run(mod.cmd_list, argparse.Namespace(limit=None, max_age=60), get=lambda url: (403, ""), today=TODAY)[2], 7)


if __name__ == "__main__":
    unittest.main()
