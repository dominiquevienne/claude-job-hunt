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
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

A, B, C = ("528142f0-f29c-420f-92d6-d9986c8d337d", "c29785c5-aa93-4f1d-a2fa-8dd5099e27a3", "56f5d45c-ce48-43ac-9720-34831a1c8302")


class JobnetDenmarkIsCutByFacetBecauseOneListStopsAtTenThousandInSilence(unittest.TestCase):
    """#1789, measured LIVE 2026-12-10 (Claude-User, `X-CSRF: 1`): `AD` is the first advert of the list,
    VERBATIM but for `description`, replaced by a SYNTHETIC text holding a synthetic contact."""

    AD = json.loads(r'''{"country": "Danmark", "municipality": "Norddjurs", "postalCode": 8950, "postalDistrictName": "Ørsted", "hiringOrgName": "Region Midtjylland", "occupation": "Social- og sundhedsassistent", "conceptUriDa": "http://data.star.dk/esco/occupation/528142f0-f29c-420f-92d6-d9986c8d337d", "jobAnnouncementTypeName": "Almindelige vilkår", "workHourPartTime": false, "jobAdId": "29670b7e-ee4c-4ee0-b82b-d073e634a1c8", "jobAdUrl": "", "logoUrl": "/bff/SharedComponents/JobAdCard/CompanyLogo/ByJobAdId/29670b7e-ee4c-4ee0-b82b-d073e634a1c8", "hasLogo": true, "workPlaceAddress": "", "cvr": "29190925", "title": "Social og sundhedsfaglig medarbejder søges til botilbuddet Tangkær SP", "description": "SYNTHETIC: kontakt Prøve Person, proeve@example.dk, 00 00 00 00", "applicationDeadline": "2026-12-21T22:59:00+01:00", "isSeen": false, "isFavorite": false, "isJoblogged": false, "isExternal": false, "publicationDate": "2026-12-10T00:00:00+01:00"}''')

    def _mod(self, gate=False, per=2, ceiling=4):
        spec = importlib.util.spec_from_file_location("_t1789", os.path.join(SCRIPTS, "jobnet_dk.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        mod.PER_PAGE, mod.CEILING = per, ceiling
        return mod

    def _ad(self, ident, occ=A, **over):
        return dict(self.AD, jobAdId=ident, conceptUriDa="http://data.star.dk/esco/occupation/" + occ, **over)

    def _board(self, mod, ads, areas, broken=None, stated=None):
        """The site: filters by area and by occupation, and past the ceiling answers 200 with an empty list."""
        self.sent = []

        def get(url):
            q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query, keep_blank_values=True)
            page, occs, area = int(q["pageNumber"][0]), q.get("occupations"), q.get("occupationAreas")
            self.sent.append((area, occs, page))
            if broken and broken in self.sent[-1:]:
                return 503, ""
            hit = [x for x in ads if (not occs or mod.occupation_id(x) in occs) and (not area or mod.occupation_id(x) in areas[area[0]])]
            served = hit[:mod.CEILING][(page - 1) * mod.PER_PAGE:page * mod.PER_PAGE]
            count = lambda o: sum(mod.occupation_id(x) == o for x in ads)
            facets = {"occupationAreas": [{"identifier": k, "jobAdCount": sum(map(count, v))} for k, v in areas.items()],
                      "occupations": [{"identifier": o, "jobAdCount": count(o)} for o in (A, B, C)],
                      "countries": [{"label": "Danmark", "identifier": "DK", "jobAdCount": 1}, {"label": "Tyskland", "identifier": "DE"}]}
            return 200, json.dumps({"jobAds": served, "searchFacets": facets, "totalJobAdCount": stated or len(hit)})
        return get

    def _run(self, mod, get, **over):
        out, err, code = io.StringIO(), io.StringIO(), 0
        ns = argparse.Namespace(**dict({"query": None, "region": None, "limit": None, "max_age": 60}, **over))
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(ns, get=get, today=datetime.date(2026, 12, 10))
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue()

    def test_the_real_advert_reads_and_neither_description_nor_street_leaves(self):
        mod = self._mod()
        code, recs, _ = self._run(mod, self._board(mod, [self.AD], {}))
        ident = "29670b7e-ee4c-4ee0-b82b-d073e634a1c8"
        self.assertEqual((code, recs), (0, [{
            "source": "jobnet_dk", "country": "DK", "ledger_id": "jobnet_dk:" + ident, "id": ident,
            "url": "https://jobnet.dk/find-job/" + ident, "external": False,
            "title": "Social og sundhedsfaglig medarbejder søges til botilbuddet Tangkær SP",
            "occupation": "Social- og sundhedsassistent", "employer": "Region Midtjylland", "cvr": "29190925", "place": "Ørsted",
            "municipality": "Norddjurs", "postal_code": "8950", "posted": "2026-12-10", "closes": "2026-12-21",
            "part_time": False, "kind": "Almindelige vilkår"}]))
        code, recs, err = self._run(mod, self._board(mod, [self._ad("s", workPlaceAddress="Prøvevej 1")], {}))
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["street"], True))
        self.assertNotIn("Prøve", json.dumps(recs, ensure_ascii=False))
        self.assertLessEqual(set(recs[0]), set(mod.KEEP))
        self.assertIn("1 with a street withheld", err)

    def test_an_external_advert_links_out_and_the_country_comes_from_the_answers_own_facet(self):
        mod = self._mod()
        ads = [self._ad("x", isExternal=True, jobAdUrl="https://example.dk/job/1", country="Tyskland"),
               self._ad("y", isExternal=True, jobAdUrl="javascript:1", country="Atlantis")]
        _, recs, err = self._run(mod, self._board(mod, ads, {}))
        self.assertEqual([(r["url"], r["external"], r["country"]) for r in recs],
                         [("https://example.dk/job/1", True, "DE"), ("https://jobnet.dk/find-job/y", True, None)])
        self.assertIn("1 without an established country", err)

    def test_above_the_ceiling_the_areas_then_the_occupations_still_short_reach_every_advert(self):
        mod = self._mod()
        ads = [self._ad(f"a{i}") for i in range(3)] + [self._ad(f"b{i}", B) for i in range(2)] + [self._ad("c0", C)]
        code, recs, err = self._run(mod, self._board(mod, ads, {"10": [A], "20": [B]}))
        self.assertEqual((code, sorted(r["id"] for r in recs)), (0, ["a0", "a1", "a2", "b0", "b1", "c0"]))
        self.assertEqual(self.sent, [(None, None, 1), (["10"], None, 1), (["10"], None, 2), (["20"], None, 1), (None, [C], 1)])
        self.assertIn("2 occupation area(s), then 1 occupation(s) still short); the site states 6", err)

    def test_at_the_ceiling_or_below_one_list_is_read_and_a_repeat_is_emitted_once(self):
        mod = self._mod()
        ads = [self._ad("a"), self._ad("b"), self._ad("a")]
        code, recs, err = self._run(mod, self._board(mod, ads, {"10": [A]}, stated=2))
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["a", "b"]))
        self.assertEqual(self.sent, [(None, None, 1)])
        code, recs, err = self._run(mod, self._board(mod, ads, {"10": [A]}))
        self.assertEqual((code, [r["id"] for r in recs], self.sent), (mod.EXIT_PARTIAL, ["a", "b"], [(None, None, 1), (None, None, 2)]))
        self.assertIn("1 more than read", err)
        self.assertIn("1 repeat(s) met again", err)

    def test_closed_and_old_adverts_are_counted_and_the_last_day_is_still_open(self):
        mod = self._mod(per=9, ceiling=9)
        ads = [self._ad("closed", applicationDeadline="2026-12-09T23:59:00+01:00"), self._ad("today", applicationDeadline="2026-12-10T00:00:00+01:00"),
               self._ad("old", applicationDeadline=None, publicationDate="2026-10-10T00:00:00+02:00"),
               self._ad("edge", applicationDeadline=None, publicationDate="2026-10-11T00:00:00+02:00"),
               self._ad("bare", applicationDeadline=None, publicationDate=None)]
        code, recs, err = self._run(mod, self._board(mod, ads, {}))
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["today", "edge", "bare"]))
        self.assertIn("1 closed by their own deadline, 1 without a deadline and published before 2026-10-11", err)
        self.assertIn("1 undated", err)

    def test_a_refusal_stops_at_once_an_unread_page_is_partial_and_a_changed_shape_is_a_misreading(self):
        mod = self._mod()
        asked = []
        code, recs, err = self._run(mod, lambda url: asked.append(url) or (401, ""))
        self.assertEqual((code, recs, len(asked)), (mod.EXIT_PARTIAL, [], 1))
        self.assertIn("HTTP 401", err)
        ads = [self._ad(f"a{i}") for i in range(5)]
        code, recs, err = self._run(mod, self._board(mod, ads, {"10": [A]}, broken=(["10"], None, 1)))
        self.assertEqual(code, mod.EXIT_PARTIAL)
        self.assertIn("1 page(s) unread", err)
        for body in ("<html>", json.dumps({"jobAds": []}), json.dumps({"jobAds": [], "totalJobAdCount": 7})):
            code, recs, err = self._run(mod, lambda url: (200, body))
            self.assertEqual((code, recs), (mod.EXIT_PARTIAL, []), body)
            self.assertIn("a misreading", err)
        code, recs, err = self._run(mod, self._board(mod, ads, {}))
        self.assertEqual((code, recs), (mod.EXIT_PARTIAL, []))
        self.assertIn("no occupation area", err)

    def test_a_refusal_in_the_middle_of_the_walk_asks_nothing_more(self):
        mod = self._mod()
        ads = [self._ad(f"a{i}") for i in range(3)] + [self._ad(f"b{i}", B) for i in range(2)]
        board = self._board(mod, ads, {"10": [A], "20": [B]})
        code, recs, err = self._run(mod, lambda u: (429, "") if "occupationAreas=10" in u else board(u))
        self.assertEqual((code, recs, self.sent), (mod.EXIT_PARTIAL, [], [(None, None, 1)]))
        self.assertIn("stopped: the host answered HTTP 429", err)

    def test_a_server_failure_is_asked_once_more_and_a_refusal_never(self):
        mod = self._mod()
        board, asked = self._board(mod, [self._ad("a")], {}), []
        code, recs, err = self._run(mod, lambda u: asked.append(u) or ((500, "") if len(asked) == 1 else board(u)))
        self.assertEqual((code, len(recs), len(asked)), (0, 1, 2))
        self.assertIn("0 page(s) unread, 1 asked twice", err)
        asked = []
        self._run(mod, lambda u: asked.append(u) or (500, ""))
        self.assertEqual(len(asked), 2)

    def test_a_limit_is_printed_as_a_stop_and_the_search_is_the_sites_own(self):
        mod = self._mod()
        code, recs, err = self._run(mod, self._board(mod, [self._ad("a"), self._ad("b")], {}), limit=1)
        self.assertEqual((code, len(recs)), (0, 1))
        self.assertIn("stopped by --limit 1", err)
        asked = []
        self._run(mod, lambda u: asked.append(u) or (0, ""), query="sygeplejerske & co", region="Midtjylland")
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(asked[0]).query)
        self.assertEqual((q["searchString"], q["regions"]), (["sygeplejerske & co"], ["Midtjylland"]))

    def test_the_gate_asks_the_rules_and_then_refuses_every_other_address(self):
        mod = self._mod(gate=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append(host) or {"allowed": True, "reason": "ok"}
        self.assertTrue(mod.gate(mod.address(1))["allowed"])
        for url in ("https://jobnet.dk/bff/User/Me", "https://job.jobnet.dk/bff/FindJob/Search", "http://jobnet.dk/bff/FindJob/Search"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate(url)
            self.assertEqual(e.exception.code, mod.EXIT_REFUSED, url)
        self.assertEqual(len(asked), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
