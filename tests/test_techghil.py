"""TECHGHIL (#1808, Q78): the agency's offers through its job page's own query. The `x-agent-token`
value is read from the page's own bundle on every run and never written here: every fixture below is
INVENTED (tenant `inventd`), in the shape measured on 2026-12-21."""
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
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TENANT = "inventd"
CHUNK_A = "/_next/static/chunks/3889-aaaa.js"
CHUNK_B = "/_next/static/chunks/8316-bbbb.js"
PAGE_HTML = ('<script src="/_next/static/chunks/fd9d-0000.js" async=""></script>'
             f'<script src="{CHUNK_A}" async=""></script><script src="{CHUNK_B}" async=""></script>'
             f'<script src="{CHUNK_A}" async=""></script>'
             '<script>self.__next_f.push([1,"{\\"config\\":{\\"token\\":{\\"code\\":200,\\"message\\":\\"ok\\",'
             f'\\"data\\":{{\\"key\\":\\"{TENANT}\\",\\"name\\":\\"Invented\\",\\"credentials\\":{{\\"source_key\\":'
             '\\"s0\\",\\"board_keys\\":[\\"b0\\"],\\"has_secret_key\\":true}}}}"])</script>')
JS_NOISE = '(self.webpackChunk_N_E=self.webpackChunk_N_E||[]).push([[1],{1:function(e,t,n){let a="x"}}]);'
JS_HEADER = 'l=e=>{return[]},i="x-agent-token"},40674:function(e,t,n){'
JS_TENANT = (f',J="decoy",xI="decoy2",I="{TENANT}",k=e=>{{let a=j[e];return{{code:200,'
             'message:"Tenant configuration",data:{key:I,name:h,description:"career-agent"}}}')


