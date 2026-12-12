"""Four readers that returned zero while their site answered — 2026-12-10.

`eleman` (an `id` added to the card), `jobindex` (the results block renamed),
`jobbkk` (the store's three keys renamed) and `eezy` (the whole site replaced).
Fixtures are cut from the pages read that day; names, addresses and numbers of
persons are invented. No network.
"""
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
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location("_sante_a_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(fn, *args, **kw):
    """`(exit code or None, records, stderr)`."""
    out, err, code = io.StringIO(), io.StringIO(), None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*args, **kw)
        except SystemExit as e:
            code = e.code
    text = out.getvalue()
    rows = [json.loads(l) for l in text.splitlines() if l.startswith("{\"")]
    return code, rows, err.getvalue()


class ElemanCardsCarryAnIdAfterTheirClass(unittest.TestCase):
    CARD = ('<div class="c-box__body ilan_listeleme_bol %s" id="ilan_id_%d"> <a href="https://www.eleman.net/is-ilani/%s-i%d" title="x iş ilanı" target="_blank"> '
            '<h3 class="c-showcase-box__title u-gap-bottom-xsmall">%s <div class="ilantik-grubu"><div class="ilantik" title="Telefonla başvuru yapabilirsiniz."> '
            '<span class="ilantik-ikon"><i class="hgi"></i></span></div> <div class="ilantik" title="Maaş Bilgisi Olan"><span class="ilantik-ikon"><i class="hgi"></i></span></div></div></h3> '
            '<div class="l-flex"><span class="c-showcase-box__body c-showcase-box c-showcase-box--lite"> <span class="c-showcase-box__subtitle"><i class="hgi"></i> NWG SERVİS <br> '
            '<i class="hgi"></i> İstanbul Anadolu - Ataşehir</span> <span class="c-showcase-box__text u-equalize-line-height " style="x"><i class="hgi hgi-eraser-add"></i> '
            '<span style="line-height:1;">Yemek Kartı</span></span> <span class="c-showcase-box__text " style="line-height:1.5;">Temizlik personelleri alınacaktır...</span></span> '
            '<div class="u-flex"></div></div> </a></div>')
    PAGER = '<select><option value="0" selected="selected">1 / 1</option></select>'

    def test_a_card_with_an_id_is_read_whole(self):
        mod = load("eleman")
        page = self.PAGER + self.CARD % ("", 4823036, "temizlik-gorevlisi", 4823036, "Temizlik Görevlisi") \
            + self.CARD % ("renkli-ilan", 4823033, "merchandiser", 4823033, "Merchandiser")
        mod.request = lambda url: (200, page)
        code, rows, err = run(mod.cmd_list, argparse.Namespace(city=None, pages=10, limit=None))
        self.assertIsNone(code, err)
        self.assertEqual([(r["id"], r["title"], r["employer"], r["place"], r["benefits"], r["apply_by_telephone"], r["salary_stated"], r["highlighted"]) for r in rows],
                         [("4823036", "Temizlik Görevlisi", "NWG SERVİS", "İstanbul Anadolu - Ataşehir", "Yemek Kartı", True, True, False),
                          ("4823033", "Merchandiser", "NWG SERVİS", "İstanbul Anadolu - Ataşehir", "Yemek Kartı", True, True, True)])
        self.assertIn("2 emitted over 1 page(s)", err)

    def test_an_ad_past_its_own_closing_date_is_not_emitted(self):
        mod = load("eleman")
        ld = {"@type": "JobPosting", "title": "Garson", "datePosted": "2026-11-01", "validThrough": "2026-12-09", "description": "x"}
        page = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"
        mod.request = lambda url: (200, page)
        a = argparse.Namespace(url="https://www.eleman.net/is-ilani/garson-i1")
        mod.utc_today = lambda: datetime.date(2026, 12, 10)
        code, rows, err = run(mod.cmd_ad, a)
        self.assertEqual((code, rows), (3, []))
        self.assertIn("closed on 2026-12-09", err)
        mod.utc_today = lambda: datetime.date(2026, 12, 9)   # its last day still counts
        code, rows, err = run(mod.cmd_ad, a)
        self.assertEqual((code, rows[0]["valid_through"]), (None, "2026-12-09"))


