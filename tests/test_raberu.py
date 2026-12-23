"""raberu.py reads a city's (or a specialisation's) vacancy list on raberu.ru against its ItemList count — off by
default under § 4.2.2 of the user agreement (#2797).

Measured 2026-12-23 by `bin/fetch-body.py` (the single reading; no live run of the script): `/moscow/vacancies` states
11 244 with 37 on page 1, `?page=41` answers page 1, `/moscow/vacancies/barista` states 90 with 39. Pages below are
INVENTED in that shape.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t2797_raberu", os.path.join(SCRIPTS, "raberu.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R = load()
P1, P2, P3 = R.list_url("moscow"), R.list_url("moscow", n=2), R.list_url("moscow", n=3)


def uid(n):
    return f"1f1fd53a-9e26-6ede-ad53-{n:012d}"


def vac(n, anon=False, manager=True):
    """A vacancy in Nuxt's devalue shape: a flat list, objects pointing at indices."""
    return {"id": uid(n), "publicId": str(1000 + n), "title": f"Бариста {n}", "isAnonymous": anon,
            "company": None if anon else {"title": f"ООО Ромашка {n}"}, "city": {"name": "Москва", "slug": "moscow"},
            "metro": {"name": "Пражская"}, "specialization": {"name": "Бариста", "slug": "barista"},
            "manager": {"name": "Иванова И.И.", "phone": "+7 (900) 000-00-00", "email": "hr@example.ru"} if manager
            else {"name": None, "phone": None, "email": None},
            "salaryMin": 58000, "salaryMax": 62000, "paymentPeriod": "За месяц", "paymentFormat": "На руки",
            "schedule": "Полный день", "employment": "Полная занятость", "experience": "Нет опыта",
            "publishedAt": "2026-12-11T10:00:00+00:00"}


def devalue(objs):
    d = [["ShallowReactive", 1], []]

    def put(v):
        if isinstance(v, dict):
            i = len(d)
            d.append(None)
            d[i] = {k: put(x) for k, x in v.items()}
            return i
        d.append(v)
        return len(d) - 1
    d[1] = [put(o) for o in objs]
    return json.dumps(d, ensure_ascii=False)


def page(stated, *ns, nxt=None, extra=(), names=None, base="/moscow/vacancies"):
    items = [{"@type": "ListItem", "position": i + 1, "url": f"https://raberu.ru/moscow/vacancy/{uid(n)}",
              "name": (names or {}).get(n, f"Бариста {n}")} for i, n in enumerate(ns)]
    ld = {"@graph": [{"@type": "WebSite"}, {"@type": "ItemList", "numberOfItems": stated, "itemListElement": items}]}
    link = f'<a href="{base}?page={nxt}">{nxt}</a>' if nxt else ""
    return 200, (f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
                 f'<h1>Найдено {stated} вакансий</h1>{link}'
                 f'<script type="application/json" id="__NUXT_DATA__">{devalue([vac(n) for n in ns] + list(extra))}</script>')


