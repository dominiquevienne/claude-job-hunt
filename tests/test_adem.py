"""ADEM JobBoard (#1423): a list refused in writing, read only under the user's own key. SYNTHETIC answers, in the shape the page's own code reads."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import html
import importlib.util
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _override  # noqa: E402
import _robots  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
RULES = {"adem.public.lu": "User-agent: *\nDisallow: /*?*\nAllow: /*?b=*\nDisallow: /*?b=*&*\n"}


def load():
    spec = importlib.util.spec_from_file_location("_t_adem", os.path.join(SCRIPTS, "adem.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Rules(unittest.TestCase):
    """The real `_robots.allowed()`, on the rules as read; the user's key is `self.key`. Nothing is fetched."""

    def setUp(self):
        self.key, self.sent = True, []
        saved = (_robots._fetch, _override.enabled)
        _robots._fetch = lambda host: {"state": "read", "body": RULES.get(host, "User-agent: *\nDisallow:\n"), "final": host, "status": 200,
                                       "bytes": 1, "attempts": 1, "read_at": "2026-12-10T08:00:00Z"}
        _override.enabled = lambda board: (self.key and board == "adem", f"boards.{board}.override_robots: true in /w/config.yml")

        def restore():
            _robots._fetch, _override.enabled = saved
            self.clear()
        self.addCleanup(restore)
        self.clear()
        self.mod = load()

    def clear(self):
        _robots._BANNERED.clear()
        for store in (_robots._CACHE, _robots._ALIAS):
            for k in [k for k in store if any(h in str(k) for h in RULES)]:
                del store[k]

    def run_list(self, answers, **over):
        """`answers` maps a URL's beginning to `(code, body)`; every URL passes the real gate first, as `fetch` does."""
        def get(url, accept=None):
            self.mod.gate(url)
            self.sent.append(url)
            return next(v for k, v in answers.items() if url == k or (k.endswith("*") and url.startswith(k[:-1])))
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.cmd_list(argparse.Namespace(**dict({"limit": None, "max_age": 60}, **over)), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue()


class AdemIsReadOnlyUnderTheUsersOwnKey(_Rules):
    PAGE = "https://adem.public.lu/en/jobboard.html"
    LIST = "https://adem.public.lu/ctie/jobboard?id=L2Nvbg"

    def page(self, endpoint="/ctie/jobboard?id=L2Nvbg"):
        return 200, '<div class="cmp-jobboard" data-config="' + html.escape(json.dumps({"endpoint": endpoint, "itemsPerPage": 20})) + '"></div>'

    def item(self, ref, **over):
        return dict({"ref": str(ref), "title": "Aide-soignant (m/f) à Esch", "offerType": "Candidature directe", "employer": "Société Synthétique",
                     "commune": "Esch", "canton": "Esch-sur-Alzette", "domain": "Santé", "contract": "CDI", "duration": "Indéterminée",
                     "time": "Temps plein", "hours": 40, "languages": ["français", "allemand"], "publicationDate": "2026-12-01"}, **over)

    def stream(self, *items, total=None, tail=""):
        lines = [{"type": "meta", "total": len(items) if total is None else total}, {"type": "items", "items": list(items)}]
        return 200, "\n".join(map(json.dumps, lines)) + "\n" + tail

    def site(self, answer):
        return {self.PAGE: self.page(), self.LIST: answer}

    def test_without_the_key_nothing_is_requested_and_the_reason_names_the_rule_and_the_key(self):
        self.key = False
        code, recs, err = self.run_list(self.site(self.stream(self.item(1))))
        self.assertEqual((code, recs, self.sent), (7, [], []))
        for needed in ("refused in writing", "/*?*", "boards.adem.override_robots: true", "requested nothing"):
            self.assertIn(needed, err)

    def test_with_the_key_the_page_then_its_own_list_are_read_and_the_crossing_is_said(self):
        code, recs, err = self.run_list(self.site(self.stream(self.item(101), self.item(102))))
        self.assertEqual((code, self.sent, [r["id"] for r in recs]), (0, [self.PAGE, self.LIST], ["101", "102"]), err)
        self.assertIn(_robots.CROSSED_MARK, err)
        self.assertIn("**2 emitted** of 2 advert(s) in one answer; the site states 2.", err)

    def test_the_record_is_the_list_s_and_its_address_the_component_s(self):
        _c, (r,), _e = self.run_list(self.site(self.stream(self.item(101, employer="", hours=0))))
        self.assertEqual(r["url"], "https://adem.public.lu/en/jobboard/offre/aide-soignant-m-f-a-esch-101.html")
        self.assertEqual((r["country"], r["place"], r["posted"], r["employer"], r["hours"]), ("LU", "Esch", "2026-12-01", None, None))
        self.assertEqual(self.mod.advert_url("7", "Œuvre " + "x" * 90), "https://adem.public.lu/en/jobboard/offre/oeuvre-" + "x" * 73 + "-7.html")

    def test_an_old_advert_is_counted_and_a_canton_elsewhere_has_no_country(self):
        _c, recs, err = self.run_list(self.site(self.stream(self.item(1, publicationDate="2026-10-10"), self.item(2, canton="Trier"))))
        self.assertEqual([(r["id"], r["country"]) for r in recs], [("2", None)])
        self.assertIn("1 published before 2026-10-11", err)
        self.assertIn("1 without a Luxembourg canton", err)

    def test_an_answer_of_another_shape_stops_the_run_and_says_it_was_never_run(self):
        for answer in ((200, "<html>verify</html>"), (200, '{"offers": []}'), self.stream({"reference": "1", "label": "x"}), (500, "")):
            with self.subTest(answer[1][:20]):
                code, recs, err = self.run_list(self.site(answer))
                self.assertEqual((code, recs), (6, []))
                self.assertIn("not the shape the page's own code reads", err)

    def test_a_refusal_stops_without_a_second_request(self):
        for status in (403, 429):
            self.sent.clear()
            code, _r, err = self.run_list(self.site((status, "")))
            self.assertEqual((code, len(self.sent)), (7, 2))
            self.assertIn("no retry", err)

    def test_fewer_adverts_than_stated_or_a_broken_line_is_a_partial_run(self):
        self.assertEqual(self.run_list(self.site(self.stream(self.item(1), total=9)))[0], 6)
        code, recs, err = self.run_list(self.site(self.stream(self.item(1), tail='{"type":"it')))
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("1 line(s) unread", err)

    def test_a_page_without_its_endpoint_never_asks_the_list(self):
        for endpoint in ("https://elsewhere.example/ctie/jobboard?id=x", "/ctie/other?id=x"):
            self.sent.clear()
            answers = {self.PAGE: self.page(endpoint)}
            self.assertEqual(self.run_list(answers)[0], 6)
            self.assertEqual(self.sent, [self.PAGE])

    def test_the_gate_opens_the_page_and_the_list_only(self):
        for no in ("https://adem.public.lu/ctie/jobboard/offer?id=x", "https://adem.public.lu/ctie/jobboard/search?id=x", "https://adem.public.lu/fr.html"):
            with self.subTest(no), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                self.mod.gate(no)
            self.assertEqual(e.exception.code, 7)


if __name__ == "__main__":
    unittest.main()
