"""`unjobnet.py` (#2622): invented pages in the board's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_unjobnet", os.path.join(SCRIPTS, "unjobnet.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://www.unjobnet.org"


def card(slug, iso, name, n):
    return (f'<div class="country-row col-lg-3" data-country="{slug}"> <a href="/countries/{slug}" class="country-card d-flex p-3">'
            f' <div class="fflag fflag-{iso} ff-round ff-lg flex-shrink-0"></div> <div class="flex-grow-1" style="min-width:0">'
            f' <div class="fw-bold text-truncate">{name}</div> <div class="small text-muted">{n} jobs</div> </div> </a> </div>')


INDEX = ('<a href="/countries/compare" class="ui-hero-chip">Compare two duty stations</a>'
         + card("invented-land", "XA", "Invented Land", 3) + card("other-land", "XB", "Other Land", "1,204"))


def job(jid, flags=("XA",), deadline="2099-01-07T20:55:00Z", **kw):
    loc = "".join(f'<div class="fflag fflag-{f} ff-md"></div><a href="/countries/x">X</a>' for f in flags)
    j = {"JobID": jid, "Title": f"Invented Officer {jid}", "Grade": "P-3", "Level": "Mid-level Professional",
         "CitiesCountries": "Invented City (Invented Land)", "AppType": "Staff position", "WorkSchedule": "Full-time",
         "ShortName": "INV", "LongName": "Invented Agency", "DatePosted": "2099-01-01 08:00:00",
         "DeadlineUtc": deadline, "LocationFlags": loc, "IsRemote": False, "GradeLabel": "P-3",
         "Url": f"/jobs/detail/inv-invented-officer-{jid}", "IsExpired": False, "IsGone": False}
    j.update(kw)
    return j


def page(jobs, total, nxt=None):
    return (f'<template> pager : {{{{pager.total}}}} </template><script> var app = {{ jobs : {json.dumps(jobs)}, '
            f'pager : {json.dumps({"total": total, "perPage": 20, "next": nxt})}, initialPage : 1 }}</script>')


class TheIndexAndTheRecord(unittest.TestCase):
    def test_the_index_maps_each_card_s_flag_to_its_link_and_skips_what_is_not_a_country(self):
        self.assertEqual(load().index(INDEX), {"XA": ("invented-land", "Invented Land", 3), "XB": ("other-land", "Other Land", 1204)})

    def test_the_record_carries_every_flag_and_the_utc_closing_date(self):
        r = load().record(job("101", flags=("XA", "XB", "XA")))
        self.assertEqual(r, {"source": "unjobnet", "country": "XA", "countries": ["XA", "XB"], "ledger_id": "unjobnet:101",
                             "id": "101", "title": "Invented Officer 101", "employer": "Invented Agency", "organisation": "INV",
                             "places": "Invented City (Invented Land)", "grade": "P-3", "level": "Mid-level Professional",
                             "contract": "Staff position", "schedule": "Full-time", "posted": "2099-01-01",
                             "closes": "2099-01-07", "remote": False, "url": f"{B}/jobs/detail/inv-invented-officer-101"})
        self.assertIsNone(load().record(job("102", deadline=""))["closes"])

    def test_a_job_without_a_numeric_id_a_title_or_a_job_page_cannot_be_named(self):
        m = load()
        self.assertEqual([m.record(job("x")), m.record(job("103", Title=" ")), m.record(job("104", Url="/go/elsewhere"))],
                         [None, None, None])


class ARun(unittest.TestCase):
    def run_cmd(self, pages, *argv):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(list(argv))
            except SystemExit as e:
                code = e.code
        return out.getvalue().splitlines(), err.getvalue(), code, asked

    def test_the_pager_is_followed_as_written_an_expired_job_is_set_aside_and_the_total_is_met(self):
        nxt = f"{B}/countries/invented-land?page=1&page=2"
        pages = {f"{B}/countries": (200, INDEX),
                 f"{B}/countries/invented-land": (200, page([job("1"), job("2", IsExpired=True)], 3, nxt)),
                 nxt: (200, page([job("3"), job("1")], 3))}
        out, err, code, asked = self.run_cmd(pages, "list", "--country", "xa")
        self.assertEqual(([json.loads(l)["id"] for l in out], code), (["1", "3"], 0))
        self.assertEqual(asked, [f"{B}/countries", f"{B}/countries/invented-land", nxt])
        self.assertIn("2 emitted, 1 expired or gone", err)

    def test_a_shortfall_against_the_stated_total_is_a_partial_run(self):
        pages = {f"{B}/countries": (200, INDEX), f"{B}/countries/invented-land": (200, page([job("1")], 3))}
        self.assertEqual(self.run_cmd(pages, "list", "--country", "XA")[2], 6)

    def test_a_page_without_its_embedded_list_is_a_partial_run(self):
        pages = {f"{B}/countries": (200, INDEX), f"{B}/countries/invented-land": (200, "<html>changed</html>")}
        self.assertEqual(self.run_cmd(pages, "list", "--country", "XA")[2], 6)

    def test_a_page_with_its_list_but_without_its_pager_is_a_partial_run(self):
        listed = f'<script> var app = {{ jobs : {json.dumps([job("1")])}, initialPage : 1 }}</script>'
        pages = {f"{B}/countries": (200, INDEX), f"{B}/countries/invented-land": (200, listed)}
        self.assertEqual(self.run_cmd(pages, "list", "--country", "XA")[2], 6)

    def test_a_country_without_a_card_is_refused_before_any_country_page(self):
        out, err, code, asked = self.run_cmd({f"{B}/countries": (200, INDEX)}, "list", "--country", "XC")
        self.assertEqual((code, asked), (7, [f"{B}/countries"]))

    def test_countries_prints_the_cards(self):
        out, err, code, asked = self.run_cmd({f"{B}/countries": (200, INDEX)}, "countries")
        self.assertEqual((out, code), (["XA\tinvented-land\tInvented Land\t3", "XB\tother-land\tOther Land\t1204"], 0))


class TheRequest(unittest.TestCase):
    def test_another_host_or_a_path_outside_the_country_pages_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/countries", f"{B}/go/x", f"{B}/jd/1.pdf", f"{B}/jobs", f"http://www.unjobnet.org/countries"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
