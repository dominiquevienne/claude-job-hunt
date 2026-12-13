"""`pef.py` (#1774): the job list of the Palestinian Employment Fund, every page its pager writes.

Standalone: nothing here reaches the network. `get` is a dictionary; `gate` is reached only with the rules stubbed.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import checked_run  # noqa: E402
import pef  # noqa: E402

TODAY = datetime.date(2026, 12, 13)
RLM = "&#x200F;"

# The served markup of 2026-12-13 18:25Z, reduced to its form. Titles are invented; the publisher is the fund, a
# public body. No entry holds a person's name, an e-mail or a number to call.
BLOCK = '''<div class="job-block col-lg-12 col-md-12 col-sm-12">
<div class="inner-box"><div class="content">
<span class="company-logo"><img src="/files/image/EmployersImg/x.png" alt="" title=""></span>
<h4 style="margin-bottom: 0px;"><a href="/ar/Jobs/Details/{id}">{title}</a></h4>
<div class="font-4 text-secondary mb-3">&#x627;&#x644;&#x635;&#x646;&#x62F;&#x648;&#x642;</div>
<ul class="job-info">
{place}<li><i class="fa-solid fa-clock"></i> تاريخ الاعلان: {posted}</li>
<li><i class="fa-solid fa-clock"></i> نهاية الاعلان: {closes}</li>
<li><i class="fa-solid fa-id-badge"></i> عدد الشواغر: {vac}</li>
</ul>
<ul class="job-other-info"><li class="time">دوام كلي</li><li class="privacy"><span>قطاع عام</span></li></ul>
</div></div></div>'''
TEMPLATE = ('''<script>for (var i in jobs) { html += '<div class="job-block col-lg-12"><h4><a href="/ar/Jobs/Details/' '''
            '''+ jobs[i].id + '">' + jobs[i].title + '</a></h4><li> عدد الشواغر: ' + (jobs[i].beneficiaryCount) '''
            '''+ '</li></div>'; }</script>''')
UNSTATED = "&#x63A;&#x64A;&#x631; &#x645;&#x62D;&#x62F;&#x62F;"   # «غير محدد», entity-encoded as served


def d(s):
    y, m, dd = s.split("-")
    return f"{y}{RLM}/{m}{RLM}/{dd}"


def block(id_, title="وظيفة", posted="2026-10-18", closes="2026-12-17", vac="3", place=None):
    where = f'<li><i class="fa-sharp fa-solid fa-location-dot"></i> {place}</li>\n' if place else ""
    return BLOCK.format(id=id_, title=title, posted=d(posted), closes=d(closes), vac=vac, place=where)


def page(blocks, last=1):
    pager = (f'<ul class="pagination"><li class="page-item"><a class="page-link" href="/ar/Jobs?PageNumber=1">الأولى</a></li>'
             f'<li class="page-item"><a class="page-link" href="/ar/Jobs?PageNumber={last}">الأخيرة</a></li></ul>'
             if last else "")
    return f'<html><body><div class="row" id="jobsListCont">{"".join(blocks)}</div>{pager}{TEMPLATE}</body></html>'


def run(pages):
    """`(exit code, records, stderr, the URLs asked, the launcher's class)` of one `list`."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        return (200, pages[url]) if url in pages else (404, "")
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            pef.cmd_list(argparse.Namespace(), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    classe = checked_run.verdict(code, out.getvalue(), err.getvalue(), pef.RUN_CONTRACT, True)[0]
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), asked, classe


class TheEntries(unittest.TestCase):

    def test_the_script_template_is_never_read_as_an_entry(self):
        self.assertEqual(pef.entries(page([block(1)])), pef.entries(page([block(1)]).replace(TEMPLATE, "")))
        self.assertNotIn(None, pef.entries(page([block(1)])))

    def test_an_entry_reads_with_its_dates_written_right_to_left(self):
        e = pef.entries(page([block(7231, place="غزة", posted="2024-12-02", closes="2026-12-31", vac="0")]))[0]
        self.assertEqual((e["id"], e["location"], e["posted"], e["closes"], e["vacancies"]),
                         ("7231", "غزة", datetime.date(2024, 12, 2), datetime.date(2026, 12, 31), 0))
        self.assertEqual((e["working_time"], e["sector"]), ("دوام كلي", "قطاع عام"))

    def test_unspecified_vacancies_are_null_and_an_unreadable_count_is_no_entry(self):
        es = pef.entries(page([block(1, vac=UNSTATED), block(2, vac="بعض")]))
        self.assertIsNone(es[0]["vacancies"])
        self.assertIsNone(es[1])


