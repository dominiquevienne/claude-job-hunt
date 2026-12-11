import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import adorio_hr as P  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
# The first card of 2026-12-10, its styles, its icon and its extract shortened.
CARD = '''<a class="target-link-blue--md g-hidden-lg-up" href="oglas-za-posao/7767826" >
 <article class="g-bg-white " role="tab"><div style="font-size: 12px;"><span><div><img src="data:image/png;base64,iVBO"></div></span>
              <span style="color:#212225;font-size:12px;">
                  www.a1.hr                    ·                   danas              </span>
          </div>
           <h2 class="target-link-blue--md" style="font-size: 20px;">
           Fix Proposition &amp; Portfolio Management Expert           </h2>
           <div><span class="g-pa-0 g-ma-0" style="color:#555;">A1 Hrvatska d.o.o. · Zagreb</span></div>
            <div class="g-pr-25--lg">Što očekujemo od tebe: ana@a1.hr</div></article></a>'''
HEAD = '<h3 class="g-hidden-md-down">7.165 oglasa za posao </h3>'


def card(n, when="danas", who="A1 Hrvatska d.o.o. · Zagreb"):
    return CARD.replace("7767826", str(n)).replace("danas", when).replace("A1 Hrvatska d.o.o. · Zagreb", who)


class OnePageIsAllTheRulesLeaveOpen(unittest.TestCase):
    def run_(self, page, code=200):
        asked = []

        def get(url):
            asked.append(url)
            return code, page
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                P.cmd_list(argparse.Namespace(), get=get, today=TODAY)
            except SystemExit as e:
                rc = e.code
        return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), rc, asked

    def test_the_record_once_though_the_card_is_printed_twice_and_without_its_extract(self):
        rows, line, rc, _ = self.run_(HEAD + CARD + CARD.replace("--md g-hidden-lg-up", " g-hidden-md-down"))
        self.assertEqual((rows, rc), ([{
            "source": "adorio_hr", "country": "HR", "ledger_id": "adorio_hr:7767826", "id": "7767826",
            "url": "https://www.adorio.hr/oglas-za-posao/7767826", "title": "Fix Proposition & Portfolio Management Expert",
            "employer": "A1 Hrvatska d.o.o.", "place": "Zagreb", "employer_site": "www.a1.hr", "posted": "2026-12-10"}], 0))
        self.assertIn("1 emitted of the 1 adverts of the one page", line)
        self.assertIn("the site states 7.165", line)

    def test_one_request_and_never_the_pager_or_an_advert(self):
        page = HEAD + "".join(card(i) for i in range(25)) + '<a href="https://www.adorio.hr/poslovi?q1=&q2=&page=2">2</a>'
        self.assertEqual(self.run_(page)[3], ["https://www.adorio.hr/poslovi"])

    def test_the_posting_day(self):
        for s, d in (("danas", "2026-12-10"), ("jučer", "2026-12-09"), ("prije 6 dana", "2026-12-04"), ("prije 1 dan", "2026-12-09"), ("prije 2 mjeseca", None)):
            self.assertEqual(self.run_(card(1, s))[0][0]["posted"], d, s)

    def test_sixty_days_is_kept_and_sixty_one_is_not(self):
        rows, line, *_ = self.run_(card(1, "prije 60 dana") + card(2, "prije 61 dana") + card(3, "nedavno"))
        self.assertEqual([r["id"] for r in rows], ["1", "3"])
        self.assertIn("1 posted more than 60 days ago. 1 emitted without a posting day", line)

    def test_an_employer_without_a_place_and_one_with_a_dot(self):
        self.assertEqual([(r["employer"], r["place"]) for r in self.run_(card(1, who="INA d.d.") + card(2, who="Vina · Kušić · Split"))[0]],
                         [("INA d.d.", None), ("Vina · Kušić", "Split")])

    def test_a_failure_is_not_an_empty_board(self):
        for page, code in (("<html></html>", 200), ("", 403)):
            self.assertEqual(self.run_(page, code)[2], P.EXIT_PARTIAL)
        _, line, rc, _ = self.run_(card(1) + '<a class="x" href="oglas-za-posao/2" >x</a>')
        self.assertEqual(rc, P.EXIT_PARTIAL)
        self.assertIn("1 unreadable", line)
        self.assertIn("no total that could be read", line)


if __name__ == "__main__":
    unittest.main()
