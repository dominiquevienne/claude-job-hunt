"""KirkkoRekry (#2130): the Finnish church's board, read by `kuntarekry.py --host kirkkorekry`."""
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
LIST = "https://kirkkorekry.fi/fi/tyopaikat/"
COUNT = LIST + "?view=count&format=json"
PAGER = ('<ip-pagination data-translations="{&quot;previous&quot;:&quot;Edellinen&quot;}" prev="" next="" current="%d" total="%d">')
# the advertising slot every page carries, as served: promoted, and without a job-id
SLOT = '<job-card\n            is-promoted="true"\n            variant="extended-organisation"          >\n          </job-card>'
# two cards VERBATIM from the page served on 2026-12-10 13:14Z (their `data-translations` shortened)
CARD = ("""<basic-job-card  theme="kirkkorekry" data-translations='{&quot;applyBefore&quot;:&quot;Hakuaika&quot;}' """
        """profit-center="Oulun ev.lut. seurakuntayhtymä" title="Nuorisotyönohjaajan virka, Kiimingin seurakunta" """
        """organisation-title="Oulun ev.lut. seurakuntayhtymä" organisation-type="Seurakunta" region="Pohjois-Pohjanmaa" """
        """employment-type="Kokoaikatyö" profession="Hengellinen työ" publication-date="10.12.2026" publication-time="13:30" """
        """publication-end="5.1.2027" publication-end-time="15:00" ext-id="5565" """
        """url="/fi/tyopaikat/nuorisotyonohjaajan-virka-kiimingin-seurakunta-5565/" job-id="297595" job-key="5565" """
        """tags='[&quot;Oulu&quot;]' published="Tänään">""")


def card(ident, title="Seurakuntapastori", end="31.12.2026", posted="4.12.2026", tags="[&quot;Lapua&quot;,&quot;Sein\\u00e4joki&quot;]"):
    return (CARD.replace('"297595"', f'"{ident}"').replace("Nuorisotyönohjaajan virka, Kiimingin seurakunta", title)
            .replace('publication-date="10.12.2026"', f'publication-date="{posted}"').replace("5.1.2027", end)
            .replace("[&quot;Oulu&quot;]", tags))


def page(cards, cur=1, last=1):
    return (200, PAGER % (cur, last) + "".join(cards) + SLOT)