class TheRun(unittest.TestCase):

    def test_what_the_board_publishes_leaves_zero_and_unspecified_included(self):
        code, recs, err, asked, classe = run({pef.LIST: page([
            block(10048, vac=UNSTATED), block(7231, place="غزة", posted="2024-12-02", closes="2026-12-31", vac="0")])})
        self.assertEqual((code, classe), (0, None), err)
        self.assertEqual(asked, [pef.LIST])
        self.assertEqual([(r["id"], r["vacancies"]) for r in recs], [("10048", None), ("7231", 0)])
        self.assertEqual(set(recs[0]), set(pef.KEEP))
        self.assertEqual((recs[0]["ledger_id"], recs[0]["url"]), ("pef:10048", "https://e.pef.ps/ar/Jobs/Details/10048"))
        self.assertIn("1 entr(y/ies) say 0, 1 say «غير محدد»", err)

    def test_a_closed_entry_is_counted_not_emitted(self):
        code, recs, err, *_ = run({pef.LIST: page([block(1, closes="2026-12-12"), block(2, closes="2026-12-13")])})
        self.assertEqual([r["id"] for r in recs], ["2"])   # closing today is still open
        self.assertIn("closed: 1", err)

    def test_every_page_to_the_last_the_pager_writes_is_read(self):
        pages = {pef.LIST: page([block(1)], last=3), pef.page_url(2): page([block(2)], last=3),
                 pef.page_url(3): page([block(3), block(1)], last=3)}
        code, recs, err, asked, _ = run(pages)
        self.assertEqual(asked, [pef.LIST, pef.page_url(2), pef.page_url(3)])
        self.assertEqual([r["id"] for r in recs], ["1", "2", "3"])   # an entry met again is emitted once

    def test_a_pager_without_a_last_page_reads_page_one_and_says_so(self):
        code, recs, err, asked, _ = run({pef.LIST: page([block(1)], last=None)})
        self.assertEqual(asked, [pef.LIST])
        self.assertIn("page 1 alone is read", err)

    def test_an_empty_list_is_kept_zero_not_a_failure(self):
        code, recs, err, *_ = run({pef.LIST: page([])})
        self.assertEqual((code, recs), (0, []))

    def test_a_first_page_that_does_not_read_is_partial_never_an_empty_board(self):
        code, recs, err, *_ = run({})
        self.assertEqual(code, pef.EXIT_PARTIAL)
        self.assertIn("this is not an empty board", err)
        code, recs, err, *_ = run({pef.LIST: "<html>maintenance</html>"})
        self.assertEqual(code, pef.EXIT_PARTIAL)

    def test_a_later_page_that_does_not_read_is_named_and_partial(self):
        code, recs, err, *_ = run({pef.LIST: page([block(1)], last=2)})
        self.assertEqual((code, len(recs)), (pef.EXIT_PARTIAL, 1))
        self.assertIn(f"{pef.page_url(2)}: HTTP 404", err)


class TheGate(unittest.TestCase):

    def test_only_the_list_and_its_pages_are_asked(self):
        rules = {"allowed": True, "reason": "stub"}
        with mock.patch.object(pef, "robots_allowed", return_value=rules):
            self.assertIs(pef.gate(pef.page_url(4)), rules)
            for url in ("https://e.pef.ps/ar/Jobs/Details/10048", "https://e.pef.ps/ar/Jobs?PageNumber=1&ResCountOption=3",
                        "https://e.pef.ps/en/Jobs", "https://evil.example/ar/Jobs"):
                with self.subTest(url=url), contextlib.redirect_stderr(io.StringIO()) as err, \
                        self.assertRaises(SystemExit) as cm:
                    pef.gate(url)
                self.assertEqual(cm.exception.code, pef.EXIT_BROKEN)
                self.assertIn("never sent", err.getvalue())


if __name__ == "__main__":
    unittest.main()
