"""vieclam24h.py reads the sitemap, never the site's search (#2458).

Measured 2026-12-18: `vieclam24h.vn/robots.txt` refuses `/*?q` to everyone, so
`/tim-kiem-viec-lam-nhanh?q=…`, the only page `search` used to ask for, is closed.
The declared sitemap index names `job-0.xml` on `cdn1.vieclam24h.vn`, which names
`tintuyendung-N.xml` files of 5 000 advert pages each. The fixtures are INVENTED on
that shape: no advert text, no contact and no personal data are copied.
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

B, C = "https://vieclam24h.vn", "https://cdn1.vieclam24h.vn"
INDEX = (f"<sitemapindex><sitemap><loc>{C}/file/sitemap/daily/blog-0.xml</loc></sitemap>"
         f"<sitemap><loc>{C}/file/sitemap/daily/job-0.xml</loc></sitemap></sitemapindex>")
JOB0 = (f"<sitemapindex><sitemap><loc>{C}/file/sitemap/job/tintuyendung-0.xml</loc></sitemap>"
        f"<sitemap><loc>{C}/file/sitemap/job/tintuyendung-1.xml</loc></sitemap></sitemapindex>")
TT0 = ("<urlset>"
       f"<url><loc>{B}/ke-toan/ke-toan-tong-hop-c1p1id101.html</loc><lastmod>2026-12-18</lastmod></url>"
       f"<url><loc>{B}/co-khi/van-hanh-may-cnc-c2p2id102.html</loc><lastmod>2026-12-18</lastmod></url>"
       f"<url><loc>{B}/ke-toan/ke-toan-tong-hop-c1p1id101.html</loc><lastmod>2026-12-18</lastmod></url>"
       f"<url><loc>{B}/tim-kiem-viec-lam-nhanh?q=x</loc></url>"
       f"<url><loc>{B}/co-khi/tho-han-c2p2id103.html</loc><lastmod>2026-12-18</lastmod></url>"
       "</urlset>")
TT1 = f"<urlset><url><loc>{B}/ban-hang/nhan-vien-ban-hang-c3p3id104.html</loc></url></urlset>"

TITLES = {"101": "Kế toán tổng hợp", "102": "Vận hành máy CNC", "103": "Thợ hàn", "104": "Nhân viên bán hàng"}


def ad(i):
    job = {"id": int(i), "title": TITLES[i], "title_slug": "x", "salary_min": 1, "salary_max": 2,
           "contact_name": "Người Liên Hệ", "contact_email": "tuyendung@example.vn", "contact_phone": "0900000000",
           "employer_info": {"contact_name": "Người Khác", "fax": "0280000000"}}
    data = {"props": {"initialState": {"api": {"jobDetailHiddenContact": {"data": job}}}}}
    return f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script>'


class VieclamSearchReadsTheSitemapAndSendsNoQuery(unittest.TestCase):

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2458_vl", os.path.join(SCRIPTS, "vieclam24h.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.robots_verdict = lambda host: {"sweep": True, "reason": "stub"}
        mod.time.sleep = lambda s: None
        return mod

    def _run(self, ns, pages=None, fn="cmd_search"):
        mod = self._mod()
        asked, pages = [], pages or {}

        def fake(path):
            url = path if path.startswith("http") else B + path
            asked.append(url)
            if url in pages:
                return pages[url]
            if url.endswith("sitemap-index.xml"):
                return 200, INDEX
            if url.endswith("job-0.xml"):
                return 200, JOB0
            if url.endswith("tintuyendung-0.xml"):
                return 200, TT0
            if url.endswith("tintuyendung-1.xml"):
                return 200, TT1
            if "blog" in url:
                raise AssertionError("a non-job family was read")
            return 200, ad(url.rsplit("id", 1)[1].split(".")[0])
        mod.get = fake
        out, err = io.StringIO(), io.StringIO()
        rc = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                getattr(mod, fn)(ns)
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), rc, asked

    def ns(self, **k):
        d = dict(keyword=None, limit=30, max_ads=300, files=None, delay=0)
        d.update(k)
        return argparse.Namespace(**d)

    def test_no_query_string_is_ever_asked(self):
        rows, err, rc, asked = self._run(self.ns(keyword="ke toan"))
        self.assertEqual([u for u in asked if "?" in u], [])
        self.assertFalse(any("tim-kiem" in u for u in asked))

    def test_every_advert_of_the_job_files_is_read_once(self):
        rows, err, rc, asked = self._run(self.ns())
        self.assertEqual(([r["id"] for r in rows], rc), ([101, 102, 103, 104], 0), err)
        self.assertIn("4 ad URL(s) in 2 of the 2 job sitemap file(s); 4 advert page(s) read, 0 gone (404/410), 4 kept", err)

    def test_the_keyword_filters_the_titles_read_here(self):
        rows, err, rc, asked = self._run(self.ns(keyword="KẾ TOÁN"))
        self.assertEqual([r["id"] for r in rows], [101])
        self.assertEqual(sum(1 for u in asked if u.endswith(".html")), 4)

    def test_files_and_max_ads_bound_the_requests(self):
        rows, err, rc, asked = self._run(self.ns(files=1, max_ads=2))
        self.assertFalse(any(u.endswith("tintuyendung-1.xml") for u in asked))
        self.assertEqual(sum(1 for u in asked if u.endswith(".html")), 2)
        self.assertEqual([r["id"] for r in rows], [101, 102])

    def test_the_record_keeps_the_url_and_copies_no_contact(self):
        rows, err, rc, asked = self._run(self.ns(limit=1))
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"]),
                         ("vieclam24h:101", f"{B}/ke-toan/ke-toan-tong-hop-c1p1id101.html", "Kế toán tổng hợp"))
        blob = json.dumps(rows, ensure_ascii=False)
        for leak in ("example.vn", "0900000000", "0280000000", "Người Liên Hệ", "Người Khác"):
            self.assertNotIn(leak, blob)
        self.assertTrue(r["contacts_withheld"])

    def test_a_gone_advert_is_counted_and_the_run_goes_on(self):
        pages = {f"{B}/ke-toan/ke-toan-tong-hop-c1p1id101.html": (404, "")}
        rows, err, rc, asked = self._run(self.ns(), pages)
        self.assertEqual([r["id"] for r in rows], [102, 103, 104])
        self.assertIn("1 gone (404/410)", err)

    def test_an_index_without_a_job_family_is_a_misreading(self):
        pages = {f"{B}/file/sitemap/sitemap-index.xml": (200, "<sitemapindex></sitemapindex>")}
        rows, err, rc, asked = self._run(self.ns(), pages)
        self.assertEqual(rc, 6)
        self.assertIn("a misreading, not an empty board", err)

    def test_the_sitemap_command_lists_the_same_addresses(self):
        rows, err, rc, asked = self._run(argparse.Namespace(limit=None, files=None, delay=0), fn="cmd_sitemap")
        self.assertEqual([r["id"] for r in rows], [101, 102, 103, 104])


if __name__ == "__main__":
    unittest.main()
