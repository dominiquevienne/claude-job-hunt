"""`opensooq.py` (#2628): invented pages in the board's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest
import urllib.parse

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_opensooq", os.path.join(SCRIPTS, "opensooq.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


H = "jo.opensooq.com"
B = f"https://{H}"
LIST = "/ar/وظائف/وظائف-شاغرة"
ENC = urllib.parse.quote(LIST)


def job(jid, title="مطلوب موظف مخترع", host=H, **kw):
    j = {"@type": "JobPosting", "url": f"https://{host}/ar/job-posters/{jid}", "title": title, "name": title,
         "description": "اتصل على 0790000000", "identifier": {"@type": "PropertyValue", "name": "OpenSooq", "value": jid},
         "datePosted": "2099-11-22", "validThrough": "2099-12-20", "hiringOrganization": {"@type": "Organization", "name": "شركة مخترعة"},
         "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressCountry": "JO", "streetAddress": "خلدا",
                                                       "addressLocality": "عمان", "addressRegion": "عمان"}},
         "employmentType": "FULL_TIME"}
    j.update(kw)
    return j


def page(jobs, stated, links=()):
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": ["CollectionPage", "SearchResultsPage"]},
        {"@type": "ItemList", "numberOfItems": len(jobs),
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": j} for i, j in enumerate(jobs)]}]}
    pager = "".join(f'<a href="{B}{ENC}?page={n}">{n}</a>' for n in links)
    return (f'<script id="organization-schema" type="application/ld+json">{{"@type":"Organization"}}</script>'
            f'<script id="serp-json-ld-0" type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>'
            f'<script type="application/ld+json">{{"@type":"FAQPage","text":"يوجد {stated} إعلان وظيفة شاغرة مطابق"}}</script>'
            f'<p>يوجد {stated} إعلان وظيفة شاغرة مطابق</p>{pager}')


ROOT = f'<a href="/ar/وظائف">وظائف</a><a href="{LIST}">وظائف شاغرة</a><a href="/ar/عمان{LIST[3:]}">عمان</a>'


class TheRecord(unittest.TestCase):
    def test_the_posting_s_own_fields_and_never_the_description(self):
        r = load().record(job("101"), H)
        self.assertEqual(r, {"source": "opensooq", "country": "JO", "ledger_id": "opensooq:101", "id": "101",
                             "title": "مطلوب موظف مخترع", "employer": "شركة مخترعة", "city": "عمان", "region": "عمان",
                             "district": "خلدا", "posted": "2099-11-22", "closes": "2099-12-20", "contract": "FULL_TIME",
                             "url": f"{B}/ar/job-posters/101"})
        self.assertNotIn("0790000000", json.dumps(r, ensure_ascii=False))

    def test_another_instance_s_address_no_title_or_an_id_not_in_the_address_cannot_be_named(self):
        m = load()
        self.assertEqual([m.record(job("102", host="iq.opensooq.com"), H), m.record(job("103", title=" ", name=""), H),
                          m.record(job("104", url=f"{B}/ar/job-posters/999"), H)], [None, None, None])

    def test_only_the_list_the_root_links_is_taken(self):
        m = load()
        self.assertEqual((m.list_link(ROOT), m.list_link('<a href="/ar/وظائف">x</a>')), (LIST, None))


class ARun(unittest.TestCase):
    def run_list(self, pages, site="jo"):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", "--site", site])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["id"] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_root_s_list_then_the_pages_it_links_lowest_first_and_the_stated_count_met(self):
        p2, p3 = f"{B}{LIST}?page=2", f"{B}{LIST}?page=3"
        pages = {f"{B}/": (200, ROOT), f"{B}{LIST}": (200, page([job("1"), job("2")], 5, links=(2, 3))),
                 p2: (200, page([job("3"), job("1")], 5, links=(3,))), p3: (200, page([job("4"), job("5")], 5, links=(2,)))}
        ids, err, code, asked = self.run_list(pages)
        self.assertEqual((ids, code, asked), (["1", "2", "3", "4", "5"], 0, [f"{B}/", f"{B}{LIST}", p2, p3]))

    def test_the_stated_count_is_of_slots_so_a_pinned_ad_repeated_in_its_page_is_no_shortfall(self):
        pages = {f"{B}/": (200, ROOT), f"{B}{LIST}": (200, page([job("1"), job("2"), job("1")], 3))}
        ids, err, code, asked = self.run_list(pages)
        self.assertEqual((ids, code), (["1", "2"], 0))
        self.assertIn("3 postings over 1 page(s), the list states 3; 2 distinct ads (1 repeated in their page)", err)

    def test_a_page_number_another_list_links_is_not_followed(self):
        other = urllib.parse.quote("/ar/عمان/وظائف/وظائف-شاغرة")
        first = page([job("1"), job("2")], 4, links=(2,)) + f'<a href="{B}{other}?page=9">9</a>'
        pages = {f"{B}/": (200, ROOT), f"{B}{LIST}": (200, first), f"{B}{LIST}?page=2": (200, page([job("3"), job("4")], 4))}
        ids, err, code, asked = self.run_list(pages)
        self.assertEqual((ids, code, asked), (["1", "2", "3", "4"], 0, [f"{B}/", f"{B}{LIST}", f"{B}{LIST}?page=2"]))

    def test_a_shortfall_against_the_stated_count_is_a_partial_run(self):
        pages = {f"{B}/": (200, ROOT), f"{B}{LIST}": (200, page([job("1")], 3))}
        self.assertEqual(self.run_list(pages)[2], 6)

    def test_a_root_that_links_no_list_stops_before_any_list_page(self):
        ids, err, code, asked = self.run_list({f"{B}/": (200, '<a href="/ar">x</a>')})
        self.assertEqual((code, asked), (6, [f"{B}/"]))

    def test_a_list_without_its_count_or_without_postings_is_a_partial_run(self):
        no_count = page([job("1")], 1).replace("يوجد 1 إعلان وظيفة شاغرة", "")
        no_jobs = page([], 4)
        for body in (no_count, no_jobs):
            self.assertEqual(self.run_list({f"{B}/": (200, ROOT), f"{B}{LIST}": (200, body)})[2], 6)

    def test_an_unreadable_posting_is_a_partial_run(self):
        pages = {f"{B}/": (200, ROOT), f"{B}{LIST}": (200, page([job("1"), job("2", title="", name="")], 1))}
        self.assertEqual(self.run_list(pages)[2], 6)

    def test_an_instance_robots_txt_does_not_name_is_refused_before_any_request(self):
        ids, err, code, asked = self.run_list({}, site="xx")
        self.assertEqual((code, asked), (7, []))


class TheRequest(unittest.TestCase):
    def test_another_host_or_another_path_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://opensooq.example/", "https://xx.opensooq.com/", f"{B}/ar/job-posters/101", f"{B}{ENC}?city=1",
                    f"{B}/ar/termOfUse", f"http://{H}/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)

    def test_the_written_refusal_is_asked_before_anything_is_sent(self):
        m = load()

        class Stopped(Exception):
            pass
        seen = []
        m._refusal = type("R", (), {"stop": staticmethod(lambda r: (seen.append(r["board"]), (_ for _ in ()).throw(Stopped()))[1])})
        m._gated = type("G", (), {"urlopen": staticmethod(lambda *a, **k: self.fail("sent"))})
        m.robots_allowed = lambda *a, **k: self.fail("rules asked before the refusal")
        with self.assertRaises(Stopped):
            m.request(f"{B}/")
        self.assertEqual(seen, ["opensooq"])


if __name__ == "__main__":
    unittest.main()
