"""`jobseswazi.py` (#2728): invented answers in the shape of WP Job Manager's `get_listings`. No test here reaches
the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
DAY = dt.date(2026, 12, 22)
B = "https://jobs.eswazi.org"
LIST = f"{B}/jm-ajax/get_listings/"


def load():
    spec = importlib.util.spec_from_file_location("_t_jobseswazi", os.path.join(SCRIPTS, "jobseswazi.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: DAY
    return mod


def card(slug, title="INVENTED OFFICER", org="Invented Ltd", place="Mbabane", closes="December 31, 2026",
         posted="2026-12-18"):
    dl = (f'<li class="application-deadline "><label>Closes:</label> {closes}</li>' if closes else "")
    return (f'<li class="post-1 job_listing type-job_listing job-type-full-time" data-longitude=""> '
            f'<a href="{B}/job/{slug}/"> <figure><img class="company_logo" src="x.png" alt="{org}" /></figure> '
            f'<div class="position"> <h3>{title}</h3> <div class="company"> <strong>{org}</strong> </div> </div> '
            f'<div class="location"> {place} </div> <ul class="meta"> <li class="job-type full-time">Full Time</li> '
            f'{dl} <div class="job-date"><time datetime="{posted}">Posted 4 days ago</time></div> </ul> </a> </li>')


def answer(cards, pages):
    return 200, json.dumps({"found_jobs": True, "max_num_pages": pages, "html": "".join(cards)})


class TheCard(unittest.TestCase):
    def test_the_card_s_fields_and_an_unwritten_deadline(self):
        m = load()
        self.assertEqual(m.card(card("a-1")), {
            "source": "jobseswazi", "country": "SZ", "ledger_id": "jobseswazi:a-1", "id": f"{B}/job/a-1/",
            "title": "INVENTED OFFICER", "employer": "Invented Ltd", "place": "Mbabane", "contract": "Full Time",
            "posted": "2026-12-18", "closes": "2026-12-31", "url": f"{B}/job/a-1/"})
        r = m.card(card("b", title="", closes=None))
        self.assertEqual((r["title"], r["closes"]), (None, None))
        self.assertIsNone(m.card(card("b").replace(f"{B}/job/b/", "https://elsewhere.example/job/b/")))


class ARun(unittest.TestCase):
    def run_list(self, answers, pages=None):
        m = load()
        sent = []

        def request(url, form=None):
            sent.append((url, form and form["page"]))
            return answers.get(form["page"], (500, "")) if form else (pages or {}).get(url, (404, ""))
        m.request = request
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                code = e.code
        rows = [json.loads(l) for l in out.getvalue().splitlines()]
        return [r["ledger_id"].split(":")[1] for r in rows], err.getvalue(), code, sent, rows

    def test_two_pages_closed_set_aside_stale_said_and_an_untitled_card_titled_from_its_own_page(self):
        ld = '<script type="application/ld+json">{"@type":"JobPosting","title":"Plant Accountant"}</script>'
        p1 = answer([card(f"j{i}") for i in range(9)] + [card("untitled", title="")], 2)
        p2 = answer([card("j0"), card("shut", closes="December 1, 2026"),
                     card("old", closes=None, posted="2026-09-01")], 2)
        ids, err, code, sent, rows = self.run_list({1: p1, 2: p2}, {f"{B}/job/untitled/": (200, ld)})
        self.assertEqual(code, 0, err)
        self.assertEqual(ids, [f"j{i}" for i in range(9)] + ["untitled", "old"])
        self.assertEqual(rows[9]["title"], "Plant Accountant")
        self.assertEqual(sent, [(LIST, 1), (LIST, 2), (f"{B}/job/untitled/", None)])
        self.assertIn("2 of 2 list page(s) read, 12 distinct: 11 emitted, 1 past their closing date (not emitted), "
                      "1 with no closing date (1 of them posted more than 60 days ago, likely stale), 0 the site left "
                      "untitled even on their own page (not emitted), 0 card(s) that do not read", err)

    def test_a_short_page_a_failed_page_or_an_empty_list_is_partial_an_untitled_job_is_not(self):
        self.assertEqual(self.run_list({1: answer([card("a")], 2), 2: answer([card("b")], 2)})[2], 6)
        ids, err, code, _, _ = self.run_list({1: answer([card(f"j{i}") for i in range(10)], 2)})
        self.assertEqual((len(ids), code), (10, 6))
        self.assertIn("page 2 (500)", err)
        ids, err, code, _, _ = self.run_list({1: answer([card("a"), card("u", title="")], 1)})
        self.assertEqual((ids, code), (["a"], 0))       # the site's own empty title: said, not a fault of the run
        self.assertIn("1 the site left untitled even on their own page (not emitted)", err)
        ids, err, code, _, _ = self.run_list({1: answer([], 1)})
        self.assertEqual((ids, code), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)
        self.assertEqual(self.run_list({1: (403, "")})[2], 6)


class TheRequest(unittest.TestCase):
    def test_only_the_page_s_own_values_and_a_job_page_are_ever_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        own = {"per_page": 10, "orderby": "featured", "order": "DESC", "page": 2}
        for url, form in ((LIST, dict(own, search_keywords="x")), (LIST, dict(own, per_page=100)),
                          (LIST, {"page": 1}), (f"{B}/find-a-job/", own), (LIST, None), (f"{B}/job/a/?x=1", None),
                          (f"{B}/wp-admin/", None), ("https://elsewhere.example/job/a/", None),
                          ("http://jobs.eswazi.org/job/a/", None)):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url, form)
            self.assertEqual(e.exception.code, 7, (url, form))


if __name__ == "__main__":
    unittest.main()