class KirkkoRekryIsKuntarekrysTemplateAndItsOpenApplicationsAreCountedApart(unittest.TestCase):
    """Cards verbatim from the pages of 2026-12-10; every person, telephone and e-mail below is SYNTHETIC."""

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2130", os.path.join(SCRIPTS, "kuntarekry.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: {"allowed": True}
        return mod

    def call(self, fn, site, **args):
        mod, self.sent = self._mod(), []

        def request(url, accept=None):
            self.sent.append(url)
            got = site[url]
            if got == "no answer":
                mod.die(f"{url}: URLError")
            return got
        mod.request = request
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                fn(mod, argparse.Namespace(**args))
            except SystemExit as e:
                code = e.code
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue()

    def search(self, count, *pages, host="kirkkorekry", **over):
        site = {LIST if n == 1 else f"{LIST}sivu{n}/": p for n, p in enumerate(pages, 1)}
        site[COUNT] = (200, json.dumps({"count": count})) if count is not None else (500, "")
        return self.call(lambda m, a: m.cmd_search(a, today=TODAY), site,
                         **dict({"host": host, "filter": None, "pages": 10, "limit": None, "max_age": None}, **over))

    def test_the_served_card_reads_exactly_and_the_advertising_slot_is_no_posting(self):
        code, recs, err = self.search(1, page([CARD]))
        self.assertEqual(code, 0, err)
        self.assertEqual(recs, [{
            "source": "kirkkorekry", "country": "FI", "ledger_id": "kirkkorekry:297595", "id": "297595", "key": "5565",
            "url": "https://kirkkorekry.fi/fi/tyopaikat/nuorisotyonohjaajan-virka-kiimingin-seurakunta-5565/",
            "title": "Nuorisotyönohjaajan virka, Kiimingin seurakunta", "employer": "Oulun ev.lut. seurakuntayhtymä",
            "organisation": "Oulun ev.lut. seurakuntayhtymä", "posted": "10.12.2026", "application_deadline": "5.1.2027 15:00",
            "language": "fi", "place": "Oulu", "region": "Pohjois-Pohjanmaa", "employment_type": "Kokoaikatyö",
            "profession": "Hengellinen työ", "closes": "2027-01-05"}])
        self.assertIn("**1 emitted** from 1 posting(s) read over 1 page(s) of 1 (kirkkorekry.fi); the site counts 1. ", err)

    def test_the_pager_is_walked_to_its_end_and_a_repeat_leaves_once(self):
        code, recs, err = self.search(4, page([card(9), card(8)], 1, 3), page([card(8), card(7)], 2, 3), page([card(6)], 3, 3))
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["9", "8", "7", "6"]), err)
        self.assertEqual(self.sent, [COUNT, LIST, LIST + "sivu2/", LIST + "sivu3/"])
        self.assertEqual(recs[0]["place"], "Lapua, Seinäjoki")

    def test_an_open_application_is_counted_apart_and_a_post_that_only_mentions_one_is_not(self):
        apart = ["Avoin haku - Kuopion seurakuntayhtymä", "Avoin työhakemus", "Avoin hakemus papin virkaan, Oulun hiippakunta",
                 "Avoin ilmoittautuminen papin virkaan, Espoon hiippakunta", "Öppen ansökan"]
        kept = ["Avoin virka: kanttori", "Avoimen varhaiskasvatuksen ohjaaja", "Kirkkoherra, avoin virka", "Hautausmaan kesätyöntekijä"]
        code, recs, err = self.search(9, page([card(i, t, end="31.12.2099") for i, t in enumerate(apart + kept, 1)]))
        self.assertEqual((code, [r["title"] for r in recs]), (0, kept), err)
        self.assertIn(" 5 open application(s), by the first words of the title", err)

    def test_a_closed_posting_is_counted_one_closing_today_leaves_and_an_old_one_without_deadline_does_not(self):
        ads = [card(1, end="9.12.2026"), card(2, end="10.12.2026"), card(3, end="", posted="1.10.2026"), card(4, end="", posted="1.12.2026")]
        code, recs, err = self.search(4, page(ads))
        self.assertEqual((code, [(r["id"], r["closes"]) for r in recs]), (0, [("2", "2026-12-10"), ("4", None)]), err)
        self.assertIn("1 closed by the advert's own date or word, 1 with no closing date and posted more than 60 days ago", err)
        self.assertEqual(len(self.search(4, page(ads), max_age=0)[1]), 3)

    def test_a_contact_in_a_title_is_struck_and_declared(self):
        _code, recs, _err = self.search(3, page([card(1, "Kanttori, p. 040 555 0000"), card(2, "Suntio proba@example.fi"), card(3, "Kesätyö 2027 (20 %)")]))
        self.assertEqual([(r["title"], r.get("withheld_fields"), r.get("contacts_withheld")) for r in recs], [
            ("Kanttori, p. [telephone withheld]", ["title:telephone"], True), ("Suntio [e-mail withheld]", ["title:e-mail"], True),
            ("Kesätyö 2027 (20 %)", None, None)])

    def test_a_page_that_cannot_be_read_keeps_what_was_read_and_is_a_partial_run(self):
        for lost in ((500, ""), (200, "<html></html>"), page([card(9)], 1, 3), "no answer"):     # the third: the page did not turn
            code, recs, err = self.search(3, page([card(9)], 1, 3), lost, page([card(7)], 3, 3))
            self.assertEqual((code, [r["id"] for r in recs]), (6, ["9"]), err)
            self.assertIn("NOT READ: https://kirkkorekry.fi/fi/tyopaikat/sivu2/", err)
            self.assertIn("the site counts 3, 2 more than read", err)

    def test_a_walk_short_of_the_site_s_count_is_partial_and_a_first_page_without_cards_is_a_misreading(self):
        self.assertEqual(self.search(2, page([card(9)]))[0], 6)
        code, recs, err = self.search(54, (200, PAGER % (1, 5) + "<new-job-card></new-job-card>"))
        self.assertEqual((code, recs), (6, []))
        self.assertIn("a reading fault, not an empty list", err)
        code, _recs, err = self.search(1, page([card(9).replace("profit-center", "x").replace("organisation-title", "y")]))
        self.assertEqual(code, 6)
        self.assertIn("NO CARD HAS: employer", err)

    def test_limit_counts_what_is_emitted_and_is_printed_as_a_stop(self):
        pages = (page([card(1, "Avoin haku"), card(2)], 1, 2), page([card(3), card(4)], 2, 2))
        code, recs, err = self.search(4, *pages, limit=2)
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["2", "3"]), err)
        self.assertIn("Stopped by --limit", err)
        code, recs, err = self.search(4, *pages, pages=1)
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["2"]), err)
        self.assertIn("Stopped by --pages", err)

    def test_the_two_sister_boards_keep_their_walk_open_applications_included(self):
        own = {u.replace("kirkkorekry", "kuntarekry"): v for u, v in {LIST: page([card(1, "Avoin haku"), card(2, end="9.12.2026")]),
                                                                    COUNT: (200, '{"count": 2}')}.items()}
        args = {"host": "kuntarekry", "filter": None, "pages": 10, "limit": None}
        code, recs, err = self.call(lambda m, a: m.cmd_search(a), own, **args)
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["1", "2"]))
        self.assertEqual(err, "[kuntarekry] 2 emitted over 1 page(s), site counts 2 (kuntarekry.fi) — equal.\n")
        self.assertEqual(list(recs[0]), ["source", "country", "ledger_id", "id", "key", "url", "title", "employer", "organisation",
                                         "posted", "application_deadline", "language"])
        code, _recs, err = self.call(lambda m, a: m.cmd_search(a), own, max_age=30, **args)
        self.assertEqual(code, 2)
        self.assertIn("--max-age is read for kirkkorekry only", err)

    def test_the_advert_leaves_without_its_description_and_its_contact_block_is_declared(self):
        url = LIST + "seurakuntamestari-5560/"
        posting = {"@type": "JobPosting", "title": "Seurakuntamestari", "hiringOrganization": {"name": "Kuopion ev.lut. seurakuntayhtymä"},
                   "jobLocation": {"address": {"addressLocality": "Kuopio", "addressRegion": "Pohjois-Savo", "streetAddress": "Katu 1"}},
                   "datePosted": "2026-12-10T12:00:00+02:00", "validThrough": "2026-12-31T20:00:00+02:00",
                   "description": "Kysy: Testi Henkilö, p. 040 555 0000"}
        body = ('<script type="application/ld+json">' + json.dumps(posting, ensure_ascii=False) + '</script><job-view \n job-ext-id="5560">'
                '<ip-details headerIcon="envelop2" title="Yhteystiedot" relative reverse padding="s" border="top">\n'
                '<p>Kirkkoherra Testi Henkilö, p. 040 555 0000</p><p>testi.henkilo@example.fi</p></ip-details>')
        code, recs, err = self.call(lambda m, a: m.cmd_ad(a), {url: (200, body)}, url=url)
        self.assertEqual(code, 0, err)
        self.assertEqual((recs[0]["ledger_id"], recs[0]["workplace"]), ("kirkkorekry:key:5560", "Kuopio, Pohjois-Savo"))
        self.assertNotIn("description", recs[0])
        self.assertNotIn("Henkilö", json.dumps(recs, ensure_ascii=False))
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]),
                         (["contact:e-mail", "contact:telephone", "premises:street", "telephone"], True))

    def test_the_rules_are_asked_for_this_host_before_any_request(self):
        for rules, exit_code in ((False, 7), (None, 8)):
            spec = importlib.util.spec_from_file_location("_t2130g", os.path.join(SCRIPTS, "kuntarekry.py"))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            asked, left = [], []
            mod.robots_allowed = lambda host, path, **k: asked.append((host, path)) or {"allowed": rules, "reason": "synthetic rules"}
            self.addCleanup(setattr, mod._gated, "urlopen", mod._gated.urlopen)  # shared by every test: put it back
            mod._gated.urlopen = lambda *a, **k: left.append(a)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.request(LIST + "sivu2/")
            self.assertEqual((e.exception.code, left, asked), (exit_code, [], [("kirkkorekry.fi", "/fi/tyopaikat/sivu2/")]))


if __name__ == "__main__":
    unittest.main()
