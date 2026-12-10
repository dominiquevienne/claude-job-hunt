"""The first silence, 403 or 429 stops the requests to a host, in the opener every adapter uses (#2327).

The server is on this machine: the real opener is exercised, and nothing leaves."""
import contextlib
import http.server
import importlib.util
import io
import os
import re
import sys
import threading
import unittest
import urllib.error
import urllib.request

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

# A copy of its own: another bench of the suite leaves a stub in the place of `_gated.urlopen`.
_spec = importlib.util.spec_from_file_location("_gated_alone", os.path.join(SCRIPTS, "_gated.py"))
_gated = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_gated)


class Host:
    """A server that answers each path by the code it names (`/403/x`), closes on `/cut/` and counts what reaches it."""

    def __enter__(self):
        seen = self.seen = []

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                seen.append(self.path)
                what = self.path.split("/")[1]
                if what == "cut":
                    self.connection.close()
                    return
                body = b"ok"
                self.send_response(int(what))
                self.send_header("Content-Length", str(len(body)))
                if what == "302":
                    self.send_header("Location", "/403/moved")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass
        self.s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.name = f"127.0.0.1:{self.s.server_port}"
        return self

    def __exit__(self, *a):
        self.s.shutdown()
        self.s.server_close()


class TheFirstRefusalStopsTheHost(unittest.TestCase):
    def setUp(self):
        self._was = dict(_gated._STOPPED)
        _gated._STOPPED.clear()

    def tearDown(self):
        _gated._STOPPED.clear()
        _gated._STOPPED.update(self._was)

    def ask(self, host, *paths, opener=None):
        """What the caller receives for each path: a code, or the name of the failure."""
        got, err = [], io.StringIO()
        with contextlib.redirect_stderr(err):
            for p in paths:
                try:
                    u = f"http://{host.name}{p}"
                    with (opener.open(u, timeout=5) if opener else _gated.urlopen(u, timeout=5, allow=lambda h, q: {"allowed": True})) as r:
                        got.append(r.status)
                except urllib.error.HTTPError as e:
                    got.append(e.code)
                except (urllib.error.URLError, OSError):
                    got.append("silence")
        return got, err.getvalue()

    def test_a_403_and_a_429_stop_and_the_caller_gets_the_same_code(self):
        for code in (403, 429):
            with Host() as h:
                got, err = self.ask(h, "/200/a", f"/{code}/b", "/200/c", "/200/d")
                self.assertEqual((got, len(h.seen)), ([200, code, code, code], 2), code)
                self.assertEqual(err.count(f"[stop] {h.name}: HTTP {code}"), 1)
                self.assertEqual(_gated.stopped(h.name), code)

    def test_a_silence_stops_and_stays_a_network_failure(self):
        with Host() as h:
            got, err = self.ask(h, "/200/a", "/cut/b", "/200/c")
            self.assertEqual((got, len(h.seen)), ([200, "silence", "silence"], 2))
            self.assertIn("no answer", err)

    def test_an_opener_with_cookies_stops_too(self):
        with Host() as h:
            o = _gated.gated_opener(None, urllib.request.HTTPCookieProcessor())
            self.assertEqual((self.ask(h, "/403/a", "/200/b", opener=o)[0], len(h.seen)), ([403, 403], 1))
            self.assertEqual((self.ask(h, "/200/c")[0], len(h.seen)), ([403], 1), "another opener of the same run knows it")

    def test_a_script_that_follows_no_redirect_stops_too(self):
        with Host() as h:
            o = urllib.request.build_opener(*_gated.stop_handlers())
            self.assertEqual((self.ask(h, "/200/a", "/429/b", "/200/c", opener=o)[0], len(h.seen)), ([200, 429, 429], 2))
        with Host() as h:
            o = urllib.request.build_opener(*_gated.stop_handlers())
            self.assertEqual((self.ask(h, "/cut/b", "/200/c", opener=o)[0], len(h.seen)), (["silence", "silence"], 1))

    def test_no_script_builds_an_opener_without_the_stop(self):
        bare = []
        for f in sorted(os.listdir(SCRIPTS)):
            if f.endswith(".py") and not f.startswith("_"):
                with open(os.path.join(SCRIPTS, f), encoding="utf-8") as fh:
                    s = fh.read()
                if s.count("urllib.request.build_opener(") != s.count("*_gated.stop_handlers())") or re.search(r"= ?urllib\.request\.urlopen\(|with urllib\.request\.urlopen\(", s):
                    bare.append(f)
        self.assertEqual(bare, [])

    def test_a_refusal_behind_a_redirect_counts(self):
        with Host() as h:
            self.assertEqual((self.ask(h, "/302/a", "/200/b")[0], h.seen), ([403, 403], ["/302/a", "/403/moved"]))

    def test_a_missing_page_or_a_server_error_stops_nothing(self):
        with Host() as h:
            self.assertEqual((self.ask(h, "/404/a", "/410/b", "/500/c", "/200/d")[0], len(h.seen)), ([404, 410, 500, 200], 4))

    def test_another_host_is_not_touched_and_go_on_asks_again(self):
        with Host() as h, Host() as other:
            self.ask(h, "/403/a")
            self.assertEqual(self.ask(other, "/200/a")[0], [200])
            _gated.go_on(h.name)
            self.assertEqual((self.ask(h, "/200/b")[0], len(h.seen)), ([200], 2))

    def test_only_two_scripts_ask_again_and_each_says_why(self):
        """`go_on` undoes the rule: a third use is a decision, written here with its reason."""
        uses = {}
        for f in sorted(os.listdir(SCRIPTS)):
            if f.endswith(".py") and f != "_gated.py":
                with open(os.path.join(SCRIPTS, f), encoding="utf-8") as fh:
                    n = fh.read().count("go_on(")
                if n:
                    uses[f] = n
        self.assertEqual(uses, {"optius.py": 1,       # one request more, after the `Retry-After` the host asked for
                                "umantis.py": 1})     # its 403 is the ordinary answer for one closed advert


if __name__ == "__main__":
    unittest.main()