class JobindexResultsBlockIsFoundByItsPrefix(unittest.TestCase):
    @staticmethod
    def _row(tid, first="2026-12-10", last="2027-01-07", deadline=None):
        return {"tid": tid, "headline": "Teknisk værkfører", "companytext": "Firma A/S", "area": "Rødding", "firstdate": first,
                "lastdate": last, "apply_deadline": deadline, "home_workplace": False, "is_archived": False}

    @staticmethod
    def _page(rows, block="jobsearch/result_app/list"):
        sr = {"hitcount": 17087, "page_size": 20, "total_pages": 855, "results": rows}
        stash = {"common": {"lang": "da"}, "jobsearch/result_app_other": {"storeData": {}}, block: {"mountSelector": "#jobsearch-app", "storeData": {"searchResponse": sr}}, "login": {}}
        return "<script>//<![CDATA[\nvar Stash = " + json.dumps(stash) + ";\n\n//]]></script>"

    def _search(self, page, **kw):
        mod = load("jobindex")
        mod.get = lambda url: (200, page)
        a = argparse.Namespace(q="", area=None, with_text=False, limit=0, max_age=60)
        return run(mod.cmd_search, a, today=datetime.date(2026, 12, 10))

    def test_the_renamed_block_is_read_beside_the_sites_count(self):
        code, rows, err = self._search(self._page([self._row("h1723505")]))
        self.assertIsNone(code, err)
        self.assertEqual((rows[0]["ledger_id"], rows[0]["title"], rows[0]["company"], rows[0]["location"], rows[0]["lastdate"]),
                         ("jobindex:h1723505", "Teknisk værkfører", "Firma A/S", "Rødding", "2027-01-07"))
        self.assertIn("1 emitted of 1 returned on page 1; the site states hitcount 17087", err)

    def test_a_block_of_another_name_stays_a_reading_fault(self):
        code, rows, err = self._search(self._page([self._row("h1")], block="other/app"))
        self.assertEqual((code, rows), (6, []))

    def test_closed_and_undeadlined_old_ads_are_set_aside_and_counted(self):
        rows = [self._row("h1", last="2026-12-09"), self._row("h2", deadline="2026-12-09T22:59:59Z"), self._row("h3", last="2026-12-10"),
                self._row("h4", first="2026-10-01", last=None), self._row("h5", first="2026-11-01", last=None), self._row("h6", first="2026-01-01")]
        code, got, err = self._search(self._page(rows))
        self.assertIsNone(code, err)
        self.assertEqual([r["id"] for r in got], ["h3", "h5", "h6"])
        self.assertIn("Set aside: 2 past their own closing date, 1 without one and up for more than 60 days", err)

    def test_the_ads_own_section_is_read_and_its_contact_line_withheld(self):
        mod = load("jobindex")
        link = '<a href="https://www.jobindex.dk/jobannonce/h1/slug">x</a>'
        ad = ('<nav>34.100 job i dag</nav><section class="container my-4"><article><h1>T</h1><section class="jobtext-jobad__body">\n<p>Som teknisk\nværkfører siden 1936.</p>'
              '<section><p>Frist 10.12.2026.</p></section><p>Ring til Direktør Hans Hansen på 1234 5678 eller <a href="mailto:job@firma.example">job@firma.example</a>.</p>'
              "<p>Vi glæder os.</p></section></article></section><footer>menu</footer>")
        mod.get = lambda url: (200, ad if "/jobannonce/" in url else link)
        t = mod.ad_text("h1")
        self.assertEqual(t["text"], "Som teknisk værkfører siden 1936.\nFrist 10.12.2026.\n[contact withheld]\nVi glæder os.")
        self.assertEqual((t["withheld_fields"], t["contacts_withheld"]), (["e-mail", "telephone"], True))
        self.assertNotIn("Hansen", json.dumps(t))


