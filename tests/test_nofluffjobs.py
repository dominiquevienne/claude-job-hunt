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


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


class NoFluffJobsReadsTheAdvertsServedOnPlAndOnTheCategoriesItLinks(unittest.TestCase):
    """#2048, measured LIVE 2026-12-10 (Claude-User). The adverts are the state's own objects, VERBATIM
    but for the `logo` block and, on REMOTE, the last 12 of 18 places. They name no person."""

    DAY = r'''{"id":"QEDE12LU","name":"Grant Thornton Global Delivery Center Poland","location":{"places":[{"country":{"code":"POL","name":"Poland"},"city":"Poznań","street":"A. Baraniaka 88E","postalCode":"61-131","geoLocation":{"latitude":52.3998286,"longitude":16.9659007},"url":"manager-platform-engineering-cyber-security-projects-poznan-hybrid-grant-thornton-global-delivery-center-poland-poznan"}],"fullyRemote":false,"covidTimeRemotely":false,"hybridDesc":"","type":"hybrid"},"posted":1794524417550,"renewed":1796598017550,"title":"Manager - Platform Engineering (Cyber Security Projects) (Poznań - hybrid)","category":"security","seniority":["Lead"],"url":"manager-platform-engineering-cyber-security-projects-poznan-hybrid-grant-thornton-global-delivery-center-poland-poznan","regions":["pl"],"fullyRemote":false,"salary":{"from":17000,"to":24000,"type":"permanent","currency":"PLN","period":"Month","disclosedAt":"VISIBLE","flexibleUpperBound":false,"containsSalary":"VISIBLE"},"flavors":["it"],"topInSearch":false,"highlighted":false,"help4Ua":false,"searchBoost":false,"onlineInterviewAvailable":true,"tiles":{"values":[{"value":"security","type":"category"},{"value":"Cloud security","type":"requirement"},{"value":"Audit","type":"requirement"},{"value":"PMP","type":"requirement"}]}}'''
    OFFER = r'''{"id":"application-security-engineer-ework-group-Wroclaw-1","name":"Ework Group","location":{"places":[{"country":{"code":"pl","name":"Polish"},"city":"Wroclaw","street":"","postalCode":"","geoLocation":{"latitude":51.10929480000001,"longitude":17.0386019},"url":"application-security-engineer-ework-group-wroclaw-1"}],"fullyRemote":false,"covidTimeRemotely":false,"hybridDesc":"","type":"hybrid"},"posted":1796715507665,"renewed":1796888307665,"title":"Application Security Engineer","technology":"Python","category":"security","seniority":["Mid"],"url":"application-security-engineer-ework-group-wroclaw-1","regions":["pl"],"fullyRemote":false,"salary":{"from":90,"to":100,"type":"b2b","currency":"PLN","period":"Hour","disclosedAt":"VISIBLE","flexibleUpperBound":false,"containsSalary":"VISIBLE"},"flavors":["it"],"topInSearch":false,"highlighted":false,"help4Ua":false,"reference":"7CJ1T8FR","searchBoost":false,"onlineInterviewAvailable":true,"tiles":{"values":[{"value":"security","type":"category"},{"value":"Python","type":"requirement"},{"value":"SAST","type":"requirement"},{"value":"CI/CD Pipelines","type":"requirement"}]},"appliedWithoutAccount":false}'''
    REMOTE = r'''{"id":"product-lead-trading-railsware-Remote-2","name":"Railsware","location":{"places":[{"city":"Remote","url":"product-lead-trading-railsware-remote-2"},{"country":{"code":"POL","name":"Poland"},"city":"Kraków","street":"Szlak 50/A4","postalCode":"31153","geoLocation":{"latitude":50.07085559999999,"longitude":19.9444466},"url":"product-lead-trading-railsware-krakow-2"},{"country":{"code":"UKR","name":"Ukraine"},"city":"Kyiv","street":"Kniaziv Ostrozkykh St, 8, Creative States","postalCode":"02000","geoLocation":{"latitude":50.4416304,"longitude":30.5433693},"url":"product-lead-trading-railsware-kyiv-2"},{"country":{"code":"POL","name":"Poland"},"city":"Warszawa","street":"Koszykowa 61","postalCode":"","geoLocation":{"latitude":52.2225183,"longitude":21.0120166},"url":"product-lead-trading-railsware-warszawa-2"},{"country":{"code":"POL","name":"Poland"},"province":"lower-silesian","url":"product-lead-trading-railsware-lower-silesian-2","provinceOnly":true},{"country":{"code":"POL","name":"Poland"},"province":"kuyavian-pomeranian","url":"product-lead-trading-railsware-kuyavian-pomeranian-2","provinceOnly":true}],"fullyRemote":true,"covidTimeRemotely":false,"hybridDesc":"","type":"remote"},"posted":1794783636501,"renewed":1796857236501,"title":"Product Lead (Trading)","category":"productManagement","seniority":["Senior"],"url":"product-lead-trading-railsware-remote-2","regions":["pl","ua"],"fullyRemote":false,"salary":{"type":"b2b","currency":"USD","period":"Month","disclosedAt":"BEFORE_FIRST_INTERVIEW","flexibleUpperBound":false,"containsSalary":"SALARY_MATCH"},"flavors":["it"],"topInSearch":false,"highlighted":false,"help4Ua":true,"reference":"2C1HFPQJ","searchBoost":true,"onlineInterviewAvailable":true,"tiles":{"values":[{"value":"product-management","type":"category"},{"value":"Trading","type":"requirement"},{"value":"Tech background","type":"requirement"},{"value":"Product vision","type":"requirement"}]},"appliedWithoutAccount":false}'''
    LAW = '''<a _ngcontent-serverapp-c2316519817="" nfjscrolltoponclick="" class="tw-text-gray-60 hover:tw-text-gray-60" href="/pl/law">'''
    TODAY = datetime.date(2026, 12, 10)

    def _mod(self, gate=False):
        spec = importlib.util.spec_from_file_location("_t2048", os.path.join(SCRIPTS, "nofluffjobs.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        return mod

    def _page(self, *offers, day=(), total=20516, divs=3187, links=None, cats=()):
        offers = [json.loads(o) if isinstance(o, str) else o for o in offers]
        day = [json.loads(o) if isinstance(o, str) else o for o in day]
        state = {"USER_COUNTRY": {"isoCode": "US"}, "/joboffers/oftheday?region=pl": day, "__nghData__": [{"t": {}}],
                 "d17c51dcb87107121ed246c0e4461267": {"postings": offers, "totalCount": total, "divs": divs}}
        links = [o["url"] for o in day + offers] if links is None else links
        return ("".join(f'<a id="x" href="/pl/job/{u}" target="_self">' for u in links) + "".join(cats)
                + '<script id="serverApp-state" type="application/json">' + json.dumps(state) + "</script>")

    def _offer(self, ref, **kw):
        return dict(json.loads(self.OFFER), reference=ref, url=ref.lower() + "-slug", **kw)

    def _run(self, mod, pages, limit=None, max_age=60):
        sent = []

        def get(url):
            sent.append(url.replace(mod.BASE, ""))
            return (200, pages[sent[-1]]) if sent[-1] in pages else (404, "")
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(limit=limit, max_age=max_age), get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def test_the_real_adverts_read_exactly_and_the_run_line_is_a_declared_sample(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {"/pl": self._page(self.OFFER, day=[self.DAY], cats=[self.LAW]),
                                                "/pl/law": self._page(self.REMOTE, total=7, divs=1)})
        self.assertEqual((code, sent), (0, ["/pl", "/pl/law"]))
        self.assertEqual({r["id"]: r for r in recs}["7CJ1T8FR"], {
            "source": "nofluffjobs", "country": "PL", "ledger_id": "nofluffjobs:7CJ1T8FR", "id": "7CJ1T8FR",
            "url": "https://nofluffjobs.com/pl/job/application-security-engineer-ework-group-wroclaw-1",
            "title": "Application Security Engineer", "employer": "Ework Group", "place": "Wroclaw", "work_mode": "hybrid",
            "category": "security", "seniority": ["Mid"], "salary_min": 90, "salary_max": 100, "salary_currency": "PLN",
            "salary_unit": "Hour", "contract": "b2b", "posted": "2026-12-08", "renewed": "2026-12-10"})
        self.assertEqual([r["id"] for r in recs], ["QEDE12LU", "7CJ1T8FR", "2C1HFPQJ"])
        self.assertTrue(all(tuple(r) == mod.KEEP for r in recs))
        self.assertIn("**sample 3, the site's selection, of 20516; the rest under `Disallow: /api/`**", err)
        self.assertIn("`divs` counts 3187 adverts", err)
        self.assertIn("2 page(s) read of 2", err)

    def test_an_advert_in_two_countries_has_none_and_a_hidden_salary_carries_no_currency(self):
        mod = self._mod()
        _, recs, err, _ = self._run(mod, {"/pl": self._page(self.REMOTE, cats=[self.LAW]), "/pl/law": self._page()})
        r = recs[0]
        self.assertEqual((r["country"], r["place"], r["work_mode"]), (None, "Kraków; Kyiv; Warszawa", "remote"))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]), (None,) * 4)
        self.assertIn("1 with no single country established, 1 with no salary shown", err)
        self.assertIn("1 page(s) with an empty list", err)

    def test_an_unpaid_internship_keeps_its_zero(self):
        """The site writes `from: 0, to: 0` and shows «bezpłatny staż» (4 adverts on 2026-12-10)."""
        mod = self._mod()
        r = mod.record(self._offer("FREE", salary={"from": 0, "to": 0, "type": "intern", "currency": "PLN", "period": "Month"}))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["contract"]), (0, 0, "PLN", "intern"))
        r = mod.record(self._offer("FREE", salary={"from": 0, "type": "intern", "currency": "PLN", "period": "Month"}))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"]), (0, None, "PLN"))  # a lower bound alone

    def test_a_country_is_read_from_both_spellings_and_never_assumed(self):
        mod = self._mod()
        self.assertEqual(mod.country([{"country": {"code": "POL"}}, {"city": "Remote"}, {"country": {"code": "pl"}}]), "PL")
        self.assertEqual(mod.country([{"country": {"code": "SWE"}}]), "SE")
        self.assertIsNone(mod.country([{"city": "Remote"}]))

    def test_a_place_is_the_cities_then_remote_then_the_provinces(self):
        mod = self._mod()
        prov = {"province": "lodz", "provinceOnly": True}
        self.assertEqual(mod.place({"places": [{"city": "Remote"}, prov], "fullyRemote": True}), "Remote")
        self.assertEqual(mod.place({"places": [prov, {"province": "opole"}], "fullyRemote": False}), "lodz; opole")
        self.assertEqual(mod.place({"places": [{"city": "Remote"}, {"city": "Gdynia"}, prov], "fullyRemote": True}), "Gdynia")

    def test_an_advert_met_again_is_counted_once_and_each_category_is_read_once(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {"/pl": self._page(self.OFFER, cats=[self.LAW, self.LAW]),
                                                "/pl/law": self._page(self.OFFER, self._offer("NEW1"))})
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["7CJ1T8FR", "NEW1"]))
        self.assertEqual(sent, ["/pl", "/pl/law"])
        self.assertIn("1 repeat(s)", err)

    def test_an_old_advert_is_set_aside_whatever_its_renewal_and_an_undated_one_is_emitted(self):
        mod = self._mod()
        old = self._offer("OLD1", posted=1791200000000)  # 2026-10-05, renewed 2026-12-10
        page = {"/pl": self._page(old, self._offer("NOD1", posted=None), cats=[self.LAW]), "/pl/law": self._page()}
        code, recs, err, _ = self._run(mod, page)
        self.assertEqual((code, [(r["id"], r["posted"]) for r in recs]), (0, [("NOD1", None)]))
        self.assertIn("1 first posted more than 60 days ago (set aside), 1 undated", err)
        self.assertEqual(len(self._run(mod, page, max_age=70)[1]), 2)
        self.assertEqual(len(self._run(mod, page, max_age=66)[1]), 2)  # the last day of the window is in it
        self.assertEqual(len(self._run(mod, page, max_age=65)[1]), 1)

    def test_the_pages_that_hold_no_advert_are_not_read_and_an_advert_link_is_no_category(self):
        mod = self._mod()
        links = [f'<a href="{p}">' for p in ("/pl/companies", "/pl/kalkulator-wynagrodzen", "/pl", "/hu/backend")]
        code, _, err, sent = self._run(mod, {"/pl": self._page(self.OFFER, cats=links + [self.LAW]), "/pl/law": self._page()})
        self.assertEqual((code, sent), (0, ["/pl", "/pl/law"]))

    def test_an_unread_category_is_named_and_the_run_is_partial(self):
        mod = self._mod()
        for pages in ({}, {"/pl/law": "<html>Prawo</html>"}):
            code, recs, err, _ = self._run(mod, dict(pages, **{"/pl": self._page(self.OFFER, cats=[self.LAW])}))
            self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))
            self.assertIn("1 page(s) unread: /pl/law", err)
            self.assertIn("1 page(s) read of 2", err)

    def test_a_page_whose_links_and_state_disagree_is_partial_both_ways(self):
        mod = self._mod()
        for links in (["application-security-engineer-ework-group-wroclaw-1", "stray"], []):
            code, recs, err, _ = self._run(mod, {"/pl": self._page(self.OFFER, links=links, cats=[self.LAW]),
                                                 "/pl/law": self._page()})
            self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))
            self.assertIn("1 advert(s) in the links or the state but not both", err)

    def test_changed_markup_is_a_misreading_never_an_empty_board(self):
        mod = self._mod()
        page = self._page(self.OFFER, cats=[self.LAW])
        for changed in ("<html>", page.replace("serverApp-state", "ng-state"), page.replace('"postings"', '"jobs"'),
                        self._page(cats=[self.LAW]), page.replace("{", "[", 1)):
            code, recs, err, _ = self._run(mod, {"/pl": changed})
            self.assertEqual((code, recs), (mod.EXIT_PARTIAL, []))
            self.assertIn("a misreading, not an empty board", err)
        for was, now, field in (("name", "company", "employer"), ("city", "town", "place"), ("title", "label", "title")):
            code, recs, err, _ = self._run(mod, {"/pl": page.replace(f'"{was}"', f'"{now}"'), "/pl/law": self._page()})
            self.assertEqual((code, recs[0][field]), (mod.EXIT_PARTIAL, None))
            self.assertIn("1 with no title, employer or place", err)
        code, _, err, _ = self._run(mod, {"/pl": self._page(self.OFFER)})
        self.assertEqual(code, mod.EXIT_PARTIAL)
        self.assertIn("links no category page", err)

    def test_a_limit_is_printed_as_a_stop_and_reads_no_further_page(self):
        mod = self._mod()
        page = {"/pl": self._page(self.OFFER, self._offer("NEW1"), cats=[self.LAW]), "/pl/law": self._page()}
        for limit in (1, 2):
            code, recs, err, sent = self._run(mod, page, limit=limit)
            self.assertEqual((code, len(recs), sent), (0, limit, ["/pl"]))
            self.assertIn(f"stopped by --limit {limit}", err)

    def test_the_gate_asks_the_rules_first_and_then_refuses_every_shape_but_the_sample(self):
        mod = self._mod(gate=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((path, agents)) or {"allowed": True, "reason": "ok"}
        for path in ("/pl", "/pl/backend"):
            self.assertTrue(mod.gate(mod.BASE + path)["allowed"])
        refused = ("/pl/job/x-warszawa", "/api/search/posting", "/pl/posting/x", "/pl?page=2", "/pl/backend?page=2", "/hu", "/", "/posting/x")
        for path in refused:
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate(mod.BASE + path)
            self.assertEqual(e.exception.code, mod.EXIT_REFUSED, path)
        self.assertEqual([p for p, _ in asked], ["/pl", "/pl/backend"] + list(refused))
        self.assertEqual({a for _, a in asked}, {("claude-user",)})
        for verdict, code in ((False, mod.EXIT_REFUSED), (None, mod.EXIT_UNKNOWN)):
            mod.robots_allowed = lambda host, path, agents: {"allowed": verdict, "reason": "rule"}
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate(mod.BASE + "/pl")
            self.assertEqual(e.exception.code, code)


if __name__ == "__main__":
    unittest.main(verbosity=2)
