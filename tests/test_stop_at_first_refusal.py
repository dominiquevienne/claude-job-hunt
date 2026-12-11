"""The first silence, 403 or 429 stops the requests to a host, in the opener every adapter uses (#2327).

The server is on this machine: the real opener is exercised, and nothing leaves."""
import _offline  # noqa: F401 — first: no test leaves the machine

import ast
import contextlib
import http.client
import http.server
import importlib.util
import io
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
import unittest.mock
import urllib.error
import urllib.parse
import urllib.request

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import checked_run  # noqa: E402

# A copy of its own: another bench of the suite leaves a stub in the place of `_gated.urlopen`.
_spec = importlib.util.spec_from_file_location("_gated_alone", os.path.join(SCRIPTS, "_gated.py"))
_gated = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_gated)


CLIENTS = {"requests", "httpx", "aiohttp", "urllib3", "pycurl", "ftplib", "telnetlib", "http3", "websocket", "websockets"}
SENDERS = {"urlopen", "urlretrieve", "build_opener", "install_opener", "OpenerDirector", "URLopener", "FancyURLopener", "HTTPConnection",
           "HTTPSConnection", "create_connection", "open_connection"}


def ways_past(source):
    """The lines of a script that could send a request without the common opener, read in its syntax tree and not in its text."""
    out, stopping = [], set()
    tree = ast.parse(source)

    def dotted(n):
        return f"{dotted(n.value)}.{n.attr}" if isinstance(n, ast.Attribute) else n.id if isinstance(n, ast.Name) else "?"
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and dotted(n.func) == "urllib.request.build_opener" and any(
                isinstance(x, ast.Starred) and isinstance(x.value, ast.Call) and dotted(x.value.func) == "_gated.stop_handlers" for x in n.args):
            stopping.add(id(n.func))
    for n in ast.walk(tree):
        why = None
        if isinstance(n, ast.Import):
            why = next((x.name for x in n.names if x.name.split(".")[0] in CLIENTS or (x.asname and x.name in ("urllib.request", "http.client", "socket"))), None)
        elif isinstance(n, ast.ImportFrom):
            names = {x.name for x in n.names}
            if (n.module or "").split(".")[0] in CLIENTS or (n.module in ("urllib.request", "http.client", "socket", "_gated") and names & (SENDERS - {"urlopen"} | {"*", "socket"})) \
                    or (n.module == "urllib.request" and "urlopen" in names) or (n.module == "urllib" and "request" in names) or (n.module == "http" and "client" in names):
                why = f"from {n.module}"
        elif isinstance(n, ast.Attribute):
            name = dotted(n)
            if n.attr in SENDERS and name != "_gated.urlopen" and id(n) not in stopping:
                why = name
            elif name in ("socket.socket", "os.system", "os.popen") or (name.startswith("_gated._") and "urlopen" in name):
                why = name
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.split(".")[0] in CLIENTS | {"curl", "wget"}:
            why = None if not any(isinstance(c, ast.Call) and any(n in ast.walk(x) for x in c.args) and re.search(
                r"subprocess|import", dotted(c.func)) for c in ast.walk(tree)) else n.value
        if why:
            out.append((n.lineno, why))
    return out


