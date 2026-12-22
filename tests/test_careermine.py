"""`careermine.py` (#2684): invented pages in the board's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
NOW = datetime.datetime(2026, 12, 22, 1, 30, tzinfo=datetime.timezone.utc)


def load():
    spec = importlib.util.spec_from_file_location("_t_careermine", os.path.join(SCRIPTS, "careermine.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.now = lambda: NOW
    return mod


B = "https://www.careermine.com"
ER = f"{B}/jobs/eritrea"


def job(jid, title="Invented Fitter", exp="2027-01-10T02:00:00-05:00", state="published", path=None):
    return {"__typename": "Job", "id": jid, "title": title, "organization": "Invented Mining",
            "url": {"__typename": "Url", "path": path or f"/job/invented-fitter-{jid}"},
            "published": "2026-12-01T09:00:00-05:00", "expiration": exp,
            "workflowState": {"value": state, "label": state.title()}, "address": ["Eritrea"],
            "occupationalField": [{"tid": 1, "label": "Maintenance"}], "remoteOptions": [{"tid": 2, "label": "FIFO"}]}


def page(jobs, total):
    data = {"props": {"pageProps": {"data": {"jobs": {"result_count": total, "pages": jobs}}}}}
    return f'<html><script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script></html>'


class TheRecord(unittest.TestCase):
    def test_the_job_s_own_fields(self):
        self.assertEqual(load().record(job(7), "ER"), {
            "source": "careermine", "country": "ER", "ledger_id": "careermine:7", "id": "7",
            "title": "Invented Fitter", "employer": "Invented Mining", "published": "2026-12-01T09:00:00-05:00",
            "expires": "2027-01-10T02:00:00-05:00", "address": ["Eritrea"], "fields": ["Maintenance"],
            "remote": ["FIFO"], "state": "published", "url": f"{B}/job/invented-fitter-7"})

    def test_no_id_no_title_or_a_foreign_path_cannot_be_named(self):
        m = load()
        self.assertEqual([m.record(job(0), "ER"), m.record(job(8, title=" "), "ER"),
                          m.record(job(9, path="https://elsewhere.example/x"), "ER")], [None] * 3)


class ARun(unittest.TestCase):
    def run_list(self, pages, country="eritrea"):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", "--country", country])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["id"] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_expired_and_unpublished_are_counted_apart_and_the_total_is_met(self):
        jobs = [job(1), job(2, exp="2026-12-20T02:00:00-05:00"), job(3, state="draft"), job(4, exp=None), job(1)]
        ids, err, code, asked = self.run_list({ER: (200, page(jobs, 4))})
        self.assertEqual((ids, code, asked), (["1", "4"], 0, [ER]))
        self.assertIn("2 emitted, 1 past their expiry, 1 not published, 0 that do not read; 4 distinct; the page states 4", err)

    def test_more_stated_than_held_is_a_partial_run_and_no_pager_is_guessed(self):
        ids, _, code, asked = self.run_list({ER: (200, page([job(1)], 30))})
        self.assertEqual((ids, code, asked), (["1"], 6, [ER]))

    def test_a_page_without_its_data_an_unreadable_job_or_an_error_is_partial(self):
        self.assertEqual(self.run_list({ER: (200, "<html></html>")})[2], 6)
        self.assertEqual(self.run_list({ER: (200, page([job(1), job(2, title="")], 2))})[2], 6)
        self.assertEqual(self.run_list({ER: (503, "")})[2], 6)

    def test_a_country_outside_the_table_is_never_composed(self):
        ids, _, code, asked = self.run_list({}, country="atlantis")
        self.assertEqual((ids, code, asked), ([], 7, []))


class TheRequest(unittest.TestCase):
    def test_another_host_a_job_page_a_query_or_the_refused_api_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://elsewhere.example/jobs/eritrea", f"{B}/job/invented-fitter-7", f"{ER}?page=2",
                    f"{B}/api/gmapi", "http://www.careermine.com/jobs/eritrea", f"{B}/jobs/atlantis"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
