"""JenPráce.cz (`jenprace.py`, #2122): its guard, in its own file (#2096)."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import re
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


class JenPraceOpensItsOwnAdvertsAndKeepsTheSecondKindApart(unittest.TestCase):
    """#2122. Specimens LIVE 2026-12-10 08:16–08:18Z, VERBATIM: the stated total, the end of page 1's pager, a card of each kind —
    the board's own (fyaele) and one whose link is marked `not-important` (uc6c06) — and the `JobPosting` of fyaele. Only its
    description is replaced: the person, the address and the number in it are INVENTED."""

    TODAY = datetime.date(2026, 12, 10)
    HEAD = 'Vybírejte z <span class="text-yellow">25 700</span> nabídek'
    PAGER = '<a title="Poslední stránka" href="/nabidky?page=257" class="page last">257</a>\n\n                            <a title="Další stránka" href="/nabidky?page=2" class="rightArrow arrow">→</a>'
    OWN = '<article id="fyaele" data-cy="offer-slug-obsluha-cnc-stroju-m-z"\n\t\t data-ii="1" class="item with-top with-reward">\n\t<div class="row">\n\t\t<div class="d-flex flex-nowrap justify-content-between order-1 order-md-0 mt-2 mt-md-0">\n\t\t\t<div class="top-box d-flex">\n\t\t\t\t<h2 class="h4">\n\t\t\t\t\t<a class="container-link"\n\t\t\t\t\t\t\thref="https://www.jenprace.cz/nabidka/fyaele/obsluha-cnc-stroju-m-z"\n\t\t\t\t\t\t\t\n\t\t\t\t\t\t\t\n\t\t\t\t\t\t\t\tdata-cy="offer-link-label"\n\t\t\t\t\t\t\t>\n\t\t\t\t\t\t<span class="offer-link me-md-3">Obsluha CNC strojů (m/ž)</span>\n\t\t\t\t\t\t<span class="badge offer-top text-nowrap fw-medium ms-0 mt-2 mt-md-0" data-cy="offer-status-top">\n\t\t\t\t\t\t\tNutně vás hledají\n\t\t\t\t\t\t</span>\n\t\t\t\t\t</a>\n\t\t\t\t</h2>\n\t\t\t</div>\n\t\t\t<div class="position-relative z-10">\n\n\t<button class="heartIcon border-0"\n\t\tdata-cy="offer-heart"\n\t\ttitle="Přidat do oblíbených"\n\t\tdata-common-offer-like-button\n\t\tdata-common-offer-like-url="/nabidky?do=commonOffer-like-like"\n\t\tdata-common-offer-like-id="4630809"></button>\n\t\t\t</div>\n\t\t</div>\n\t\t<div class="order-2 order-md-1">\n\t\t\t<div class="d-flex d-sm-inline first-row flex-column gap-1 flex-sm-row flex-wrap">\n\t\t\t\t<span class="company fw-medium d-inline" data-cy="offer-ownership-company">\n\t\t\t\t\tMSYM s.r.o.&#x202F;<span class="separator mx-2 d-none d-sm-inline">|</span>\n\t\t\t\t</span>\n\t\t\t\t<span class="locality fw-medium me-3 d-inline"\n\t\t\t\t\t data-cy="offer-locality">\n\t\t\t\t\tUrbanice, Pardubice\n\t\t\t\t\t\t\n\t\t\t\t</span>\n\t\t\t</div>\n\t\t\t<div class="d-flex second-row gap-2 my-3 flex-wrap dark-mode">\n\t\t\t\t<ul>\n\t\t\t\t\t<li title="Mzda 35 000 – 45 000 Kč" class="offer-label rewardLabel text-nowrap"\n\t\t\t\t\t\tdata-cy="offer-label-reward">35 000 – 45 000 Kč\n\t\t\t\t\t</li>\n\t\t\t\t</ul>\n\t\t\t\t<ul>\n\t\t\t\t\t\t<li\n\t\t\t\t\t\t\t\tdata-cy="offer-label-employment-1"\n\t\t\t\t\t\t\t\ttitle="Typ pracovního úvazku - Plný úvazek"\n\t\t\t\t\t\t\t\tclass="offer-label employmentLabel text-nowrap">\n\t\t\t\t\t\t\tPlný úvazek\n\t\t\t\t\t\t</li>\n\t\t\t\t</ul>\n\t\t\t\t<ul>\n\t\t\t\t\t<li class="offer-label suitableLabel text-nowrap icon-1"\n\t\t\t\t\t\ttitle="Práce je vhodná pro cizince"\n\t\t\t\t\t\tdata-cy="offer-label-suitable-1">\n\t\t\t\t\t\tVhodné také pro cizince\n\t\t\t\t\t</li>\n\t\t\t\t</ul>\n\t\t\t</div>\n\t\t</div>\n\t\t<div class="d-flex justify-content-sm-between flex-column flex-sm-row third-row order-3 order-md-3 mt-3 mt-md-4">\n\t\t\t<div class="date-offer-list fs-small fw-medium" data-cy="offer-date-created">\n\t\t\t\tdnešní\n\t\t\t</div>\n\t\t\t<div class="bottom-box-left">\n\t\t\t</div>\n\t\t</div>\n\t</div>\n</article>'
    SECOND = '<article id="uc6c06" data-cy="offer-slug-pomocny-delnik-ve-vyrobe"\n\t\t data-ii="25700" class="item with-reward">\n\t<div class="row">\n\t\t<div class="d-flex flex-nowrap justify-content-between order-1 order-md-0 mt-2 mt-md-0">\n\t\t\t<div class="top-box d-flex">\n\t\t\t\t<h2 class="h4">\n\t\t\t\t\t<a class="container-link not-important"\n\t\t\t\t\t\t\thref="https://www.jenprace.cz/nabidka/uc6c06/pomocny-delnik-ve-vyrobe"\n\t\t\t\t\t\t\t\n\t\t\t\t\t\t\t\n\t\t\t\t\t\t\t\tdata-cy="offer-link-label"\n\t\t\t\t\t\t\t>\n\t\t\t\t\t\t<span class="offer-link me-md-3">Pomocný dělník ve výrobě</span>\n\t\t\t\t\t</a>\n\t\t\t\t</h2>\n\t\t\t</div>\n\t\t\t<div class="position-relative z-10">\n\n\t<button class="heartIcon border-0"\n\t\tdata-cy="offer-heart"\n\t\ttitle="Přidat do oblíbených"\n\t\tdata-common-offer-like-button\n\t\tdata-common-offer-like-url="/nabidky?page=257&amp;do=commonOffer-like-like"\n\t\tdata-common-offer-like-id="4571553"></button>\n\t\t\t</div>\n\t\t</div>\n\t\t<div class="order-2 order-md-1">\n\t\t\t<div class="d-flex d-sm-inline first-row flex-column gap-1 flex-sm-row flex-wrap">\n\t\t\t\t<span class="company fw-medium d-inline" data-cy="offer-ownership-company">\n\t\t\t\t\tSPERANTA, s.r.o.&#x202F;<span class="separator mx-2 d-none d-sm-inline">|</span>\n\t\t\t\t</span>\n\t\t\t\t<span class="locality fw-medium me-3 d-inline"\n\t\t\t\t\t data-cy="offer-locality">\n\t\t\t\t\tKamýk, Praha\n\t\t\t\t\t\t\n\t\t\t\t</span>\n\t\t\t</div>\n\t\t\t<div class="d-flex second-row gap-2 my-3 flex-wrap dark-mode">\n\t\t\t\t<ul>\n\t\t\t\t\t<li title="Mzda 22 400 Kč" class="offer-label rewardLabel text-nowrap"\n\t\t\t\t\t\tdata-cy="offer-label-reward">22 400 Kč\n\t\t\t\t\t</li>\n\t\t\t\t</ul>\n\t\t\t\t<ul>\n\t\t\t\t\t\t<li\n\t\t\t\t\t\t\t\tdata-cy="offer-label-employment-1"\n\t\t\t\t\t\t\t\ttitle="Typ pracovního úvazku - Plný úvazek"\n\t\t\t\t\t\t\t\tclass="offer-label employmentLabel text-nowrap">\n\t\t\t\t\t\t\tPlný úvazek\n\t\t\t\t\t\t</li>\n\t\t\t\t</ul>\n\t\t\t</div>\n\t\t</div>\n\t\t<div class="d-flex justify-content-sm-between flex-column flex-sm-row third-row order-3 order-md-3 mt-3 mt-md-4">\n\t\t\t<div class="date-offer-list fs-small fw-medium" data-cy="offer-date-created">\n\t\t\t\tZveřejněno: 10.&nbsp;července\n\t\t\t</div>\n\t\t\t<div class="bottom-box-left">\n\t\t\t</div>\n\t\t</div>\n\t</div>\n</article>'
    AD = '<script type="application/ld+json">\n\t\t{\n\t\t\t"@context": "https://schema.org/",\n\t\t\t"@type": "JobPosting",\n\t\t\t"title": "Obsluha CNC strojů (m/ž)",\n\t\t\t"description": "Kontakt: Jana Vymyšlená, jana.vymyslena@example.org, 601 234 567",\n\t\t\t"datePosted": "2026-12-10",\n\t\t\t"validThrough": "2027-01-09T08:48:10",\n\t\t\t"url" : "https://www.jenprace.cz/nabidka/fyaele/obsluha-cnc-stroju-m-z",\n\t\t\t"employmentType": ["FULL_TIME"],\n\t\t\t"hiringOrganization" : {\n\t\t\t\t"@type" : "Organization",\n\t\t\t\t"name" : "MSYM s.r.o."\n\t\t\t},\n\t\t\t"baseSalary": {\n\t\t\t\t"@type": "MonetaryAmount",\n\t\t\t\t"currency": "CZK",\n\t\t\t\t"value": {\n\t\t\t\t\t"@type": "QuantitativeValue",\n\t\t\t\t\t"minValue": 35000,\n\t\t\t\t\t"maxValue": 45000,\n\t\t\t\t\t"unitText": "MONTH"\n\t\t\t\t}\n\t\t\t},\n\n\t\t\t"jobLocation": {\n\t\t\t\t"@type": "Place",\n\t\t\t\t"address": {\n\t\t\t\t\t"@type": "PostalAddress",\n\t\t\t\t\t"streetAddress": "Urbanice 39",\n\t\t\t\t\t"addressLocality": "Urbanice",\n\t\t\t\t\t"postalCode": "53501",\n\t\t\t\t\t"addressRegion": "Pardubický kraj",\n\t\t\t\t\t"addressCountry": "CZ"\n\t\t\t\t}\n\t\t\t}\n\t\t\t,"jobBenefits": "dovolená navíc, sickdays, finanční bonusy a prémie, možnost kariérního růstu, firemní akce, slevy na firemní zboží, zálohy ze mzdy, příspěvek na stravování, příspěvek na spoření a pojištění, příspěvek na dopravu, příspěvek na mobilní tarif, přátelské prostředí, závodní stravování, možnost parkování"\n\t\t}\n</script>'

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2122_jp", os.path.join(SCRIPTS, "jenprace.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _swap(self, s, *pairs):
        for old, new in pairs:
            self.assertEqual(s.count(old), 1, old)
            s = s.replace(old, new)
        return s

    def _own(self, i):
        return self.OWN.replace("fyaele", i)

    def _second(self, i, when="Zveřejněno: 10.&nbsp;července"):
        return self._swap(self.SECOND.replace("uc6c06", i), ("Zveřejněno: 10.&nbsp;července", when))

    def _ad(self, i, *pairs):
        return self._swap(self.AD.replace("fyaele", i), *pairs)

    def _at(self, i):
        return f"https://www.jenprace.cz/nabidka/{i}/obsluha-cnc-stroju-m-z"

    def _run(self, mod, pages, **kw):
        a = argparse.Namespace(**dict(dict(max_pages=2, full=False, no_open=False, max_age=60, limit=None), **kw))
        sent = []

        def get(url):
            sent.append(url)
            got = pages.get(url, (404, ""))
            return got if isinstance(got, tuple) else (200, got)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(a, get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def test_a_contact_typed_in_the_title_is_taken_out_and_said(self):
        mod = self._mod()
        own = re.sub(r'(<span class="offer-link[^"]*">)', r"\1cv@text.invalid ", self._own("fyaele"))
        code, recs, err, _ = self._run(mod, {mod.LIST: self.HEAD + own, self._at("fyaele"): self.AD})
        self.assertEqual((code, len(recs)), (0, 1), err)
        self.assertNotIn("text.invalid", json.dumps(recs))
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["e-mail"], True))

    def test_an_own_advert_is_opened_and_one_row_carries_no_contact(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {mod.LIST: self.HEAD + self._own("fyaele"), self._at("fyaele"): self.AD})
        self.assertEqual((code, sent), (0, [mod.LIST, self._at("fyaele")]))
        self.assertEqual(recs, [{"source": "jenprace", "country": "CZ", "ledger_id": "jenprace:fyaele", "id": "fyaele", "url": self._at("fyaele"),
                                 "title": "Obsluha CNC strojů (m/ž)", "employer": "MSYM s.r.o.", "place": "Urbanice, Pardubice",
                                 "region": "Pardubický kraj", "postal_code": "53501", "salary_as_shown": "35 000 – 45 000 Kč",
                                 "employment_as_shown": "Plný úvazek", "suitable_for": ["cizince"], "posted": "2026-12-10",
                                 "posted_as_written": "dnešní", "closes": "2027-01-09", "closing_date_read": True,
                                 "marked_not_important": False, "mentions_labour_office": False, "withheld_fields": []}])
        self.assertEqual(set(recs[0]), set(mod.KEEP) | {"withheld_fields"})
        for leak in ("Vymyšlená", "@", "601", "Urbanice 39"):
            self.assertNotIn(leak, json.dumps(recs, ensure_ascii=False))
        self.assertIn("the site states 25700 advert(s); 1 page(s) read, to the last: 1 distinct advert(s) (1 of the board's own, 0 marked", err)

    def test_the_closing_date_decides_and_the_second_kind_is_judged_by_its_card(self):
        mod = self._mod()
        ends = '"validThrough": "2027-01-09T08:48:10",'
        page = self.HEAD + "".join(self._own(i) for i in ("o1", "o2", "o3", "o4", "o5", "o1")) + "".join(
            [self._second("u1", "Zveřejněno: 11.&nbsp;října"), self._second("u2", "Zveřejněno: 10.&nbsp;října"), self._second("u3", "včerejší"),
             self._second("u4", "brzy")])
        pages = {mod.LIST: page, self._at("o1"): self._ad("o1", (ends, '"validThrough": "2026-12-10T08:48:10",')),
                 self._at("o2"): self._ad("o2", (ends, '"validThrough": "2026-12-09T23:59:00",')),
                 self._at("o3"): self._ad("o3", (ends, ""), ('"datePosted": "2026-12-10"', '"datePosted": "2026-10-10"')),
                 self._at("o4"): (410, ""), self._at("o5"): self._ad("o5", ("Kontakt:", "Evidováno na úřadu práce."), ('"addressCountry": "CZ"', '"addressCountry": "DEU"'))}
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual([(r["id"], r["closes"], r["posted"], r["marked_not_important"], r["closing_date_read"]) for r in recs],
                         [("o1", "2026-12-10", "2026-12-10", False, True), ("o5", "2027-01-09", "2026-12-10", False, True),
                          ("u1", None, "2026-10-11", True, False), ("u3", None, "2026-12-09", True, False)])
        self.assertEqual([(r["mentions_labour_office"], r["country"]) for r in recs], [(False, "CZ"), (True, "DE"), (None, None), (None, None)])
        self.assertEqual((code, len(sent)), (0, 6))                     # none of the second kind is opened, o1 once
        self.assertIn("9 distinct advert(s) (5 of the board's own, 4 marked «not-important»), 1 shown twice, 0 card(s) that do not read; 5 opened. "
                      "**4 emitted** (2 marked «not-important»; 0 own advert(s) whose closing date was not read; 1 mention the labour office", err)
        self.assertIn("set aside: 1 past their closing date, 2 without one and older than 60 days, 1 without any date, 1 gone (404/410), "
                      "0 beyond --limit, 0 unread. Never add this total to the labour office's.", err)

    def test_the_walk_follows_the_written_link_and_a_sample_says_so(self):
        mod = self._mod()
        two, three = "https://www.jenprace.cz/nabidky?page=2", "https://www.jenprace.cz/nabidky?page=3"
        pages = {mod.LIST: self.HEAD + self._own("o1") + self.PAGER, two: self._own("o2") + self.PAGER.replace("page=2\"", "page=3\""),
                 three: self._second("u1", "dnešní")}
        code, recs, err, sent = self._run(mod, pages, no_open=True)
        self.assertEqual((code, sent), (0, [mod.LIST, two]))
        self.assertEqual([(r["id"], r["closes"], r["closing_date_read"], r["country"]) for r in recs], [("o1", None, False, None), ("o2", None, False, None)])
        self.assertIn("2 page(s) read, **not the whole list: it goes on", err)
        self.assertIn("2 own advert(s) whose closing date was not read", err)
        code, recs, err, sent = self._run(mod, pages, no_open=True, full=True)
        self.assertEqual((code, sent, [r["id"] for r in recs]), (0, [mod.LIST, two, three], ["o1", "o2", "u1"]))
        self.assertIn("3 page(s) read, to the last", err)
        self.assertEqual(self._run(mod, pages, no_open=True, limit=1)[3], [mod.LIST])

    def test_what_is_not_read_is_named(self):
        mod = self._mod()
        two = "https://www.jenprace.cz/nabidky?page=2"
        pages = {mod.LIST: self._own("o1") + self._own("o2") + self.PAGER, self._at("o1"): self._ad("o1"), self._at("o2"): self._ad("o9")}
        code, recs, err, sent = self._run(mod, pages)                  # o2 shows another advert, page 2 does not answer
        self.assertEqual(([r["id"] for r in recs], code), (["o1"], mod.EXIT_PARTIAL))
        self.assertIn(f"{self._at('o2')}: HTTP 200, no posting of its own", err)
        self.assertIn(f"{two}: HTTP 404, no card", err)
        cut = self.PAGER.replace("rightArrow", "x")                     # a pager that names a last page and no next one
        code, recs, err, sent = self._run(mod, {mod.LIST: self._own("o1") + cut}, no_open=True)
        self.assertEqual((code, "not the whole list" in err, "no address for page 2" in err), (mod.EXIT_PARTIAL, True, True))
        blank = self._own("o2").replace("offer-link me-md-3", "x")
        code, recs, err, sent = self._run(mod, {mod.LIST: self._own("o1") + blank}, no_open=True)
        self.assertEqual((code, "1 card(s) that do not read" in err), (mod.EXIT_PARTIAL, True))
        self.assertEqual(self._run(mod, {mod.LIST: "<p>x</p>"})[0], mod.EXIT_PARTIAL)
        self.assertEqual(self._run(mod, {mod.LIST: self._second("u1")})[0], mod.EXIT_BROKEN)

    def test_a_card_s_day_is_never_in_the_future(self):
        mod = self._mod()
        d = mod.card_day
        self.assertEqual(d("Zveřejněno: 10. prosince", self.TODAY), self.TODAY)
        self.assertEqual(d("Zveřejněno: 11. prosince", self.TODAY), datetime.date(2025, 12, 11))
        self.assertEqual(d("Zveřejněno: 29. února", self.TODAY), None)
        self.assertEqual((d("dnešní", self.TODAY), d("včerejší", datetime.date(2027, 1, 1))), (self.TODAY, datetime.date(2026, 12, 31)))
        self.assertEqual(mod.text("Řidič, volejte 601 234 567 nebo jana.vymyslena@example.org, 35 000 – 45 000 Kč"),
                         "Řidič, volejte [telephone withheld] nebo [e-mail withheld], 35 000 – 45 000 Kč")


if __name__ == "__main__":
    unittest.main(verbosity=2)