class Host:
    """A server that answers each path by the code it names (`/403/x`), closes on `/cut/` and counts what reaches it."""

    def __enter__(self):
        seen = self.seen = []

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                seen.append(self.path)
                what = urllib.parse.urlsplit(self.path).path.split("/")[1]      # a proxied request carries the whole address
                if what == "cut" or (what == "cutonce" and seen.count(self.path) == 1):
                    self.connection.close()
                    return
                if what == "slow" or (what == "slowonce" and seen.count(self.path) == 1):
                    threading.Event().wait(0.6)      # not `time.sleep`: another bench of the suite leaves a stub there
                    return
                what = "200" if what in ("slowonce", "cutonce") else what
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
        self.waits = []
        self.addCleanup(setattr, _gated, "_sleep", _gated._sleep)
        _gated._sleep = self.waits.append

    def tearDown(self):
        _gated._STOPPED.clear()
        _gated._STOPPED.update(self._was)

    def ask(self, host, *paths, opener=None, timeout=5):
        """What the caller receives for each path: a code, or the name of the failure."""
        got, err = [], io.StringIO()
        with contextlib.redirect_stderr(err):
            for p in paths:
                try:
                    u = f"http://{host.name}{p}"
                    with (opener.open(u, timeout=timeout) if opener else _gated.urlopen(u, timeout=timeout, allow=lambda h, q: {"allowed": True})) as r:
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
                self.assertEqual((_gated.partial(), self.waits), ([f"PARTIAL RUN — {h.name}: HTTP {code} on http://{h.name}/{code}/b. 2 later request(s) to this "
                                  "host were not sent: what was not read is NOT READ, neither absent nor zero."], []))
                _gated.go_on(h.name)
                self.assertEqual(_gated.partial(), [])

    def test_a_silence_stops_and_stays_a_network_failure(self):
        with Host() as h:
            got, _err = self.ask(h, "/200/a", "/cut/b", "/200/c")
            self.assertEqual((got, h.seen, self.waits), ([200, "silence", "silence"], ["/200/a", "/cut/b", "/cut/b"], [10.0]))
            self.assertIn("no answer, asked twice (", _gated.partial()[0])

    def test_a_connection_cut_once_is_asked_again_and_the_list_goes_on(self):
        with Host() as h:
            got, err = self.ask(h, "/200/a", "/cutonce/b", "/200/c")
            self.assertEqual((got, len(h.seen), self.waits, _gated.partial()), ([200, 200, 200], 4, [10.0], []))
            self.assertIsNone(checked_run.observed(0, err).get("error"))

    def test_a_connection_refused_stops_at_once(self):
        with Host() as h:
            pass                            # closed: nothing listens on its port any more
        self.assertEqual((self.ask(h, "/200/a", "/200/b")[0], self.waits), (["silence", "silence"], []))
        self.assertIn("no answer (", _gated.partial()[0])

    def test_which_failures_may_pass(self):
        U = urllib.error.URLError
        for e in (ssl.SSLEOFError(8, "x"), U(ssl.SSLError(1, "[SSL: UNEXPECTED_EOF_WHILE_READING] x")), U(ConnectionResetError()), socket.timeout(),
                  U(TimeoutError()), http.client.RemoteDisconnected("x")):
            self.assertTrue(_gated._passing(e), repr(e))
        for e in (U(ssl.SSLCertVerificationError(1, "x")), U(ConnectionRefusedError()), U(socket.gaierror(8, "x")), U("text"), U(ssl.SSLError(1, "handshake failure"))):
            self.assertFalse(_gated._passing(e), repr(e))

    def test_behind_a_proxy_the_host_asked_is_stopped_and_not_the_proxy(self):
        with Host() as proxy:
            o = urllib.request.build_opener(urllib.request.ProxyHandler({"http": f"http://{proxy.name}"}), *_gated.stop_handlers())
            got = []
            for u in ("http://a.example/403/x", "http://a.example/200/y", "http://b.example/200/z"):
                try:
                    with o.open(u, timeout=5) as r:
                        got.append(r.status)
                except urllib.error.HTTPError as e:
                    got.append(e.code)
            self.assertEqual((got, proxy.seen), ([403, 403, 200], ["http://a.example/403/x", "http://b.example/200/z"]))
            self.assertIn("a.example: HTTP 403 on http://a.example/403/x", _gated.partial()[0])

    def test_a_delay_that_runs_out_is_asked_once_more_and_the_list_goes_on(self):
        with Host() as h:
            got, err = self.ask(h, "/slowonce/a", "/200/b", timeout=0.2)
            self.assertEqual((got, h.seen, self.waits, _gated.partial()), ([200, 200], ["/slowonce/a", "/slowonce/a", "/200/b"], [10.0], []))
            self.assertIn("[slow]", err)
            self.assertIsNone(checked_run.observed(0, err).get("error"), "a run that recovered is not read as a failure")

    def test_a_second_delay_that_runs_out_stops_the_host(self):
        with Host() as h:
            got, _err = self.ask(h, "/slow/a", "/200/b", timeout=0.2)
            self.assertEqual((got, h.seen, self.waits), (["silence", "silence"], ["/slow/a", "/slow/a"], [10.0]))
            self.assertIn("asked twice", _gated.partial()[0])

    def test_the_wait_is_never_shorter_than_the_delay_the_host_wrote(self):
        _gated._robots._CACHE[("slow.example", _gated._robots._FETCH)] = {"body": "User-agent: *\nCrawl-delay: 30\n"}
        try:
            self.assertEqual((_gated._wait("slow.example"), _gated._wait("unknown.example")), (30.0, 10.0))
        finally:
            del _gated._robots._CACHE[("slow.example", _gated._robots._FETCH)]

    def test_the_page_is_named_without_what_could_be_a_key(self):
        self.assertEqual(_gated._page("https://u:p@x.example/list?page=12&app_key=s3cret&id=123456789"), "https://x.example/list?page=12&app_key=…&id=…")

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
            self.assertEqual((self.ask(h, "/cut/b", "/200/c", opener=o)[0], len(h.seen)), (["silence", "silence"], 2))

    def test_no_script_sends_a_request_past_the_common_opener(self):
        """What covers the lists that could not be replayed page by page (#2327): the stop stands in one opener, and nothing goes round it."""
        past, read = {}, 0
        for f in sorted(os.listdir(SCRIPTS)):
            if f.endswith(".py") and f != "_gated.py":
                read += 1
                with open(os.path.join(SCRIPTS, f), encoding="utf-8") as fh:
                    found = ways_past(fh.read())
                if found:
                    past[f] = found
        self.assertGreater(read, 600)
        self.assertEqual({f: [why for _, why in found] for f, found in past.items()}, {
            "_robots.py": ["urllib.request.urlopen"],           # the rules file alone, before the first page, with its own three attempts
            "stepstone.py": ["socket.create_connection"]})      # one connection that asks for nothing, to name a silence (#1143)

    def test_each_way_past_the_opener_is_seen(self):
        for code in ("import urllib.request\nr = urllib.request.urlopen(q)", "import urllib.request\ndef f(q): return urllib.request.urlopen(q)",
                     "import urllib.request\nsend = urllib.request.urlopen", "from urllib.request import urlopen", "from urllib.request import Request, urlopen as u",
                     "import urllib.request as r", "from urllib import request", "import urllib.request\nurllib.request.urlretrieve(u, p)",
                     "import urllib.request\no = urllib.request.build_opener(H)", "import urllib.request\no = urllib.request.OpenerDirector()",
                     "import http.client\nc = http.client.HTTPSConnection(h)", "from http.client import HTTPSConnection", "import socket\ns = socket.create_connection(a)",
                     "import requests", "from httpx import get", "import os\nos.system(c)", "import subprocess\nsubprocess.run(['curl', u])",
                     "import _gated\n_gated._urlopen(q)", "f = __import__('requests')", "import importlib\nimportlib.import_module('urllib3')"):
            with self.subTest(code):
                self.assertTrue(ways_past(code))
        for code in ("import _gated\nr = _gated.urlopen(q)", "import urllib.request\nimport _gated\no = urllib.request.build_opener(N, *_gated.stop_handlers())",
                     "import http.client\ntry: f()\nexcept http.client.IncompleteRead: pass", "import socket\ntry: f()\nexcept socket.timeout: pass",
                     "import urllib.request\nq = urllib.request.Request(u)", "import _gated\no = _gated.gated_opener()", "x = 'curl'", "def urlopen_of(x): return x"):
            with self.subTest(code):
                self.assertEqual(ways_past(code), [])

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


