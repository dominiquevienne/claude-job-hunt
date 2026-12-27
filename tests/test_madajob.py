"""madajob.py reads Madajob's public list of open offers (#2928).

Measured 2026-12-26 on the one page: «74 offres ouvertes», 74 offer objects in the React flight
data (`self.__next_f.push([1, "…"])`), each `{"id":"<uuid>","org_id":…}`, and 74 links
`/jobs/<slug>` with the same slugs; `company_display_mode` «madajob» and `client` null on all.
The fixtures are INVENTED on that shape: no title, slug, place or id is copied from the page.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def uid(n):
    return f"{n:08x}-0000-4000-8000-000000000000"


def offer(n, title="Agent d'exemple", slug=None, status="published", internal=False, contract="CDI"):
    return {"id": uid(n), "org_id": uid(999), "client_id": None, "company_display_mode": "madajob",
            "title": title, "slug": slug or f"agent-exemple-{n}", "description": "Missions …",
            "department": "EXEMPLE", "location": "VILLE-EXEMPLE", "locations": ["VILLE-EXEMPLE"],
            "workplace_type": "on_site", "contract_type": contract, "status": status, "is_internal": internal,
            "published_at": "2026-12-20T08:00:00.000+00:00", "company_display_name": "madajob",
            "client": None, "public_url": f"https://madajob.mg/jobs/{slug or f'agent-exemple-{n}'}"}


def page(offers, stated=None, link=True, split=False):
    n = len(offers) if stated is None else stated
    anchors = "".join(f'<a href="/jobs/{o["slug"]}">x</a>' for o in offers) if link else ""
    # The flight data is compact JSON, as on the page: no space after `:` or `,`.
    payload = '5:["$","div",null,{"jobs":' + json.dumps(offers, separators=(",", ":"), ensure_ascii=False) + '}]\n'
    parts = [payload[:len(payload) // 2], payload[len(payload) // 2:]] if split else [payload]
    pushes = "".join(f'<script>self.__next_f.push([1,{json.dumps(p)}])</script>' for p in parts)
    return (f'<html><body><p><span>{n}</span> offres ouvertes</p>{anchors}'
            f'<script>(self.__next_f=self.__next_f||[]).push([0])</script>{pushes}</body></html>')


class Madajob(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2928_madajob", os.path.join(SCRIPTS, "madajob.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, body, code=200, limit=None):
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), lambda url: (code, body))
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue()

    def test_every_offer_object_becomes_a_record(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1), offer(2, contract="INTERIM")]))
        self.assertIsNone(rc, err)
        self.assertEqual([(r["ledger_id"], r["url"], r["contract"], r["posted"]) for r in recs], [
            (f"madajob:{uid(1)}", "https://madajob.mg/jobs/agent-exemple-1", "CDI", "2026-12-20"),
            (f"madajob:{uid(2)}", "https://madajob.mg/jobs/agent-exemple-2", "INTERIM", "2026-12-20")])
        self.assertIsNone(recs[0]["employer"])
        self.assertEqual(recs[0]["agency"], "madajob")
        self.assertIn("2 read against 2 stated", err)

    def test_an_object_split_across_two_pushes_is_read(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1), offer(2), offer(3)], split=True))
        self.assertIsNone(rc, err)
        self.assertEqual(len(recs), 3)

    def test_an_unpublished_or_internal_offer_is_not_emitted(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1, status="draft"), offer(2, internal=True), offer(3)]))
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], [uid(3)])
        self.assertIn("2 not published or internal", err)

    def test_an_offer_not_linked_on_the_page_is_partial(self):
        m = self._m()
        body = page([offer(1), offer(2)], link=False).replace("<body>", '<body><a href="/jobs/agent-exemple-2">x</a>')
        rc, recs, err = self._run(m, body)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], [uid(2)])
        self.assertIn("1 offer(s) with no title or not linked", err)

    def test_fewer_objects_than_stated_is_partial(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1)], stated=5))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("1 offer object(s) against 5 stated", err)

    def test_a_page_with_no_object_is_a_misreading(self):
        m = self._m()
        rc, recs, err = self._run(m, "<html><body>Rien</body></html>")
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_page_that_fails_is_broken(self):
        m = self._m()
        rc, recs, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertEqual(recs, [])

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1, title="Chauffeur — écrire à rh@example.org")]))
        self.assertIsNone(rc, err)
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _ = self._run(m, page([offer(1)]))
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit(self):
        m = self._m()
        _, recs, _ = self._run(m, page([offer(1), offer(2)]), limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
