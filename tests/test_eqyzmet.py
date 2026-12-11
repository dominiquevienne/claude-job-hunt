"""Kazakhstan's civil-service portal (#2284). No request leaves: the answers have the shape read on 2026-12-10, with invented names."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import eqyzmet as m  # noqa: E402


def vacancy(n, start="2026-12-14", end="2026-12-15", contest="Общий конкурс", title="Главный специалист (№1023-04-07-12)", **more):
    return {"code": f"1014164.{n}", "profnoteRu": title, "profnoteKz": "Бас маман", "dateOpen": "2026-12-10T00:00:00+05:00", "vacanciesDateStart": start,
            "vacanciesDateEnd": end, "competitionData": {"typeConcurs": {"nameRu": contest}}, "contactEmail": "kadr@example.org", "contactPhone": "87010000000",
            "organisation": {"nameRu": None, "fullRuName": "Отдел примеров", "email": None, "phoneNumber": "87010000001", "addressRu": "ул. Примерная 1"},
            "vacancyRegion": {"nameRu": "г.Актау"}, "category": {"nameRu": "E-R-4"}, "salaryMin": 380391.0, **more}


def run(*pages, total=None, pages_wanted=0):
    """`pages`: the lists served in turn; a number is the HTTP code served in place of one."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0
    total = sum(len(p) for p in pages if isinstance(p, list)) if total is None else total

    def get(url, query=None):
        asked.append((url, query))
        p = pages[query["pageNumber"]] if query["pageNumber"] < len(pages) else 500
        return (p, "") if isinstance(p, int) else (200, p if isinstance(p, str) else json.dumps({"totalElements": total, "content": p}))
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            m.cmd_list(argparse.Namespace(pages=pages_wanted, max_age=60), get=get, today=datetime.date(2026, 12, 11))
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked


class TheDaysToApplyDecide(unittest.TestCase):
    def test_not_yet_open_open_and_closed(self):
        got, err, code, asked = run([vacancy(1), vacancy(2, "2026-12-11", "2026-12-12"), vacancy(3, "2026-12-09", "2026-12-10")])
        self.assertEqual(([(r["opens"], r["closes"], r["applications"]) for r in got], code),
                         ([("2026-12-14", "2026-12-15", "not yet open"), ("2026-12-11", "2026-12-12", "open")], 0))
        self.assertIn("2 emitted, 1 of them not yet open", err)
        self.assertIn("1 closed by", err)
        self.assertEqual(asked, [(m.API, {"pageNumber": 0, "size": 50, "filter": {"stateId": [2], "isTester": False}})])

    def test_the_day_is_the_one_in_kazakhstan(self):
        real = datetime.datetime

        class Late(real):
            @classmethod
            def now(cls, tz=None):
                return real(2026, 12, 10, 20, 0, tzinfo=tz)
        m.datetime.datetime = Late
        try:
            self.assertEqual(m.today_there(), datetime.date(2026, 12, 11))
        finally:
            m.datetime.datetime = real

    def test_the_contacts_stay_out_and_the_staff_number_stays_in(self):
        r = run([vacancy(1)])[0][0]
        self.assertEqual((r["title"], r["employer"], r["location"], r["url"]), ("Главный специалист (№1023-04-07-12)", "Отдел примеров", "г.Актау",
                                                                              "https://eqyzmet.gov.kz/#/main/vacancy/actual/1014164.1"))
        self.assertEqual(r["withheld_fields"], ["contact:email", "contact:telephone", "premises:street", "telephone"])
        for x in ("8701", "example.org", "Примерная"):
            self.assertNotIn(x, json.dumps(r, ensure_ascii=False))
        self.assertNotIn("701", run([vacancy(1, title="Специалист +7 (701) 000 00 00")])[0][0]["title"])

    def test_a_contest_for_serving_officials_is_counted_apart(self):
        got, err, _, _ = run([vacancy(1, contest="Внутренний конкурс"), vacancy(2)])
        self.assertEqual(len(got), 1)
        self.assertIn("1 reserved to serving officials", err)


class TheListIsReadToItsTotal(unittest.TestCase):
    def test_the_second_page_and_a_repeat(self):
        inside = vacancy(3, contest="Внутренний конкурс")
        got, err, code, asked = run([vacancy(1), inside], [vacancy(1), inside, vacancy(2)], total=60)
        self.assertEqual((len(got), code, [q["pageNumber"] for _, q in asked]), (2, 0, [0, 1]))
        self.assertIn("2 seen twice, 1 reserved", err)

    def test_a_refused_page_stops_and_an_answer_without_its_total_is_not_an_empty_list(self):
        got, err, code, asked = run([vacancy(1)], 403, [vacancy(3)], total=150)
        self.assertEqual((len(got), code, len(asked)), (1, 6, 2))
        for first in ("<html>", 403, '{"content": []}', '{"totalElements": 5, "content": []}'):
            self.assertEqual(run(first)[::2], ([], 6), first)
        self.assertEqual(run([])[::2], ([], 0))

    def test_a_vacancy_without_its_last_day_makes_a_part(self):
        self.assertEqual(run([vacancy(1, end=None)])[::2], ([], 6))


if __name__ == "__main__":
    unittest.main()