class TheRunIsSaidPartialUpToTheReport(unittest.TestCase):
    """The real chain: a child process, `checked_run.run`, the log, and the command the scan report pastes."""

    CHILD = '''import json, sys, urllib.error
sys.path.insert(0, {scripts!r})
import _gated
_gated._sleep = lambda s: None
_gated._robots.allowed = lambda h, p, *a, **k: {{"allowed": True}}
RUN_CONTRACT = {{"fields": ("title",), "sweep": ("list",)}}
n = 0
for p in {paths!r}:
    try:
        _gated.urlopen("http://{host}" + p, timeout=5).read()
        n += 1
        print(json.dumps({{"title": "Nurse"}})) if {emits!r} else None
    except urllib.error.HTTPError:
        pass
    except OSError:
        pass
print({said!r}.format(n=n), file=sys.stderr)
'''

    def through(self, *paths, emits=True, said="[fake] {{n}} of the 90 adverts the site states."):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        log, err = os.path.join(tmp, "board-health", "runs.jsonl"), io.StringIO()
        with Host() as h:
            with open(os.path.join(tmp, "fake.py"), "w", encoding="utf-8") as fh:
                fh.write(self.CHILD.format(scripts=SCRIPTS, paths=paths, host=h.name, emits=emits, said=said.replace("{{", "{").replace("}}", "}")))
            code = checked_run.run(os.path.join(tmp, "fake.py"), ["list"], log=log, out=io.StringIO(), err=err)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            checked_run.main(["--log", log, "disclaimers", "--since", "2026-01-01"])
        return code, err.getvalue(), out.getvalue(), checked_run.entries(log)[-1], h.name

    def test_a_list_cut_by_a_refusal_with_exit_0_is_partial_everywhere(self):
        code, err, report, entry, host = self.through("/200/1", "/200/2", "/429/3", "/200/4", "/200/5")
        self.assertEqual((code, entry["class"], entry["verified"], entry["records"]), (12, "access_refused", False, 2))
        self.assertNotIn("held", err)
        self.assertIn("PARTIAL fake: this run was cut short, 2 record(s)", err)
        for word in ("IN PART only", "**fake**", f"{host}: HTTP 429 on http://{host}/429/3", "2 later request(s)", "2 record(s) emitted", "2 of the 90 adverts"):
            self.assertIn(word, report)

    def test_a_cut_list_that_found_nothing_open_is_not_called_empty(self):
        code, err, report, entry, _ = self.through("/200/1", "/403/2", "/200/3", emits=False, said="[fake] 0 open today among the 12 read.")
        self.assertEqual((code, entry["class"]), (12, "access_refused"))
        self.assertNotIn("nothing open", err)
        self.assertIn("The adapter states no total", report)

    def test_a_silence_is_partial_too(self):
        code, _, report, entry, _ = self.through("/200/1", "/cut/2")
        self.assertIn("partial", entry)
        self.assertNotEqual(code, 0)
        self.assertIn("no answer", report)

    def test_a_list_read_whole_says_nothing_of_it(self):
        code, err, report, entry, _ = self.through("/200/1", "/404/2", "/200/3")
        self.assertEqual((code, entry["verified"], "partial" in entry), (0, True, False))
        self.assertNotIn("IN PART", report)



