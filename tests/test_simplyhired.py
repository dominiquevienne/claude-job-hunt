"""simplyhired.py reads SimplyHired's «remote, united states» search under Claude-User (#2909, owner's Q108 under Q52).

Shape read 2027-01-01 (`__NEXT_DATA__` → `pageProps.jobs`, `resultCount`, the pager's «Next page» cursor link); every job,
key and cursor below is INVENTED.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import _cards  # noqa: E402
import _robots  # noqa: E402


def load():
    spec = importlib.util.spec_from_file_location("_t2909_sh", os.path.join(SCRIPTS, "simplyhired.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()

# The rules as read on 2027-01-01, cut to the lines the tests lean on.
RULES = ("User-agent: *\nDisallow: /a/job-details/\nDisallow: /job-id/\nDisallow: /serp?\nDisallow: /c/jobs-api/\n"
         "Disallow: /out?r=\n\nUser-agent: anthropic-ai\nUser-agent: ClaudeBot\nUser-agent: GPTBot\nDisallow: /\n")


def key(i):
    return f"Zq{i:03d}InventedKeyForTests{i:03d}xY"


def job(i, title=None, **over):
    k = key(i)
    j = {"jobKey": k, "botUrl": f"/job/{k}", "title": f"Support Specialist {i}" if title is None else title,
         "company": "Acme Example Co", "location": "Remote", "salaryInfo": "$18 - $22 an hour",
         "jobTypes": ["Full-time"], "remoteAttributes": ["Remote"], "dateOnIndeed": 1798761600000,  # 2027-01-01T00:00Z
         "sponsored": False, "encodedJobClickPingUrl": "%2Fout%3Fr%3DinventedClick", "snippet": "An invented summary."}
    j.update(over)
    return j


CUR2 = M.LIST + "&cursor=AAInvented%2Bcursor2%3D%3D"
CUR3 = M.LIST + "&cursor=AAInvented%2Fcursor3"


def href(url):
    return url.replace(M.BASE, "").replace("&", "&amp;")


def page(*jobs, total=54321, nxt=None):
    data = {"props": {"pageProps": {"jobs": list(jobs), "resultCount": total, "currentPageNumber": 1}}}
    pager = (f'<a class="chakra-link x" aria-label="Next page" data-testid="pageNumberBlockNext" href="{href(nxt)}">'
             if nxt else "")
    return 200, (f'<html><body><nav role="navigation" aria-label="pagination">{pager}</nav>'
                 f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script></body></html>')


def run(pages, max_pages=5, limit=None, source=None):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(pages=max_pages, limit=limit, source=source), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


class TheNameAndTheGuard(unittest.TestCase):

    def gate(self, url, verdict):
        sent = []
        with mock.patch.object(M, "robots_allowed", side_effect=lambda h, p, agents=None: (sent.append(agents), verdict)[1]), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            try:
                M.gate(url)
                code = 0
            except SystemExit as e:
                code = e.code
        return code, sent, err.getvalue()

    def test_the_rules_are_asked_for_claude_user_and_the_request_carries_it(self):
        code, sent, _ = self.gate(M.LIST, {"allowed": True, "group": "*", "reason": "stub"})
        self.assertEqual((code, sent), (0, [("claude-user",)]))
        seen = []

        def fake(req, **k):
            seen.append(req.get_header("User-agent"))
            raise OSError("stub")
        with mock.patch.object(M, "gate"), mock.patch.object(M._PACE, "wait"), mock.patch.object(M._gated, "urlopen", fake), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            M.fetch(M.LIST)
        self.assertIn("; Claude-User;", seen[0])

    def test_a_refusal_or_an_unread_file_sends_nothing(self):
        code, _, err = self.gate(M.LIST, {"allowed": False, "group": "claude-user", "reason": "refused"})
        self.assertEqual(code, 7)
        self.assertIn("as its robots.txt outlines (Q108)", err)
        code, _, _ = self.gate(M.LIST, {"allowed": None, "group": None, "reason": "unread"})
        self.assertEqual(code, 8)

    def test_only_pages_of_the_search_are_asked(self):
        for good in (M.LIST, CUR2, CUR3):
            self.assertTrue(M.is_list(good), good)
        for bad in (M.BASE + "/search?q=nurse&l=united+states", M.LIST + "&cursor=", M.LIST + "&cursor=a b",
                    M.LIST + "&cursor=x&q=y", M.BASE + "/job/" + key(1), M.BASE + "/a/job-details/?jk=1",
                    M.BASE + "/out?r=x", "http://www.simplyhired.com/search?q=remote&l=united+states", ""):
            self.assertFalse(M.is_list(bad), bad)
        code, sent, err = self.gate(M.BASE + "/job/" + key(1), {"allowed": True, "group": "*", "reason": "stub"})
        self.assertEqual((code, sent), (7, [("claude-user",)]))
        self.assertIn("never sent", err)


class TheRulesAsRead(unittest.TestCase):
    """The real `_robots.allowed()` on the rules of 2027-01-01 (cut): `*` answers Claude-User. Nothing is fetched."""

    def setUp(self):
        self.rules = RULES
        saved = _robots._fetch
        _robots._fetch = lambda host: {"state": "read", "body": self.rules, "final": host, "status": 200, "bytes": 1,
                                       "attempts": 1, "read_at": "2027-01-01T15:53:32Z"}

        def restore():
            _robots._fetch = saved
            self.clear()
        self.addCleanup(restore)
        self.clear()

    def clear(self):
        _robots._BANNERED.clear()
        for store in (_robots._CACHE, _robots._ALIAS):
            for k in [k for k in store if M.HOST in str(k)]:
                del store[k]

    def verdict(self, path):
        return _robots.allowed(M.HOST, path, agents=M.AGENTS)

    def test_the_search_and_its_cursor_pages_are_open_to_claude_user_and_the_refused_paths_stay_refused(self):
        for path in ("/search?q=remote&l=united+states", "/search?q=remote&l=united+states&cursor=AAInvented%2B"):
            v = self.verdict(path)
            self.assertEqual((v["allowed"], v["group"]), (True, "*"), path)
        for path in ("/out?r=x", "/a/job-details/?jk=1", "/job-id/1", "/serp?q=x", "/c/jobs-api/v1"):
            self.assertIs(self.verdict(path)["allowed"], False, path)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(M.gate(CUR2)["allowed"], True)

    def test_a_group_that_names_claude_user_and_refuses_turns_the_board_off(self):
        self.rules = RULES + "\nUser-agent: Claude-User\nDisallow: /\n"
        with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.gate(M.LIST)
        self.assertEqual(e.exception.code, 7)
        self.assertIn("never sent", err.getvalue())


class List(unittest.TestCase):

    def test_the_record_the_cursor_and_the_dedup(self):
        code, rows, err, asked = run({M.LIST: page(job(1), job(2), nxt=CUR2), CUR2: page(job(2), job(3), nxt=CUR3)},
                                     max_pages=2)
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, [key(1), key(2), key(3)], [M.LIST, CUR2]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["location"], r["salary_as_shown"],
                          r["contract"], r["workplace"], r["posted"], r["sponsored"], r["country"], r["source"]),
                         (f"simplyhired:{key(1)}", f"https://www.simplyhired.com/job/{key(1)}", "Support Specialist 1",
                          "Acme Example Co", "Remote", "$18 - $22 an hour", "Full-time", "Remote", "2027-01-01", False,
                          "US", "simplyhired"))
        self.assertIn("3 job(s) read on 2 page(s) in the site's order, against 54321 stated", err)
        self.assertIn("stopped at --pages 2", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_no_click_link_and_no_summary_is_kept(self):
        _, rows, _, _ = run({M.LIST: page(job(1))}, max_pages=1)
        line = json.dumps(rows[0])
        self.assertNotIn("out?r", line)
        self.assertNotIn("out%3Fr", line)
        self.assertNotIn("invented summary", line)

    def test_the_next_link_is_followed_as_written_and_a_link_out_of_the_search_is_refused(self):
        self.assertEqual(M.next_page(page(job(1), nxt=CUR2)[1]), CUR2)
        self.assertIsNone(M.next_page(page(job(1))[1]))
        out = M.BASE + "/serp?q=remote"
        code, rows, err, asked = run({M.LIST: page(job(1), nxt=out)})
        self.assertEqual((code, rows, asked), (6, [], [M.LIST]))
        self.assertIn("leaves the search — never sent", err)

    def test_the_end_of_the_list(self):
        code, rows, err, asked = run({M.LIST: page(job(1), nxt=CUR2), CUR2: page()})
        self.assertEqual((code, len(rows), asked), (0, 1, [M.LIST, CUR2]))
        self.assertIn("stopped at the end of the list", err)
        code, rows, err, _ = run({M.LIST: page(job(1))})
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("no «Next page» link", err)
        code, _, err, asked = run({M.LIST: page(job(1), nxt=CUR2), CUR2: page(job(1), nxt=CUR3)})
        self.assertEqual((code, asked), (0, [M.LIST, CUR2]))
        self.assertIn("a page with no job not already read", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_a_job_that_does_not_read_is_partial(self):
        for bad in (job(5, title=" "), job(6, botUrl=f"/a/job-details/?jk={key(6)}"), job(7, botUrl=f"/job/{key(8)}"),
                    job(9, jobKey="short")):
            code, rows, err, _ = run({M.LIST: page(job(1), bad)}, max_pages=1)
            self.assertEqual((code, len(rows)), (6, 1), bad)
            self.assertIn("PARTIAL: 1 job(s)", err)

    def test_a_challenge_a_refusal_and_a_changed_page_are_said(self):
        for got, code, said in (((403, "<title>Just a moment...</title>"), 2, "a Cloudflare challenge served to our client"),
                                ((403, ""), 2, "HTTP 403"),
                                ((200, "<html>no data</html>"), 6, "no `__NEXT_DATA__` jobs list"),
                                ((200, '<script id="__NEXT_DATA__" type="application/json">{"props": {}}</script>'), 6,
                                 "a misreading, not an empty board")):
            c, rows, err, _ = run({M.LIST: got})
            self.assertEqual((c, rows), (code, []), said)
            self.assertIn(said, err)
        self.assertIn("--from", run({M.LIST: (403, "Just a moment")})[2])

    def test_a_contact_in_a_title_is_withheld_and_declared(self):
        _, rows, _, _ = run({M.LIST: page(job(1, title="Driver, write to hr@example.com"))}, max_pages=1)
        self.assertEqual(rows[0]["title"], "Driver, write to [e-mail withheld]")
        self.assertTrue(rows[0]["contacts_withheld"])
        self.assertNotIn("contacts_withheld", run({M.LIST: page(job(2))}, max_pages=1)[1][0])

    def test_a_saved_page_is_read_and_nothing_is_sent(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "list.html")
            with open(f, "w", encoding="utf-8") as h:
                h.write(page(job(1), job(2), nxt=CUR2)[1])
            code, rows, err, asked = run({}, source=f)
        self.assertEqual((code, len(rows), asked), (0, 2, []))
        self.assertIn("stopped at --from (one saved page)", err)

    def test_limit(self):
        code, rows, err, _ = run({M.LIST: page(job(1), job(2))}, max_pages=1, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


class TheCard(unittest.TestCase):

    def test_the_card_declares_the_one_exercised_instance_and_the_reading(self):
        with open(os.path.join(ROOT, "shared", "boards", "simplyhired.md"), encoding="utf-8") as f:
            text = f.read()
        d = _cards.declarations(text)
        self.assertEqual((d["hosts"], d["countries"], d["script"]), ("www.simplyhired.com", "US", "simplyhired.py"))
        self.assertTrue(d["terms-read"].startswith("permitted-in-writing · https://www.indeed.com/legal#tos · "))
        self.assertIn("Q108", text)
        self.assertIn("grant permission to crawl the Site solely as outlined in our robots.txt file", text)
        flat = " ".join(text.replace("*", "").split())
        self.assertIn("Nothing this adapter emits is used to train a model", flat)


if __name__ == "__main__":
    unittest.main()
