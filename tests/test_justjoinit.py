"""Just Join IT (`justjoin.it`, Poland), #2044 -- `skills/job-scan/scripts/justjoinit.py`. No network."""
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

# VERBATIM from `/job-offers/all-locations`, read 2026-12-10 07:18Z as Claude-User: the heading, one card
# link, two pager links, and one offer as the page's own script carries it (escapes included). The offer
# names no person, no phone and no e-mail, so nothing was replaced.
TITLE = '<title>Jobs - 20777 job offers (December 2026) | Just Join IT</title>'
CARD = '<a class="offer-card" style="width:100%;height:100%;position:absolute" title="View offer Data Engineer" href="https://justjoin.it/job-offer/unit8-data-engineer-krakow-data-0ba5f1ec"></a>'
PAGER_2 = '<a class="MuiButtonBase-root MuiButton-root MuiButton-ghost MuiButton-ghostPrimary MuiButton-sizeSmall MuiButton-ghostSizeSmall MuiButton-colorPrimary mui-m7tncu" tabindex="0" aria-label="Page 2" href="/job-offers/all-locations?page=2">'
PAGER_200 = '<a class="MuiButtonBase-root MuiButton-root MuiButton-ghost MuiButton-ghostPrimary MuiButton-sizeSmall MuiButton-ghostSizeSmall MuiButton-colorPrimary mui-1w4j48f" tabindex="0" aria-label="Page 200" href="/job-offers/all-locations?page=200">'
OFFER_RAW = r'''{\"applyUrl\":null,\"body\":\"Data Engineer\",\"categoryId\":0,\"city\":\"Kraków\",\"companyLogoThumbUrl\":\"https://imgproxy.justjoinit.tech/a7cWFXOJvnnNhECpsPsz_2FD6BlOuYzRanoX3FGwvnQ/h:200/w:200/plain/https://public.justjoin.it/companies/logos/original/0e51a320c01ff5ce8a6aeaf75eb762e9315e75cc.jpg\",\"companyName\":\"Unit8\",\"companyProfileSlug\":\"unit8\",\"customConsent\":null,\"displayOffer\":true,\"employmentTypes\":[{\"from\":18000,\"fromPerUnit\":18000,\"to\":26000,\"toPerUnit\":26000,\"currency\":\"PLN\",\"currencySource\":\"original\",\"type\":\"b2b\",\"unit\":\"month\",\"gross\":false},{\"from\":4399.579595727522,\"fromPerUnit\":4399.579595727522,\"to\":6354.948304939754,\"toPerUnit\":6354.948304939754,\"currency\":\"USD\",\"currencySource\":\"conversion\",\"type\":\"b2b\",\"unit\":\"month\",\"gross\":false},{\"from\":4055.698256049756,\"fromPerUnit\":4055.698256049756,\"to\":5858.230814294092,\"toPerUnit\":5858.230814294092,\"currency\":\"EUR\",\"currencySource\":\"conversion\",\"type\":\"b2b\",\"unit\":\"month\",\"gross\":false},{\"from\":3764.509045278678,\"fromPerUnit\":3764.509045278678,\"to\":5437.624176513646,\"toPerUnit\":5437.624176513646,\"currency\":\"CHF\",\"currencySource\":\"conversion\",\"type\":\"b2b\",\"unit\":\"month\",\"gross\":false},{\"from\":3386.896473864456,\"fromPerUnit\":3386.896473864456,\"to\":4892.183795581992,\"toPerUnit\":4892.183795581992,\"currency\":\"GBP\",\"currencySource\":\"conversion\",\"type\":\"b2b\",\"unit\":\"month\",\"gross\":false}],\"experienceLevel\":\"senior\",\"futureConsent\":null,\"informationClause\":\"\",\"latitude\":50.057718,\"longitude\":19.9426719,\"niceToHaveSkills\":[],\"openToHireUkrainians\":false,\"publishedAt\":\"2026-12-10T07:15:11.2581075Z\",\"lastPublishedAt\":\"2026-11-30T07:14:21.907455Z\",\"expiredAt\":\"2027-02-28T22:59:59.999999Z\",\"applyMethod\":\"external\",\"liveStatusesEnabled\":false,\"remoteInterview\":false,\"requiredSkills\":[\"PySpark\",\"Software Development\",\"Azure\",\"Amazon AWS\",\"Python\",\"Big Data\",\"Databricks\",\"Snowflake\"],\"slug\":\"unit8-data-engineer-krakow-data-0ba5f1ec\",\"street\":\"Starowiślna 13\",\"title\":\"Data Engineer\",\"workingTime\":\"full_time\",\"workplaceType\":\"hybrid\",\"guid\":\"02898f23-b798-4ce6-8117-fa6c5aecfa3e\",\"multilocation\":[{\"slug\":\"unit8-data-engineer-krakow-data-0ba5f1ec\",\"city\":\"Kraków\",\"street\":\"Starowiślna 13\",\"latitude\":50.057718,\"longitude\":19.9426719},{\"slug\":\"unit8-data-engineer-wroclaw-data-8140ba5e\",\"city\":\"Wrocław\",\"street\":\"Powstańców Śląskich 9\",\"latitude\":51.0970284,\"longitude\":17.0236248},{\"slug\":\"unit8-data-engineer-warszawa-data-00b71740\",\"city\":\"Warszawa\",\"street\":\"JP Dziekoński 1\",\"latitude\":52.1945869,\"longitude\":21.0473033}],\"isPromoted\":false,\"isSuperOffer\":false,\"applyFirstVariant\":null}'''
SLUG = "unit8-data-engineer-krakow-data-0ba5f1ec"
OFFER = json.loads(json.loads('"' + OFFER_RAW + '"'))
TODAY = datetime.date(2026, 12, 10)
BASE = "https://justjoin.it/job-offers/all-locations"