class StepstoneNamesASilence(unittest.TestCase):
    """Its own retry and its one connection were written before the common stop: the fact observed must survive it."""

    def got(self, failure, stopped):
        m = importlib.import_module("stepstone")
        sess, asked, probed, err, waits = m.Session("stepstone-de", delay=0), [], [], io.StringIO(), []

        def urlopen(req, timeout=None):
            asked.append(req.full_url)
            raise urllib.error.URLError(failure if len(asked) == 1 else "not sent: this host did not answer an earlier request of this run")
        patch = unittest.mock.patch
        with patch.object(m, "_robots_gate", lambda *a: None), patch.object(m._gated, "urlopen", urlopen), patch.object(m._gated, "stopped", lambda h: stopped), \
                patch.object(m, "connection_probe", lambda h: (probed.append(h), (True, None))[1]), patch.object(m.time, "sleep", waits.append), contextlib.redirect_stderr(err):
            self.assertIsNone(sess.get("/jobs/python"))
        return len(asked), probed, sess.unanswered, [w for w in waits if w >= 15], err.getvalue()

    def test_a_silence_is_still_told_from_a_host_out_of_reach(self):
        asked, probed, unanswered, waits, err = self.got(TimeoutError("timed out"), "no answer, asked twice")
        self.assertEqual((asked, probed, unanswered, waits), (1, ["www.stepstone.de"], True, []))
        self.assertIn("reads nothing back to us", err)

    def test_a_refused_connection_is_named_and_not_probed(self):
        asked, probed, unanswered, waits, err = self.got(ConnectionRefusedError("refused"), "no answer")
        self.assertEqual((asked, probed, unanswered, waits), (1, [], False, []))
        self.assertIn("the connection was refused", err)
        self.assertNotIn("on the retry", err)

    def test_a_body_cut_short_stops_no_host_and_is_asked_once_more(self):
        self.assertEqual(self.got(ConnectionResetError("cut"), None)[0], 2)


