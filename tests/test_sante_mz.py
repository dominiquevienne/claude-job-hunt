"""Seven boards whose page changed under their adapter, found by the health sweep of 2026-12-10 (#2159 to #2165).

SYNTHETIC adverts in the markup each site served that day; the older markup is read beside it where fronts still serve it."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location("_mz_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(fn, args):
    """`(exit code, stdout, stderr)`"""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(args)
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


class SevenPagesThatChangedUnderTheirAdapter(unittest.TestCase):

    def test_myjobmag_reads_featured_cards_and_follows_the_pager_s_own_address(self):
        mod, asked = load("myjobmag"), []

        def card(cls, slug):
            return (f'<li class="{cls}"><ul><li class="job-logo"><a  href="/jobs-at/acme" ><img src="/x.png" alt="Acme" /></a></li>'
                    f'<li class="job-info"><ul><li class="mag-b"><h2><a style=" " href="/job/{slug}">Clerk at Acme</a></h2></li>'
                    f'<li class="job-desc">Text</li><li class="job-item"><ul><li id="job-date">10 December, 2099</li></ul></li></ul></li></ul></li>')
        pages = {"/jobs": card("job-list-li job-featured", "a") + card("job-list-li", "b") + "<a href='/page/2'>2</a>", "/page/2": card("job-list-li", "c")}

        def request(url):
            asked.append(url)
            return 200, pages[url.replace("https://www.myjobmag.com", "")]
        mod.request = request
        code, out, _e = run(mod.cmd_list, argparse.Namespace(host="ng", days=None, pages=None, limit=None))
        self.assertEqual((code, [json.loads(x)["id"] for x in out.splitlines()]), (0, ["a", "b", "c"]))
        self.assertEqual(asked, ["https://www.myjobmag.com/jobs", "https://www.myjobmag.com/page/2"])
        pages["/jobs"], pages["/jobs/page/2"] = pages["/jobs"].replace("'/page/2'", "'/jobs/page/2'"), pages["/page/2"]
        asked.clear()
        run(mod.cmd_list, argparse.Namespace(host="ng", days=None, pages=None, limit=None))
        self.assertEqual(asked[1], "https://www.myjobmag.com/jobs/page/2", "the older pager is still followed")

    def test_myjobmag_sets_aside_a_call_to_suppliers_and_keeps_the_posts_that_handle_tenders(self):
        rx = load("myjobmag").TENDER_RE
        for t in ("Call for Expressions of Interest Vendor Registration and Prequalification at Pinnacle of Aid and Relief Organization",
                  "Request for Proposals: Audit Firm", "Invitation to Bid - Vehicles", "Tender for Cleaning Services", "RFQ 12/2026 Laptops", "Supplier Registration 2027"):
            self.assertTrue(rx.search(t), t)
        for t in ("Tender Officer at Acme", "Tenders Manager", "RFP Writer", "Procurement Officer (Indirect) at ReelFruit", "Vendor Relations Manager",
                  "Contractor Safety Officer"):
            self.assertFalse(rx.search(t), t)

    def test_myjobmag_counts_what_it_set_aside(self):
        mod = load("myjobmag")
        page = "".join(f'<li class="job-list-li"><ul><li class="job-info"><ul><li class="mag-b"><h2><a href="/job/{s}">{t}</a></h2></li>'
                       f'<li class="job-item"><ul><li id="job-date">10 December, 2099</li></ul></li></ul></li></ul></li>'
                       for s, t in (("a", "Clerk at Acme"), ("b", "Tender for Cleaning Services at Acme")))
        mod.request = lambda url: (200, page)
        _c, out, err = run(mod.cmd_list, argparse.Namespace(host="ng", days=None, pages=None, limit=None))
        self.assertEqual([json.loads(x)["id"] for x in out.splitlines()], ["a"])
        self.assertIn("1 call(s) to suppliers set aside", err)

    def test_secretcv_reads_links_whose_attributes_come_before_the_address(self):
        mod = load("secretcv")

        def card(attrs, firm):
            return (f'<div class="cv-job-box job-list job-content-box "><a {attrs}href="https://www.secretcv.com/acme/kasiyer-is-ilanlari-12" title="x"\n'
                    f'class="title lh-title ">Kasiyer</a>{firm}<span class="city d-grid "><span><i></i> Adana</span><small>İlan Tarihi: Bugün</small></span>'
                    '<a href="https://www.secretcv.com/giris-yap?redirect=1" class="btn">')
        new = card("data-link-tooltip data-job-detail-link ", '<a data-company-link data-link-tooltip href="https://www.secretcv.com/firma/acme-is-ilanlari"\nclass="company ">Acme</a>')
        (r,) = mod.cards(new)
        self.assertEqual((r["id"], r["title"], r["employer"], r["city"], r["age"]), ("12", "Kasiyer", "Acme", "Adana", "Bugün"))
        (r,) = mod.cards(card("", "Firma Adı Gizli"))
        self.assertEqual((r["id"], r["employer"]), ("12", None), "a hidden firm is no firm")

    def test_youthall_finds_its_section_when_the_heading_is_a_link_and_skips_the_featured_one(self):
        mod = load("youthall")

        def card(slug):
            return f'<div class="jobs">\n<a href="https://www.youthall.com/tr/acme/{slug}/"><h5>Stajyer</h5></a>\n</div>'
        for heading in ('<h2 class="c"><a href="/tr/is-ilanlari/" title="x">Tüm İlanlar</a>\n</h2>', "<h2> Tüm İlanlar </h2>"):
            with self.subTest(heading):
                rows = mod.parse_cards(f'<h2>Öne Çıkan İlanlar</h2>{card("one_1")}{heading}{card("two_2")}<h2>Filtreler</h2>{card("three_3")}')
                self.assertEqual([r["id"] for r in rows], ["acme:2"])
        self.assertIsNone(mod.parse_cards("<h2>Filtreler</h2>" + card("one_1")))

    UME = ('<div class="oferta-card-grid"><div class="oferta-card-cabecera">{tag}<h2 class="fs-5"><a href="/empleo-en_lara_contador-{n}" class="x">Contador</a></h2></div>'
           '<p class="oferta-card-descripcion mb-3">Llame al 0414-123.45.67</p><ul class="oferta-card-meta nav"><li class="nav-item"><span><svg><path d="M1"/></svg> Caracas</span></li>'
           '<li class="nav-item"><span><svg></svg> Publicación: 08/12/2026</span></li>{pay}</ul></div>')
    UME_OLD = ('<div class="item-normal"><h3><a href="empleo-en_guatemala_contador-{n}.html">Contador <i class="x"></i></a></h3><ul><li class="text-primary">Ubicación: Mixco | Estado: Guatemala</li>'
               '<li>Publicación: 09/12/2026 - Salario: A convenir</li></ul></div>')

    def test_unmejorempleo_reads_both_templates_and_counts_their_pages_as_each_does(self):
        mod, asked = load("unmejorempleo"), []
        new = lambda *ns: "Empleos 1 a 2 de 4" + "".join(self.UME.format(n=n, tag="", pay="") for n in ns)
        old = lambda *ns: "Empleos 1 a 2 de 4" + "".join(self.UME_OLD.format(n=n) for n in ns)
        for build, second in ((new, "np=2"), (old, "np=1")):
            asked.clear()

            def request(url, build=build):
                asked.append(url)
                return 200, build(1, 2) if "np" not in url else build(3, 4)
            mod.request = request
            code, out, err = run(mod.cmd_list, argparse.Namespace(host="www.unmejorempleo.com.ve", pages=None, all=True, limit=0))
            self.assertEqual((code, len(out.splitlines()), [u.split("?")[-1] for u in asked[1:]]), (0, 4, [second]), err)

    def test_unmejorempleo_new_card_and_new_advert_page(self):
        mod = load("unmejorempleo")
        pay = '<li class="nav-item"><span><svg></svg> Salario: A convenir</span></li>'
        a, b = mod.new_cards(self.UME.format(n=7, tag="<div>Oferta destacada</div>", pay=pay) + self.UME.format(n=8, tag="", pay=""), "www.unmejorempleo.com.ve", "VE")
        self.assertEqual((a["location"], a["posted"], a["salary_text"], a["featured"], a["region"]), ("Caracas", "2026-12-08", "A convenir", True, None))
        self.assertEqual((b["salary_text"], b["featured"], b["url"]), (None, None, "https://www.unmejorempleo.com.ve/empleo-en_lara_contador-8"))
        self.assertIn("[phone withheld]", a["summary"])
        mod.request = lambda url: (200, '<h1 class="fs-2">Contador</h1><h2 class="mt-4">Empresa</h2> <p class="ms-4"><a href="/e">Acme</a></p>'
                                        '<h2>Localidad</h2><p>Caracas</p><h2>Descripción de la Plaza</h2><p>Con experiencia</p>')
        code, out, err = run(mod.cmd_ad, argparse.Namespace(url="https://www.unmejorempleo.com.ve/empleo-en_lara_contador-7"))
        self.assertEqual(code, 0, err)
        r = json.loads(out)
        self.assertEqual((r["id"], r["title"], r["employer"], r["location"], r["description"]), ("7", "Contador", "Acme", "Caracas", "Con experiencia"))

    def test_rocken_keeps_page_one_when_the_rules_close_page_two(self):
        mod, asked = load("rocken"), []
        ad = lambda i: f'<a href="https://rocken.jobs/jobs/it/{i}_dev-101226/">x</a>' * 2
        pages = {1: "<title>7415 offene Stellen</title>" + ad("a1") + '<a href="/jobs/page/2/">2</a>', 2: ad("b2")}

        def get(url):
            asked.append(url)
            return 200, pages[2 if "/page/" in url else 1]
        mod.get = get
        args = argparse.Namespace(since=None, fetch=False, pages=None, limit=None)
        for allowed, code, ids, requests in ((False, 6, ["rocken:a1"], 1), (True, 0, ["rocken:a1", "rocken:b2"], 2)):
            with self.subTest(allowed):
                asked.clear()
                mod.robots_allowed = lambda host, path, allowed=allowed: {"allowed": allowed or "/page/" not in path, "rule": "/*/page/", "reason": "x"}
                got, out, err = run(mod.cmd_list, args)
                self.assertEqual((got, [x["id"] for x in json.loads(out)["ads"]], len(asked)), (code, ids, requests), err)
                self.assertEqual("10" not in err and "PARTIAL: 1 of the 7415" in err and "Disallow: /*/page/" in err, not allowed)

    def test_raadso_says_a_parked_domain_is_parked(self):
        mod = load("raadsojobs")
        for body, needle in (('<script>window._trfd.push({ap:"parking"})</script><a href="https://ads.example/">x</a>', "the domain is parked"), ("<html></html>", "the page changed shape")):
            mod.get = lambda url, body=body: (200, body)
            code, out, err = run(mod.cmd_list, argparse.Namespace(limit=None))
            self.assertEqual((code, out), (6, ""))
            self.assertIn(needle, err)
            self.assertNotIn("ads.example", err)


if __name__ == "__main__":
    unittest.main()