def run(answers, city="moscow", spec=None, pages=40, limit=None):
    asked = []

    def get(url):
        asked.append(url)
        return answers[url]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            R.cmd_list(argparse.Namespace(city=city, spec=spec, pages=pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


class Parts(unittest.TestCase):

    def test_only_a_vacancy_list_of_this_host_is_asked(self):
        for good in (P1, P2, R.list_url("moscow", "barista"), R.list_url("saint-petersburg", "barista", 4)):
            self.assertTrue(R.is_list(good), good)
        for bad in ("https://raberu.ru/moscow/vacancies?sort=date", "https://raberu.ru/moscow/vacancies?page=2&tab=x",
                    "https://raberu.ru/moscow/vacancy/" + uid(1), "https://raberu.ru/company/x?tab=vacancies",
                    "http://raberu.ru/moscow/vacancies", "https://evil.example/moscow/vacancies",
                    "https://raberu.ru/moscow/vacancies?page=0", "https://raberu.ru/Moscow/vacancies", ""):
            self.assertFalse(R.is_list(bad), bad)

    def test_the_address_guard_holds_once_the_line_is_written(self):
        sent = []
        ok = {"allowed": True, "reason": "stub"}
        with mock.patch.object(R._refusal, "stop", return_value=None), \
                mock.patch.object(R, "robots_allowed", return_value=ok), \
                mock.patch.object(R._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                R.fetch("https://raberu.ru/moscow/vacancies?sort=date")
        self.assertEqual((e.exception.code, sent), (R.EXIT_REFUSED, []))
        self.assertIn("not a vacancy list", err.getvalue())

    def test_the_payload_is_resolved_by_id(self):
        _, body = page(2, 1, 2, extra=[{"title": "not a vacancy", "publicId": "x"}])
        got = R.payload(body)
        self.assertEqual(sorted(got), [uid(1), uid(2)])
        self.assertEqual(got[uid(1)]["company"]["title"], "ООО Ромашка 1")
        self.assertEqual((R.payload("<html/>"), R.payload('<script id="__NUXT_DATA__">{oops</script>')), ({}, {}))


class List(unittest.TestCase):

    def test_the_pager_is_followed_and_held_against_the_count(self):
        code, rows, err, asked, _ = run({P1: page(3, 1, 2, nxt=2), P2: page(3, 3)})
        self.assertEqual((code, [r["public_id"] for r in rows], asked), (0, ["1001", "1002", "1003"], [P1, P2]), err)
        self.assertIn("moscow: 3 vacancy(ies) read on 2 page(s), the site states 3", err)

    def test_a_specialisation(self):
        S1, S2 = R.list_url("moscow", "barista"), R.list_url("moscow", "barista", 2)
        base = "/moscow/vacancies/barista"
        code, rows, err, asked, _ = run({S1: page(2, 1, nxt=2, base=base), S2: page(2, 2, base=base)}, spec="barista")
        self.assertEqual((code, len(rows), asked), (0, 2, [S1, S2]), err)
        self.assertIn("moscow/barista: 2", err)

    def test_the_sites_own_ceiling_is_said_and_the_run_stops(self):
        code, rows, err, asked, _ = run({P1: page(9, 1, 2, nxt=2), P2: page(9, 1, 2, nxt=3)})
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("the site serves no page past 1, so 2 of the 9 it states are readable here", err)

    def test_a_link_to_another_page_than_the_next_is_not_followed(self):
        code, _, _, asked, _ = run({P1: page(1, 1, nxt=3)})
        self.assertEqual((code, asked), (0, [P1]))

    def test_fewer_than_stated_is_partial(self):
        code, rows, err, _, _ = run({P1: page(4, 1)})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("3 fewer than the site states", err)

    def test_the_pages_bound_is_said_and_not_a_failure(self):
        code, rows, err, asked, _ = run({P1: page(9, 1, nxt=2), P2: page(9, 2, nxt=3)}, pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at the --pages bound (2)", err)

    def test_the_record_keeps_no_contact_and_says_so(self):
        _, rows, _, _, raw = run({P1: page(1, 7)})
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["metro"], r["salary_min"],
                          r["salary_max"], r["posted"], r["specialisation"]),
                         (f"raberu:{uid(7)}", f"https://raberu.ru/moscow/vacancy/{uid(7)}", "Бариста 7", "ООО Ромашка 7",
                          "Москва", "Пражская", 58000, 62000, "2026-12-11", "Бариста"))
        self.assertEqual(r["salary_currency"], "RUB")
        self.assertEqual((r["withheld_fields"], r["contacts_withheld"]),
                         (["manager:name", "manager:phone", "manager:e-mail"], True))
        for leak in ("Иванова", "+7 (900)", "hr@example.ru"):
            self.assertNotIn(leak, raw)
        for k in R.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_an_anonymous_vacancy_has_no_employer_and_no_manager_nothing_withheld(self):
        _, body = page(1, 1)
        body = body.replace(devalue([vac(1)]), devalue([vac(1, anon=True, manager=False)]))
        _, rows, _, _, _ = run({P1: (200, body)})
        self.assertEqual((rows[0]["employer"], rows[0]["withheld_fields"], "contacts_withheld" in rows[0]), (None, [], False))

    def test_without_the_payload_the_list_still_names_the_vacancy(self):
        _, body = page(1, 1)
        body = body.replace(devalue([vac(1)]), "[]")
        _, rows, _, _, _ = run({P1: (200, body)})
        self.assertEqual((rows[0]["title"], rows[0]["employer"]), ("Бариста 1", None))

    def test_an_item_that_does_not_read_is_partial_and_a_repeat_is_read_once(self):
        _, bad_url = page(2, 1, 1, 5)
        bad_url = bad_url.replace(f"vacancy/{uid(5)}", "vacancy/nope")
        for body in (bad_url, page(2, 1, 1, 6, names={6: " "})[1]):
            code, rows, err, _, _ = run({P1: (200, body)})
            self.assertEqual((code, [r["public_id"] for r in rows]), (6, ["1001"]))
            self.assertIn("1 vacancy(ies) in the list without", err)

    def test_a_changed_page_or_a_challenge_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>QRATOR</html>"), "no vacancy list"),
                          (page(4), "the site states 4 and the list carries no vacancy")):
            code, rows, err, _, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_the_slugs_are_required_and_shaped(self):
        for city, spec in (("", None), ("Москва", None), ("moscow", "a b"), ("moscow/../x", None)):
            code, _, _, asked, _ = run({}, city=city, spec=spec)
            self.assertEqual((code, asked), (7, []), (city, spec))

    def test_limit(self):
        code, rows, err, _, _ = run({P1: page(2, 1, 2)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)



class OffByDefault(unittest.TestCase):

    def test_no_request_leaves_unless_the_user_has_written_the_line(self):
        sent, asked = [], []
        with mock.patch.object(R._refusal, "answer", return_value=(False, "raberu: off")), \
                mock.patch.object(R, "robots_allowed", side_effect=lambda *a, **k: asked.append(a)), \
                mock.patch.object(R._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                R.fetch(P1)
        self.assertEqual((e.exception.code, sent, asked), (R.EXIT_REFUSED, [], []))
        self.assertIn("raberu: off", err.getvalue())


if __name__ == "__main__":
    unittest.main()
