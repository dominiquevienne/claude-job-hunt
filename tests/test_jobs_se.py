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
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


class JobsSeWalksTheListAndTakesASourceIdOnlyFromTheApplyLink(unittest.TestCase):
    """#2026, measured LIVE 2026-12-10 (Claude-User, `fetch-body.py`). `AF`, `STAD` and `VARA` are cards of
    `/lediga-jobb`, pages 1 and 2, VERBATIM. `ADVERT` keeps an advert's JobPosting, its note and its apply
    button verbatim, with the description replaced by a SYNTHETIC one (the real ones name recruiters)."""

    AF = '''<article class="row"><div class="logo-sq"  style="background:#006AA7" >
<!--[if BLOCK]><![endif]-->J
<!--[if ENDBLOCK]><![endif]--></div>
<div style="min-width:0"><h3><a href="https://jobs.se/jobb/handledare-solna-6b15081b8cce5">Handledare &quot;Solna&quot;</a></h3><div class="co">JobRivers</div><div class="meta"><span><svg class="ico"><use href="#i-pin"/></svg>Solna, Stockholms län</span><!--[if BLOCK]><![endif]--><span>Deltid</span><!--[if ENDBLOCK]><![endif]--><span>Övrigt</span></div></div><div class="side"><span class="age">2026-12-06</span><a class="btn btn-ghost" href="https://jobs.se/jobb/handledare-solna-6b15081b8cce5">Visa <svg class="ico"><use href="#i-arrow"/></svg></a></div></article>'''
    STAD = '''<article class="row"><div class="logo-sq" >
<!--[if BLOCK]><![endif]--><img src="https://media.theirstack.com/company/logo/domain/stockholm.se.jpeg" alt="Stockholms stad">
<!--[if ENDBLOCK]><![endif]--></div>
<div style="min-width:0"><h3><a href="https://jobs.se/jobb/sjostadsskolan-soker-en-engagerad-kurator-vikariat-75-100-6b14353593964">Sjöstadsskolan söker en engagerad kurator (vikariat) 75-100%</a></h3><div class="co">Stockholms stad</div><div class="meta"><span><svg class="ico"><use href="#i-pin"/></svg>Stockholm, Stockholms län</span><!--[if BLOCK]><![endif]--><!--[if ENDBLOCK]><![endif]--><span>Administration</span></div></div><div class="side"><span class="age">2026-12-05</span><a class="btn btn-ghost" href="https://jobs.se/jobb/sjostadsskolan-soker-en-engagerad-kurator-vikariat-75-100-6b14353593964">Visa <svg class="ico"><use href="#i-arrow"/></svg></a></div></article>'''
    VARA = '''<article class="row"><div class="logo-sq" >
<!--[if BLOCK]><![endif]--><img src="https://media.theirstack.com/company/logo/domain/academedia.se.jpeg" alt="Academedia Support">
<!--[if ENDBLOCK]><![endif]--></div>
<div style="min-width:0"><h3><a href="https://jobs.se/jobb/vi-soker-larare-i-matematik-och-no-for-ar-7-9-till-vittra-landborgen-6b14272523332">Vi söker lärare i matematik och NO för år 7-9 till Vittra Landborgen</a></h3><div class="co">Academedia Support</div><div class="meta"><span><svg class="ico"><use href="#i-pin"/></svg>Sverige</span><!--[if BLOCK]><![endif]--><span>Heltid</span><!--[if ENDBLOCK]><![endif]--><span>Utbildning, vetenskap och forskning</span></div></div><div class="side"><span class="age">2026-12-04</span><a class="btn btn-ghost" href="https://jobs.se/jobb/vi-soker-larare-i-matematik-och-no-for-ar-7-9-till-vittra-landborgen-6b14272523332">Visa <svg class="ico"><use href="#i-arrow"/></svg></a></div></article>'''
    AF_URL = "/jobb/handledare-solna-6b15081b8cce5"
    STAD_URL = "/jobb/sjostadsskolan-soker-en-engagerad-kurator-vikariat-75-100-6b14353593964"
    VARA_URL = "/jobb/vi-soker-larare-i-matematik-och-no-for-ar-7-9-till-vittra-landborgen-6b14272523332"
    ADVERT = '''<a class="btn btn-blue btn-lg" href="https://jobs.se/publicera-jobb">Publicera jobb</a>
<script type="application/ld+json">{"@context":"https://schema.org","@type":"JobPosting","title":"Titel","datePosted":"2026-12-06","employmentType":"FULL_TIME","hiringOrganization":{"@type":"Organization","name":"Firma"},"jobLocation":{"@type":"Place","address":{"@type":"PostalAddress","addressCountry":"SE","streetAddress":"%(town)s","addressLocality":"%(town)s","addressRegion":"%(region)s"}},"description":"Kontakta Prov Person, 000-0000000, prov@example.se"%(closes)s,"directApply":false}</script>
<div class="prose"><p>Kontakta Prov Person <a href="https://arbetsformedlingen.se/platsbanken/annonser/99999999">annons</a></p></div>
<a class="btn btn-blue btn-lg" style="width:100%%" href="%(link)s" target="_blank" rel="nofollow noopener noreferrer">Ansök hos arbetsgivaren <svg class="ico"><use href="#i-send"/></svg></a>'''
    AF_LINK = "https://arbetsformedlingen.se/platsbanken/annonser/31818843"
    LI_LINK = "https://www.linkedin.com/jobs/view/4498577360/"
    TODAY = datetime.date(2026, 12, 10)

    def _mod(self, gate=False):
        spec = importlib.util.spec_from_file_location("_t2026", os.path.join(SCRIPTS, "jobs_se.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        return mod

    def _advert(self, link, town="Solna", region="Stockholms län", closes=None):
        return self.ADVERT % {"link": link, "town": town, "region": region, "closes": f',"validThrough":"{closes}"' if closes else ""}

    def _page(self, *cards, stated=3, pager=()):
        return (f'<span data-bind="results-count">{stated} annonser</span><div class="rows">' + "\n".join(cards) + "</div><nav>"
                + "".join(f'<a href="https://jobs.se/lediga-jobb?page={n}">{n}</a>' for n in pager) + "</nav>")

    def _run(self, mod, bodies, **kw):
        sent = []
        a = argparse.Namespace(**{**{"limit": None, "pages": None, "details": 0, "max_age": 60}, **kw})

        def get(url):
            sent.append(url.replace(mod.BASE, ""))
            p = bodies.get(sent[-1], 404)
            return (p, "") if isinstance(p, int) else (200, p)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(a, get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def test_the_real_card_reads_exactly_and_a_plain_list_opens_no_advert(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {"/lediga-jobb": self._page(self.AF, self.STAD, self.VARA)})
        self.assertEqual((code, sent), (0, ["/lediga-jobb"]))
        self.assertEqual(recs[0], {
            "source": "jobs_se", "country": "SE", "ledger_id": "jobs_se:6b15081b8cce5", "id": "6b15081b8cce5",
            "url": "https://jobs.se/jobb/handledare-solna-6b15081b8cce5", "title": 'Handledare "Solna"', "employer": "JobRivers",
            "place": "Solna, Stockholms län", "employment": "Deltid", "category": "Övrigt", "posted": "2026-12-06"})
        self.assertEqual(tuple(recs[0]), mod.KEEP[:11])
        self.assertEqual([(r["employment"], r["category"]) for r in recs[1:]],
                         [(None, "Administration"), ("Heltid", "Utbildning, vetenskap och forskning")])
        self.assertIn("the site states 3 annonser; 1 page(s) of 1 read, 0 unread. Read 3 distinct adverts", err)
        self.assertIn("1 whose place is only «Sverige»", err)
        self.assertIn("no `same_as` — unread, not denied", err)
        self.assertNotIn("not met", err)

    def test_the_source_id_comes_from_the_apply_link_and_vara_is_counted_and_kept(self):
        mod = self._mod()
        pages = {"/lediga-jobb": self._page(self.AF, self.STAD, self.VARA),
                 self.AF_URL: self._advert(self.AF_LINK),
                 self.STAD_URL: self._advert("https://stockholmsstad.varbi.com/what:job/jobID:907924/type:job/where:123/apply:1",
                                             "Stockholm", closes="2026-12-27"),
                 self.VARA_URL: self._advert(self.LI_LINK, "Vara", "Västra Götalands län")}
        code, recs, err, _ = self._run(mod, pages, details=3)
        self.assertEqual(code, 0)
        self.assertEqual([r.get("same_as") for r in recs], ["platsbanken:31818843", "varbi:stockholmsstad.varbi.com:907924", None])
        self.assertNotIn("same_as", recs[2])
        self.assertEqual(tuple(recs[0]), mod.KEEP[:11] + mod.KEEP[13:])
        self.assertEqual([r["aggregated_from"] for r in recs], ["arbetsformedlingen.se", "stockholmsstad.varbi.com", "linkedin.com"])
        self.assertEqual([r["closes"] for r in recs], [None, "2026-12-27", None])
        self.assertEqual((recs[2]["place"], recs[2]["advert_place"]), ("Sverige", "Vara, Västra Götalands län"))
        self.assertIn("Platsbanken 1 · Varbi 1 · no same_as: LinkedIn 1, other 0, no apply link 0", err)
        self.assertIn("«Vara» (suspect, kept as written) 1", err)
        self.assertNotIn("Prov Person", json.dumps(recs) + err)
        self.assertNotIn("unread, not denied", err)

    def test_the_source_id_is_the_whole_link_and_matches_the_two_scripts_own_ledger_ids(self):
        mod = self._mod()
        for link, want in (
                (self.AF_LINK, "platsbanken:31818843"),
                ("https://www.arbetsformedlingen.se/platsbanken/annonser/31818843?x=1", "platsbanken:31818843"),
                ("https://axoconsulting.varbi.com/se/what:job/jobID:907886/type:job/where:62/apply:1", "varbi:axoconsulting.varbi.com:907886"),
                ("https://arbetsformedlingen.se/platsbanken/", None),
                ("https://example.se/?u=https://arbetsformedlingen.se/platsbanken/annonser/31818843", None),
                ("https://notarbetsformedlingen.se/platsbanken/annonser/31818843", None),
                ("https://example.se/what:job/jobID:907886/", None), (self.LI_LINK, None), ("", None)):
            self.assertEqual(mod.same_as(link), want, link)
        with open(os.path.join(SCRIPTS, "varbi.py"), encoding="utf-8") as f:
            self.assertIn('"ledger_id": f"{BOARD}:{host}:{jid}"', f.read())
        with open(os.path.join(SCRIPTS, "platsbanken.py"), encoding="utf-8") as f:
            self.assertIn('"ledger_id": f"platsbanken:{ident}"', f.read())

    def test_the_walk_follows_the_pages_named_keeps_a_repeat_once_and_says_what_was_not_met(self):
        mod = self._mod()
        pages = {"/lediga-jobb": self._page(self.AF, pager=(2, 3), stated=4), "/lediga-jobb?page=2": self._page(self.AF, self.STAD, pager=(1, 3)),
                 "/lediga-jobb?page=3": self._page(self.VARA, pager=(1, 2))}
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual((code, sent), (0, ["/lediga-jobb", "/lediga-jobb?page=2", "/lediga-jobb?page=3"]))
        self.assertEqual(len(recs), 3)
        self.assertIn("(1 repeats inside the walk)", err)
        self.assertIn("states 4 annonser (3 by the last page read)", err)
        self.assertIn("3 read against 4 stated: +1 not met", err)
        pages["/lediga-jobb?page=3"] = "<h2>Inga annonser matchar</h2>"
        code, recs, err, _ = self._run(mod, pages)
        self.assertEqual((code, len(recs)), (0, 2))

    def test_an_unread_page_is_named_and_partial_and_the_walk_goes_on_unless_the_site_refuses(self):
        mod = self._mod()
        pages = {"/lediga-jobb": self._page(self.AF, pager=(2, 3)), "/lediga-jobb?page=2": 500, "/lediga-jobb?page=3": self._page(self.VARA)}
        code, recs, err, _ = self._run(mod, pages)
        self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 2))
        self.assertIn("1 unread (2)", err)
        pages["/lediga-jobb?page=2"] = 429
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual((code, len(recs), len(sent)), (mod.EXIT_PARTIAL, 1, 2))
        self.assertIn("STOPPED by the site stopped answering at page 2", err)
        long = {"/lediga-jobb": self._page(self.AF, pager=(2, 3, 4, 5, 6)), **{f"/lediga-jobb?page={n}": 500 for n in (2, 3, 4)},
                "/lediga-jobb?page=5": self._page(self.STAD, pager=(6,)), "/lediga-jobb?page=6": self._page(self.VARA)}
        _, recs, err, sent = self._run(mod, long)
        self.assertEqual((len(recs), len(sent)), (1, 4))                 # three unread in a row end the walk
        self.assertIn("STOPPED by the site stopped answering at page 4", err)
        _, recs, _, _ = self._run(mod, {**long, "/lediga-jobb?page=4": self._page(self.STAD, pager=(6,)), "/lediga-jobb?page=5": 500})
        self.assertEqual(len(recs), 3)                                   # two, then one: not three in a row
        pages["/lediga-jobb?page=2"] = "<html>changed</html>"
        code, _, err, _ = self._run(mod, pages)
        self.assertEqual(code, mod.EXIT_PARTIAL)
        for broken in ("<html>changed</html>", "<h2>Inga annonser matchar</h2>", self._page(self.AF.replace("<h3>", "<h4>"))):
            code, recs, err, _ = self._run(mod, {"/lediga-jobb": broken})
            self.assertEqual((code, recs), (mod.EXIT_PARTIAL, []))
            self.assertIn("not an empty board", err)

    def test_an_old_advert_is_counted_the_window_can_be_lifted_and_an_undated_one_is_emitted(self):
        mod = self._mod()
        edge, old = self.STAD.replace("2026-12-05", "2026-10-11"), self.VARA.replace("2026-12-04", "2026-10-10")
        pages = {"/lediga-jobb": self._page(self.AF.replace("2026-12-06", "igår"), edge, old)}
        code, recs, err, _ = self._run(mod, pages)
        self.assertEqual((code, [r["posted"] for r in recs]), (0, [None, "2026-10-11"]))
        self.assertIn("1 published before 2026-10-11 (--max-age 60)", err)
        self.assertIn("1 undated", err)
        self.assertNotIn("not met", err)
        _, recs, err, _ = self._run(mod, pages, max_age=0)
        self.assertEqual(len(recs), 3)
        self.assertIn("none for age (--max-age 0)", err)

    def test_a_passed_deadline_sets_aside_the_last_day_is_open_and_a_repeated_deadline_is_printed(self):
        mod = self._mod()
        pages = {"/lediga-jobb": self._page(self.AF, self.STAD, self.VARA), self.AF_URL: self._advert(self.AF_LINK, closes="2026-12-09"),
                 self.STAD_URL: self._advert(self.LI_LINK, closes="2026-12-10"), self.VARA_URL: self._advert(self.LI_LINK, closes="2026-12-10")}
        code, recs, err, _ = self._run(mod, pages, details=3)
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["6b14353593964", "6b14272523332"]))
        self.assertIn("1 closed by their own deadline", err)
        self.assertIn("commonest deadline 2026-12-10, on 2", err)

    def test_details_opens_only_n_and_an_advert_not_read_is_emitted_from_its_card_and_partial(self):
        mod = self._mod()
        pages = {"/lediga-jobb": self._page(self.AF, self.STAD, self.VARA), self.AF_URL: "<html>changed</html>", self.STAD_URL: self._advert(self.LI_LINK)}
        code, recs, err, sent = self._run(mod, pages, details=2)
        self.assertEqual((code, len(recs), sent), (mod.EXIT_PARTIAL, 3, ["/lediga-jobb", self.AF_URL, self.STAD_URL]))
        self.assertEqual(["closes" in r for r in recs], [False, True, False])
        self.assertIn("the first 2 adverts in the window were opened, 1 of them unread", err)
        self.assertIn("the other adverts were not opened", err)
        pages[self.AF_URL] = 403
        code, recs, err, sent = self._run(mod, pages, details=3)
        self.assertEqual((code, len(recs), sent), (mod.EXIT_PARTIAL, 3, ["/lediga-jobb", self.AF_URL]))
        self.assertIn("STOPPED opening, the site refused one", err)

    def test_a_tender_is_counted_apart_a_foreign_place_gets_no_country_and_a_changed_card_is_misread(self):
        mod = self._mod()
        tender = self.STAD.replace(self.STAD_URL, "/upphandlingar/stadning-6b14353593964")
        abroad = self.VARA.replace("</svg>Sverige", "</svg>Oslo")
        code, recs, err, _ = self._run(mod, {"/lediga-jobb": self._page(self.AF, tender, abroad)})
        self.assertEqual((code, [r["country"] for r in recs]), (0, ["SE", None]))
        self.assertIn("1 tender(s), 0 scholarship(s), 0 card(s) misread", err)
        self.assertIn("1 with no country established", err)
        changed = self.STAD.replace("<h3>", "<h4>")
        code, recs, err, _ = self._run(mod, {"/lediga-jobb": self._page(self.AF, changed)})
        self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))
        self.assertIn("1 card(s) misread", err)

    def test_a_vara_on_the_card_is_counted_and_a_stop_is_printed(self):
        mod = self._mod()
        pages = {"/lediga-jobb": self._page(self.VARA.replace("</svg>Sverige", "</svg>Vara, Västra Götalands län"),
                                            self.STAD.replace("</svg>Stockholm,", "</svg>Varaberg,"), pager=(2,))}
        code, recs, err, sent = self._run(mod, pages, pages=1)
        self.assertEqual((code, recs[0]["place"], len(sent)), (0, "Vara, Västra Götalands län", 1))
        self.assertIn("1 whose card says «Vara»", err)
        self.assertIn("STOPPED by --pages 1", err)
        _, recs, err, _ = self._run(mod, pages, limit=1)
        self.assertEqual(len(recs), 1)
        self.assertIn("STOPPED by --limit 1", err)

    def test_a_contact_in_a_title_leaves_neither_by_the_title_nor_by_the_address_and_is_declared(self):
        mod = self._mod()                        # the shape of a live title of 2026-12-10, with a synthetic number
        tel = self.AF.replace("Handledare &quot;Solna&quot;", "Taxi förare Uber &amp; Bolt 0700000000").replace("handledare-solna-", "taxi-forare-uber-bolt-0700000000-")
        dates = self.STAD.replace("(vikariat) 75-100%", "Uppdragsperiod 2026-03-30-2027-03-31")
        pay = self.VARA.replace("Vittra Landborgen</a>", "(20 000 - 40 000:-/mån)</a>")
        code, recs, err, _ = self._run(mod, {"/lediga-jobb": self._page(tel, dates, pay)})
        self.assertEqual(code, 0)
        self.assertEqual((recs[0]["title"], recs[0]["url"]), ("Taxi förare Uber & Bolt [telephone withheld]",
                                                              "https://jobs.se/jobb/taxi-forare-uber-bolt-6b15081b8cce5"))
        self.assertEqual((recs[0]["contacts_withheld"], recs[0]["withheld_fields"]), (True, ["telephone"]))
        self.assertNotIn("0700000000", json.dumps(recs))
        self.assertTrue(recs[1]["title"].endswith("2026-03-30-2027-03-31") and recs[2]["title"].endswith("(20 000 - 40 000:-/mån)"))
        self.assertNotIn("contacts_withheld", recs[1])
        self.assertIn("1 with a contact withheld from the title", err)
        self.assertEqual(mod.scrub("Skriv till prov@example.se"), "Skriv till [e-mail withheld]")

    def test_a_scholarship_is_counted_apart_and_the_officer_who_handles_them_is_a_post(self):
        mod = self._mod()
        grant = self.STAD.replace("Sjöstadsskolan söker en engagerad kurator (vikariat) 75-100%", "Stipendium för Utlandsstudier")   # a live title
        post = self.VARA.replace("Vi söker lärare i matematik och NO för år 7-9 till Vittra Landborgen", "Stipendiehandläggare")
        code, recs, err, _ = self._run(mod, {"/lediga-jobb": self._page(self.AF, grant, post)})
        self.assertEqual((code, [r["title"] for r in recs]), (0, ['Handledare "Solna"', "Stipendiehandläggare"]))
        self.assertIn("1 scholarship(s)", err)

    def test_the_gate_asks_the_rules_first_then_refuses_every_shape_but_the_three(self):
        mod = self._mod(gate=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": True, "reason": "ok"}
        for ok in ("/lediga-jobb", "/lediga-jobb?page=825", self.AF_URL):
            self.assertTrue(mod.gate(mod.BASE + ok)["allowed"])
        refused = ("/upphandlingar", "/upphandlingar?page=2", "/lediga-jobb?q=kock", "/lediga-jobb?ort=solna", "/lediga-jobb?lan=x",
                   "/lediga-jobb?page=2&q=kock", "/api/jobs", "/profile", "/logga-in", "/publicera-jobb")
        for path in refused:
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate(mod.BASE + path)
            self.assertEqual(e.exception.code, mod.EXIT_REFUSED, path)
            self.assertEqual(asked[-1], ("jobs.se", path, ("claude-user",)))
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            mod.gate(self.LI_LINK)

    def test_a_refusal_of_the_rules_stops_before_any_request_and_unknown_rules_are_told_apart(self):
        for said, code in ((False, 7), (None, 8)):
            mod = self._mod(gate=True)
            mod.robots_allowed = lambda host, path, agents: {"allowed": said, "reason": "the rules"}
            with self.subTest(said), mock.patch.object(mod._gated, "urlopen", side_effect=AssertionError("a request left")), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(mod.BASE + "/lediga-jobb")
            self.assertEqual(e.exception.code, code)


if __name__ == "__main__":
    unittest.main(verbosity=2)