class JobbkkStoreIsReadUnderItsNewKeys(unittest.TestCase):
    @staticmethod
    def _rec(i, refreshed="2026-12-10 08:33:58", **kw):
        return dict({"jobpost_id": i, "company_id": 9, "company_name": "บริษัท ก", "position": "P%d" % i, "detail": "งาน {ก} \"ข\"", "salary_start": 14000, "salary_end": 15000,
                     "salary_not_show": "0", "created_at": "2022-04-13 08:17:39", "updated_at": refreshed, "date_up": "10/12/2026"}, **kw)

    def _page(self, results, suggest, total, cut=False):
        strip = {"total": total, "search_result": []}
        payload = ('{"data":[{"name":"ก"}]}{"items":' + json.dumps([self._rec(700)]) + ',"section":{"source":"random_recommend"}}' + json.dumps({"initData": strip}, separators=(",", ":"))
                   + ',"storeName":"jobListReducer","children":["$L33",["$","$L34",null,{"data":' + json.dumps(results, separators=(",", ":"))
                   + ',"suggest":' + json.dumps(suggest, separators=(",", ":")) + ',"total":%d,"currentPage":1}],{"total":104938,"data":[]}]' % total)
        body = json.dumps(payload, ensure_ascii=False)[1:-1]
        if cut:   # a push that ends inside a record
            at = body.index("P1")
            body = body[:at] + '"])</script><script>self.__next_f.push([1,"' + body[at:]
        links = "".join('<a href="/jobs/detailurgent/9/%d">x</a>' % r["jobpost_id"] for r in results or suggest)
        return links + '<script>self.__next_f.push([1,"' + body + '"])</script>'

    def _search(self, served, **kw):
        mod = load("jobbkk")
        it = iter(served)
        mod.get = lambda path: next(it)
        a = argparse.Namespace(**dict(dict(keyword="x", province="ทุกจังหวัด", category="ทั้งหมด", limit=None, pages=None, delay=0, max_age=60), **kw))
        return run(mod.cmd_search, a, today=datetime.date(2026, 12, 10))

    def test_the_results_are_emitted_and_the_page_past_the_end_stops_the_walk(self):
        code, rows, err = self._search([self._page([self._rec(1), self._rec(2)], [], 3, cut=True), self._page([self._rec(3, detail="$35")], [], 3), self._page([], [self._rec(8)], 3)])
        self.assertIsNone(code, err)
        self.assertEqual([r["id"] for r in rows], ["9/1", "9/2", "9/3"], "a suggestion or the recommendation strip reached stdout")
        self.assertEqual((rows[0]["title"], rows[0]["salary_min"], rows[0]["duties_chars"], rows[2]["duties_chars"]), ("P1", 14000, 11, None))
        self.assertIn("page 3 lists no result of its own", err)
        self.assertIn("3 emitted over 3 page(s) read, board states 3.", err)

    def test_the_boards_own_zero_is_said_with_its_witness(self):   # #2366
        import checked_run
        code, rows, err = self._search([self._page([], [self._rec(8)], 0)])
        self.assertEqual((code, rows), (None, []), err)
        self.assertIsNone(checked_run.verdict(0, "", err, {}, True)[0], err)

    def test_an_empty_page_before_the_stated_end_does_not_stop_the_walk(self):
        full = [self._page([self._rec(i) for i in range(p, p + 25)], [], 75) for p in (100, 300)]
        code, rows, err = self._search([full[0], self._page([], [self._rec(8)], 75), full[1], self._page([], [self._rec(9)], 75)])
        self.assertEqual(len(rows), 50, err)
        self.assertIn("page 2 lists no result while the board states 75", err)
        self.assertIn("50 emitted over 4 page(s) read, board states 75 — 25 short", err)

    def test_an_ad_not_refreshed_for_sixty_days_is_set_aside(self):
        code, rows, err = self._search([self._page([self._rec(1), self._rec(2, refreshed="2026-10-01 00:00:00")], [], 2)], pages=1)
        self.assertEqual([r["id"] for r in rows], ["9/1"])
        self.assertIn("Set aside: 1 last refreshed more than 60 days ago", err)

    def test_a_hidden_salary_stays_hidden_and_a_lost_store_exits_6(self):
        code, rows, err = self._search([self._page([self._rec(1, salary_not_show="1")], [], 1)], pages=1)
        self.assertEqual((rows[0]["salary_min"], rows[0]["salary_withheld"]), (None, True))
        code, rows, err = self._search([self._page([self._rec(1)], [], 1).replace("jobListReducer", "other")])
        self.assertEqual((code, rows), (6, []))
        self.assertIn("this reader did not find", err)


