"""SJOB (#1951): a list refused in writing, read only under the user's own key. SYNTHETIC adverts, in the shapes the portal's own pages and code show."""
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _override  # noqa: E402
import _robots  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
RULES = {"api.sjob.gl": "User-agent: *\nDisallow: /\n", "www.sjob.gl": "User-agent: *\nDisallow:\n"}


def load():
    spec = importlib.util.spec_from_file_location("_t_sjob", os.path.join(SCRIPTS, "sjob.py"))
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
        _override.enabled = lambda board: (self.key and board == "sjob", f"boards.{board}.override_robots: true in /w/config.yml")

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


class SjobIsReadOnlyUnderTheUsersOwnKey(_Rules):
    HOME, API = "https://www.sjob.gl/", "https://api.sjob.gl/api/v1/article/*"
    SETTINGS = """<script>window.dachserData.push('tagboard', {
                id: '1',
                url: 'https://api.sjob.gl/api/v1/article/?orderBy=published&query=visibility_status:P%20AND%20published:[*%20NOW]',
                articleCount: '20',
                articleFetchCount: '200',
                siteId: '6',
                tagOptions: {
                    groups: [["undervisning","kontor og økonomi"],["sermersooq","andet"]]
                }
            });
    </script>"""

    def advert(self, ident, tags="job dk, kontor og økonomi, sermersooq", **over):
        return dict({"id": ident, "title": f"Arkivar {ident}", "published_url": f"/job-dk/arkivar/{ident}", "siteDomain": "https://www.sjob.gl", "tags": tags}, **over)

    def page(self, deadline="17. januar 2027", box=True):
        facts = ("<p><span>Stillingstype</span>:<span><strong> Arkivar</strong></span></p><p><span>Virksomhed</span>: <strong>Prøve A/S</strong></p>"
                 f"<p><span>Ansøgningsfrist</span>: {deadline}</p><p><span>Kontakt</span>: Prøve Person</p><p>proeve@example.gl</p>")
        return 200, ('<meta property="article:published_time" content="2026-12-01T12:00:00.000Z">'
                     + (f'<div id="factbox-content-9" class="fact">{facts}</div>' if box else ""))

    def site(self, rows, total=None, pages=None, api=None):
        answers = {self.HOME: (200, self.SETTINGS), self.API: api or (200, json.dumps({"totalCount": len(rows) if total is None else total, "result": rows}))}
        for x in rows:
            answers["https://www.sjob.gl" + str(x.get("published_url"))] = (pages or {}).get(x.get("id"), self.page())
        return answers

    def test_without_the_key_nothing_is_requested_and_the_reason_names_the_rule_and_the_key(self):
        self.key = False
        code, recs, err = self.run_list(self.site([self.advert(1)]))
        self.assertEqual((code, recs, self.sent), (7, [], []))
        for needed in ("refused in writing", "Disallow: /`", "boards.sjob.override_robots: true", "requested nothing"):
            self.assertIn(needed, err)

    def test_with_the_key_the_list_is_asked_once_as_the_page_asks_it_then_each_advert(self):
        code, recs, err = self.run_list(self.site([self.advert(1), self.advert(2)]))
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["1", "2"]), err)
        self.assertEqual([self.sent[0]] + self.sent[2:], [self.HOME, "https://www.sjob.gl/job-dk/arkivar/1", "https://www.sjob.gl/job-dk/arkivar/2"])
        self.assertEqual(self.sent[1], "https://api.sjob.gl/api/v1/article/?orderBy=published&query=visibility_status:P%20AND%20published:[*%20NOW]"
                         "%20AND%20(tag%3Aundervisning%20OR%20tag%3A%22kontor%20og%20%C3%B8konomi%22)%20AND%20(tag%3Asermersooq%20OR%20tag%3Aandet)"
                         "&fields=*,-bodytext,-ai_*,-bodytextHTML&limit=200&site_id=6")
        self.assertIn(_robots.CROSSED_MARK, err)
        self.assertIn("**2 emitted** of 2 advert(s) listed; the API states 2.", err)

    def test_the_record_reads_the_box_and_the_contact_never_leaves(self):
        _c, (r,), _e = self.run_list(self.site([self.advert(1)]))
        self.assertEqual((r["employer"], r["position"], r["closes"], r["posted"], r["region"], r["country"]),
                         ("Prøve A/S", "Arkivar", "2027-01-17", "2026-12-01", "sermersooq", "GL"))
        self.assertNotIn("Person", json.dumps(r))
        self.assertNotIn("proeve@", json.dumps(r))
        self.assertTrue(r["contacts_withheld"])

    def test_closed_and_old_adverts_are_counted_and_the_last_day_is_open(self):
        old = (200, '<meta property="article:published_time" content="2026-09-01T12:00:00.000Z">')
        pages = {1: self.page("9. december 2026"), 2: self.page("10. december 2026"), 3: old, 4: self.page(box=False)}
        _c, recs, err = self.run_list(self.site([self.advert(i) for i in (1, 2, 3, 4)], pages=pages))
        self.assertEqual([r["id"] for r in recs], ["2", "4"])
        self.assertIn("1 closed by their own deadline, 1 without a deadline and published before", err)
        self.assertIn("1 whose page has no «FAKTA» box", err)

    def test_a_tag_outside_greenland_s_municipalities_gives_no_country(self):
        _c, (r,), _e = self.run_list(self.site([self.advert(1, tags="job dk, andet")]))
        self.assertEqual((r["country"], r["region"]), (None, None))

    def test_an_answer_of_another_shape_stops_the_run_and_says_it_was_never_run(self):
        for api in ((200, "<html>verify</html>"), (200, '{"articles": []}'), (200, '{"result": [{"uid": 1}]}'), (500, "")):
            with self.subTest(api[1][:20]):
                code, recs, err = self.run_list(self.site([], api=api))
                self.assertEqual((code, recs), (6, []))
                self.assertIn("not the shape the page's own code reads", err)

    def test_a_refusal_stops_the_run_on_either_host(self):
        code, _r, err = self.run_list(self.site([], api=(403, "")))
        self.assertEqual((code, len(self.sent)), (7, 2))
        self.sent.clear()
        code, recs, err = self.run_list(self.site([self.advert(1), self.advert(2), self.advert(3)], pages={2: (429, "")}))
        self.assertEqual((code, [r["id"] for r in recs]), (6, ["1"]))
        self.assertNotIn("https://www.sjob.gl/job-dk/arkivar/3", self.sent)

    def test_a_longer_list_than_the_one_answered_is_a_partial_run(self):
        code, _r, err = self.run_list(self.site([self.advert(1)], total=240))
        self.assertEqual(code, 6)
        self.assertIn("the API states 240, 239 more than it listed", err)

    def test_missing_settings_or_an_address_elsewhere_never_ask_the_list(self):
        for page in ("<html></html>", self.SETTINGS.replace("api.sjob.gl", "api.elsewhere.example")):
            self.sent.clear()
            self.assertEqual(self.run_list({self.HOME: (200, page)})[0], 6)
            self.assertEqual(self.sent, [self.HOME])

    def test_the_gate_opens_the_front_page_the_list_and_adverts_only(self):
        for no in ("https://www.sjob.gl/annoncer", "https://www.sjob.gl/?query=x", "https://api.sjob.gl/article?query=id:1"):
            with self.subTest(no), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                self.mod.gate(no)
            self.assertEqual(e.exception.code, 7)


if __name__ == "__main__":
    unittest.main()
