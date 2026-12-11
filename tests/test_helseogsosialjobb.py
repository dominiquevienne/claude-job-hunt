"""Helse- og sosialjobb (`helseogsosialjobb.py`, #2152): its guard, in its own file (#2096)."""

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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def _mod():
    spec = importlib.util.spec_from_file_location("helseogsosialjobb_under_test", os.path.join(SCRIPTS, "helseogsosialjobb.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.gate = lambda url: None
    return mod


def _run(mod, pages, today, **args):
    """(exit code, records, stderr, the URLs asked) of one run over `pages`, with no network."""
    sent = []

    def get(url):
        sent.append(url)
        return (200, pages[url]) if url in pages else (404, "")
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(argparse.Namespace(**dict({"without_nav": False, "max_age": 60, "limit": None}, **args)), get=get, today=today)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent


# Specimens LIVE 2026-12-10 08:16-08:27Z, VERBATIM but for the advert's text: advert 1bf16480b0fa, which carries NAV's
# identifier, and advert dc76527ba360, whose page has no JobPosting at all.
NAV_AD = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"JobPosting","title":"Audiograf","descriptio'
    'n":"<p>Teksten.</p>","datePosted":"2026-12-08T00:00:00+01:00","hiringOrganization":{"@type":"Organization","name":"Finnm'
    'arkssykehuset HF"},"jobLocation":[{"@type":"Place","address":{"@type":"PostalAddress","addressLocality":"Hammerfest","ad'
    'dressCountry":"NO"}}],"identifier":{"@type":"PropertyValue","name":"Finnmarkssykehuset HF","value":"NAV-NO-67664-31a5e04'
    '4-9372-4fff-ae01-9a6caa9bad0f"},"url":"https://helseogsosialjobb.no/firma/finnmarkssykehuset-hf/jobb/audiograf-1bf16480b'
    '0fa","validThrough":"2027-01-03T00:00:00+01:00","employmentType":"FULL_TIME"}</script><div class="network-advert-facts">'
    '\n                    <h2>Om stillingen</h2>\n                    <dl>\n                        <div><dt>Arbeidsgiver</dt><'
    'dd>Finnmarkssykehuset HF</dd></div>                        <div><dt>Arbeidssted</dt><dd>Hammerfest (NO)</dd></div>      '
    '                  <div><dt>Publisert</dt><dd><time datetime="2026-12-08">2026-12-08</time></dd></div>                   '
    '     <div><dt>Søknadsfrist</dt><dd><time datetime="2027-01-03">2027-01-03</time></dd></div>                        <div>'
    '<dt>Yrkesområde</dt><dd><span class="network-advert-category">Spesialist</span></dd></div>                        <div><'
    'dt>Ansettelsesform</dt><dd>Full-time</dd></div>                    </dl>')
BARE_AD = ('<header class="network-advert-hero">\n        <div class="container">\n            <a class="network-advert-back" href="ht'
    'tps://helseogsosialjobb.no/jobb"><span aria-hidden="true">←</span> Alle ledige stillinger</a>\n            <div class="ne'
    'twork-advert-heading">\n                <div class="network-advert-heading-copy">\n                    <p class="network-a'
    'dvert-eyebrow">Dedicare</p>                    <h1>Intensivsykepleier i Dedicare - Fleksibel arbeidsgiver</h1>          '
    '          <div class="network-advert-meta">\n                                                <span>Full-time</span>      '
    '              </div>\n                </div>\n                                    <div class="network-advert-logo"><img sr'
    'c="/images/company_logo/company_30675_logo.png" alt="Dedicare"></div>\n                            </div>\n               '
    '     </div>\n    </header><div class="network-advert-facts">\n                    <h2>Om stillingen</h2>\n                 '
    '   <dl>\n                        <div><dt>Arbeidsgiver</dt><dd>Dedicare</dd></div>                                       '
    '         <div><dt>Publisert</dt><dd><time datetime="2026-10-21">2026-10-21</time></dd></div>                            '
    '                    <div><dt>Yrkesområde</dt><dd><span class="network-advert-category">Sykepleiere</span></dd></div>    '
    '                    <div><dt>Ansettelsesform</dt><dd>Full-time</dd></div>                    </dl>')
TODAY = datetime.date(2026, 12, 10)
NAV_ID = "NAV-NO-67664-31a5e044-9372-4fff-ae01-9a6caa9bad0f"


class HelseOgSosialjobbCountsNavsAdvertsApart(unittest.TestCase):
    """#2152."""

    MAP = "https://helseogsosialjobb.no/sitemap-jobs-2884.xml"

    def _url(self, i):
        return f"https://helseogsosialjobb.no/firma/dedicare/jobb/audiograf-{i:0>12}"

    def _pages(self, mod, ads):
        index = f"<sitemapindex><sitemap><loc>https://helseogsosialjobb.no/sitemap-companies-4.xml</loc></sitemap><sitemap><loc>{self.MAP}</loc></sitemap></sitemapindex>"
        pages = {mod.SITEMAP: index, self.MAP: "<urlset>" + "".join(f"<url><loc>{self._url(i)}</loc></url>" for i in ads) + "</urlset>"}
        return dict(pages, **{self._url(i): a for i, a in ads.items() if a})

    def _bare(self, posted):
        self.assertEqual(BARE_AD.count("2026-10-21"), 2)
        return BARE_AD.replace("2026-10-21", posted)

    def test_navs_adverts_are_emitted_and_named_unless_set_aside(self):
        mod = _mod()
        own = NAV_AD.replace(NAV_ID, "CE-1234")
        pages = self._pages(mod, {"a1": NAV_AD, "a2": own, "a3": BARE_AD})
        code, recs, err, sent = _run(mod, pages, TODAY, without_nav=True)
        self.assertEqual(sent, [mod.SITEMAP, self.MAP] + [self._url(i) for i in ("a1", "a2", "a3")])
        self.assertEqual([(r["id"][-2:], r["origin"], r["nav_uuid"]) for r in recs], [("a2", "board", None), ("a3", None, None)])
        self.assertIn("names 3 advert(s), 3 read, 0 unread: **2 emitted** (1 with no closing date, 1 whose page does not say where", err)
        self.assertIn("1 open advert(s) carry NAV's identifier, set aside (--without-nav)", err)
        self.assertEqual(code, 0)
        code, recs, err, _ = _run(mod, pages, TODAY)
        self.assertEqual(recs[0], {"source": "helseogsosialjobb", "country": "NO", "ledger_id": "helseogsosialjobb:0000000000a1",
                                   "id": "0000000000a1", "url": self._url("a1"), "title": "Audiograf", "employer": "Finnmarkssykehuset HF",
                                   "place": "Hammerfest", "places": ["Hammerfest"], "employment_type": "FULL_TIME", "posted": "2026-12-08",
                                   "closes": "2027-01-03", "origin": "nav", "nav_uuid": "31a5e044-9372-4fff-ae01-9a6caa9bad0f"})
        self.assertEqual(len(recs), 3)
        self.assertIn("emitted with `origin: nav` and `nav_uuid`", err)
        self.assertIn("**3 emitted**", err)

    def test_a_page_without_jobposting_is_read_from_its_own_block(self):
        mod = _mod()
        rec = _run(mod, self._pages(mod, {"a3": BARE_AD}), TODAY)[1][0]
        self.assertEqual((rec["title"], rec["employer"], rec["place"], rec["places"], rec["employment_type"], rec["posted"], rec["closes"]),
                         ("Intensivsykepleier i Dedicare - Fleksibel arbeidsgiver", "Dedicare", None, None, "FULL_TIME", "2026-10-21", None))
        counties = NAV_AD.replace('"addressLocality":"Hammerfest"', '"addressLocality":""').replace("Hammerfest (NO)", "Oslo (NO), Møre og Romsdal (NO)")
        rec = _run(mod, self._pages(mod, {"a1": counties}), TODAY)[1][0]
        self.assertEqual((rec["place"], rec["places"]), ("Oslo", ["Oslo", "Møre og Romsdal"]))

    def test_the_closing_date_decides_and_without_one_the_age_does(self):
        mod = _mod()
        own = NAV_AD.replace(NAV_ID, "CE-1234")
        ads = {"1": own.replace("2027-01-03", "2026-12-10"), "2": own.replace("2027-01-03", "2026-12-09"),
               "3": self._bare("2026-10-11"), "4": self._bare("2026-10-10"), "5": NAV_AD.replace("2027-01-03", "2026-12-09"),
               "6": own.replace("2026-12-08", "2026-03-19")}
        code, recs, err, _ = _run(mod, self._pages(mod, ads), TODAY)
        self.assertEqual([r["id"][-1] for r in recs], ["1", "3", "6"])     # closes today; sixty days old; old but dated
        self.assertIn("2 past their closing date, 1 with none and older than 60 days (--max-age), set aside; 0 open advert(s) carry NAV", err)

    def test_nothing_but_nav_set_aside_is_said_and_is_not_a_success(self):
        mod = _mod()
        code, recs, err, _ = _run(mod, self._pages(mod, {"a1": NAV_AD}), TODAY, without_nav=True)
        self.assertEqual((code, recs), (mod.EXIT_BROKEN, []))
        self.assertIn("every open advert came from NAV", err)

    def test_an_unread_page_is_named_and_a_limit_is_counted(self):
        mod = _mod()
        code, recs, err, _ = _run(mod, self._pages(mod, {"1": BARE_AD, "2": None, "3": "<h1>Feil</h1>"}), TODAY)
        self.assertEqual((len(recs), code), (1, mod.EXIT_PARTIAL))
        self.assertIn(f"{self._url('2')}: HTTP 404", err)
        self.assertIn("2 unread", err)
        code, recs, err, sent = _run(mod, self._pages(mod, {"1": BARE_AD, "2": BARE_AD}), TODAY, limit=1)
        self.assertEqual((len(recs), len(sent), code), (1, 3, 0))
        self.assertIn("1 not opened (--limit)", err)
        self.assertEqual(_run(mod, {mod.SITEMAP: "<sitemapindex/>"}, TODAY)[0], mod.EXIT_PARTIAL)


if __name__ == "__main__":
    unittest.main(verbosity=2)
