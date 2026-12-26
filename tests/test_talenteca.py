"""talenteca.py reads the newest offers of Talenteca's list (#2923), off by default.

Measured 2026-12-26 on the one page: the HTML carries `window._tk_tamarin_job_ad_search_initial_payload`
with `payload.search_response.job_ads_results` = total 7 749, total_pages 369, 20 results. The
fixtures are INVENTED on that shape: no id, title or company is copied from the page.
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
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

LIST = "https://www.talenteca.com/empleos"


def offer(n, title="Ayudante de ejemplo", active=True, test=False, lo=9000, hi=11000, url=None):
    jid = f"{n:024x}"
    return {"id": jid, "title": title, "official_company_name_or_default": "Empresa Ejemplo",
            "city": "Ciudad Ejemplo", "region": "Estado Ejemplo", "country_code": "mx",
            "category": "Ventas", "industry": "Comercio", "monthly_min_salary": lo, "monthly_max_salary": hi,
            "published_at": 1798200000000, "description_plain_text": "",
            "job_ad_url": url or f"https://www.talenteca.com/anuncio?j_id={jid}",
            "is_active": active, "recruiter_is_test_account": test}


def page(offers, total=None):
    p = {"status": "ok", "payload": {"status": True, "search_response": {"job_ads_results": {
        "total": len(offers) if total is None else total, "total_pages": 1, "results": offers}}}}
    return (f'<html><body><div id="tamarin-jobads-skeleton"></div><script type="text/javascript" '
            f'class="tk_tamarin_job_ad_search_initial_payload">window._tk_tamarin_job_ad_search_initial_payload = '
            f'{json.dumps(p, ensure_ascii=False)};</script></body></html>')


class Talenteca(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2923_talenteca", os.path.join(SCRIPTS, "talenteca.py"))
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

    def test_every_offer_of_the_payload_becomes_a_record(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1), offer(2, lo=8000, hi=8000)], total=7749))
        self.assertIsNone(rc, err)
        r = recs[0]
        self.assertEqual((r["ledger_id"], r["country"], r["employer"], r["location"], r["salary"], r["posted"]),
                         (f"talenteca:{1:024x}", "MX", "Empresa Ejemplo", "Ciudad Ejemplo, Estado Ejemplo",
                          "MXN 9 000–11 000 / month", "2026-12-25"))
        self.assertEqual(recs[1]["salary"], "MXN 8 000 / month")
        self.assertIn("the newest 2 of 7749 stated — a declared sample", err)

    def test_an_inactive_offer_or_a_test_account_is_not_emitted(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1, active=False), offer(2, test=True), offer(3)]))
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], [f"{3:024x}"])
        self.assertIn("2 inactive or from a test account", err)

    def test_an_address_off_the_host_is_partial(self):
        m = self._m()
        rc, recs, err = self._run(m, page([offer(1, url="https://elsewhere.example/anuncio?j_id=1"), offer(2)]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("1 offer(s) with no id, title or address", err)

    def test_an_empty_result_list_against_a_total_is_partial(self):
        m = self._m()
        rc, _, err = self._run(m, page([], total=50))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("no offer in the payload against 50 stated", err)

    def test_no_salary_gives_none(self):
        m = self._m()
        _, recs, _ = self._run(m, page([offer(1, lo=None, hi=None)]))
        self.assertIsNone(recs[0]["salary"])

    def test_a_page_with_no_payload_is_a_misreading(self):
        m = self._m()
        rc, _, err = self._run(m, "<html><body>Nada</body></html>")
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_page_that_fails_is_broken(self):
        m = self._m()
        rc, _, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _ = self._run(m, page([offer(1, title="Vendedor — rh@example.org")]))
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


class OffByDefault(unittest.TestCase):

    def test_no_request_leaves_unless_the_user_has_written_the_line(self):
        spec = importlib.util.spec_from_file_location("_t2923_talenteca_off", os.path.join(SCRIPTS, "talenteca.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        sent = []
        with mock.patch.object(m._refusal, "answer", return_value=(False, "talenteca: off")), \
                mock.patch.object(m._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                m.fetch(LIST)
        self.assertEqual((e.exception.code, sent), (m.EXIT_REFUSED, []))
        self.assertIn("talenteca: off", err.getvalue())


if __name__ == "__main__":
    unittest.main()
