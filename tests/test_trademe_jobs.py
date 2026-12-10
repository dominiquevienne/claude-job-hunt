"""Trade Me Jobs (`trademe_jobs.py`, #1962 and #1965): its guard, in its own file (#2096)."""

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TODAY = datetime.date(2026, 12, 10)


def load():
    spec = importlib.util.spec_from_file_location("_t1962_tm", os.path.join(SCRIPTS, "trademe_jobs.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TradeMeJobsWalksTheCategoriesAndThePagerItsPagesWrite(unittest.TestCase):
    """Measured LIVE 2026-12-10: the menu of `/a/jobs` (its markup kept, shortened), the pager links of a category,
    and the state each page embeds. The adverts are INVENTED on the measured shape: no real name, number or address."""

    UL = ('<ul _ngcontent-frend-c2443293680 tglist2 class="browse-menu-dropdown-tabs__body browse-menu-dropdown-tabs__body--columns">'
          '%s</ul>')
    LI = ('<li _ngcontent-frend-c2443293680 class="browse-menu-dropdown-tabs__list-item"><a _ngcontent-frend-c2443293680 '
          'tmscrollto=".tm-root__main" class="browse-menu-dropdown-tabs__link" href="/a/jobs/%s"> x </a></li>')

    @staticmethod
    def _item(lid, title, end="2027-01-02"):
        return {"listingId": lid, "title": title, "company": "Firm Ltd", "region": "Wellington", "district": "Wellington",
                "jobType": "FT", "priceDisplay": "$80K - $90K annually", "startDate": "__date__:2026-12-02T01:00:00.000Z",
                "endDate": f"__date__:{end}T10:59:59.000Z", "body": "Call 021 000 0000",
                "jobApplicationDetails": {"contactName": "A Person", "phoneNumber": "021 000 0000"},
                "canonicalPath": f"/jobs/accounting/accountants/wellington/wellington/full-time/listing/{lid}"}

    def _root(self, *cats, stated=7406):
        return ('<a href="/a/jobs/salary-guide">x</a>' + self.UL % "".join(self.LI % c for c in cats)
                + self.UL % (self.LI % "auckland") + f"<h2>We have {stated:,} jobs across New Zealand</h2>")

    @staticmethod
    def _list(items, path="", pages=(), total=None):
        st = {"x": {"b": {"NGRX_STATE": {"listing": {"cachedSearchResults": {"entities": {str(i["listingId"]): {"item": i} for i in items}}}}}}}
        return ("".join(f'<a class="o-pagination__link" href="/a/jobs/{path}?page={n}">{n}</a>' for n in pages)
                + (f'<i data-x=\'{{"totalCount":{total},"pageSize":22}}\'></i>' if total is not None else "")
                + f'<script id="frend-state" type="application/json">{json.dumps(st)}</script>')

    def _run(self, mod, pages, limit=None, full=True, max_pages=None):
        sent = []

        def get(url):
            sent.append(url.replace(mod.BASE, ""))
            v = pages.get(url.replace(mod.BASE, ""), 404)
            return (200, v) if isinstance(v, str) else (v, "")
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(limit=limit, max_pages=max_pages, full=full), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def _site(self):
        return {"/a/jobs": self._root("accounting", "it"),
                "/a/jobs/accounting": self._list([self._item(1, "Accountant"), self._item(2, "Old", end="2026-12-09")], "accounting", (2,), 4),
                "/a/jobs/accounting?page=2": self._list([self._item(3, "Auditor", end="2026-12-10")], "accounting", (2, 3)),
                "/a/jobs/accounting?page=3": self._list([self._item(4, "Clerk")], "accounting", (2,)),
                "/a/jobs/it": self._list([self._item(1, "Accountant"), self._item(5, "Developer")], "it", (), 2)}

    def test_the_first_pages_then_the_pages_they_write_each_once(self):
        code, recs, err, sent = self._run(load(), self._site())
        self.assertEqual(sent, ["/a/jobs", "/a/jobs/accounting", "/a/jobs/it", "/a/jobs/accounting?page=2", "/a/jobs/accounting?page=3"])
        self.assertEqual([r["id"] for r in recs], ["1", "5", "3", "4"])          # 2 closed yesterday; 3 closes today; 1 is in two lists
        self.assertEqual((recs[0]["closes"], recs[0]["posted"], recs[0]["work_type"]), ("2027-01-02", "2026-12-02", "full-time"))
        self.assertIn("4 page(s) read over 2 of the 2 categories of the menu, 0 unread; 6 card(s), the categories read state 6 between them", err)
        self.assertIn("**4 emitted**, 1 past their endDate — **5 distinct advert(s) read of 7,406 stated by the site**. No advert page is opened.", err)
        self.assertEqual(code, 0)

    def test_the_default_is_a_declared_sample(self):
        mod = load()
        mod.SAMPLE_PAGES = 3
        code, recs, err, sent = self._run(mod, self._site(), full=False)
        self.assertEqual(sent[1:], ["/a/jobs/accounting", "/a/jobs/it", "/a/jobs/accounting?page=2"])
        self.assertIn("; 1 page(s) the pager wrote were not read — a SAMPLE", err)
        self.assertEqual(len(self._run(mod, self._site(), full=False, max_pages=1)[3]), 2)

    def test_an_unread_page_is_named_and_three_silences_end_the_walk(self):
        mod, site = load(), self._site()
        site["/a/jobs/accounting?page=2"] = 503
        code, recs, err, sent = self._run(mod, site)
        self.assertEqual((code, [r["id"] for r in recs]), (mod.EXIT_PARTIAL, ["1", "5"]))
        self.assertIn("/a/jobs/accounting?page=2: HTTP 503, no embedded list — not read, named here", err)
        site = {"/a/jobs": self._root(*"abcde"), "/a/jobs/a": self._list([self._item(7, "Nurse")]),
                "/a/jobs/b": None, "/a/jobs/c": None, "/a/jobs/d": None, "/a/jobs/e": self._list([self._item(8, "Cook")])}
        code, recs, err, sent = self._run(mod, site)
        self.assertNotIn("/a/jobs/e", sent)
        self.assertIn("3 requests in a row without an answer", err)

    def test_a_landing_page_without_its_menu_is_a_misreading(self):
        mod = load()
        code, recs, err, sent = self._run(mod, {"/a/jobs": '<a href="/a/jobs/accounting">x</a>'})
        self.assertEqual((code, sent), (mod.EXIT_BROKEN, ["/a/jobs"]))
        self.assertIn("a misreading, not an empty board", err)

    def test_only_the_keep_keys_leave(self):
        mod = load()
        recs = self._run(mod, self._site())[1]
        self.assertEqual(set(recs[0]), set(mod.KEEP))
        blob = json.dumps(recs, ensure_ascii=False)
        for leak in ("021 000", "A Person", "Call "):
            self.assertNotIn(leak, blob)


class TradeMeJobsIsAskedUnderTheNameItsRulesOpen(unittest.TestCase):
    """#1965, the owner's Q41 of 2026-12-10: «le plus permissif des deux», and the request carries THAT name. The rules are
    the host's own, read on 2026-12-10, cut to the lines that decide; the real `_robots` reads them."""

    RULES = ("User-agent: *\nDisallow: /a/*page=\nDisallow: /a/jobs/*\nAllow: /a/jobs$\nAllow: /a/jobs/accounting$\n\n"
             "User-agent: ClaudeBot\nAllow: /a/\nDisallow: /a/my-trade-me\nDisallow: /a/*login\n")
    P1, P2 = "/a/jobs/accounting", "/a/jobs/accounting?page=2"

    def _with(self, rules):
        import _robots
        real = _robots._fetch
        for cache in (_robots._CACHE, _robots._ALIAS):
            cache.clear()
            self.addCleanup(cache.clear)
        self.addCleanup(setattr, _robots, "_fetch", real)
        _robots._fetch = lambda host: {"state": "read", "final": host, "attempts": 1, "body": rules}
        return _robots

    def _sent(self, rules, path):
        """What leaves for `path` under `rules`: the request's User-Agent, or the exit code that stopped it."""
        self._with(rules)
        mod, out = load(), []
        mod._PACE = argparse.Namespace(wait=lambda: None)

        class Answer(io.BytesIO):
            headers = {}

            def getcode(self):
                return 200

        def urlopen(req, timeout=None, allow=None):
            out.append((req.get_header("User-agent"), allow("www.trademe.co.nz", self.P1)["allowed"], allow("www.trademe.co.nz", self.P2)["allowed"]))
            return Answer(b"ok")
        mod._gated = argparse.Namespace(urlopen=urlopen)
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                mod.fetch(mod.BASE + path)
            except SystemExit as e:
                self.assertEqual(out, [])
                return e.code
        return out[0]

    def test_the_name_sent_is_the_name_the_rules_open(self):
        ua, p1, p2 = self._sent(self.RULES, self.P1)
        self.assertIn("; Claude-User;", ua)
        self.assertNotIn("ClaudeBot", ua)
        self.assertEqual((p1, p2), (True, False))          # a redirect from here to the pager is judged for Claude-User: refused
        ua, p1, p2 = self._sent(self.RULES, self.P2)
        self.assertIn("; ClaudeBot;", ua)
        self.assertNotIn("Claude-User", ua)
        self.assertIn("+https://github.com/dominiquevienne/claude-job-hunt", ua)
        self.assertEqual((p1, p2), (True, True))

    def test_closed_to_both_is_never_sent(self):
        both = self.RULES.replace("Disallow: /a/my-trade-me", "Disallow: /a/*page=")
        self.assertEqual(self._sent(both, self.P2), 7)
        self.assertEqual(self._sent(self.RULES, "/a/my-trade-me"), 7)
        self.assertEqual(self._sent(self.RULES, "/a/jobs/accounting?search=x"), 7)       # open to ClaudeBot, but no page wrote it
        self.assertEqual(self._sent(self.RULES, "/a/jobs/accounting/x/listing/1"), 7)     # no advert page is opened

    def test_allowed_identity_and_fetch_body_name_the_same_token(self):
        """The check the issue asks for: one URL, three decisions, one name — and the other name where the rules turn round."""
        turned = self.RULES.replace("ClaudeBot", "Claude-User")
        for rules, path, want in ((self.RULES, self.P2, "ClaudeBot"), (self.RULES, self.P1, "Claude-User"), (turned, self.P2, "Claude-User")):
            with self.subTest(path=path, want=want):
                r = self._with(rules)
                self.assertIs(r.allowed("www.trademe.co.nz", path)["allowed"], True)
                self.assertEqual(r.identity("www.trademe.co.nz", path)["token"], want.lower())
                spec = importlib.util.spec_from_file_location("_fb", os.path.join(SCRIPTS, "..", "..", "..", "bin", "fetch-body.py"))
                fb = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(fb)
                self.assertEqual(fb.token_for("www.trademe.co.nz", path), want)
                self.assertEqual(fb.shown_token(fb.ua_for(want)), want)
                seen = {}
                fb._gated = argparse.Namespace(urlopen=lambda req, timeout=None, context=None, allow=None: seen.update(p2=allow("www.trademe.co.nz", self.P2)["allowed"]))
                fb._urlopen(fb.urllib.request.Request("https://www.trademe.co.nz" + path, headers={"User-Agent": fb.ua_for(want)}))
                self.assertIs(seen["p2"], path == self.P2)      # the redirect is judged for the name carried

    def test_no_third_name_can_be_carried(self):
        import _ua
        self.assertEqual(_ua.ua_for("claude-user"), _ua.UA)
        with self.assertRaises(ValueError):
            _ua.ua_for("Googlebot")


if __name__ == "__main__":
    unittest.main(verbosity=2)