def offer(slug, **over):
    """The real offer under another slug, one city, with `over` changed."""
    o = dict(OFFER, slug=slug, guid="guid-" + slug, multilocation=[dict(OFFER["multilocation"][0], slug=slug)])
    o.update(over)
    return o


def page(offers, pager="", linked=None, title=TITLE):
    """A page of the served shape: card links in the HTML, the offers in two pushes cut mid-object."""
    stream = '12b:["$","$L129",null,{"offers":' + json.dumps(offers, ensure_ascii=False) + ',"variant":"default"}]\n'
    cut = len(stream) // 2
    push = "".join("<script>self.__next_f.push(" + json.dumps([1, part], ensure_ascii=False, separators=(",", ":")) + ")</script>"
                   for part in (stream[:cut], stream[cut:]))
    slugs = [o.get("slug") for o in offers] if linked is None else linked
    return title + "".join(CARD.replace(SLUG, s) for s in slugs) + pager + push


class JustJoinItReadsTheOffersThePageCarries(unittest.TestCase):

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2044_jj", os.path.join(SCRIPTS, "justjoinit.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _run(self, bodies, codes=None, **opts):
        mod, sent = self._mod(), []

        def get(url):
            sent.append(url)
            n = int(url.split("page=")[1]) if "page=" in url else 1
            return (200, bodies[n]) if n in bodies else ((codes or {}).get(n, 404), "")
        ns = argparse.Namespace(pages=None, limit=None, max_age=60)
        for k, v in opts.items():
            setattr(ns, k, v)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(ns, get=get, today=TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent

    def test_the_real_offer_reads_exactly(self):
        html = TITLE + CARD + '<script>self.__next_f.push([1,"{\\"offers\\":[' + OFFER_RAW + ']}"])</script>'
        code, recs, err, _ = self._run({1: html})
        self.assertEqual(code, 0)
        one = "https://justjoin.it/job-offer/unit8-data-engineer-"
        self.assertEqual(recs, [{
            "source": "justjoinit", "country": "PL", "ledger_id": "justjoinit:" + SLUG, "id": SLUG,
            "offer_id": "02898f23-b798-4ce6-8117-fa6c5aecfa3e", "url": one + "krakow-data-0ba5f1ec",
            "title": "Data Engineer", "employer": "Unit8", "place": "Kraków",
            "locations": [{"city": "Kraków", "url": one + "krakow-data-0ba5f1ec"},
                          {"city": "Wrocław", "url": one + "wroclaw-data-8140ba5e"},
                          {"city": "Warszawa", "url": one + "warszawa-data-00b71740"}],
            "workplace": "hybrid", "level": "senior", "working_time": "full_time", "contract_types": ["b2b"],
            "salary": [{"from": 18000, "to": 26000, "currency": "PLN", "unit": "month", "gross": False, "contract": "b2b"}],
            "skills": ["PySpark", "Software Development", "Azure", "Amazon AWS", "Python", "Big Data", "Databricks", "Snowflake"],
            "posted": "2026-11-30", "closes": "2027-02-28"}])
        self.assertIn("1 distinct offer(s), naming 3 city URL(s)", err)
        self.assertIn("1 emitted with several cities", err)

    def test_keep_is_exact_and_nothing_else_leaves(self):
        mod = self._mod()
        self.assertEqual(set(mod.KEEP), {"source", "country", "ledger_id", "id", "offer_id", "url", "title", "employer",
                         "place", "locations", "workplace", "level", "working_time", "contract_types", "salary", "skills",
                         "posted", "closes"})
        mark = "SYNTHETIC jan.kowalski@example.invalid +48 000 000 000"
        _, recs, _, _ = self._run({1: page([offer("a", informationClause=mark, customConsent=mark, futureConsent=mark, street=mark)])})
        self.assertEqual(list(recs[0]), list(mod.KEEP))
        self.assertNotIn("SYNTHETIC", json.dumps(recs))

    def test_the_walk_follows_the_linked_pages_and_says_the_list_falls_short(self):
        pages = {1: page([offer("a"), offer("b")], PAGER_2), 2: page([offer("b"), offer("c")], PAGER_2.replace("=2", "=3")),
                 3: page([offer("d")], PAGER_2)}
        code, recs, err, sent = self._run(pages)
        self.assertEqual(sent, [BASE, BASE + "?page=2", BASE + "?page=3"])
        self.assertEqual([r["id"] for r in recs], ["a", "b", "c", "d"])
        self.assertEqual(code, 0)
        self.assertIn("**4 emitted** from 4 distinct offer(s)", err)
        self.assertIn("the site states 20777, 20773 more than the distinct offers read: the pager ends at page 3, "
                      "so the list serves no more than that", err)
        self.assertIn("1 repeat(s) met again", err)

    def test_the_pager_is_read_to_its_highest_link(self):
        _, _, err, sent = self._run({1: page([offer("a")], PAGER_2 + PAGER_200)}, pages=1)
        self.assertEqual(sent, [BASE])
        self.assertIn("stopped by --pages 1, the pager links 200", err)
        self.assertNotIn("serves no more", err)

    def test_a_limit_is_printed_as_a_stop(self):
        code, recs, err, sent = self._run({1: page([offer("a"), offer("b")], PAGER_2)}, limit=1)
        self.assertEqual((code, [r["id"] for r in recs], sent), (0, ["a"], [BASE]))
        self.assertIn("stopped by --limit 1 on page 1", err)
        self.assertNotIn("serves no more", err)

    def test_one_offer_filed_per_city_is_one_record_per_url(self):
        # the EPAM form of the issue: the same title under one slug per city, each linked by the list
        got = [offer("epam-systems-lead-hpc-engineer-" + c + "-devops") for c in ("gdansk", "katowice", "krakow")]
        _, recs, err, _ = self._run({1: page(got)})
        self.assertEqual([r["url"] for r in recs], ["https://justjoin.it/job-offer/" + o["slug"] for o in got])
        self.assertNotIn("same_as", recs[0])
        self.assertIn("0 repeat(s)", err)

    def test_closed_old_undated_and_the_edges(self):
        got = [offer("closed", expiredAt="2026-12-09T22:59:59.999Z"), offer("last-day", expiredAt="2026-12-10T22:59:59.999Z"),
               offer("old", expiredAt=None, lastPublishedAt="2026-10-10T08:00:00Z"),
               offer("day-60", expiredAt=None, lastPublishedAt="2026-10-11T08:00:00Z"),
               offer("standing", lastPublishedAt="2026-03-13T08:00:00Z"),
               offer("undated", expiredAt="$undefined", lastPublishedAt="soon")]
        _, recs, err, _ = self._run({1: page(got)})
        self.assertEqual([r["id"] for r in recs], ["last-day", "day-60", "standing", "undated"])
        self.assertIn("1 closed by their own date, 1 without a deadline and posted before 2026-10-11 (60 days)", err)
        self.assertIn("1 emitted posted before that date but with a deadline still open, 1 emitted undated", err)

    def test_posted_is_never_the_bumped_slot(self):
        _, recs, _, _ = self._run({1: page([offer("a", publishedAt="2026-12-10T10:15:13.6Z", lastPublishedAt="2026-12-08T12:15:13.600493Z")])})
        self.assertEqual(recs[0]["posted"], "2026-12-08")

    def test_country_needs_a_polish_name_and_coordinates_in_poland(self):
        pl, berlin, prague = {"latitude": 52.23, "longitude": 21.01}, {"latitude": 52.5, "longitude": 13.4}, {"latitude": 50.08, "longitude": 14.43}
        cases = [("Warszawa", pl, "PL"), ("Warszawa (Mazowieckie)", pl, "PL"), ("warsaw", pl, "PL"), ("Płock/Warszawa", pl, "PL"),
                 ("Poland (Remote)", berlin, "PL"), ("Poland Remote", pl, "PL"), ("Szczecin", berlin, None), ("Praha", prague, None),
                 ("Warszawa, Praha", pl, None), ("London", {"latitude": 51.5, "longitude": -0.12}, None),
                 ("Warszawa", {"latitude": None, "longitude": None}, None), ("", pl, None)]
        got = [offer("c%d" % i, city=c, **xy) for i, (c, xy, _) in enumerate(cases)]
        _, recs, err, _ = self._run({1: page(got)})
        self.assertEqual([(r["place"] or "", r["country"]) for r in recs], [(c, want) for c, _, want in cases])
        self.assertIn("6 emitted without an established country", err)

    def test_an_undisclosed_salary_is_none_and_a_conversion_never_leaves(self):
        none = [dict(e, **{"from": None, "to": None}) for e in OFFER["employmentTypes"]]
        _, recs, _, _ = self._run({1: page([offer("a", employmentTypes=none), offer("b")])})
        self.assertIsNone(recs[0]["salary"])
        self.assertEqual(recs[0]["contract_types"], ["b2b"])
        self.assertEqual([s["currency"] for s in recs[1]["salary"]], ["PLN"])

    def test_a_reference_is_not_text_and_an_escaped_dollar_is(self):
        _, recs, _, _ = self._run({1: page([offer("a", title="$$1,000 bonus", companyName="$undefined")])})
        self.assertEqual((recs[0]["title"], recs[0]["employer"]), ("$1,000 bonus", None))

    def test_an_unread_page_is_named_the_walk_goes_on_and_the_run_is_partial(self):
        pages = {1: page([offer("a")], PAGER_2.replace("=2", "=3")), 3: page([offer("c")])}
        code, recs, err, sent = self._run(pages, codes={2: 500})
        self.assertEqual((code, [r["id"] for r in recs], len(sent)), (6, ["a", "c"], 3))
        self.assertIn("Unread: 1 page(s) (2)", err)
        self.assertNotIn("serves no more", err)

    def test_a_refusal_stops_the_walk(self):
        pages = {1: page([offer("a")], PAGER_2.replace("=2", "=3")), 3: page([offer("c")])}
        for status in (403, 429):
            code, recs, err, sent = self._run(pages, codes={2: status})
            self.assertEqual((code, len(recs), len(sent)), (6, 1, 2))
            self.assertIn("stopped at page 2: the host answered HTTP %d" % status, err)

    def test_changed_markup_is_a_misreading_never_an_empty_board(self):
        good = page([offer("a")])
        code, recs, err, _ = self._run({1: good.replace('\\"offers\\"', '\\"jobs\\"')})
        self.assertEqual((code, recs), (6, []))
        self.assertIn("a misreading, not an empty board", err)
        code, recs, _, _ = self._run({}, codes={1: 500})
        self.assertEqual((code, recs), (2, []))

    def test_a_linked_offer_that_is_not_read_makes_the_run_partial(self):
        code, recs, err, _ = self._run({1: page([offer("a")], linked=["a", "ghost"])})
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("1 offer(s) linked and not read, or without a title: ghost", err)
        code, recs, err, _ = self._run({1: page([offer("a")], linked=[])})
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("no card link at all", err)
        code, recs, err, _ = self._run({1: page([offer("a"), offer("b", title="$5f")])})
        self.assertEqual((code, [r["id"] for r in recs]), (6, ["a"]))

    def test_no_stated_total_is_said(self):
        _, _, err, _ = self._run({1: page([offer("a")], title="<title>Jobs</title>")})
        self.assertIn("no total is stated", err)

    def test_every_request_is_guarded_on_its_exact_url_first(self):
        mod, asked = self._mod(), []

        def gate(url):
            asked.append(url)
            raise SystemExit(7)
        mod.gate = gate
        mod._PACE = None       # reached only if the gate let the call through
        with self.assertRaises(SystemExit) as e:
            mod.fetch(BASE + "?page=2")
        self.assertEqual((e.exception.code, asked), (7, [BASE + "?page=2"]))


if __name__ == "__main__":
    unittest.main()
