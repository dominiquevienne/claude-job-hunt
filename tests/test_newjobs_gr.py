"""newjobs_gr.py: Newjobs (Greece) by the page's own token chain (#2247). OFF by default (§ 10).

Shapes measured 2026-12-23 (home 5 jobs + token, page 2 20 jobs + token, totalSize 9115); values INVENTED in them.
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
    spec = importlib.util.spec_from_file_location("_t2247_newjobs", os.path.join(SCRIPTS, "newjobs_gr.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


N = load()


def job(i, **kw):
    j = {"id": f"id-{i}", "title": f" Οδηγός {i} ", "state": "published",
         "url": f"https://www.newjobs.gr/view/Abc{i}defGHIjk/%CE%BF%CE%B4%CE%B7%CE%B3%CF%8C%CF%82-in-athens-at-x",
         "description": "<p>never kept</p>", "company": {"title": "Sinc.", "description": "never kept either"},
         "locations": ["Chalandri, Attica, Greece"], "location": {"city": "Chalandri", "subregion": "Attica", "countryName": "Greece"},
         "created": "2026-12-18T14:45:10.513Z", "updated": "2026-12-19T10:00:00.000Z", "employmentType": "Full-time",
         "workplace": "on_site", "isFeatured": False}
    j.update(kw)
    return j


def home(jobs, token="tok1abcd==", total=9115):
    d = {"title": "NewJobs", "totalSize": total, "nextPageToken": token, "jobs": jobs}
    return 200, ('<script>window.jobBoard = { initialState: {"api/v2/user":{"status":401},"api/v1/jobs":{"status":200,'
                 '"data":' + json.dumps(d, ensure_ascii=False) + '}}, other: x };</script>')


def api(jobs, token=None, total=9115):
    return 200, json.dumps({"title": "NewJobs", "totalSize": total, "nextPageToken": token, "jobs": jobs})


def run(answers, pages=25, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return answers[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            N.cmd_list(argparse.Namespace(pages=pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


P2, P3 = N.page_url("tok1abcd=="), N.page_url("tok2abcd==")


class OffByDefault(unittest.TestCase):

    def test_nothing_leaves_before_the_answer(self):
        sent = []
        with mock.patch.object(N._refusal, "answer", return_value=(False, "x: off")), \
                mock.patch.object(N, "robots_allowed", side_effect=lambda *a: sent.append(a)), \
                mock.patch.object(N._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            N.fetch(N.ROOT)
        self.assertEqual((e.exception.code, sent), (7, []))


class Gate(unittest.TestCase):

    def test_only_the_home_page_and_the_token_get(self):
        for good in (N.ROOT, P2, N.page_url("eyJzZWFyY2hBdCI6IjIwMjYifQ==")):
            self.assertTrue(N.is_asked(good), good)
        for bad in ("https://www.newjobs.gr/search?q=x", "https://www.newjobs.gr/api/v1/jobs",
                    P2 + "&q=driver", P2 + "&pageToken=tok2abcd==", "https://www.newjobs.gr/api/v1/jobs?pageToken=a%20b", N.page_url("x"),
                    "http://www.newjobs.gr/", "https://www.newjobs.gr/api/v1/companies/x?pageToken=tok1abcd==", P2 + "#f", ""):
            self.assertFalse(N.is_asked(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(N._refusal, "stop"), \
                mock.patch.object(N, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(N._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            N.fetch("https://www.newjobs.gr/search?q=x")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())


class List(unittest.TestCase):

    def test_the_chain_to_its_end_and_the_record(self):
        code, rows, err, asked, raw = run({N.ROOT: home([job(1)], total=3), P2: api([job(2), job(1)], "tok2abcd==", total=3),
                                           P3: api([job(3)], None, total=3)})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["id-1", "id-2", "id-3"], [N.ROOT, P2, P3]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["title"], r["employer"], r["place"], r["places"], r["country"], r["posted"],
                          r["updated"], r["employment"], r["workplace"], r["featured"]),
                         ("newjobs-gr:id-1", "Οδηγός 1", "Sinc.", "Chalandri, Attica, Greece", ["Chalandri, Attica, Greece"],
                          "GR", "2026-12-18", "2026-12-19", "Full-time", "on_site", False))
        self.assertNotIn("never kept", raw)
        self.assertIn("3 job(s) read on 3 page(s); the site states 3; the chain ended; non-job notices: not marked by the source.", err)
        for k in N.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_a_job_abroad_has_no_country(self):
        _, rows, _, _, _ = run({N.ROOT: home([job(1, location={"city": "Nicosia", "countryName": "Cyprus"},
                                                   locations=["Nicosia, Cyprus"])], None, total=1)})
        self.assertEqual((rows[0]["country"], rows[0]["place"]), (None, "Nicosia, Cyprus"))

    def test_the_bound_is_said_and_is_not_a_failure(self):
        code, rows, err, asked, _ = run({N.ROOT: home([job(1)]), P2: api([job(2)], "tok2abcd==")}, pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [N.ROOT, P2]))
        self.assertIn("2 job(s) read on 2 page(s); the site states 9115; stopped at --pages 2 with a next page still offered", err)

    def test_pages_zero_walks_to_the_end(self):
        code, rows, _, asked, _ = run({N.ROOT: home([job(1)], total=3), P2: api([job(2)], "tok2abcd==", total=3),
                                       P3: api([job(3)], None, total=3)}, pages=0)
        self.assertEqual((code, len(rows), len(asked)), (0, 3, 3))
        code, _, _, asked, _ = run({}, pages=-1)
        self.assertEqual((code, asked), (7, []))

    def test_fewer_than_stated_at_the_end_is_partial(self):
        code, _, err, _, _ = run({N.ROOT: home([job(1)], None, total=5)})
        self.assertEqual(code, 6)
        self.assertIn("4 fewer than the site states, at the end of its own chain", err)

    def test_a_job_elsewhere_than_published_is_counted(self):
        code, rows, err, _, _ = run({N.ROOT: home([job(1), job(2, state="archived")], None, total=2)})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["id-1"]))
        self.assertIn("1 not published, not emitted", err)

    def test_a_job_that_does_not_read_is_partial(self):
        for bad in (job(9, url="https://evil.example/view/x/y"), job(9, title=" "), job(9, id=None), "x"):
            code, rows, err, _, _ = run({N.ROOT: home([job(1), bad], None, total=2)})
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["id-1"]), bad)
            self.assertIn("1 job(s) did not read", err)

    def test_a_changed_answer_is_broken(self):
        cases = (({N.ROOT: (503, "")}, "HTTP 503"), ({N.ROOT: (200, "<html>x</html>")}, "no job list in the page"),
                 ({N.ROOT: home([job(1)]), P2: (500, "")}, "(page 2): HTTP 500"),
                 ({N.ROOT: home([job(1)]), P2: (200, "<html/>")}, "(page 2): HTTP 200 and no job list"),
                 ({N.ROOT: home([job(1)], token="bad token!")}, "unknown shape"))
        for answers, said in cases:
            code, _, err, _, _ = run(answers)
            self.assertEqual(code, 2, said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _, _ = run({N.ROOT: home([job(1), job(2)], None, total=2)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)



class Unmarked(unittest.TestCase):

    def test_non_job_notices_are_said_unmarked_never_zero(self):
        self.assertEqual(N.NOT_MARKED, "non-job notices: not marked by the source")
        src = open(os.path.join(SCRIPTS, "newjobs_gr.py"), encoding="utf-8").read()
        self.assertNotRegex(src, r"0 non-job|non-job notices: 0")

if __name__ == "__main__":
    unittest.main()
