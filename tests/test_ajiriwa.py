"""`ajiriwa.py` (#2607): invented pages in the board's form. No test here reaches the network."""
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
    spec = importlib.util.spec_from_file_location("_t_ajiriwa", os.path.join(SCRIPTS, "ajiriwa.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://www.ajiriwa.net"
ROOT = f'<a href="{B}/browse-jobs">Browse</a><a href="{B}/privacy-policy">Privacy</a><a href="{B}/view-job/x-1">X</a>'


def lst(slugs, nxt=None, total=146):
    cards = "".join(f'<a href="{B}/view-job/{s}" class="block group"><h3>T</h3></a><a href="{B}/view-job/{s}">View Details</a>' for s in slugs)
    pager = f'<a href="{B}/browse-jobs?page={nxt}" rel="next" class="x">Next</a>' if nxt else ""
    return (f'<p>Showing <span class="font-medium">1</span> to <span class="font-medium">10</span> of\n'
            f'<span class="font-medium">{total}</span>\n results</p>{cards}{pager}')


def advert(rid, title="Invented Officer", closes="2099-01-31T23:59:59+00:00", **kw):
    jp = {"@context": "https://schema.org", "@type": "JobPosting", "title": title,
          "identifier": {"@type": "PropertyValue", "name": "Invented Ltd", "value": rid},
          "hiringOrganization": {"@type": "Organization", "name": "Invented Ltd"},
          "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Arusha", "addressCountry": "TZ"}},
          "employmentType": "FULL_TIME", "datePosted": "2099-01-01T08:00:00+00:00", "validThrough": closes,
          "description": "Send your CV to Invented Person, invented@example.org, +255 700 000 000"}
    jp.update(kw)
    return f'<script type="application/ld+json">{json.dumps(jp)}</script><script type="application/ld+json">{{"@type":"BreadcrumbList"}}</script>'


class TheRecord(unittest.TestCase):
    def test_the_advert_s_own_fields_and_never_its_description(self):
        m = load()
        r = m.record("invented-officer-a1", m.job_posting(advert("101")))
        self.assertEqual(r, {"source": "ajiriwa", "country": "TZ", "ledger_id": "ajiriwa:101", "id": "101",
                             "title": "Invented Officer", "employer": "Invented Ltd", "place": "Arusha", "contract": "FULL_TIME",
                             "posted": "2099-01-01", "closes": "2099-01-31", "url": f"{B}/view-job/invented-officer-a1"})
        for leak in ("Invented Person", "example.org", "700 000"):
            self.assertNotIn(leak, json.dumps(r))

    def test_no_id_or_no_title_cannot_be_named(self):
        m = load()
        self.assertIsNone(m.record("s", m.job_posting(advert(""))))
        self.assertIsNone(m.record("s", m.job_posting(advert("102", title=" "))))


class TheListPage(unittest.TestCase):
    def test_slugs_in_order_once_the_written_next_and_the_stated_count(self):
        self.assertEqual(load().list_page(lst(["a-1", "b-2"], nxt=2)), (["a-1", "b-2"], f"{B}/browse-jobs?page=2", 146))

    def test_a_last_page_writes_no_next(self):
        self.assertIsNone(load().list_page(lst(["a-1"]))[1])


class ARun(unittest.TestCase):
    def run_list(self, pages, *extra):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", *extra])
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def pages(self):
        return {B + "/": (200, ROOT), f"{B}/browse-jobs": (200, lst(["a-1", "b-2"], nxt=2, total=3)),
                f"{B}/browse-jobs?page=2": (200, lst(["b-2", "c-3"], total=3)),
                f"{B}/view-job/a-1": (200, advert("1")), f"{B}/view-job/b-2": (200, advert("2", closes="2001-01-01T00:00:00Z")),
                f"{B}/view-job/c-3": (200, advert("3"))}

    def test_the_pages_the_list_writes_are_followed_and_a_closed_advert_set_aside(self):
        got, err, code, asked = self.run_list(self.pages())
        self.assertEqual(([r["id"] for r in got], code), (["1", "3"], 0))
        self.assertIn("2 emitted from 3 adverts on 2 list pages, of the 3 stated; 1 past their closing date, 0 that do not read", err)
        self.assertEqual(asked.count(f"{B}/view-job/b-2"), 1)

    def test_an_advert_with_no_jobposting_makes_the_run_partial_after_the_others(self):
        p = self.pages()
        p[f"{B}/view-job/a-1"] = (200, "<html>no ld</html>")
        got, err, code, asked = self.run_list(p)
        self.assertEqual(([r["id"] for r in got], code), (["3"], 6))

    def test_limit_stops_reading(self):
        got, err, code, asked = self.run_list(self.pages(), "--limit", "1")
        self.assertEqual([r["id"] for r in got], ["1"])
        self.assertNotIn(f"{B}/browse-jobs?page=2", asked)
        self.assertNotIn(f"{B}/view-job/b-2", asked)

    def test_a_root_without_the_list_is_a_changed_page_not_an_empty_board(self):
        got, err, code, asked = self.run_list({B + "/": (200, "<html></html>")})
        self.assertEqual((got, code), ([], 6))

    def test_the_count_stated_is_the_first_page_s(self):
        p = self.pages()
        p[f"{B}/browse-jobs?page=2"] = (200, lst(["b-2", "c-3"], total=99))
        got, err, code, asked = self.run_list(p)
        self.assertIn("of the 3 stated", err)

    def test_every_request_is_sent_under_claude_user(self):
        m = load()
        sent = []

        class Stop(Exception):
            pass

        def fake_open(req, timeout=None):
            sent.append(req.get_header("User-agent"))
            raise Stop()
        m.gate = lambda url: {"allowed": True}
        m.Pace = lambda host, own=0.0: type("P", (), {"wait": lambda self: None})()
        self.addCleanup(setattr, m._gated, "urlopen", m._gated.urlopen)
        m._gated.urlopen = fake_open
        with self.assertRaises(Stop):
            m.request(f"{B}/browse-jobs")
        self.assertIn("Claude-User", sent[0])
        self.assertNotIn("ClaudeBot", sent[0])


if __name__ == "__main__":
    unittest.main()
