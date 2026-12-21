"""Diandza (#2536, Q80): the Firestore query the site's own page sends, with the key read from the page on
every run and an explicit projection of the offer's own fields. Every fixture is INVENTED: no real key,
project, offer or person."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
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

KEY = "AIza" + "X" * 35                     # invented, the shape only
PROJECT = "invented-0000"
PAGE_HTML = ('<link href="/_nuxt/aaa111.js" rel="preload"><script src="/_nuxt/aaa111.js"></script>'
             '<script src="/_nuxt/aaa111.js"></script>'
             '<script src="/_nuxt/bbb222.js"></script><script src="/_nuxt/ccc333.js"></script>')
CONFIG_JS = (f'var wr={{apiKey:"{KEY}",authDomain:"{PROJECT}.firebaseapp.com",projectId:"{PROJECT}",'
             'storageBucket:"x.appspot.com"}')


def s(x):
    return {"stringValue": x}


def doc(oid, title="Comptable", closes="2026-12-29", published=True, **extra):
    f = {"intitule": s(title), "typeContrat": s("CDD"), "places": s("02"),
         "ville": {"arrayValue": {"values": [{"mapValue": {"fields": {"libelle": s("Libreville"), "id": s("v1")}}}]}},
         "dateCloture": s(closes) if closes is not None else s(""),
         "createdAt": {"timestampValue": "2026-12-01T10:00:00Z"},
         "experience": {"mapValue": {"fields": {"type": s("ans"), "value": s("3")}}},
         "competences": {"mapValue": {"fields": {"tech": {"arrayValue": {"values": [s("Excel")]}},
                                                  "metier": {"arrayValue": {"values": [s("Comptabilité")]}}}}},
         "isPublished": {"booleanValue": published}}
    f.update(extra)
    return {"document": {"name": f"projects/{PROJECT}/databases/(default)/documents/offres/e1/offreEntreprise/{oid}",
                         "fields": f}}


class DiandzaReadsThePagesOwnQuery(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2536_diandza", os.path.join(SCRIPTS, "diandza.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, docs, page=PAGE_HTML, js=None, status=200):
        js = {"/_nuxt/bbb222.js": CONFIG_JS} if js is None else js
        calls = []

        def get(url, data=None, key=None):
            calls.append((url, data, key))
            p = urllib.parse.urlsplit(url)
            if url == m.PAGE:
                return 200, page
            if p.netloc == m.HOST:
                return 200, js.get(p.path, "var a=1;")
            return status, json.dumps(docs + [{"readTime": "2026-12-21T00:00:00Z"}])
        out, err = io.StringIO(), io.StringIO()
        code = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=None), get, today="2026-12-21")
            except SystemExit as e:
                code = e.code
        return code, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), calls

    def _firestore(self, m, calls):
        return [c for c in calls if urllib.parse.urlsplit(c[0]).netloc == m.FIRESTORE]

    def test_the_key_comes_from_the_page_and_the_query_is_the_pages_own_projected(self):
        m = self._m()
        code, recs, err, calls = self._run(m, [doc("o1")])
        self.assertIsNone(code, err)
        self.assertEqual([c[0] for c in calls[:3]], [m.PAGE, "https://www.diandza.ga/_nuxt/aaa111.js",
                                                     "https://www.diandza.ga/_nuxt/bbb222.js"],
                         "the page, then its scripts in its order, each once, stopping at the configuration")
        (url, data, key), = self._firestore(m, calls)
        self.assertEqual(url, f"https://firestore.googleapis.com/v1/projects/{PROJECT}/databases/(default)/documents:runQuery")
        self.assertEqual(key, KEY)
        q = json.loads(data)["structuredQuery"]
        self.assertEqual(q["from"], [{"collectionId": "offreEntreprise", "allDescendants": True}])
        self.assertEqual(q["where"]["fieldFilter"]["field"]["fieldPath"], "isPublished")
        self.assertEqual(q["where"]["fieldFilter"]["value"], {"booleanValue": True})
        asked = {f["fieldPath"] for f in q["select"]["fields"]}
        self.assertEqual(asked, set(m.FIELDS), "an explicit projection: nothing outside it is received")
        for never in ("description", "entreprise", "parent", "ref"):
            self.assertNotIn(never, asked)
        self.assertNotIn(KEY, err, "the key is never printed")

    def test_without_the_configuration_firestore_is_never_asked(self):
        m = self._m()
        for name, js in (("absent", {}), ("no project", {"/_nuxt/bbb222.js": CONFIG_JS.replace("projectId:", "pid:")}),
                         ("not a key", {"/_nuxt/bbb222.js": CONFIG_JS.replace(KEY, "notakey")})):
            with self.subTest(name):
                code, recs, err, calls = self._run(m, [doc("o1")], js=js)
                self.assertEqual(code, m.EXIT_PARTIAL)
                self.assertEqual(self._firestore(m, calls), [])
                self.assertIn("3 script(s)", err)

    def test_an_answer_wider_than_the_projection_stops_and_emits_nothing(self):
        m = self._m()
        code, recs, err, _ = self._run(m, [doc("o1"), doc("o2", description=s("Écrire à x@example.invalid"))])
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])
        self.assertIn("1 field(s) outside the projection", err)
        self.assertNotIn("description", err, "not even the names")
        self.assertNotIn("example.invalid", err)

    def test_a_record_holds_the_offers_own_fields_only(self):
        m = self._m()
        _, recs, _, _ = self._run(m, [doc("o1")])
        r = recs[0]
        self.assertEqual((r["ledger_id"], r["title"], r["contract"], r["towns"], r["posts"], r["posted"], r["closes"],
                          r["experience"], r["skills"], r["country"], r["url"]),
                         ("diandza:o1", "Comptable", "CDD", ["Libreville"], 2, "2026-12-01", "2026-12-29",
                          "3 ans", ["Excel", "Comptabilité"], "GA", m.PAGE))
        self.assertEqual(set(r) - {"source", "country", "ledger_id", "id", "url", "title", "contract", "towns", "posts",
                                   "posted", "closes", "experience", "skills", "diplomas", "languages"}, set())

    def test_closed_undated_and_unpublished_are_never_emitted_and_the_count_is_stated(self):
        m = self._m()
        docs = [doc("open"), doc("today", closes="2026-12-21"), doc("unpadded", closes="2026-12-9"),
                doc("bad", closes="2026-13-40"), doc("none", closes=None), doc("draft", published=False)]
        code, recs, err, _ = self._run(m, docs)
        self.assertEqual([r["id"] for r in recs], ["open", "today"])
        self.assertIn("2 offer(s) emitted, closing today (2026-12-21) or later, against 6 published", err)
        self.assertIn("1 past their closing date, 2 without a readable one, 1 not published", err)

    def test_a_refused_or_misshapen_answer_stops(self):
        m = self._m()
        code, recs, err, _ = self._run(m, [doc("o1")], status=403)
        self.assertEqual(code, m.EXIT_BROKEN)
        self.assertEqual(recs, [])

    def test_only_the_page_its_scripts_and_the_one_query_are_ever_sent(self):
        m = self._m()
        body = json.dumps(m.query_body()).encode()
        rq = m.run_query_url(PROJECT)
        self.assertTrue(m._ours(m.PAGE, None))
        self.assertTrue(m._ours("https://www.diandza.ga/_nuxt/abc123.js", None))
        self.assertTrue(m._ours(rq, body))
        wider = m.query_body()
        del wider["structuredQuery"]["select"]
        other = m.query_body()
        other["structuredQuery"]["from"][0]["collectionId"] = "users"
        unfiltered = m.query_body()
        del unfiltered["structuredQuery"]["where"]
        bad = [("https://www.diandza.ga/site/x", None), ("https://www.diandza.ga/_nuxt/a.js?v=1", None),
               (m.PAGE, body), ("http://www.diandza.ga/", None), ("https://elsewhere.invalid/_nuxt/a.js", None),
               (rq, None), (rq, json.dumps(wider).encode()), (rq, json.dumps(other).encode()),
               (rq, json.dumps(unfiltered).encode()),
               (rq.replace(":runQuery", "/users"), body), (rq.replace("firestore.googleapis.com", "elsewhere.invalid"), body)]
        self.assertEqual([u for u, d in bad if m._ours(u, d)], [])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            m.request(rq, json.dumps(wider).encode())
        self.assertIs(m.cmd_jobs.__defaults__[0], m.request, "a run sends through the address check")

    def test_the_repository_never_carries_a_key(self):
        with open(os.path.join(SCRIPTS, "diandza.py"), encoding="utf-8") as fh:
            self.assertNotRegex(fh.read(), r"AIza[0-9A-Za-z_-]{30}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