class TechghilReadsTheHeaderFromThePagesOwnBundle(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t1808_techghil", os.path.join(SCRIPTS, "techghil.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    @staticmethod
    def _job(key, closes="2026-12-20T00:00:00", state="Validée", employer="Invented SARL"):
        tags = [{"name": "techghil_employeur", "value": employer},
                {"name": "techghil_type_contrat", "value": "CDD"},
                {"name": "techghil_etat_offre", "value": state},
                {"name": "techghil_date_publication", "value": "2026-12-06T00:00:00"},
                {"name": "techghil_nbr_recrute", "value": "2"},
                {"name": "techghil_is_offre_externe", "value": "False"}]
        if closes is not None:
            tags.append({"name": "techghil_date_limite", "value": closes})
        return {"key": key, "reference": "28", "name": "Comptable &amp; caissier",
                "url": "https://techghil.mr/offres/show/" + key, "summary": "Écrire à x@y.invalid",
                "html": "<p>Contact 00 00 00 00</p>", "location": {"text": "Nouakchott Ouest"}, "tags": tags}

    def _run(self, m, pages, page=PAGE_HTML, js=None, fail=None):
        js = {CHUNK_A: JS_NOISE + JS_HEADER, CHUNK_B: JS_NOISE + JS_TENANT} if js is None else js
        calls = []

        def get(url, headers=None):
            calls.append((url, headers))
            if url == m.PAGE:
                return 200, page
            s = urllib.parse.urlsplit(url)
            if s.path.startswith("/_next/"):
                return 200, js.get(s.path, JS_NOISE)
            n = int(urllib.parse.parse_qs(s.query)["page"][0])
            if fail and n == fail:
                return 503, ""
            jobs = pages[n - 1] if n <= len(pages) else []
            return 200, json.dumps({"code": 200, "meta": {"page": n, "maxPage": len(pages),
                                                          "total": sum(map(len, pages))}, "data": {"jobs": jobs}})
        out, err = io.StringIO(), io.StringIO()
        code = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=None), get, today="2026-12-08")
            except SystemExit as e:
                code = e.code
        return code, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), calls

    def _proxy(self, m, calls):
        return [c for c in calls if c[0].startswith(m.API)]

    def test_the_header_is_the_bundles_literal_and_the_query_the_pages_own(self):
        m = self._m()
        code, recs, err, calls = self._run(m, [[self._job("k1")]])
        self.assertIsNone(code, err)
        scripts = [u for u, _ in calls if "/_next/" in u]
        self.assertEqual(scripts, ["https://network.techghil.mr/_next/static/chunks/fd9d-0000.js",
                                   "https://network.techghil.mr" + CHUNK_A, "https://network.techghil.mr" + CHUNK_B],
                         "the page's scripts, in its order, each once, and none past the two that answer")
        self.assertTrue(all(h is None for u, h in calls if "/_next/" in u), "nothing is sent to read a script")
        url, headers = self._proxy(m, calls)[0]
        self.assertEqual(headers, {"x-agent-token": TENANT})
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        self.assertEqual(json.loads(q["board_keys"][0]), ["b0"])
        self.assertEqual((q["sort_by"][0], q["order_by"][0], q["status"][0], q["limit"][0]),
                         ("created_at", "desc", "true", "24"))
        self.assertNotIn("s0", url, "the source key is not part of the browse query")
        self.assertNotIn(TENANT, err, "the value is never printed")

    def test_without_the_header_name_in_the_bundle_the_proxy_is_never_asked(self):
        m = self._m()
        code, recs, err, calls = self._run(m, [[self._job("k1")]], js={CHUNK_B: JS_TENANT})
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertEqual(self._proxy(m, calls), [])
        self.assertIn("no script names the header", err)
        self.assertIn("3 of the page's 3 script(s) read", err)

    def test_without_the_tenant_literal_in_the_bundle_the_proxy_is_never_asked(self):
        m = self._m()
        for name, tenant_js in (("no configuration", JS_NOISE),
                                ("configuration, no literal", JS_TENANT.replace(f'I="{TENANT}"', 'I=q.k')),
                                ("a value of another shape", JS_TENANT.replace(f'I="{TENANT}"', 'I="Has Space"'))):
            with self.subTest(name):
                code, recs, err, calls = self._run(m, [[self._job("k1")]], js={CHUNK_A: JS_HEADER, CHUNK_B: tenant_js})
                self.assertEqual(code, m.EXIT_PARTIAL)
                self.assertEqual(self._proxy(m, calls), [])
                self.assertIn("no script carries the tenant configuration's literal", err)

    def test_the_literal_is_the_named_one_not_a_neighbour(self):
        m = self._m()
        js = {CHUNK_A: JS_HEADER, CHUNK_B: JS_TENANT.replace(f'I="{TENANT}"', 'I="other"')}
        code, recs, err, calls = self._run(m, [[self._job("k1")]], js=js)
        self.assertEqual(code, m.EXIT_PARTIAL, "neither `J=` nor `xI=` is taken for `I=`")
        self.assertIn("differ", err)
        self.assertEqual(self._proxy(m, calls), [])

    def test_bundle_and_configuration_must_agree(self):
        m = self._m()
        code, recs, err, calls = self._run(m, [[self._job("k1")]], page=PAGE_HTML.replace(TENANT, "elsewhere"))
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertEqual(self._proxy(m, calls), [])

    def test_a_record_carries_no_description_and_no_contact(self):
        m = self._m()
        _, recs, _, _ = self._run(m, [[self._job("k1")]])
        r = recs[0]
        self.assertEqual((r["title"], r["employer"], r["contract"], r["posts"], r["closes"], r["posted"], r["country"]),
                         ("Comptable & caissier", "Invented SARL", "CDD", 2, "2026-12-20", "2026-12-06", "MR"))
        flat = json.dumps(r, ensure_ascii=False)
        self.assertNotIn("x@y.invalid", flat)
        self.assertNotIn("00 00 00 00", flat)
        self.assertGreater(r["description_chars"], 0)

    def test_past_deadline_undated_and_unvalidated_are_never_emitted_and_the_count_is_stated(self):
        m = self._m()
        page = [self._job("open"), self._job("today", closes="2026-12-08T00:00:00"),
                self._job("past", closes="2026-12-07T00:00:00"), self._job("nodate", closes=None),
                self._job("draft", state="En attente")]
        code, recs, err, _ = self._run(m, [page])
        self.assertEqual([r["id"] for r in recs], ["open", "today"])
        self.assertIn("2 offer(s) emitted, deadline today (2026-12-08) or later, against 5 the page shows as «ouvertes»", err)
        self.assertIn("1 past their own deadline, 1 without one, 1 not «Validée»", err)

    def test_every_page_the_answer_names_is_read_past_expired_ones(self):
        m = self._m()
        pages = [[self._job("a", closes="2026-01-01T00:00:00")], [self._job("b", closes="2026-01-01T00:00:00")],
                 [self._job("c")]]
        code, recs, err, calls = self._run(m, pages)
        self.assertEqual([r["id"] for r in recs], ["c"], "sorted by creation, not deadline: no early stop")
        self.assertEqual(len(self._proxy(m, calls)), 3)
        self.assertIn("3 page(s) read", err)

    def test_a_page_without_the_configuration_is_a_misreading(self):
        m = self._m()
        code, recs, err, calls = self._run(m, [[self._job("k1")]], page="<html>changed</html>")
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertEqual(len(calls), 1, "neither a script nor the proxy is asked without the page's own keys")

    def test_a_failing_later_page_is_partial_and_says_how_many_were_not_read(self):
        m = self._m()
        code, recs, err, calls = self._run(m, [[self._job("p1")], [self._job("p2")], [self._job("p3")]], fail=2)
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertIn("2 page(s) the answer names were not read", err)

    def test_only_the_page_its_scripts_and_its_query_are_ever_sent(self):
        m = self._m()
        ok = [m.PAGE, "https://network.techghil.mr/_next/static/chunks/app/%5Blocale%5D/jobs/page-4a83.js",
              m.API + "?page=1"]
        bad = ["https://network.techghil.mr/fr/jobs?x=1", "https://network.techghil.mr/dashboard",
               "https://techghil.mr/fr/jobs", "http://network.techghil.mr/fr/jobs",
               "https://network.techghil.mr/_next/static/chunks/a.js?v=1",
               "https://network.techghil.mr/_next/static/chunks/a.css", m.API,
               "https://elsewhere.invalid/_next/static/chunks/a.js", "https://elsewhere.invalid/api/hrflow/jobs/?page=1"]
        self.assertEqual([u for u in ok if not m._ours(u)], [])
        self.assertEqual([u for u in bad if m._ours(u)], [])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            m.request(bad[1])
        self.assertIs(m.cmd_jobs.__defaults__[0], m.request, "a run sends through the address check")

    def test_the_host_is_read_through_its_own_intermediate(self):
        import _tls
        self.assertIsNotNone(_tls.context_for("network.techghil.mr"))
        self.assertIsNone(_tls.context_for("techghil.mr"), "the apex is another server")
        end = _tls.expires("network.techghil.mr")
        self.assertEqual(f"{end:%Y-%m-%d}", "2036-03-21")
        with self.assertRaises(_tls.Expired):
            _tls.context_for("network.techghil.mr", now=end + datetime.timedelta(days=1))

    def test_the_repository_never_carries_a_value(self):
        with open(os.path.join(SCRIPTS, "techghil.py"), encoding="utf-8") as fh:
            here = fh.read()
        self.assertNotRegex(here, r'"x-agent-token"\s*:\s*"[a-z]', "the value is read, never written")


if __name__ == "__main__":
    unittest.main(verbosity=2)
