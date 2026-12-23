"""`cubajobs.py` (#2733): invented pages in the board's WorkScout form. No test here reaches the network."""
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
B = "https://cubajobs.net"


def load():
    spec = importlib.util.spec_from_file_location("_t_cubajobs", os.path.join(SCRIPTS, "cubajobs.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: DAY
    return mod


def card(pid, title="Especialista Inventado", posted="2026-12-18", employer="Empresa Inventada"):
    when = f'<time datetime="{posted}">Publicado hace 4 días</time>' if posted else ""
    return (f'<li class="cj-feed-card job post-{pid} job_listing type-job_listing job_listing_category-contables '
            f'job-type-jornada-completa" data-job_id="{pid}"> <a class="cj-feed-card-link" href="{B}/job/puesto-{pid}/">'
            f' <div class="cj-feed-card-content"> <h2><span class="cj-feed-title-link">{title}</span></h2> '
            f'<p class="cj-feed-company jc"><b>{employer}</b></p> <div class="cj-feed-meta meta"> '
            f'<span class="cj-feed-location cj-job-location"><svg width="14"><path d="M1"/></svg>Cerro, La Habana</span> '
            f'<span class="cj-feed-employment"><span class="job-type x">Jornada completa</span></span> </div> </div> '
            f'<div class="cj-feed-card-footer"> <span class="cj-feed-date date">{when}</span></div></a></li>\n')


def page(cards, pages=()):
    nav = "".join(f'<li><a href="{B}/buscar-trabajo/?cj_job_page={n}" data-page="{n}">{n}</a></li>' for n in pages)
    return '<ul class="job_listings">' + "".join(cards) + "</ul><nav><ul>" + nav + "</ul></nav>"


class ARun(unittest.TestCase):
    def run_list(self, pages, *argv):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", *argv])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["id"] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_pager_is_walked_each_job_once_and_the_stale_ones_said(self):
        p1 = page([card(1), card(2, posted="2026-09-01")], pages=(2, 3))
        p2 = page([card(1), card(3, posted=None)], pages=(1, 3))
        p3 = page([card(4)], pages=(1, 2))
        ids, err, code, asked = self.run_list({f"{B}/buscar-trabajo/": (200, p1),
                                               f"{B}/buscar-trabajo/?cj_job_page=2": (200, p2),
                                               f"{B}/buscar-trabajo/?cj_job_page=3": (200, p3)})
        self.assertEqual((code, ids), (0, ["1", "2", "3", "4"]), err)
        self.assertEqual(asked, [f"{B}/buscar-trabajo/", f"{B}/buscar-trabajo/?cj_job_page=2",
                                 f"{B}/buscar-trabajo/?cj_job_page=3"])
        self.assertIn("4 distinct over 3 page(s) (the pager's highest: 3): 4 emitted, 1 posted more than 60 days ago "
                      "(likely stale), 1 with no date, 0 card(s) that do not read", err)

    def test_the_record(self):
        r = load().record(card(7, title="Auditor &amp; Contable"))
        self.assertEqual(r, {"source": "cubajobs", "country": "CU", "ledger_id": "cubajobs:7", "id": "7",
                             "url": f"{B}/job/puesto-7/", "title": "Auditor & Contable", "employer": "Empresa Inventada",
                             "place": "Cerro, La Habana", "contract": "Jornada completa", "category": "contables",
                             "posted": "2026-12-18"})
        self.assertIsNone(load().record(card(8, title=" ")))

    def test_a_failed_page_an_unreadable_card_or_an_empty_list_is_partial(self):
        ids, err, code, _ = self.run_list({f"{B}/buscar-trabajo/": (200, page([card(1)], pages=(2,)))})
        self.assertEqual((ids, code), (["1"], 6))
        self.assertIn("page 2 (404)", err)
        self.assertEqual(self.run_list({f"{B}/buscar-trabajo/": (200, page([card(1), card(2, title="")]))})[2], 6)
        ids, err, code, _ = self.run_list({f"{B}/buscar-trabajo/": (200, "<p>nada</p>" * 40)})
        self.assertEqual((ids, code), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)


class TheRequest(unittest.TestCase):
    def test_another_host_path_or_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://www.cubajobs.net/buscar-trabajo/", "http://cubajobs.net/buscar-trabajo/",
                    f"{B}/buscar-trabajo/?cj_job_page=1", f"{B}/buscar-trabajo/?cj_job_page=0",
                    f"{B}/buscar-trabajo/?search_location=La%20Habana", f"{B}/buscar-trabajo/?cj_job_page=2&x=1",
                    f"{B}/job/puesto-1/", f"{B}/wp-admin/", f"{B}/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
