"""`psc_zw.py`, Zimbabwe's Public Service Commission (#2031). No test here reaches the network."""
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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.gate = lambda url: None
    return mod


def run(fn, *a, **k):
    """(rows, stderr, exit code)"""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **k)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), code


class ThePscListGivesItsVacanciesAndMarksTheInternalOnes(unittest.TestCase):
    """Cards and page heads LIVE 2026-12-10 07:20Z, reduced (icons dropped, the text of the post cut). 281 is
    «Government Employees Only», 283 is open to all.

    Mutated (`-B`, detached copy): `internal_only` forced false -> the first case; internal posts dropped -> the
    first case; the closed test removed or made `<=` -> the closing case; the next page never followed -> the
    pager case; the unread count dropped -> the unread case."""

    INTERNAL = '<div class="group relative bg-white rounded-2xl shadow-sm border border-gray-200 hover:shadow-xl hover:border-indigo-300 transition-all duration-300 flex flex-col h-full"> <div class="p-8 flex-grow flex flex-col"> <div class="flex justify-between items-start mb-4"> <div class="flex flex-wrap gap-2"> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-indigo-50 text-indigo-700"> Full-time </div> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-amber-50 text-amber-800 border border-amber-200" title="Open only to current government employees, verified by EC Number"> <svg></svg> Government Employees Only </div> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-gray-100 text-gray-700 border border-gray-200"> Ref: A/GEN/13/4 </div> </div> <span class="flex h-3 w-3"> <span class="relative inline-flex rounded-full h-3 w-3 bg-red-500" title="Ending Soon"></span> </span> </div> <h3 class="text-xl font-bold text-gray-900 mb-2 uppercase group-hover:text-indigo-600 transition-colors"> <a href="https://erecruitment.psc.gov.zw/jobs/281" class="focus:outline-none"> <span class="absolute inset-0" aria-hidden="true"></span> DISTRICT DEVELOPMENT COORDINATOR </a> </h3> <p class="text-gray-500 text-sm font-medium mb-4 flex items-center uppercase"> <svg></svg> Ministry of Local Government and Public Works </p> <p class="text-gray-600 line-clamp-3 mb-6 text-sm flex-grow"> 1. Contribute to the formulation, coordination, monitoring and evaluation of economic developmental programmes and plans for the District through the... </p> <div class="mt-auto pt-6 border-t border-gray-100 flex items-center justify-between"> <div class="flex items-center text-sm text-gray-500"> <svg></svg> Harare </div> <div class="text-sm font-medium text-red-600"> Closes Dec 18 </div></div></div></div>'
    OPEN = '<div class="group relative bg-white rounded-2xl shadow-sm border border-gray-200 hover:shadow-xl hover:border-indigo-300 transition-all duration-300 flex flex-col h-full"> <div class="p-8 flex-grow flex flex-col"> <div class="flex justify-between items-start mb-4"> <div class="flex flex-wrap gap-2"> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-indigo-50 text-indigo-700"> Full-time </div> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-gray-100 text-gray-700 border border-gray-200"> Ref: A/Gen/13/7 </div> </div> <span class="flex h-3 w-3"> <span class="relative inline-flex rounded-full h-3 w-3 bg-red-500" title="Ending Soon"></span> </span> </div> <h3 class="text-xl font-bold text-gray-900 mb-2 uppercase group-hover:text-indigo-600 transition-colors"> <a href="https://erecruitment.psc.gov.zw/jobs/283" class="focus:outline-none"> <span class="absolute inset-0" aria-hidden="true"></span> Manager, Business And Systems Analysis </a> </h3> <p class="text-gray-500 text-sm font-medium mb-4 flex items-center uppercase"> <svg></svg> Public Service Commission (PSC) </p> <p class="text-gray-600 line-clamp-3 mb-6 text-sm flex-grow"> The Manager, Business and Systems Analysis is responsible for leading and managing a team of Business Analysts, Systems Analysts, Scrum Masters, and T... </p> <div class="mt-auto pt-6 border-t border-gray-100 flex items-center justify-between"> <div class="flex items-center text-sm text-gray-500"> <svg></svg> Harare </div> <div class="text-sm font-medium text-red-600"> Closes Jan 13 </div></div></div></div>'
    P281 = '<div class="flex flex-wrap gap-2 mb-4"> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-indigo-800 text-yellow-400 border border-indigo-700"> Full-time </div> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-amber-50 text-amber-800 border border-amber-200" title="Open only to current government employees, verified by EC Number"> <svg></svg> Government Employees Only </div> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-indigo-800 text-indigo-200 border border-indigo-700"> Ref: A/GEN/13/4 </div> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-indigo-800 text-indigo-200 border border-indigo-700"> Vacancy No: 145 OF 26 </div> </div> <h1 class="text-3xl sm:text-4xl font-extrabold text-white leading-tight"> DISTRICT DEVELOPMENT COORDINATOR </h1> <div class="mt-2 text-xl text-indigo-200 font-medium"> Ministry of Local Government and Public Works </div> <div class="mt-4 text-indigo-100 flex items-center text-sm"> <svg></svg> Harare, Zimbabwe </div> <p class="mt-3 text-sm text-indigo-200 max-w-md"> Open only to current government employees — verified by EC Number. </p> </div> <div class="flex flex-col items-start md:items-end w-full md:w-auto"> <div class="bg-indigo-800 bg-opacity-50 rounded-lg p-4 border border-indigo-700/50 backdrop-blur-sm mb-6 md:mb-0 w-full text-left md:text-right"> <span class="text-xs font-medium text-indigo-200 block uppercase tracking-wider mb-1">Application Deadline</span> <span class="text-lg font-bold text-yellow-400">December 18, 2026</span> </div> </div> </div> </div> <!-- Action Bar --> <h2>Role Overview</h2> <p>Duties of the post.</p> </main>'
    P283 = '<div class="flex flex-wrap gap-2 mb-4"> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-indigo-800 text-yellow-400 border border-indigo-700"> Full-time </div> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-indigo-800 text-indigo-200 border border-indigo-700"> Ref: A/Gen/13/7 </div> <div class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold tracking-wide bg-indigo-800 text-indigo-200 border border-indigo-700"> Vacancy No: 09 </div> </div> <h1 class="text-3xl sm:text-4xl font-extrabold text-white leading-tight"> Manager, Business And Systems Analysis </h1> <div class="mt-2 text-xl text-indigo-200 font-medium"> Public Service Commission (PSC) </div> <div class="mt-4 text-indigo-100 flex items-center text-sm"> <svg></svg> Harare, Zimbabwe </div> </div> <div class="flex flex-col items-start md:items-end w-full md:w-auto"> <div class="bg-indigo-800 bg-opacity-50 rounded-lg p-4 border border-indigo-700/50 backdrop-blur-sm mb-6 md:mb-0 w-full text-left md:text-right"> <span class="text-xs font-medium text-indigo-200 block uppercase tracking-wider mb-1">Application Deadline</span> <span class="text-lg font-bold text-yellow-400">January 13, 2027</span> </div> </div> </div> </div> <!-- Action Bar --> <h2>Role Overview</h2> <p>Duties of the post.</p> </main>'
    TODAY = datetime.date(2026, 12, 10)

    def _run(self, pages, today=None):
        mod = load("psc_zw")
        asked = []

        def get(url):
            asked.append(url.replace(mod.BASE, ""))
            p = pages.get(asked[-1])
            return (200, p) if p is not None else (404, "")
        return (*run(mod.cmd_list, argparse.Namespace(limit=None), get=get, today=today or self.TODAY), asked)

    def _root(self, *cards, showing="Showing 1 - 2 of 2", more=""):
        return "<span> " + showing + " </span>" + "".join(cards) + more

    def test_both_are_emitted_and_internal_only_is_a_field(self):
        rows, err, code, asked = self._run({"/": self._root(self.OPEN, self.INTERNAL), "/jobs/281": self.P281, "/jobs/283": self.P283})
        self.assertEqual([(r["id"], r["internal_only"], r["closes"], r["vacancy_no"], r["reference"]) for r in rows],
                         [("283", False, "2027-01-13", "09", "A/Gen/13/7"), ("281", True, "2026-12-18", "145 OF 26", "A/GEN/13/4")])
        self.assertEqual((rows[1]["title"], rows[1]["employer"], rows[1]["location"], rows[1]["country"], rows[1]["contract"]),
                         ("DISTRICT DEVELOPMENT COORDINATOR", "Ministry of Local Government and Public Works", "Harare, Zimbabwe", "ZW", "Full-time"))
        self.assertIn("the list states 2 — equal; **emitted 2**, of them 1 «Government Employees Only»", err)
        self.assertEqual((code, asked), (0, ["/", "/jobs/283", "/jobs/281"]))

    def test_a_vacancy_closing_today_is_open_and_the_next_day_closed(self):
        pages = {"/": self._root(self.INTERNAL, showing="Showing 1 - 1 of 1"), "/jobs/281": self.P281}
        self.assertEqual(len(self._run(pages, datetime.date(2026, 12, 18))[0]), 1)
        rows, err, code, _ = self._run(pages, datetime.date(2026, 12, 19))
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("1 past their deadline, not emitted", err)

    def test_a_written_next_page_is_followed(self):
        more = '<a href="https://erecruitment.psc.gov.zw/?page=2">Next</a>'
        pages = {"/": self._root(self.OPEN, more=more), "/?page=2": self._root(self.INTERNAL), "/jobs/281": self.P281, "/jobs/283": self.P283}
        rows, err, code, asked = self._run(pages)
        self.assertEqual([r["id"] for r in rows], ["283", "281"])
        self.assertIn("2 list page(s), 2 vacancy(ies) listed", err)

    def test_an_unread_vacancy_is_named_and_a_changed_list_is_not_an_empty_one(self):
        rows, err, code, _ = self._run({"/": self._root(self.OPEN, self.INTERNAL), "/jobs/283": self.P283})
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("/jobs/281: HTTP 404", err)
        self.assertIn("1 not read", err)
        rows, err, code, _ = self._run({"/": "<span>Showing 1 - 5 of 5</span>"})
        self.assertEqual((rows, code), ([], 6))
        self.assertIn("a misreading, not an empty list", err)

    def test_a_card_and_a_page_that_disagree_are_named(self):
        rows, err, _, _ = self._run({"/": self._root(self.INTERNAL.replace("Closes Dec 18", "Closes Dec 20"), showing="Showing 1 - 1 of 1"),
                                     "/jobs/281": self.P281})
        self.assertEqual(rows[0]["closes"], "2026-12-18")
        self.assertIn("two days for 281", err)


if __name__ == "__main__":
    unittest.main()
