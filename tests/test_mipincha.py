"""`mipincha.py` (#2736): invented answers in the shape of the board's `/backend/jobs/explore`. No test here reaches
the network, and no address in it is anyone's."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
DAY = dt.date(2026, 12, 22)
API = "https://mipinchacuba.com/backend/jobs/explore"


def load():
    spec = importlib.util.spec_from_file_location("_t_mipincha", os.path.join(SCRIPTS, "mipincha.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: DAY
    return mod


def job(i, title="Cocinero Inventado", created="2026-12-18 09:00:00", status="active", expires=None,
        email="rh@invented.example", gender="Cualquiera", age="Cualquiera"):
    return {"id": i, "title": title, "company_name": "Mipyme Inventada", "company_verified": 1, "company_email": email,
            "location": "Playa, La Habana", "category": "Hostelería y Turismo", "industry": None,
            "employment_type": "Tiempo completo", "modality": "Presencial", "positions": 2, "salary": "5000",
            "currency": "CUP", "created_at": created, "expires_at": expires, "status": status,
            "gender_preference": gender, "age_range": age, "description": "  Cocina   criolla. "}


def answer(jobs, total, pages, page=1):
    return json.dumps({"success": True, "data": {"jobs": jobs, "total": total, "page": page, "limit": 30,
                                                 "total_pages": pages}})


class ARun(unittest.TestCase):
    def run_list(self, pages):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["id"] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_every_page_to_the_stated_count_the_gone_and_the_stale_said(self):
        p1 = answer([job(1), job(2, status="paused"), job(3, expires="2026-12-01 00:00:00")], 5, 2)
        p2 = answer([job(1), job(4, created="2026-09-01 10:00:00"), job(5)], 5, 2, page=2)
        ids, err, code, asked = self.run_list({f"{API}?page=1": (200, p1), f"{API}?page=2": (200, p2)})
        self.assertEqual((code, asked, ids), (0, [f"{API}?page=1", f"{API}?page=2"], ["1", "4", "5"]), err)
        self.assertIn("«total 5» stated over 2 page(s); 5 distinct read: 3 emitted, 2 not active or past their expiry "
                      "(not emitted), 1 posted more than 60 days ago (likely stale), 0 with no date, 0 job(s) that do "
                      "not read", err)

    def test_the_record_withholds_the_e_mail_and_a_stated_preference_never_any(self):
        m = load()
        r = m.record(job(7, gender="Masculino"))
        self.assertEqual(r, {"source": "mipincha", "country": "CU", "ledger_id": "mipincha:7", "id": "7",
                             "url": "https://mipinchacuba.com/job?id=7", "title": "Cocinero Inventado",
                             "employer": "Mipyme Inventada", "employer_verified": True, "place": "Playa, La Habana",
                             "category": "Hostelería y Turismo", "industry": None, "contract": "Tiempo completo",
                             "modality": "Presencial", "openings": 2, "salary": "5000", "currency": "CUP",
                             "posted": "2026-12-18", "expires": None, "description_chars": 15,
                             "withheld_fields": ["company.email", "gender"], "contacts_withheld": True})
        self.assertNotIn("invented.example", json.dumps(r))
        bare = m.record(job(8, email=None, age="Cualquiera"))
        self.assertEqual(bare["withheld_fields"], [])
        self.assertNotIn("contacts_withheld", bare)
        self.assertIsNone(m.record(job(9, title=" ")))

    def test_short_of_the_total_a_failed_page_or_no_list_is_partial(self):
        ids, err, code, _ = self.run_list({f"{API}?page=1": (200, answer([job(1)], 2, 1))})
        self.assertEqual((ids, code), (["1"], 6))
        self.assertIn("read 1 against 2 stated", err)
        ids, err, code, _ = self.run_list({f"{API}?page=1": (200, answer([job(1)], 2, 2))})
        self.assertEqual(code, 6)
        self.assertIn("page 2 (404)", err)
        ids, err, code, _ = self.run_list({f"{API}?page=1": (200, json.dumps({"success": False, "message": "x"}))})
        self.assertEqual((ids, code), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)


class TheRequest(unittest.TestCase):
    def test_another_host_path_or_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://www.mipinchacuba.com/backend/jobs/explore?page=1", "http://mipinchacuba.com/backend/jobs/explore?page=1",
                    f"{API}?page=0", f"{API}", f"{API}?page=1&category=x", f"{API}?q=x&page=1",
                    "https://mipinchacuba.com/backend/accounts/session?page=1", "https://mipinchacuba.com/jobs"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
