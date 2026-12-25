"""`myjobconcierge.py` (#2762): an invented list in the site's card form. No test here reaches the network."""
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
LIST = "https://lr.myjobconcierge.com/jobs/"
TODAY = dt.date(2026, 12, 23)


def load():
    spec = importlib.util.spec_from_file_location("_t_myjobconcierge", os.path.join(SCRIPTS, "myjobconcierge.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def card(slug, title, company="Inventada Ltd", place=None, age="1 month ago", deadline=None):
    loc = f'<span class="location">{place}</span>' if place else ""
    dl = f'<span class="job-deadline">Deadline: {deadline}</span>' if deadline else ""
    return (f'<a href="/jobs/{slug}/" class="job-card"> <div class="job-title">{title}</div> '
            f'<div class="company-name">{company}</div> {loc} <span class="posted-time">{age}</span> {dl} </a>\n')


def page(n, *cards):
    return f"<h2>{n} jobs found in Liberia</h2>\n" + "".join(cards)


class ARun(unittest.TestCase):
    def run_list(self, body, code=200):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), (code, body))[1]
        out, err, rc = io.StringIO(), io.StringIO(), 0
        a = type("A", (), {"limit": None})()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(a, today=TODAY)
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), rc, asked

    def test_each_card_once_the_stale_dropped_and_the_count_compared(self):
        body = page(3, card("lr_head-of-x-1-monrovia-4EC2F8", "LR_Head of X (1)", place="Monrovia, LR"),
                    card("old-one-55F0A6", "Old One", deadline="Dec 20, 2026"),
                    card("open-one-E57F35", "Open One", age="2 days ago", deadline="Jan 8, 2027"),
                    card("open-one-E57F35", "Open One again"))
        recs, err, rc, asked = self.run_list(body)
        self.assertEqual((rc, asked), (0, [LIST]), err)
        self.assertEqual(recs, [
            {"source": "myjobconcierge", "country": "LR", "ledger_id": "myjobconcierge:lr_head-of-x-1-monrovia-4EC2F8",
             "id": "lr_head-of-x-1-monrovia-4EC2F8", "url": "https://lr.myjobconcierge.com/jobs/lr_head-of-x-1-monrovia-4EC2F8/",
             "title": "LR_Head of X (1)", "company": "Inventada Ltd", "location": "Monrovia, LR",
             "posted_ago": "1 month ago", "deadline": None},
            {"source": "myjobconcierge", "country": "LR", "ledger_id": "myjobconcierge:open-one-E57F35",
             "id": "open-one-E57F35", "url": "https://lr.myjobconcierge.com/jobs/open-one-E57F35/", "title": "Open One",
             "company": "Inventada Ltd", "location": None, "posted_ago": "2 days ago", "deadline": "2027-01-08"}])
        self.assertIn("3 card(s) read, the list states 3 — equal. 2 emitted, 1 past their deadline", err)

    def test_a_count_that_differs_an_untitled_card_or_a_failed_page_is_partial(self):
        self.assertEqual(self.run_list(page(4, card("a-1", "A")))[2], 6)
        self.assertEqual(self.run_list(page(1, card("a-1", " ")))[2], 6)
        self.assertEqual(self.run_list("", code=503)[2], 6)
        recs, err, rc, _ = self.run_list("<p>nada</p>")
        self.assertEqual((recs, rc), ([], 6))
        self.assertIn("INDETERMINATE", err)

    def test_a_stated_zero_is_a_zero_and_a_stated_number_without_cards_is_not(self):
        recs, err, rc, _ = self.run_list(page(0))
        self.assertEqual((recs, rc), ([], 0))
        self.assertIn("a stated zero", err)
        recs, err, rc, _ = self.run_list(page(5))
        self.assertEqual((recs, rc), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)

    def test_nothing_but_the_list_is_sent_and_never_the_api(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://lr.myjobconcierge.com/api/jobs/", "https://lr.myjobconcierge.com/jobs/a-1/",
                    "https://lr.myjobconcierge.com/", LIST + "?page=2", "http://lr.myjobconcierge.com/jobs/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
