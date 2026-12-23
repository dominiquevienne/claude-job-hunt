"""`cargadetrabalhos.py` (#2141): invented adverts in the form `/ofertas/` serves (Noo JobMonster, 2026-12-23). No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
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
B = "https://cargadetrabalhos.pt"


def load():
    spec = importlib.util.spec_from_file_location("_t2141_cdt", os.path.join(SCRIPTS, "cargadetrabalhos.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def advert(slug, title, company="Some Studio", kind="Full Time", place="Lisboa", posted="23 de Dezembro, 2026",
           closing="23 de Janeiro, 2027"):
    u = "%s/ofertas/%s/" % (B, slug)
    return ('<article class="loadmore-item noo_job style-1 post-1 type-noo_job no-featured">\n<a class="job-details-link" href="%s"></a>'
            '<div class="loop-item-content"><h3 class="loop-item-title">\n<a href="%s" title="%s">%s</a>\n</h3>'
            '<p class="content-meta"><span class="job-company" > <a href="%s/empresas/x/"><span >%s</span></a>\n</span>\n'
            '<span class="job-type"><a href="%s/job-type/x/"><span>%s</span></a></span>\n'
            '<span itemprop="jobLocation" itemscope itemtype="http://schema.org/Place" class="job-location">\n'
            '<a href="%s/job-location/x/"><em>%s</em></a>\n</span>\n<span class="job-date">\n<time class="entry-date" '
            'datetime="2026-12-23T16:52:41+00:00">\n<span class="job-date__posted" >\n%s\n</span>\n'
            '<span class="job-date__closing" >\n - %s\n</span>\n</time>\n</span>\n<span class="job-category">\n'
            '<a href="%s/job-category/x/"> Design</a> - <a href="%s/job-category/y/"> Marketing</a>\n</span></p></div>\n</article>\n'
            % (u, u, title, title, B, company, B, kind, B, place, posted, closing, B, B))


def page(n, total, ads, nxt=None):
    return ("<p>%d–%d de %d ofertas</p>" % ((n - 1) * 20 + 1, n * 20, total) + "".join(ads)
            + ('<a class="page-numbers" href="%s/ofertas/page/%d/">%d</a>' % (B, nxt, nxt) if nxt else ""))


P1 = page(1, 4, [advert("designer-1", "Designer &amp; Editor"), advert("old-post-2", "Old Post", closing="27 de Novembro, 2026"),
                 advert("intern-3", "Estagiário", kind="Estágio Profissional", place="Porto")], nxt=2)
P2 = page(2, 4, [advert("designer-1", "Designer &amp; Editor"), advert("video-4", "Editor de Vídeo", kind="Freelancer",
                                                                        posted="9 de Dezembro, 2026")])


class ARun(unittest.TestCase):
    def run_list(self, pages):
        m = load()
        sent = []

        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(argparse.Namespace(limit=None), get=get, today=dt.date(2026, 12, 23))
            except SystemExit as e:
                code = e.code or 0
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, sent

    def test_every_page_read_and_a_closed_post_counted_apart(self):
        recs, err, code, sent = self.run_list({B + "/ofertas/": P1, B + "/ofertas/page/2/": P2})
        self.assertEqual((code, sent), (0, [B + "/ofertas/", B + "/ofertas/page/2/"]))
        self.assertEqual([r["id"] for r in recs], ["designer-1", "intern-3", "video-4"])
        self.assertEqual(recs[0], {"source": "cargadetrabalhos", "country": "PT", "ledger_id": "cargadetrabalhos:designer-1",
                                   "id": "designer-1", "url": B + "/ofertas/designer-1/", "title": "Designer & Editor",
                                   "employer": "Some Studio", "place": "Lisboa", "type": "Full Time",
                                   "category": "Design - Marketing", "posted": "2026-12-23", "closes": "2027-01-23"})
        self.assertEqual((recs[1]["type"], recs[1]["place"]), ("Estágio Profissional", "Porto"))
        self.assertEqual(recs[2]["posted"], "2026-12-09")
        self.assertIn("2 page(s) read, to the end of the pager; 4 advert(s) of the 4 the site states", err)
        self.assertIn("1 past their closing day. **3 emitted.**", err)

    def test_a_failed_page_or_an_unreadable_date_is_partial(self):
        # page 1 states its own 3: only the page that failed can make this run partial
        recs, err, code, _ = self.run_list({B + "/ofertas/": P1.replace("de 4 ofertas", "de 3 ofertas")})
        self.assertEqual((code, len(recs)), (6, 2))
        self.assertIn("3 advert(s) of the 3 the site states", err)
        self.assertIn("1 page(s) read; ", err)
        self.assertIn(B + "/ofertas/page/2/: HTTP 404, no advert — not read, named here", err)
        bad = page(1, 1, [advert("designer-1", "Designer", closing="em breve")])
        recs, err, code, _ = self.run_list({B + "/ofertas/": bad})
        self.assertEqual((code, recs), (6, []))
        self.assertIn("an advert that does not read, named here: " + B + "/ofertas/designer-1/", err)


class TheAddressGuard(unittest.TestCase):
    def test_only_the_list_and_its_pager_pass(self):
        m = load()
        for u in (B + "/ofertas/", B + "/ofertas/page/2/", B + "/ofertas/page/12/"):
            self.assertTrue(m.addressed(u), u)
        for u in (B + "/ofertas/designer-1/", B + "/candidatos/x/", B + "/ofertas/?s=design", "http://cargadetrabalhos.pt/ofertas/",
                  "https://cargadetrabalhos.pt.evil.example/ofertas/", B + "/wp-sitemap-posts-noo_resume-1.xml"):
            self.assertFalse(m.addressed(u), u)


if __name__ == "__main__":
    unittest.main()
