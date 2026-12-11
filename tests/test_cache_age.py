"""_cache_age.py: the age of cached pages is said for every adapter. #2102.

Driven in a child process against a local server, through `_gated.urlopen`: the line is
printed when the process ends, and a stubbed opener would not prove the handler is wired.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import datetime
import http.server
import os
import subprocess
import sys
import threading
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import _cache_age  # noqa: E402
import checked_run  # noqa: E402
import naydizdes  # noqa: E402

OLD, YOUNG, MUTE, MISS = "377640", "41400", "mute", "miss"     # 104.9 h, 11.5 h


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        kind = self.path.strip("/").split("?")[0]
        self.send_response(404 if kind == "gone" else 200)
        if kind == "gone":
            self.send_header("Age", OLD)
        elif kind == MISS:
            self.send_header("X-Cache", "Miss from cloudfront")
        else:
            self.send_header("X-Cache", "Hit from cloudfront")
            if kind != MUTE:
                self.send_header("Age", kind)
        if self.path.endswith("?script"):
            self.send_header("Content-Type", "application/javascript; charset=utf-8")
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *a):
        pass


class TheAgeIsSaidForEveryAdapter(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}/"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def child(self, *paths, then=""):
        code = ("import sys, urllib.error; sys.path.insert(0, sys.argv[1]); import _gated\n"
                "for u in sys.argv[2:]:\n"
                "    try: _gated.urlopen(u, timeout=10).read()\n"
                "    except urllib.error.HTTPError: pass\n"
                "print('row')\n" + then)
        r = subprocess.run([sys.executable, "-c", code, SCRIPTS]
                           + [self.base + p for p in paths],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout.strip(), "row", r.stderr)
        return r.returncode, r.stderr

    def test_an_old_page_is_said_with_the_age_of_every_page(self):
        code, err = self.child(MISS, OLD, YOUNG, MUTE)
        self.assertEqual(code, 0, "this layer changes no exit code")
        self.assertIn("1 of 4 page(s) read", err)
        self.assertIn("the oldest 104.9 h", err)
        self.assertIn("from the origin, 104.9 h, 11.5 h, age not given", err)

    def test_pages_under_a_day_or_from_the_origin_say_nothing(self):
        self.assertEqual(self.child(MISS, YOUNG), (0, ""))

    def test_an_age_the_host_does_not_give_says_nothing(self):
        self.assertEqual(self.child(MUTE), (0, ""))

    def test_an_error_page_is_not_a_page_read(self):
        self.assertEqual(self.child("gone"), (0, ""))

    def test_an_old_script_is_not_a_page_read(self):
        self.assertEqual(self.child(MISS, OLD + "?script"), (0, ""))

    def test_the_line_is_said_when_the_run_exits_on_its_own_code(self):
        code, err = self.child(OLD, then="sys.exit(6)")
        self.assertEqual(code, 6)
        self.assertIn("[cache age]", err)

    def test_a_caller_that_said_it_itself_is_not_repeated(self):
        self.assertEqual(self.child(OLD, then="import _cache_age; _cache_age.clear()"),
                         (0, ""))

    def test_the_address_is_never_printed(self):
        _code, err = self.child(OLD + "?app_key=SECRET")
        self.assertIn("[cache age] 127.0.0.1:", err)
        self.assertNotIn("SECRET", err)
        self.assertNotIn("app_key", err)

    def test_the_line_gives_the_run_checker_no_failure_to_read(self):
        line = "\n".join(_cache_age.lines([("h.example", int(OLD), True)]))
        self.assertTrue(line)
        self.assertEqual(checked_run.observed(6, line), checked_run.observed(6, ""))

    def test_hosts_are_told_apart(self):
        said = _cache_age.lines([("a.example", int(OLD), True), ("b.example", 60, True)])
        self.assertEqual(len(said), 1)
        self.assertIn("a.example", said[0])
        self.assertIn("1 of 1", said[0])


class ARelativeDateCountsFromThePage(unittest.TestCase):
    """naydizdes, #2197: «2 hours ago» on a page 88.5 h old."""

    NOW = datetime.datetime(2026, 12, 10, 8, 29, tzinfo=datetime.timezone.utc)

    def setUp(self):
        kept = list(_cache_age._READS)
        self.addCleanup(lambda: _cache_age._READS.__setitem__(slice(None), kept))
        _cache_age.clear()

    def dated(self, age, cached, text):
        _cache_age._READS.append(("h.example", age, cached))
        row = {"posted_relative": text, "posted": None}
        return naydizdes.date_rows([row], _cache_age.produced(self.NOW))[0]

    def test_an_old_page_moves_the_date_back_by_its_age(self):
        r = self.dated(318526, True, "2 hours ago")
        self.assertEqual(r["posted_estimated"], "2026-12-06")
        self.assertEqual(r["posted_relative_as_of"], "2026-12-06T21:00+05:00")

    def test_a_page_from_the_origin_counts_from_now(self):
        self.assertEqual(self.dated(None, False, "2 days ago")["posted_estimated"], "2026-12-08")

    def test_an_unknown_age_emits_no_date_at_all(self):
        r = self.dated(None, True, "2 hours ago")
        self.assertEqual((r["posted_relative"], r["posted_estimated"], r["posted_relative_as_of"]),
                         (None, None, None))

    def test_the_last_page_read_is_the_one_that_counts(self):
        self.dated(318526, True, "2 hours ago")
        self.assertEqual(self.dated(0, True, "yesterday")["posted_estimated"], "2026-12-09")

    def test_an_estimate_is_never_given_as_the_date(self):
        self.assertIsNone(self.dated(None, False, "2 days ago")["posted"])

    def test_what_names_no_day_gives_none(self):
        for text in ("last week", "2 weeks ago", "", None, "ago"):
            self.assertIsNone(_cache_age.estimated_date(text, self.NOW), text)


if __name__ == "__main__":
    unittest.main()