class EezyServesItsListingPageByPage(unittest.TestCase):
    NOW = datetime.datetime(2026, 12, 10, 8, 0, tzinfo=datetime.timezone.utc)
    OPTIONS = '<select name="location"><option value="lappi" >Lappi</option><option value="rovaniemi" >Rovaniemi</option></select>'

    @staticmethod
    def _card(ident, slug, employer="Caverion Suomi Oy", closes="2026-12-20T23:59:59+02:00", title="Kokki"):
        item = json.dumps({"item_id": ident, "item_name": title, "item_category2": "lappi,rovaniemi"}).replace('"', "&quot;")
        fact = '<div class="f"> <dt class="screen-reader-text">%s</dt> <dd> <img src="x.svg" alt=""> <span>%s</span> </dd> </div>'
        return ('<article class="pureblocks-job-highlights__card" data-analytics-job="%s" data-job-deadline="1"> <h3 class="pureblocks-job-highlights__title">'
                '<a href="https://tyopaikat.eezy.fi/tyopaikat/%s/">%s</a></h3> <p class="pureblocks-job-highlights__employer"> <span>%s</span> '
                '<span class="pureblocks-job-highlights__industry">Ravitsemuspalvelut (HoReCa)</span> </p> <dl>%s%s%s</dl>%s</article>'
                % (item, slug, title, employer, fact % ("Sijainti", "Rovaniemi +1"), fact % ("Työaika", "Kokoaikainen"), fact % ("Työsuhde", "Määräaikainen"),
                   '<footer><p>Haku päättyy <time datetime="%s">x</time></p></footer>' % closes if closes else ""))

    def _page(self, cards, total, more=False):
        return ('<h2>Suodata työpaikkoja <span data-job-total>(%d)</span></h2>' % total + self.OPTIONS + '<div data-job-results>' + "".join(cards) + "</div>"
                + ('<button type="button" class="next page-numbers" data-job-page="2">Seuraava</button>' if more else ""))

    AD = ('<main><h1>Kokki</h1><aside class="pureblocks-job-content__sidebar"><dl><div><dt>Työaika</dt> <dd>Kokoaikainen</dd></div><div><dt>Työsuhde</dt> <dd>Määräaikainen</dd></div></dl>'
          '<div class="pureblocks-job-content__application wp-block-button"> <a class="b" href="https://talent.core.eezy.example/jobapply?id=ZzSecret">Hae</a></div></aside>'
          '<section class="pureblocks-job-content__contact"> <h2>Yhteyshenkilö</h2> <p class="pureblocks-job-content__contact-name">Saara Saalo</p> '
          '<a href="mailto:saara@eezy.example">saara@eezy.example</a> <a href="tel:+358401836260">+358401836260</a></section></main>')

    def _ad(self, ident="core:-nQSUc--PfQ", employer="confidential", **kw):
        ld = dict({"@context": "https://schema.org", "@type": "JobPosting", "title": "Kokki", "description": "<p>Kokkaat.</p>\n<p>Lisätietoja antaa Saara Saalo p. 040 183 6260.</p>",
                   "datePosted": "2026-12-10T00:00:00+02:00", "hiringOrganization": {"name": employer}, "identifier": {"value": ident}, "industry": "Ravitsemuspalvelut (HoReCa)",
                   "jobLocation": [{"address": {"addressLocality": "Rovaniemi", "addressRegion": "Lappi"}}]}, **kw)
        return '<script type="application/ld+json" class="yoast">{"@graph":[]}</script><script type="application/ld+json">' + json.dumps(ld) + "</script>" + self.AD

    def _run(self, served, cmd="list", **kw):
        mod = load("eezy")
        self.asked = []

        def request(url):
            self.asked.append(url)
            return served.get(url, (404, ""))
        mod.request, mod.utc_now = request, lambda: self.NOW
        a = argparse.Namespace(**dict(dict(limit=None, max_age=60), **kw))
        return run(mod.cmd_list if cmd == "list" else mod.cmd_ad, a)

    L = "https://tyopaikat.eezy.fi/tyopaikat/"

    def test_the_pages_are_walked_by_their_address_and_every_id_keeps_its_case(self):
        one = self._page([self._card("core:A-BJqx", "a-bjqx"), self._card("core:-nQSUc--PfQ", "nqsuc-pfq", employer="Eezy")], 3, more=True)
        two = self._page([self._card("talentadore_personell:MlbvL", "mlbvl", employer="Recticel &amp; Co")], 3)
        code, rows, err = self._run({self.L: (200, one), self.L + "?page=2": (200, two)})
        self.assertIsNone(code, err)
        self.assertEqual(self.asked, [self.L, self.L + "?page=2"])
        self.assertEqual([(r["ledger_id"], r["url"], r["company"], r["company_hidden"], r["feed"]) for r in rows],
                         [("eezy:A-BJqx", self.L + "a-bjqx/", "Caverion Suomi Oy", False, "Core"), ("eezy:-nQSUc--PfQ", self.L + "nqsuc-pfq/", None, True, "Core"),
                          ("eezy:MlbvL", self.L + "mlbvl/", "Recticel & Co", False, "Personnel")])
        self.assertEqual((rows[0]["place"], rows[0]["places"], rows[0]["places_stated"], rows[0]["work_time"], rows[0]["employment_type"], rows[0]["valid_through"], rows[0]["fields"]),
                         ("Rovaniemi", ["Lappi", "Rovaniemi"], 2, "Kokoaikainen", "Määräaikainen", "2026-12-20", ["Ravitsemuspalvelut (HoReCa)"]))
        self.assertIn("3 emitted over 2 page(s); the listing states 3 — every one accounted for", err)

    def test_a_closed_ad_and_an_old_one_without_a_date_on_its_card_are_set_aside(self):
        page = self._page([self._card("core:Aaaa", "aaaa", closes="2026-12-09T23:59:59+02:00"), self._card("core:Bbbb", "bbbb", closes=None), self._card("core:Cccc", "cccc", closes=None)], 4)
        served = {self.L: (200, page), self.L + "bbbb/": (200, self._ad("core:Bbbb", datePosted="2026-06-22T14:00:00+03:00")), self.L + "cccc/": (200, self._ad("core:Cccc"))}
        code, rows, err = self._run(served)
        self.assertEqual([(r["id"], r["posted"], r["valid_through"]) for r in rows], [("Cccc", "2026-12-10", None)])
        self.assertIn("1 emitted over 1 page(s); the listing states 4 — 1 not met on any page. Set aside: 1 past their closing date, 1 without one", err)

    def test_a_page_without_its_count_or_without_its_cards_is_a_fault_and_a_stated_zero_is_not(self):
        for page, want in (("<html>moved</html>", 6), (self._page([], 262), 6), (self._page([], 0), None)):
            code, rows, err = self._run({self.L: (200, page)})
            self.assertEqual((code, rows), (want, []), err)

    def test_the_ad_is_read_from_its_posting_and_the_recruiter_never_leaves(self):
        url = self.L + "nqsuc-pfq/"
        code, rows, err = self._run({url: (200, self._ad())}, cmd="ad", url="https://tyopaikat.eezy.fi/fi/tyopaikat/-nQSUc--PfQ")   # the old address of the same id
        self.assertIsNone(code, err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["company"], r["company_hidden"], r["work_time"], r["employment_type"], r["places"], r["posted"], r["apply_host"], r["description"]),
                         ("eezy:-nQSUc--PfQ", url, None, True, "Kokoaikainen", "Määräaikainen", ["Rovaniemi", "Lappi"], "2026-12-10", "talent.core.eezy.example", "Kokkaat.\n[contact withheld]"))
        self.assertEqual((r["withheld_fields"], r["contacts_withheld"]), (["recruiter:email", "recruiter:name", "recruiter:telephone", "telephone"], True))
        for secret in ("Saalo", "saara", "183 6260", "401836260", "ZzSecret"):
            self.assertNotIn(secret, json.dumps(rows, ensure_ascii=False) + err)

    def test_the_declaration_is_absent_when_nothing_was_there(self):
        mod = load("eezy")
        body = self._ad()
        ld = dict(mod.posting(body), description="<p>Kokkaat.</p>")
        r = mod.record(ld, "<main></main>", "u")
        self.assertIsNone(r["withheld_fields"])
        self.assertNotIn("contacts_withheld", r)
        named = '<section class="pureblocks-job-content__contact"><p class="pureblocks-job-content__contact-name">Saara</p></section>'
        r = mod.record(ld, named, "u")
        self.assertEqual(r["withheld_fields"], ["recruiter:name"])
        self.assertNotIn("contacts_withheld", r, "a name identifies, it does not reach")

    def test_a_closed_ad_another_ad_and_a_404_are_not_emitted(self):
        url = self.L + "aaaa/"
        for served, want in (((200, self._ad("core:Aaaa", validThrough="2026-12-09T23:59:59+02:00")), 3), ((200, self._ad("core:Other")), 6), ((404, ""), 3)):
            code, rows, err = self._run({url: served}, cmd="ad", url=url)
            self.assertEqual((code, rows), (want, []), err)


if __name__ == "__main__":
    unittest.main()
