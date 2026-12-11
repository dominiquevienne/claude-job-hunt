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


class YoungCapitalReadsTheResultPagesAndTheSitemapDatesThem(unittest.TestCase):
    """#2068, measured LIVE 2026-12-10 (Claude-User, `fetch-body.py`): `CARD` is a card of `/vacatures`,
    `STATED` the line of the same page that states its totals, `LD` the JobPosting of advert 3733013 and
    `DATA` its page data, all VERBATIM but for the description and the long lists; the recruiter's name
    is SYNTHETIC."""

    CARD = '''<a onclick="" target="_self" rel="noopener noreferrer" data-job-opening-id="9637457" data-job-opening-title="Weekend Verkoopmedewerker in Den Bosch &amp; Tilburg" data-job-opening-item-brand="LIFE" data-job-opening-item-category="Commercieel / Verkoop / Inkoop" data-job-opening-item-category2="Winkelwerk / Retail / Detailhandel" data-job-opening-employment="Parttime (overdag), Weekendwerk" data-job-opening-item-variant="connected_to_request" data-job-opening-gbai="false" data-job-opening-topjob="false" data-job-opening-favorite="false" data-job-opening-salary-max="15.37" data-job-opening-salary-min="15.37" data-job-opening-mb="1.0" data-job-opening-knock-out-questions-count="0" data-vacancy-conversion-analytics-item="9637457" class="card__body job-opening__item  -cro-optimized" href="/vacatures/9637457-weekend-verkoopmedewerker-in-den-bosch-tilburg">

  <div class="flex-row between-xs">
    <h3>Weekend Verkoopmedewerker in Den Bosch &amp; Tilburg</h3>
    <div class="toggle-candidate-job-opening-favorite "
      data-url="https://www.youngcapital.nl/kandidaat/favoriete-vacatures/toggle.json?job_opening_id=9637457">
      <i class="favorite-icon favorite-icon__empty ml-1x" data-favorite-icon="9637457"></i>
    </div>
  </div>
  <div>
    <div class="flex-row between-xs top-xs ">
      <div>
        <div class="start-xs top-xs mt-1x mb-1x">
          <div class="icon__row flex-column">
              <div class="flex-row">
                <span class="nyc-icon nyc-icon-location mr-2x"></span>
                <span>&#39;s-Hertogenbosch</span>
              </div>

              <div class="flex-row">
                <span class="nyc-icon nyc-icon-euro-circle mr-2x"></span>
                <span>€15,37 per uur</span>
              </div>

              <div class="flex-row">
                <span class="nyc-icon nyc-icon-time mr-2x"></span>
                <span>0 - 16 uur per week</span>
              </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</a>
'''
    ID = "9637457"
    STATED = '''"hours":{"min":null,"max":null},"numberOfResults":%d,"pages":{"numberOfPages":%d,"currentPage":%d}});'''
    ENTRY = '''  <url>
    <loc>https://www.youngcapital.nl/vacatures/%s-ga-aan-de-slag</loc>
    <lastmod>%s</lastmod>
    <changefreq>daily</changefreq>
    <priority>0.9</priority>
  </url>
'''
    LD = {"@context": "http://schema.org", "@type": "JobPosting", "title": "Freelance kassamedewerkers gezocht in Emmen",
          "identifier": {"@type": "PropertyValue", "name": "YoungCapital", "value": "0"}, "description": "X",
          "employmentType": ["PART_TIME"], "datePosted": "2026-11-10T08:59:09+01:00",
          "jobLocation": [{"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Emmen", "addressRegion": ["NL-DR"], "addressCountry": "NL"}}],
          "hiringOrganization": {"@type": "Organization", "name": "YoungCapital", "url": "https://www.youngcapital.nl"},
          "baseSalary": None, "directApply": False}
    DATA = ('        var jobOpeningData = {"vacancyId":975612,"msjid":null,"employer":7333,"clientName":"NLvoorelkaar",'
            '"recruiterName":%s,"vacancyType":"pool","locations":{"country":"Nederland","region":["Drenthe"]},"favorite":false}\n'
            '        window.jobOpeningDataLayer = jobOpeningData;\n')

    def _mod(self, gate=False):
        spec = importlib.util.spec_from_file_location("_t2068", os.path.join(SCRIPTS, "youngcapital.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        return mod

    def _c(self, ident):
        return self.CARD.replace(self.ID, ident)

    def _page(self, *cards, n=1, pages=1, total=1):
        return self.STATED % (total, pages, n) + "".join(cards)

    def _map(self, *rows):
        return "<urlset>\n" + "".join(self.ENTRY % r for r in rows) + "</urlset>"

    def _ad(self, recruiter='"Vera Proef"', **over):
        return f'<script type="application/ld+json">{json.dumps(dict(self.LD, **over))}</script>\n' + self.DATA % recruiter

    def _run(self, mod, served, **over):
        sent = []
        base = {"/sitemap/job_openings.xml": self._map((self.ID, "2026-12-09")),
                "/sitemap/inactive_job_openings.xml": self._map(("8895239", "2026-11-18"))}
        served = dict(base, **served)

        def get(url):
            sent.append(url.replace(mod.BASE, ""))
            p = served.get(sent[-1], 404)
            return (p, "") if isinstance(p, int) else (200, p)
        args = dict(limit=None, pages=None, max_age=60, details=False)
        args.update(over)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(**args), get=get, today=datetime.date(2026, 12, 10))
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def test_the_real_card_reads_exactly_and_opens_no_advert(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {"/vacatures": self._page(self.CARD)})
        self.assertEqual(code, 0)
        self.assertEqual(recs, [{
            "source": "youngcapital", "country": None, "ledger_id": "youngcapital:9637457", "id": "9637457",
            "url": "https://www.youngcapital.nl/vacatures/9637457-weekend-verkoopmedewerker-in-den-bosch-tilburg",
            "title": "Weekend Verkoopmedewerker in Den Bosch & Tilburg", "employer": "LIFE", "agency": "YoungCapital",
            "place": "'s-Hertogenbosch", "employment": "Parttime (overdag), Weekendwerk", "hours": "0 - 16 uur per week",
            "salary": "€15,37 per uur", "category": "Commercieel / Verkoop / Inkoop, Winkelwerk / Retail / Detailhandel",
            "updated": "2026-12-09", "posted": None, "withheld_fields": None, "contacts_withheld": None}])
        self.assertEqual(tuple(recs[0]), mod.KEEP)
        self.assertEqual(sent, ["/sitemap/job_openings.xml", "/sitemap/inactive_job_openings.xml", "/vacatures"])
        self.assertIn("in sitemap 1, **emitted 1**; the list states 1 on 1 page(s)", err)

    def test_a_card_without_a_client_or_naming_the_agency_has_no_employer(self):
        mod = self._mod()
        bare = self.CARD.replace(' data-job-opening-item-brand="LIFE"', "")
        own = self._c("22").replace('brand="LIFE"', 'brand="YoungCapital"')
        _, recs, err, _ = self._run(mod, {"/vacatures": self._page(bare, own)})
        self.assertEqual([(r["employer"], r["agency"]) for r in recs], [(None, "YoungCapital")] * 2)
        self.assertIn("client named 2, `updated` 1, country 2", err)

    def test_the_walk_goes_to_the_last_stated_page_and_a_repeat_is_emitted_once(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {
            "/sitemap/job_openings.xml": self._map((self.ID, "2026-12-09"), ("22", "2026-12-09"), ("33", "2026-12-09"), ("44", "2024-09-27")),
            "/vacatures": self._page(self.CARD, pages=3, total=4),
            "/vacatures?page=2": self._page(self.CARD, n=2, pages=3, total=4),
            "/vacatures?page=3": self._page(self._c("22"), n=3, pages=3, total=5)})
        self.assertEqual((code, [r["id"] for r in recs]), (0, [self.ID, "22"]))
        self.assertEqual(sent[2:], ["/vacatures", "/vacatures?page=2", "/vacatures?page=3"])
        self.assertIn("states 4 then 5 on 3 page(s), 2 distinct card(s) read, 1 met again", err)
        self.assertIn("2 of the sitemap on no page read, 1 of them inside the window", err)

    def test_an_advert_unchanged_for_more_than_the_window_is_set_aside_and_the_first_day_is_kept(self):
        mod = self._mod()
        pages = {"/sitemap/job_openings.xml": self._map(("11", "2026-10-10"), ("22", "2026-10-11")),
                 "/vacatures": self._page(self._c("11"), self._c("22"), self._c("33"))}
        _, recs, err, _ = self._run(mod, pages)
        self.assertEqual([(r["id"], r["updated"]) for r in recs], [("22", "2026-10-11"), ("33", None)])
        self.assertIn("1 not changed since 2026-10-11 (--max-age 60)", err)
        self.assertIn("`updated` 1", err)
        _, recs, _, _ = self._run(mod, pages, max_age=0)
        self.assertEqual(len(recs), 3)

    def test_the_inactive_sitemap_is_counted_and_never_emitted(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {
            "/sitemap/inactive_job_openings.xml": self._map(("22", "2026-11-18"), ("55", "2026-11-18")),
            "/vacatures": self._page(self.CARD, self._c("22"))})
        self.assertEqual((code, [r["id"] for r in recs]), (0, [self.ID]))
        self.assertIn("1 in the inactive sitemap (2 there, counted apart)", err)
        code, recs, err, _ = self._run(mod, {"/sitemap/inactive_job_openings.xml": 500, "/vacatures": self._page(self.CARD)})
        self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))

    def test_the_sliding_date_is_never_a_posting_day_and_a_real_one_is(self):
        mod = self._mod()
        today = datetime.date(2026, 12, 10)
        d = mod.detail(self._ad(), today)
        self.assertEqual((d["posted"], d["slides"], d["country"], d["employer"]), (None, True, "NL", None))
        d = mod.detail(self._ad(datePosted="2026-11-11T08:00:00+01:00"), today)
        self.assertEqual((d["posted"], d["slides"]), ("2026-11-11", False))
        self.assertEqual(mod.detail(self._ad(datePosted=None), today)["posted"], None)

    def test_details_add_country_client_and_day_and_the_recruiter_is_withheld(self):
        mod = self._mod()
        bare = self.CARD.replace(' data-job-opening-item-brand="LIFE"', "")
        path = "/vacatures/9637457-weekend-verkoopmedewerker-in-den-bosch-tilburg"
        ad = self._ad(datePosted="2026-12-08T08:00:00+01:00", hiringOrganization={"@type": "Organization", "name": "Coolblue"})
        code, recs, err, sent = self._run(mod, {"/vacatures": self._page(bare), path: ad}, details=True)
        self.assertEqual((code, sent[-1]), (0, path))
        self.assertEqual({k: recs[0][k] for k in ("country", "employer", "posted", "withheld_fields", "contacts_withheld")},
                         {"country": "NL", "employer": "Coolblue", "posted": "2026-12-08",
                          "withheld_fields": ["recruiter:name"], "contacts_withheld": None})
        self.assertNotIn("Vera Proef", json.dumps(recs) + err)
        self.assertNotIn("NLvoorelkaar", json.dumps(recs))
        _, recs, _, _ = self._run(mod, {"/vacatures": self._page(self.CARD), path: ad.replace('"Vera Proef"', "null")}, details=True)
        self.assertEqual((recs[0]["employer"], recs[0]["withheld_fields"]), ("LIFE", None))
        code, recs, err, _ = self._run(mod, {"/vacatures": self._page(bare), path: "<p>x</p>"}, details=True)
        self.assertEqual((code, recs[0]["country"]), (mod.EXIT_PARTIAL, None))

    def test_the_country_is_the_region_code_never_the_default_addresscountry(self):
        """`SOFIA` is the jobLocation of a live advert for a job in Sofia, verbatim: `addressCountry` says NL."""
        mod = self._mod()
        place = lambda region: {"@type": "Place", "address": {"@type": "PostalAddress", "addressRegion": region, "addressCountry": "NL"}}
        sofia = [{"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Europa", "postalCode": None,
                                                "addressRegion": None, "addressCountry": "NL"}}]
        read = lambda where: mod.detail(self._ad(jobLocation=where), datetime.date(2026, 12, 10))["country"]
        self.assertIsNone(read(sofia))
        self.assertEqual(read([place(["NL-OV"]), place("NL-UT")]), "NL")
        self.assertEqual(read(place("BE-VAN")), "BE")
        self.assertIsNone(read([place(["NL-OV"]), place("BE-VAN")]))
        self.assertIsNone(read([place(["NL-OV"]), place(None)]))
        self.assertIsNone(read(None))

    def test_a_refusal_ends_the_run_at_once(self):
        mod = self._mod()
        for status in (403, 429):
            code, recs, err, sent = self._run(mod, {"/vacatures": self._page(self.CARD, pages=3, total=3), "/vacatures?page=2": status})
            self.assertEqual((code, len(recs), sent[-1]), (mod.EXIT_PARTIAL, 1, "/vacatures?page=2"))
            self.assertIn(f"HTTP {status}", err)
            code, recs, _, sent = self._run(mod, {"/vacatures": status})
            self.assertEqual((code, recs, len(sent)), (mod.EXIT_REFUSED, [], 3))
            code, _, _, sent = self._run(mod, {"/sitemap/job_openings.xml": status})
            self.assertEqual((code, len(sent)), (mod.EXIT_REFUSED, 1))

    def test_an_unread_page_is_partial_and_the_walk_goes_on(self):
        mod = self._mod()
        pages = {"/vacatures": self._page(self.CARD, pages=3, total=3), "/vacatures?page=3": self._page(self._c("33"), n=3, pages=3, total=3)}
        for second in (500, "<html>x</html>", self._page(self._c("22"), n=1, pages=3, total=3)):
            code, recs, err, _ = self._run(mod, dict(pages, **{"/vacatures?page=2": second}))
            self.assertEqual((code, [r["id"] for r in recs]), (mod.EXIT_PARTIAL, [self.ID, "33"]))
            self.assertIn("1 page(s) unread", err)

    def test_changed_markup_is_a_misreading_never_an_empty_board(self):
        mod = self._mod()
        for pages in ({"/vacatures": self._page()}, {"/vacatures": self.CARD},
                      {"/sitemap/job_openings.xml": "<urlset></urlset>", "/vacatures": self._page(self.CARD)}):
            code, recs, err, _ = self._run(mod, pages)
            self.assertEqual((code, recs), (mod.EXIT_PARTIAL, []))
            self.assertIn("misreading", err)
        for other in ('href="/vacature/22-', 'href="/vacatures/23-'):
            lost = self._c("22").replace('href="/vacatures/22-', other)
            code, recs, err, _ = self._run(mod, {"/vacatures": self._page(self.CARD, lost)})
            self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))
            self.assertIn("1 card(s) misread", err)

    def test_a_stop_is_printed_as_a_stop(self):
        mod = self._mod()
        pages = {"/vacatures": self._page(self.CARD, self._c("22"), pages=2, total=3), "/vacatures?page=2": self._page(self._c("33"), n=2, pages=2, total=3)}
        _, recs, err, sent = self._run(mod, pages, limit=1)
        self.assertEqual((len(recs), sent[-1]), (1, "/vacatures"))
        self.assertIn("stopped by --limit 1", err)
        _, recs, err, sent = self._run(mod, pages, pages=1)
        self.assertEqual((len(recs), sent[-1]), (2, "/vacatures"))
        self.assertIn("stopped by --pages 1", err)

    def test_the_gate_asks_the_rules_as_claude_user_on_the_exact_path(self):
        mod = self._mod(gate=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": "zoeken" not in path, "reason": "r"}
        mod.gate(mod.LIST + "?page=2")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            mod.gate(mod.BASE + "/zoeken?q=x")
        self.assertEqual(e.exception.code, mod.EXIT_REFUSED)
        self.assertEqual(asked[0], ("www.youngcapital.nl", "/vacatures?page=2", ("claude-user",)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
