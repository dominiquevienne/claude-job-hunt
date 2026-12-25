"""cake_me.py reads Cake's public job list from its own payload (#2299), on by default under Q52.

Shape read 2026-12-24 (Q56: `/jobs` and `?page=2`, 22 a page, `pagination` 50 pages / 1100 entries); adverts INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t2299_ck", os.path.join(SCRIPTS, "cake_me.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def ad(path, company="acme", country="TW", title="Backend Engineer", name="Acme 股份有限公司", salary=None, places=None):
    return {"path": path, "title": title, "jobType": "full_time", "seniorityLevel": "mid_senior_level", "numberOfOpenings": 2,
            "salary": salary if salary is not None else {"min": "60000", "max": "90000", "currency": "TWD", "type": "per_month"},
            "page": {"path": company, "name": name, "country": country},
            "locationsWithLocale": places if places is not None else [{"en": "Taipei City, Taiwan", "zh-TW": "台北市, 台灣"}],
            "contentUpdatedAt": "2026-12-16T11:29:12.670061Z"}


def page(n, *ads, total_pages=50, total=1100, order=None):
    ents = {f"cake:{a['path']}": a for a in ads}
    ids = order if order is not None else list(ents)
    state = {"props": {"pageProps": {"initialState": {"jobSearch": {
        "entityByPathId": ents, "activeFilterKey": '{"filters":{}}',
        "viewsByFilterKey": {'{"filters":{}}': {"pageMap": {str(n): ids},
                                                "pagination": {"current_page": n, "total_pages": total_pages,
                                                               "per_page": 22, "total_entries": total}}}}}}}}
    return 200, f'<html><script id="__NEXT_DATA__" type="application/json">{json.dumps(state, ensure_ascii=False)}</script></html>'


def run(pages, max_pages=10, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(pages=max_pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


P1, P2, P3 = M.page_url(1), M.page_url(2), M.page_url(3)


class Parts(unittest.TestCase):

    def test_only_list_pages_are_asked(self):
        self.assertEqual((P1, P2), ("https://www.cake.me/jobs", "https://www.cake.me/jobs?page=2"))
        for good in (P1, P2, M.page_url(50)):
            self.assertTrue(M.is_list(good), good)
        for bad in (P1 + "?page=1", P1 + "?page=0", P1 + "?page=2&job_types=full_time", P1 + "/for-it",
                    "https://www.cake.me/", "http://www.cake.me/jobs", "https://cake.me/jobs", ""):
            self.assertFalse(M.is_list(bad), bad)

    def test_the_paths_robots_refuses_to_ai_are_never_sent(self):
        """The AI group refuses /me/, /resumes/, /s-- and /*.json; Claude-User is not in it, and they are refused anyway."""
        for url in ("https://www.cake.me/me/someone", "https://www.cake.me/resumes/someone", "https://www.cake.me/s--abc",
                    "https://www.cake.me/jobs.json"):
            sent = []
            with mock.patch.object(M, "robots_allowed", side_effect=lambda *a, **k: sent.append(a)), \
                    mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                    contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
                M.fetch(url)
            self.assertEqual((e.exception.code, sent), (7, []), url)
            self.assertIn("never sent", err.getvalue())
        self.assertFalse(M.never(P2))

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.fetch("https://www.cake.me/companies/acme")
        self.assertEqual((e.exception.code, sent), (7, []))

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.gate(P2)
            self.assertEqual(e.exception.code, code)

    def test_the_guard_is_asked_for_claude_user_and_the_request_goes_under_it(self):
        seen = {}

        class R:
            headers = {}

            def getcode(self):
                return 200

            def read(self):
                return b"<html></html>"

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def opened(req, timeout):
            seen["ua"] = req.get_header("User-agent")
            return R()
        with mock.patch.object(M, "robots_allowed", side_effect=lambda h, p, agents: seen.update(agents=agents) or
                               {"allowed": True, "reason": "s"}), \
                mock.patch.object(M._PACE, "wait", return_value=None), mock.patch.object(M._gated, "urlopen", side_effect=opened):
            M.fetch(P1)
        self.assertEqual(seen["agents"], ("claude-user",))
        self.assertIn("Claude-User", seen["ua"])

    def test_a_page_without_the_payload(self):
        self.assertIsNone(M.payload("<html>Just a moment</html>"))
        self.assertIsNone(M.payload('<script id="__NEXT_DATA__">{"props":{}}</script>'))
        self.assertIsNone(M.payload('<script id="__NEXT_DATA__">{not json</script>'))


class Records(unittest.TestCase):

    def test_the_record(self):
        ids, ents, _ = M.payload(page(1, ad("backend-engineer-1a2"))[1])
        self.assertEqual(M.record(ents[ids[0]]), {
            "source": "cake-me", "ledger_id": "cake-me:acme/backend-engineer-1a2", "id": "acme/backend-engineer-1a2",
            "url": "https://www.cake.me/companies/acme/jobs/backend-engineer-1a2", "title": "Backend Engineer",
            "employer": "Acme 股份有限公司", "place": "Taipei City, Taiwan", "places": ["Taipei City, Taiwan"], "country": "TW",
            "salary": {"min": "60000", "max": "90000", "currency": "TWD", "type": "per_month"}, "job_type": "full_time",
            "seniority": "mid_senior_level", "openings": 2, "updated": "2026-12-16"})

    def test_each_record_carries_its_own_country(self):
        ids, ents, _ = M.payload(page(1, ad("a"), ad("b", country="ID"), ad("c", country="VN"))[1])
        self.assertEqual([M.record(ents[i])["country"] for i in ids], ["TW", "ID", "VN"])

    def test_a_currency_alone_is_no_salary_and_no_place_is_none(self):
        r = M.record(ad("a", salary={"min": None, "max": None, "currency": "TWD", "type": "per_month"}, places=[]))
        self.assertEqual((r["salary"], r["place"], r["places"]), (None, None, []))
        self.assertEqual(M.record(ad("b", salary={"min": "1000", "max": None, "currency": "TWD", "type": "per_month"}))["salary"]["min"],
                         "1000")
        self.assertEqual(M.record(ad("c", salary={"min": None, "max": "90000", "currency": "TWD", "type": "per_month"}))["salary"]["max"],
                         "90000")

    def test_page_map_keys_are_read_in_page_order(self):
        ids, _, _ = M.payload(page(1, ad("a"))[1].replace('{"1": ["cake:a"]}', '{"10": ["cake:z"], "9": ["cake:a"]}'))
        self.assertEqual(ids, ["cake:a", "cake:z"])

    def test_a_missing_field_is_none(self):
        for bad in (ad(""), ad("a", company=""), ad("a", title=" "), ad("a", name=""), ad("a", country="")):
            self.assertIsNone(M.record(bad))


class List(unittest.TestCase):

    def test_the_last_page_the_list_names_and_the_ceiling_is_said(self):
        code, rows, err, asked = run({P1: page(1, ad("a"), ad("b"), total_pages=2, total=44),
                                      P2: page(2, ad("c"), total_pages=2, total=44)})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["acme/a", "acme/b", "acme/c"], [P1, P2]), err)
        self.assertIn("3 advert(s) read on 2 page(s); the list's total_entries is 44 (a ceiling of the search, not a count); "
                      "stopped at the last page the list names (2)", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(rows[0][k], k)

    def test_the_payload_order_is_kept(self):
        code, rows, _, _ = run({P1: page(1, ad("a"), ad("b"), total_pages=1, order=["cake:b", "cake:a"])})
        self.assertEqual([r["id"] for r in rows], ["acme/b", "acme/a"])

    def test_nothing_new_and_the_page_bound(self):
        code, rows, err, asked = run({P1: page(1, ad("a")), P2: page(2, ad("a"))})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("stopped at a page with no advert not already read", err)
        code, rows, err, asked = run({P1: page(1, ad("a")), P2: page(2, ad("b"))}, max_pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at --pages 2", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_an_advert_that_does_not_read_is_partial(self):
        code, rows, err, _ = run({P1: page(1, ad("a"), ad("b", title=""), total_pages=1)})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("1 advert(s) did not read", err)
        code, rows, err, _ = run({P1: page(1, ad("a"), total_pages=1, order=["cake:a", "cake:ghost"])})
        self.assertEqual((code, len(rows)), (6, 1))

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((403, ""), "HTTP 403"), ((200, "<html>Just a moment</html>"), "no job search"),
                          (page(1, total_pages=1), "no job search")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run({P1: page(1, ad("a"), ad("b"), total_pages=1)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
