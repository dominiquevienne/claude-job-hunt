"""One advert whose address the user gives, on a site whose publisher refuses automated access in words: one notice, and the
reading goes on (#2310). The notice is `_refusal.py --advert <URL>`; nothing here makes a request."""

import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import functools
import io
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import _refusal  # noqa: E402

CARD = """# B

<!-- hosts: {hosts} -->
<!-- script: none -->
{terms}
"""
REFUSES = """<!-- terms: forbids-automation · § 9 · 2026-12-10 -->

## Refused in writing by the publisher

> «No robots here.»

<https://{h}/terms>, read 2026-12-10.
"""


class _Said(unittest.TestCase):
    def said(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = _refusal.main(["--advert", *argv])
        return rc, out.getvalue(), err.getvalue()


class TheRealCards(_Said):
    def setUp(self):
        def never(*a):
            raise AssertionError("the user's config is not consulted: no answer is needed")
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        _refusal.board_value = never

    def test_one_line_with_the_sites_own_sentence_and_the_reading_goes_on(self):
        every = _refusal.declared()
        for url, board in (("https://www.jobup.ch/fr/emplois/detail/x/", "jobup"), ("https://hellowork.com/fr-fr/emplois/1.html", "hellowork"),
                           ("https://www.posao.hr/oglasi/x/1/", "posao-hr"), ("https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=1", "alljobs")):
            with self.subTest(board):
                rc, out, err = self.said(url)
                self.assertEqual((rc, err, out.count("\n")), (0, "", 1))
                for owed in (f"«{every[board]['says']}»", every[board]["at"], f"read {every[board]['read']}", "this one advert is read as usual"):
                    self.assertIn(owed, out)
                for asked in ("terms_acknowledged", "?»", "No request was made", "BOARD NOT READ"):
                    self.assertNotIn(asked, out)

    def test_a_sum_of_money_is_in_the_notice(self):
        self.assertIn("A SUM OF MONEY IS SET: 5 000 euros", self.said("https://www.posao.hr/oglasi/x/1/")[1])

    def test_a_site_that_refuses_nothing_shows_nothing(self):
        for url in ("https://boards.greenhouse.io/x/jobs/1", "https://www.edarabia.com/jobs/x", "https://www.randstad.fr/offre/x", "https://careers.example.org/jobs/1"):
            with self.subTest(url):
                self.assertEqual(self.said(url), (0, "", ""))

    def test_a_card_that_only_records_the_refusal_sends_to_its_sentence(self):
        rc, out, _err = self.said("https://www.ghanajob.com/job/1")
        self.assertEqual(rc, 0)
        self.assertIn("NOTICE — www.ghanajob.com refuses", out)

    def test_one_host_for_several_countries_names_the_country_asked(self):
        self.assertIn("NOTICE — www.goafricaonline.com/sn refuses", self.said("https://www.goafricaonline.com/sn/emploi/1")[1])

    def test_every_refusal_with_a_host_can_be_found_by_its_address(self):
        every, lost = _refusal.declared(), []
        for name, value in (("declared", lambda boards=None: every), ("declarations", functools.lru_cache(None)(_refusal.declarations))):
            self.addCleanup(setattr, _refusal, name, getattr(_refusal, name))      # read once: this asks for each of them in turn
            setattr(_refusal, name, value)
        for board, r in sorted(every.items()):
            got = _refusal.of_address("https://" + r["host"])
            if not got or got["says"] != r["says"]:
                lost.append(board)
        self.assertEqual(lost, [])


class WhichCardAnswers(_Said):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.card("a", "www.a.example, a.example", REFUSES.format(h="a.example"))
        self.card("a-free", "jobs.a.example", "<!-- terms-read: no-clause · https://jobs.a.example/t · 2026-12-10 -->")
        self.card("z-free", "z.a.example", "")       # read after `a`: the longest host wins whatever the order

    def card(self, name, hosts, terms):
        with open(os.path.join(self.dir, name + ".md"), "w", encoding="utf-8") as fh:
            fh.write(CARD.format(hosts=hosts, terms=terms))

    def of(self, url):
        r = _refusal.of_address(url, self.dir)
        return r and r["board"]

    def test_the_site_its_subdomains_and_no_other(self):
        for url, board in (("https://www.a.example/1", "a"), ("http://a.example/1?x=2", "a"), ("a.example/1", "a"), ("https://fr.a.example/1", "a"),
                           ("https://WWW.A.EXAMPLE:443/1", "a"), ("https://nota.example/1", None), ("https://a.example.org/1", None),
                           ("https://jobs.a.example/1", None), ("https://z.a.example/1", None), ("https://b.example/?u=https://a.example", None)):
            with self.subTest(url):
                self.assertEqual(self.of(url), board)

    def test_what_is_not_an_address_is_said_and_is_not_a_silence(self):
        for bad in ("", "not an address", "https://"):
            rc, out, err = self.said(bad)
            self.assertEqual((rc, out), (1, ""), bad)
            self.assertIn("stops nothing", err)


class TheSkillAndTheSetupSayTheSame(unittest.TestCase):
    def read(self, *p):
        with open(os.path.join(ROOT, *p), encoding="utf-8") as fh:
            return re.sub(r"[*\s]+", " ", fh.read())

    def test_both_say_that_the_notice_never_stops_the_reading(self):
        skill, setup = self.read("skills", "cover-letter", "SKILL.md"), self.read("shared", "setup.md")
        for text in (skill, setup):
            for owed in ('_refusal.py" --advert "<URL>"', "never stops the reading", "#2310"):
                self.assertIn(owed, text)
        self.assertLess(skill.index('--advert "<URL>"'), skill.index("WebFetch the URL and extract"), "the notice comes before the page is read")
        self.assertIn("No question, no wait", skill)


if __name__ == "__main__":
    unittest.main()