class ThroughAChildProcess(unittest.TestCase):
    """A script that sends its requests through a child keeps the child's stderr: the line of a cut run must still reach the caller."""
    LINE = "PARTIAL RUN — fake.example: HTTP 429 on https://fake.example/list?page=2. 0 later request(s)"

    def ran(self, code, stdout=""):
        return lambda *a, **k: subprocess.CompletedProcess(a, code, stdout, "[fake] one\n" + self.LINE + "\n")

    def said(self, fn, code, stdout=""):
        err = io.StringIO()
        with unittest.mock.patch.object(subprocess, "run", self.ran(code, stdout)), contextlib.redirect_stderr(err):
            out = fn()
        return out, err.getvalue().splitlines()

    def test_the_five_that_fetch_each_page_in_a_child_repeat_its_line(self):
        for name in ("dom767", "jobtoday", "lesjeudis", "ntchito", "onlinejobmw"):
            with self.subTest(name):
                m = importlib.import_module(name)
                with unittest.mock.patch.object(m, "gate", lambda url: None), unittest.mock.patch("time.sleep", lambda s: None):
                    (body, _), err = self.said(lambda: m.fetch("https://fake.example/list?page=2"), 1)
                self.assertIsNone(body)
                self.assertEqual(err, [self.LINE])      # its own line, at the start: `checked_run.py` reads it there

    def test_a_child_cut_short_that_exits_0_is_repeated_and_its_rows_are_kept(self):
        child = importlib.import_module("_child")
        out, err = self.said(lambda: child.run(["x"], self.fail, "fake"), 0, "{}\n")
        self.assertEqual((out, err), ("{}\n", [self.LINE]))

    def test_a_list_cut_on_its_second_page_by_a_child_exits_0_and_is_not_verified(self):
        m = importlib.import_module("onlinejobmw")
        pages = [[{"id": 1, "slug": m.JOB_SLUGS[0], "name": "Jobs", "count": 150}], [{"id": i, "job-category": [1]} for i in range(m.PER_PAGE)]]

        def child(cmd, **k):
            if pages:
                with open(cmd[-1], "w", encoding="utf-8") as fh:
                    json.dump(pages.pop(0), fh)
                return subprocess.CompletedProcess(cmd, 0, "", "")
            with open(cmd[-1] + ".provenance.json", "w", encoding="utf-8") as fh:
                json.dump({"status": 429}, fh)
            return subprocess.CompletedProcess(cmd, 6, "", self.LINE + "\n")
        err, out = io.StringIO(), io.StringIO()
        patch = unittest.mock.patch
        with patch.object(m, "gate", lambda url: None), patch("time.sleep", lambda s: None), patch.object(subprocess, "run", child), \
                patch.object(m, "row", lambda r, t: {"id": r["id"]}), patch.object(sys, "argv", ["onlinejobmw.py", "list"]), \
                contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
            code = m.main()
        self.assertEqual((code, len(out.getvalue().splitlines())), (0, m.PER_PAGE))
        self.assertEqual(checked_run.partial(err.getvalue()), [self.LINE])

    def test_every_script_that_runs_another_repeats_its_line(self):
        text = {}
        for n in os.listdir(SCRIPTS):
            if n.endswith(".py"):
                with open(os.path.join(SCRIPTS, n), encoding="utf-8") as fh:
                    text[n] = fh.read()
        runs = {n for n, s in text.items() if re.search(r"(?m)^[^#`\n]*subprocess\.(?:run|Popen|check_\w+)\(", s)}
        self.assertGreaterEqual(len(runs), 8)
        self.assertEqual({n for n in runs if "_gated.relay(" not in text[n]}, {"checked_run.py"})      # it passes the whole stderr on


if __name__ == "__main__":
    unittest.main()
