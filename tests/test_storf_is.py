"""Störf.is (#2042): an aggregator read from the data its served pages carry."""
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

TODAY = datetime.date(2026, 12, 10)
UUID = "x-0f0e0d0c-1111-2222-3333-444455556666"


class StorfIsIsReadFromItsServedPagesAndNamesEachSource(unittest.TestCase):
    """The shapes are those read LIVE on 2026-12-10; the adverts are SYNTHETIC, contacts included."""

    def _mod(self, rules=True):
        spec = importlib.util.spec_from_file_location("_t2042", os.path.join(SCRIPTS, "storf_is.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.asked = []
        mod.robots_allowed = lambda host, path, agents=None: (
            self.asked.append((host, path, agents)) or {"allowed": rules, "reason": "synthetic rules"})
        return mod

    def ad(self, ident, **over):
        return dict({"id": ident, "title": f"Starf {ident}", "company": {"name": "Heilbrigð\xadis\xadstofnun"}, "url": f"https://jobs.example.is/{ident}",
                     "applyUrl": None, "applyEmail": None, "seoUrl": f"starf-{ident}", "area": "Norðurland", "town": "Akureyri",
                     "createdAt": "2026-12-01T10:00:00.000Z", "expires": "2026-12-20T00:00:00.000Z",
                     "categories": [{"name": "Kennsla"}], "description": "SYNTHETIC: hringið í Prufu Persónu, 555 0000"}, **over)

    def page(self, obj):
        """The page's own scripts, the value cut across two of them as the site does."""
        st = "1:" + json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        half = len(st) // 2
        return "<html>" + "".join("<script>self.__next_f.push(" + json.dumps([1, s], separators=(",", ":")) + ")</script>" for s in (st[:half], st[half:])) + "</html>"

    def home(self, newest, total, boosted=()):
        return self.page({"initialBoostedListings": {"items": list(boosted), "total": len(boosted)},
                          "initialListings": {"items": newest, "total": total}})

    def site(self, newest, total, pages, boosted=()):
        sitemap = "".join(f"<loc>https://www.storf.is{p}</loc>" for p in list(pages) + ["/go/x", "/fyrirtaeki/auglysing", "/starf/y"])
        self.sent = []

        def get(url):
            path = url[len("https://www.storf.is"):]
            self.sent.append(path)
            if path == "/":
                return 200, self.home(newest, total, boosted)
            if path == "/sitemap.xml":
                return 200, sitemap
            got = pages[path]
            return got if isinstance(got, tuple) else (200, self.page({"pages": [got]}))
        return get

    def run_list(self, get, mod=None, **over):
        mod = mod or self._mod()
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(**dict({"limit": None, "max_age": 60}, **over)), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue()

    def test_every_category_and_region_page_is_read_and_each_advert_leaves_once(self):
        a, b, c, d = (self.ad(i) for i in (1, 2, 3, 4))
        code, recs, err = self.run_list(self.site([a], 3, {"/flokkur/kennsla": [a, b], "/landssvaedi/nordurland": [b, c]}, boosted=[d]))
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["4", "1", "2", "3"]), err)
        self.assertEqual(self.sent, ["/", "/sitemap.xml", "/flokkur/kennsla", "/landssvaedi/nordurland"])
        self.assertIn("**4 emitted** over 3 page(s)", err)
        self.assertIn("the site states 4. ", err)
        self.assertIn("2 repeat(s) met again", err)

    def test_adverts_the_pages_do_not_hold_are_a_stated_gap_and_not_a_full_run(self):
        code, _recs, err = self.run_list(self.site([self.ad(1)], 7, {"/flokkur/kennsla": [self.ad(1)]}))
        self.assertEqual(code, 6)
        self.assertIn("the site states 7, 6 more than read", err)

    def test_a_closed_advert_and_an_old_one_without_a_deadline_are_counted_and_never_leave(self):
        ads = [self.ad(1, expires="2026-12-09T00:00:00.000Z"), self.ad(2, expires=None, createdAt="2026-10-01T00:00:00.000Z"),
               self.ad(3, expires="2026-12-10T00:00:00.000Z"), self.ad(4, expires=None)]
        _code, recs, err = self.run_list(self.site(ads, 4, {"/flokkur/kennsla": ads}))
        self.assertEqual([r["id"] for r in recs], ["3", "4"], "the last day is open; no deadline keeps 60 days")
        self.assertIn("1 closed by their own deadline, 1 without a deadline", err)

    def test_the_record_names_its_source_and_same_as_only_from_the_link(self):
        rec = self._mod().record
        r = rec(self.ad(1, url=f"https://island.is/starfatorg/{UUID}"))
        self.assertEqual((r["same_as"], r["aggregated_from"]), (f"island-is:{UUID}", "island.is"))
        self.assertEqual(rec(self.ad(1, url="https://www.hagvangur.is/jobs/bokari/"))["same_as"], "hagvangur:bokari")
        self.assertNotIn("same_as", rec(self.ad(1, url="https://island.is/frettir/bokari")))
        own = rec(self.ad(1, url=None, seoUrl="bókari"))
        self.assertEqual((own["url"], own["aggregated_from"]), ("https://www.storf.is/starf/b%C3%B3kari", None))
        self.assertEqual(own["employer"], "Heilbrigðisstofnun", "the source's soft hyphens leave the name")

    def test_the_apply_address_and_the_description_never_leave(self):
        _c, recs, _e = self.run_list(self.site([self.ad(1, applyEmail="prufa@example.is"), self.ad(2)], 2, {"/flokkur/kennsla": []}))
        raw = json.dumps(recs)
        self.assertNotIn("prufa@", raw)
        self.assertNotIn("555 0000", raw)
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["application_email"], True))
        self.assertNotIn("contacts_withheld", recs[1])

    def test_the_country_is_iceland_only_where_every_region_is(self):
        c = self._mod().country
        self.assertEqual([c("Norðurland"), c("Höfuðborgarsvæðið, Suðurland"), c(None), c("Norðurland, Danmörk")], ["IS", "IS", None, None])

    def test_a_page_without_its_list_is_named_and_the_run_is_partial(self):
        code, recs, err = self.run_list(self.site([self.ad(1)], 1, {"/flokkur/kennsla": (200, "<html></html>")}))
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("/flokkur/kennsla: HTTP 200, no list", err)
        self.assertIn("1 page(s) unread", err)

    def test_a_refusal_stops_the_walk_and_a_front_page_without_adverts_is_a_misreading(self):
        code, _r, err = self.run_list(self.site([self.ad(1)], 1, {"/flokkur/a": (403, ""), "/flokkur/b": [self.ad(2)]}))
        self.assertEqual(code, 6)
        self.assertNotIn("/flokkur/b", self.sent)
        self.assertIn("the host answered HTTP 403", err)
        code, recs, err = self.run_list(lambda url: (200, "<html></html>"))
        self.assertEqual((code, recs), (6, []))
        self.assertIn("a misreading, not an empty board", err)

    def test_the_limit_is_a_stated_stop(self):
        code, recs, err = self.run_list(self.site([self.ad(1), self.ad(2)], 9, {"/flokkur/kennsla": []}), limit=1)
        self.assertEqual((code, len(recs)), (0, 1))
        self.assertIn("stopped by --limit 1", err)

    def test_the_gate_asks_the_rules_then_refuses_every_other_path(self):
        mod = self._mod()
        for ok in ("/", "/sitemap.xml", "/flokkur/kennsla", "/landssvaedi/nordurland"):
            mod.gate("https://www.storf.is" + ok)
        for no in ("/go/x", "/starf/y", "/api/listings", "/fyrirtaeki/auglysing", "/?page=2", "/flokkur/kennsla/x"):
            with self.subTest(no), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate("https://www.storf.is" + no)
            self.assertEqual(e.exception.code, 7)
            self.assertEqual(self.asked[-1], ("www.storf.is", no, ("claude-user",)))
        for rules, want in ((False, 7), (None, 8)):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                self._mod(rules).gate("https://www.storf.is/")
            self.assertEqual(e.exception.code, want)


if __name__ == "__main__":
    unittest.main()
