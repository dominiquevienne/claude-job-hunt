"""Praca.pl (`pracapl.py`, #2045). No network: `get` and `now` are handed in, and `gate` is stubbed.

The cards, the pager and the home page's button are copied VERBATIM from bodies served on
2026-12-10 (07:16-07:17Z, Claude-User, `fetch-body.py`). They carry no person's name, phone or
e-mail, so nothing in them was replaced.
"""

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

NOW = datetime.datetime(2026, 12, 10, 8, 16)
B = "https://www.praca.pl"

# A featured card («Oferta tygodnia»), one place in Poland.
WEEK = '''<li class="listing-v2__item listing-v2__item--week"
    data-ad-id="8024262"
    data-ad-title="Dyrektor / Dyrektorka Agencji"
>
    <div class="listing-v2__main">
        <div class="listing-v2__logo">
            <img class="listing-v2__logo-image" loading="lazy" src="https://static.praca.pl/2/b/aaaaaa-1.png" alt="Praca Prudential Polska Sp. z o.o.">
        </div>

        <div class="listing-v2__content">
                            <div class="listing-v2__badges">
                                            <span class="listing-v2__badge">
                            <i class="fal fa-bolt" aria-hidden="true"></i>Oferta tygodnia
                        </span>
                                                                            </div>
            
            <h3 class="listing-v2__heading">
                                    <a class="listing-v2__title" href="https://www.praca.pl/dyrektor-dyrektorka-agencji_11749047.html" title="Dyrektor / Dyrektorka Agencji">Dyrektor / Dyrektorka Agencji</a>
                            </h3>

            <p class="listing-v2__origin">
                <span class="listing-v2__company">
                                            <a class="listing-v2__employer" href="https://www.praca.pl/746088,prudential_polska_sp_z_o_o,warszawa,firma.html" title="Praca Prudential Polska Sp. z o.o.">Prudential Polska Sp. z o.o.</a>
                                                            <span class="listing-v2__separator" aria-hidden="true">·</span>
                </span>

                                    <span class="listing-v2__location" title="Polska, podlaskie, Białystok">
                                                    <i class="fal fa-location-dot" aria-hidden="true"></i>
                                                Białystok
                    </span>
                            </p>

                                        
                            <ul class="listing-v2__tags">
                                            <li class="listing-v2__tag listing-v2__tag--mode">
                                                        <span class="listing-v2__tag-text">Stacjonarna / Hybrydowa / Zdalna</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--neutral">
                                                        <span class="listing-v2__tag-text">Kontrakt B2B</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--neutral">
                                                        <span class="listing-v2__tag-text">Dyrektor / dyrektorka</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--neutral">
                                                        <span class="listing-v2__tag-text">Pełny etat</span>
                        </li>
                                    </ul>
                    </div>

                    <button type="button"
                    class="listing-v2__fav gtm-action-star"
                    aria-pressed="false"
                    data-observe-id="11749047"
                    data-ad-title="Dyrektor / Dyrektorka Agencji"
            >
                <i class="fal fa-heart listing-v2__fav-icon" aria-hidden="true"></i>
                <i class="fal fa-spinner-third listing-v2__fav-spinner" aria-hidden="true"></i>
                <span class="sr-only">Obserwuj ofertę Dyrektor / Dyrektorka Agencji</span>
            </button>
            </div>

    
    <div class="listing-v2__footer">
        <span class="listing-v2__published">2 dni temu</span>
                    <button type="button"
                    class="listing-v2__teaser-btn"
                    data-listing-v2-toggle="teaser"
                    aria-expanded="false"
                    aria-controls="listingV2TeaserlistingV2749853Ad8024262-1"
            >
                <span>Pokaż opis</span>
                <i class="fal fa-chevron-down listing-v2__chevron" aria-hidden="true"></i>
            </button>
            </div>

            <div class="listing-v2__teaser" id="listingV2TeaserlistingV2749853Ad8024262-1">
            <div class="listing-v2__teaser-inner">
                <p class="listing-v2__teaser-text">Za co będziesz odpowiadać: własny biznes przychodowy i zarządzanie zespołem sprzedaży, rekrutację i wdrożenie nowych Konsultantów ds. Planowania Finansowego oraz Menedżerów, budowanie portfela Klientów poprzez aktywną sprzedaż własną, zapewnienie wsparcia współpracownikom na...</p>
            </div>
        </div>
    </li>'''

# One place in Germany, a salary, no working mode.
GERMANY = '''<li class="listing-v2__item"
    data-ad-id="8013393"
    data-ad-title="Operator wózka widłowego frontowego  (K/M)"
>
    <div class="listing-v2__main">
        <div class="listing-v2__logo">
            <img class="listing-v2__logo-image" loading="lazy" src="https://static.praca.pl/f/b/logo-8.png" alt="Praca Operis HR sp. z o.o.">
        </div>

        <div class="listing-v2__content">
                            <div class="listing-v2__badges">
                                                                <span class="listing-v2__badge listing-v2__badge--recommended">
                            <i class="fal fa-star" aria-hidden="true"></i>Polecamy
                        </span>
                                                        </div>
            
            <h3 class="listing-v2__heading">
                                    <a class="listing-v2__title" href="https://www.praca.pl/operator-wozka-widlowego-frontowego-k-m_11718069.html#e6cf4e3c4d3728e39f04f7c2f1b4da1b" title="Operator wózka widłowego frontowego  (K/M)">Operator wózka widłowego frontowego  (K/M)</a>
                            </h3>

            <p class="listing-v2__origin">
                <span class="listing-v2__company">
                                            <a class="listing-v2__employer" href="https://www.praca.pl/1009192,operis_hr_sp_z_o_o,swidnica,firma.html" title="Praca Operis HR sp. z o.o.">Operis HR sp. z o.o.</a>
                                                            <span class="listing-v2__separator" aria-hidden="true">·</span>
                </span>

                                    <span class="listing-v2__location" title="Niemcy, Emden">
                                                    <span class="listing-v2__hint" tabindex="0">
                                <i class="fal fa-arrows-rotate listing-v2__relocation" aria-hidden="true"></i>
                                <span class="listing-v2__hint-bubble">Relokacja</span>
                            </span>
                                                Niemcy, Emden
                    </span>
                            </p>

                                        
                            <ul class="listing-v2__tags">
                                            <li class="listing-v2__tag listing-v2__tag--salary">
                                                        <span class="listing-v2__tag-text">11 500 - 13 500 zł brutto/mies.</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--neutral">
                                                        <span class="listing-v2__tag-text">Umowa o pracę</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--neutral">
                                                        <span class="listing-v2__tag-text">Pracownik fizyczny / pracowniczka fizyczna</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--neutral">
                                                        <span class="listing-v2__tag-text">Pełny etat</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--vacancies">
                            <i class="fal fa-users" aria-hidden="true"></i>                            <span class="listing-v2__tag-text">Szukamy kilku pracowników</span>
                        </li>
                                    </ul>
                    </div>

                    <button type="button"
                    class="listing-v2__fav gtm-action-star"
                    aria-pressed="false"
                    data-observe-id="11718069"
                    data-ad-title="Operator wózka widłowego frontowego  (K/M)"
            >
                <i class="fal fa-heart listing-v2__fav-icon" aria-hidden="true"></i>
                <i class="fal fa-spinner-third listing-v2__fav-spinner" aria-hidden="true"></i>
                <span class="sr-only">Obserwuj ofertę Operator wózka widłowego frontowego  (K/M)</span>
            </button>
            </div>

    
    <div class="listing-v2__footer">
        <span class="listing-v2__published">3 dni temu</span>
                    <button type="button"
                    class="listing-v2__teaser-btn"
                    data-listing-v2-toggle="teaser"
                    aria-expanded="false"
                    aria-controls="listingV2TeaserlistingV292303Ad8013393-12"
            >
                <span>Pokaż opis</span>
                <i class="fal fa-chevron-down listing-v2__chevron" aria-hidden="true"></i>
            </button>
            </div>

            <div class="listing-v2__teaser" id="listingV2TeaserlistingV292303Ad8013393-12">
            <div class="listing-v2__teaser-inner">
                <p class="listing-v2__teaser-text">Transport oraz rozmieszczanie palet w magazynie; Kontrola stanu przewożonych towarów; Przestrzeganie zasad bezpieczeństwa i dbanie o powierzony sprzęt;</p>
            </div>
        </div>
    </li>'''

# Three regions, the employer masked by the site.
REGIONS = '''<li class="listing-v2__item"
    data-ad-id="8001498"
    data-ad-title="Specjalista / Specjalistka ds. Sprzedaży B2B"
>
    <div class="listing-v2__main">
        <div class="listing-v2__logo">
            <img class="listing-v2__logo-image" loading="lazy" src="/praca2/assets/images/offer/building.svg" alt="Praca Klient portalu Praca.pl">
        </div>

        <div class="listing-v2__content">
            
            <h3 class="listing-v2__heading">
                                    <button type="button"
                            class="listing-v2__title listing-v2__title--toggle"
                            data-listing-v2-toggle="regions"
                            aria-expanded="false"
                            aria-controls="listingV2RegionslistingV2858701Ad8001498-2"
                    >Specjalista / Specjalistka ds. Sprzedaży B2B</button>
                            </h3>

            <p class="listing-v2__origin">
                <span class="listing-v2__company">
                                            <span class="listing-v2__employer">Klient portalu Praca.pl</span>
                                                            <span class="listing-v2__separator" aria-hidden="true">·</span>
                </span>

                                    <button type="button"
                            class="listing-v2__regions-toggle"
                            data-listing-v2-toggle="regions"
                            aria-expanded="false"
                            aria-controls="listingV2RegionslistingV2858701Ad8001498-2"
                    >
                        <i class="fal fa-location-dot" aria-hidden="true"></i>
                        <span>3 regiony</span>
                        <i class="fal fa-chevron-down listing-v2__chevron" aria-hidden="true"></i>
                    </button>
                            </p>

            
                            <ul class="listing-v2__tags">
                                            <li class="listing-v2__tag listing-v2__tag--salary">
                                                        <span class="listing-v2__tag-text">12 000 zł / mies. (w zal. od umowy)</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--mode">
                                                        <span class="listing-v2__tag-text">Mobilna</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--neutral">
                                                        <span class="listing-v2__tag-text">Kontrakt B2B / umowa agencyjna</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--neutral">
                                                        <span class="listing-v2__tag-text">Specjalista / specjalistka (mid)</span>
                        </li>
                                            <li class="listing-v2__tag listing-v2__tag--nocv">
                            <i class="fal fa-clipboard-user" aria-hidden="true"></i>                            <span class="listing-v2__tag-text">Aplikuj bez CV</span>
                        </li>
                                    </ul>
                    </div>

            </div>

            <div class="listing-v2__regions" id="listingV2RegionslistingV2858701Ad8001498-2">
            <div class="listing-v2__regions-inner">
                <p class="listing-v2__regions-header">Wybierz region · 3 regiony</p>
                <ul class="listing-v2__regions-list">
                                            <li class="listing-v2__region">
                            <a class="listing-v2__region-link" href="https://www.praca.pl/specjalista-specjalistka-ds-sprzedazy-b2b_11691300.html#5da2f2f1604ea9ab554373d03ea7b71c" title="Specjalista / Specjalistka ds. Sprzedaży B2B, Bielsko-Biała">
                                <i class="fal fa-location-dot listing-v2__region-icon" aria-hidden="true"></i><span class="listing-v2__region-text">Bielsko-Biała</span>
                            </a>
                                                            <button type="button"
                                        class="listing-v2__fav listing-v2__fav--region gtm-action-star"
                                        aria-pressed="false"
                                        data-observe-id="11691300"
                                        data-ad-title="Specjalista / Specjalistka ds. Sprzedaży B2B, Bielsko-Biała"
                                >
                                    <i class="fal fa-heart listing-v2__fav-icon" aria-hidden="true"></i>
                                    <i class="fal fa-spinner-third listing-v2__fav-spinner" aria-hidden="true"></i>
                                    <span class="sr-only">Obserwuj ofertę Specjalista / Specjalistka ds. Sprzedaży B2B w lokalizacji Bielsko-Biała</span>
                                </button>
                                                    </li>
                                            <li class="listing-v2__region">
                            <a class="listing-v2__region-link" href="https://www.praca.pl/specjalista-specjalistka-ds-sprzedazy-b2b_11691318.html#5da2f2f1604ea9ab554373d03ea7b71c" title="Specjalista / Specjalistka ds. Sprzedaży B2B, Tychy">
                                <i class="fal fa-location-dot listing-v2__region-icon" aria-hidden="true"></i><span class="listing-v2__region-text">Tychy</span>
                            </a>
                                                            <button type="button"
                                        class="listing-v2__fav listing-v2__fav--region gtm-action-star"
                                        aria-pressed="false"
                                        data-observe-id="11691318"
                                        data-ad-title="Specjalista / Specjalistka ds. Sprzedaży B2B, Tychy"
                                >
                                    <i class="fal fa-heart listing-v2__fav-icon" aria-hidden="true"></i>
                                    <i class="fal fa-spinner-third listing-v2__fav-spinner" aria-hidden="true"></i>
                                    <span class="sr-only">Obserwuj ofertę Specjalista / Specjalistka ds. Sprzedaży B2B w lokalizacji Tychy</span>
                                </button>
                                                    </li>
                                            <li class="listing-v2__region">
                            <a class="listing-v2__region-link" href="https://www.praca.pl/specjalista-specjalistka-ds-sprzedazy-b2b_11691321.html#5da2f2f1604ea9ab554373d03ea7b71c" title="Specjalista / Specjalistka ds. Sprzedaży B2B, Żywiec">
                                <i class="fal fa-location-dot listing-v2__region-icon" aria-hidden="true"></i><span class="listing-v2__region-text">Żywiec</span>
                            </a>
                                                            <button type="button"
                                        class="listing-v2__fav listing-v2__fav--region gtm-action-star"
                                        aria-pressed="false"
                                        data-observe-id="11691321"
                                        data-ad-title="Specjalista / Specjalistka ds. Sprzedaży B2B, Żywiec"
                                >
                                    <i class="fal fa-heart listing-v2__fav-icon" aria-hidden="true"></i>
                                    <i class="fal fa-spinner-third listing-v2__fav-spinner" aria-hidden="true"></i>
                                    <span class="sr-only">Obserwuj ofertę Specjalista / Specjalistka ds. Sprzedaży B2B w lokalizacji Żywiec</span>
                                </button>
                                                    </li>
                                    </ul>
            </div>
        </div>
    
    <div class="listing-v2__footer">
        <span class="listing-v2__published">przed chwilą</span>
                    <button type="button"
                    class="listing-v2__teaser-btn"
                    data-listing-v2-toggle="teaser"
                    aria-expanded="false"
                    aria-controls="listingV2TeaserlistingV2858701Ad8001498-2"
            >
                <span>Pokaż opis</span>
                <i class="fal fa-chevron-down listing-v2__chevron" aria-hidden="true"></i>
            </button>
            </div>

            <div class="listing-v2__teaser" id="listingV2TeaserlistingV2858701Ad8001498-2">
            <div class="listing-v2__teaser-inner">
                <p class="listing-v2__teaser-text">Doradztwo i sprzedaż skutecznych rozwiązań promocyjnych dla sektora B2B. Efektywna realizacja planów sprzedażowych poprzez pozyskiwanie nowych kontraktów i współpracę z dotychczasowymi klientami. Kreowanie profesjonalnego wizerunku firmy jako stabilnego i rzetelnego partnera w biznesie....</p>
            </div>
        </div>
    </li>'''

PAGER = '''<div id="pagination" class="pagination">
                <div class="pagination__pages-buttons" role="navigation">
            
            
            <span class="pagination__item pagination__item--current">1</span>

                                                                        <a class="pagination__item" title="Strona 2"  href="/oferty-pracy_2.html">2</a>
                                                                                <a class="pagination__item" title="Strona 3"  href="/oferty-pracy_3.html">3</a>
                                                                                <a class="pagination__item" title="Strona 4"  href="/oferty-pracy_4.html">4</a>
                                                                                <a class="pagination__item" title="Strona 5"  href="/oferty-pracy_5.html">5</a>
                                    
                        <span aria-hidden="true">z&nbsp;&nbsp;<a class="pagination__item pagination__item--last" href="/oferty-pracy_172.html">172</a></span>

                            <a class="pagination__item pagination__item--next" title="Następna strona" href="/oferty-pracy_2.html">
                    Następna
                </a>
                    </div>
    </div>'''

HOME = '''<button type="button"
                    class="gtm-hp-offers-chip hp-offers__chip hp-offers__chip--active"
                    aria-pressed="true"
                    aria-controls="todayOffersPanel1"
                    data-hp-offers-chip
                    data-more-count="13258"
                    data-more-text="Zobacz wszystkie 13 258 ofert"
                    data-more-url="/oferty-pracy.html"
            >Oferty tygodnia</button>'''

NO_OFFERS = '<p class="al__no-offers-title">Nie znaleźliśmy ofert pracy spełniających wybrane kryteria.</p>'


def load():
    spec = importlib.util.spec_from_file_location("_t2045_pracapl", os.path.join(SCRIPTS, "pracapl.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.gate = lambda url: None
    return mod


def pager(last):
    return PAGER.replace("oferty-pracy_172.html", f"oferty-pracy_{last}.html").replace(">172<", f">{last}<")


def card(ad, title=None, shown=None):
    out = WEEK.replace('data-ad-id="8024262"', f'data-ad-id="{ad}"')
    if title:
        out = out.replace("Dyrektor / Dyrektorka Agencji", title)
    if shown:
        out = out.replace("2 dni temu", shown)
    return out


def url(n):
    return f"{B}/oferty-pracy.html" if n == 1 else f"{B}/oferty-pracy_{n}.html"


class Base(unittest.TestCase):
    def setUp(self):
        self.mod = load()

    def walk(self, served, **opts):
        """`served`: {number: body or (code, body)}; the home page is served unless `home=` says otherwise."""
        home = opts.pop("home", (200, HOME))
        sent = []

        def get(u):
            sent.append(u)
            if u == B + "/":
                return home
            for n, v in served.items():
                if u == url(n):
                    return v if isinstance(v, tuple) else (200, v)
            return 404, ""

        a = argparse.Namespace(**{"limit": None, "pages": None, "max_age": 60, **opts})
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.cmd_list(a, get=get, now=NOW)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


class TheServedCardsReadExactly(Base):
    def test_one_place_in_poland(self):
        code, recs, err, _ = self.walk({1: WEEK + pager(1)})
        self.assertEqual(recs, [{
            "source": "pracapl", "country": "PL", "ledger_id": "pracapl:8024262", "id": "8024262",
            "url": B + "/dyrektor-dyrektorka-agencji_11749047.html", "region_urls": None,
            "title": "Dyrektor / Dyrektorka Agencji", "employer": "Prudential Polska Sp. z o.o.",
            "place": "Polska, podlaskie, Białystok", "mode": "Stacjonarna / Hybrydowa / Zdalna",
            "salary_as_shown": None, "updated": "2026-12-08"}])
        self.assertEqual(code, 0)

    def test_one_place_abroad_takes_the_country_its_card_names(self):
        rec = self.walk({1: GERMANY + pager(1)})[1][0]
        self.assertEqual((rec["country"], rec["place"], rec["salary_as_shown"], rec["mode"], rec["updated"]),
                         ("DE", "Niemcy, Emden", "11 500 - 13 500 zł brutto/mies.", None, "2026-12-07"))
        self.assertEqual(rec["url"], B + "/operator-wozka-widlowego-frontowego-k-m_11718069.html")   # no `#…` tracking part
        self.assertEqual(rec["title"], "Operator wózka widłowego frontowego (K/M)")

    def test_several_regions_keep_every_page_and_assume_no_country(self):
        _, recs, err, _ = self.walk({1: REGIONS + pager(1)})
        rec = recs[0]
        self.assertEqual(rec["place"], "Bielsko-Biała; Tychy; Żywiec")
        self.assertEqual(rec["region_urls"], [B + f"/specjalista-specjalistka-ds-sprzedazy-b2b_{n}.html"
                                              for n in (11691300, 11691318, 11691321)])
        self.assertEqual(rec["url"], rec["region_urls"][0])
        self.assertIsNone(rec["country"])
        self.assertIsNone(rec["employer"])                  # «Klient portalu Praca.pl» is a mask, not an employer
        self.assertEqual((rec["title"], rec["updated"]), ("Specjalista / Specjalistka ds. Sprzedaży B2B", "2026-12-10"))
        self.assertIn("1 for several regions without a country, 0 other(s) without a country, 1 with the employer masked", err)

    def test_only_the_named_keys_leave_and_the_teaser_does_not(self):
        _, recs, _, _ = self.walk({1: WEEK + GERMANY + REGIONS + pager(1)})
        self.assertEqual(len(recs), 3)
        self.assertEqual([tuple(r) for r in recs], [self.mod.KEEP] * 3)
        self.assertEqual(set(self.mod.KEEP), {"source", "country", "ledger_id", "id", "url", "region_urls", "title",
                                              "employer", "place", "mode", "salary_as_shown", "updated"})
        blob = json.dumps(recs, ensure_ascii=False)
        for teaser in ("Za co będziesz odpowiadać", "Transport oraz rozmieszczanie", "Doradztwo i sprzedaż"):
            self.assertIn(teaser, WEEK + GERMANY + REGIONS)
            self.assertNotIn(teaser, blob)

    def test_a_country_name_not_in_the_table_is_none_and_printed(self):
        _, recs, err, _ = self.walk({1: GERMANY.replace('title="Niemcy, Emden"', 'title="Atlantyda, Emden"') + pager(1)})
        self.assertIsNone(recs[0]["country"])
        self.assertIn("1 other(s) without a country (Atlantyda)", err)


class TheWalkFollowsThePager(Base):
    def test_every_page_to_the_last_named_then_the_stated_total(self):
        code, recs, err, sent = self.walk({1: WEEK + pager(3), 2: GERMANY + pager(3), 3: REGIONS + pager(3)})
        self.assertEqual(sent, [url(1), url(2), url(3), B + "/"])
        self.assertEqual([r["id"] for r in recs], ["8024262", "8013393", "8001498"])
        self.assertIn("**emitted 3 over 3 pages**, 3 distinct card(s) linking 5 advert page(s); 0 repeat(s)", err)
        self.assertIn("the home page states 13258 offers, where each region of a card is one: +13253 against the 5 advert "
                      "pages linked, +13255 against the cards emitted (what is left against the pages linked is not explained).", err)
        self.assertEqual(code, 0)

    def test_the_served_pager_names_172(self):
        self.assertEqual(self.mod.last_page(PAGER), 172)

    def test_a_list_that_grows_or_shrinks_is_followed(self):
        _, _, _, sent = self.walk({1: card(1) + pager(2), 2: card(2) + pager(3), 3: card(3) + pager(3)})
        self.assertEqual(sent[:-1], [url(1), url(2), url(3)])
        code, recs, _, sent = self.walk({1: card(1) + pager(3), 2: card(2) + pager(2)})
        self.assertEqual((sent[:-1], len(recs), code), ([url(1), url(2)], 2, 0))

    def test_the_sites_own_no_offer_page_is_the_end_and_not_an_unread_page(self):
        code, recs, err, _ = self.walk({1: card(1) + pager(2), 2: NO_OFFERS})
        self.assertEqual((code, len(recs)), (0, 1))
        self.assertIn("ends here", err)

    def test_a_repeated_id_is_emitted_once_and_counted(self):
        code, recs, err, _ = self.walk({1: WEEK + pager(2), 2: WEEK + GERMANY + pager(2)})
        self.assertEqual([r["id"] for r in recs], ["8024262", "8013393"])
        self.assertIn("1 repeat(s) of an id, 0 of them with more regions", err)
        self.assertIn("up to 1 advert(s) can have slipped between two of them", err)

    def test_the_fuller_card_of_an_id_wins_in_either_order(self):
        narrow = card(8001498)                                  # page 1 features ONE region of the same advert
        for first, second in ((narrow, REGIONS), (REGIONS, narrow)):
            _, recs, err, _ = self.walk({1: first + pager(2), 2: second + pager(2)})
            self.assertEqual([len(r["region_urls"]) for r in recs], [3])
            self.assertIn(f"1 repeat(s) of an id, {int(first is narrow)} of them with more regions", err)

    def test_two_adverts_with_one_title_are_two(self):
        self.assertEqual(len(self.walk({1: card(1) + card(2) + pager(1)})[1]), 2)

    def test_pages_and_limit_say_that_they_stopped(self):
        p = {n: card(n) + card(n + 10) + pager(3) for n in (1, 2, 3)}
        code, recs, err, sent = self.walk(p, pages=2)
        self.assertEqual((len(recs), sent[:-1], code), (4, [url(1), url(2)], 0))
        self.assertIn("stopped by --pages 2: 1 page(s) of 3 not asked", err)
        code, recs, err, sent = self.walk(p, limit=3)
        self.assertEqual((len(recs), sent[:-1]), (3, [url(1), url(2)]))
        self.assertIn("1 read but held back by --limit", err)
        self.assertIn("stopped by --limit 3: 1 page(s) of 3 not asked", err)

    def test_no_stated_total_is_said(self):
        for home in ((200, "<html></html>"), (503, "")):
            code, _, err, _ = self.walk({1: WEEK + pager(1)}, home=home)
            self.assertIn(f"no total is stated (home page: HTTP {home[0]})", err)
            self.assertEqual(code, 0)


class ReasonsToSetAside(Base):
    def test_older_than_the_window_is_counted_and_the_edge_is_kept(self):
        _, recs, err, _ = self.walk({1: card(1, shown="60 dni temu") + card(2, shown="61 dni temu") + pager(1)})
        self.assertEqual([(r["id"], r["updated"]) for r in recs], [("1", "2026-10-11")])
        self.assertIn("set aside: 1 shown before 2026-10-11 (--max-age 60)", err)

    def test_a_day_that_does_not_read_is_emitted_and_counted_undated(self):
        _, recs, err, _ = self.walk({1: card(1, shown="niedawno") + pager(1)})
        self.assertIsNone(recs[0]["updated"])
        self.assertIn("1 undated", err)

    def test_explicit_titles_only(self):
        away = {"Przetarg na dostawę sprzętu": "tender", "Zapytanie ofertowe nr 3": "tender", "Stypendium dla studentów": "grant",
                "Szukam pracy jako kierowca": "looking for work", "Modelka erotyczna": "adult content"}
        for t, why in away.items():
            _, recs, err, _ = self.walk({1: card(1, title=t) + card(2) + pager(1)})
            self.assertEqual([r["id"] for r in recs], ["2"], t)
            self.assertIn(f"1 {why}", err)
        # titles the live list carried on 2026-12-10, every one a job
        for t in ("Specjalista / Specjalistka ds. przetargów i zamówień publicznych", "Masażystka / Masażysta",
                  "Psychoterapeuta os. dorosłe / Psycholog dziecięcy / Seksuolog", "Specjalista ds. zamówień publicznych (K/M)"):
            self.assertIsNone(self.mod.aside(t), t)
        # composed here, not served: the word inside a title does not make the advert a tender
        self.assertIsNone(self.mod.aside("Asystent / Asystentka (przetarg i oferty)"))


class AMisreadingIsNeverAnEmptyBoard(Base):
    def test_a_first_page_without_a_card_is_partial(self):
        for first in ("<html></html>", (403, ""), WEEK.replace("listing-v2__item", "listing-v3__item") + pager(1), NO_OFFERS):
            code, recs, err, _ = self.walk({1: first})
            self.assertEqual((code, recs), (self.mod.EXIT_PARTIAL, []))
            self.assertIn("not an empty board", err)

    def test_an_unread_page_is_named_and_the_walk_goes_on(self):
        code, recs, err, sent = self.walk({1: card(1) + pager(3), 2: (500, ""), 3: card(3) + pager(3)})
        self.assertEqual((code, [r["id"] for r in recs]), (self.mod.EXIT_PARTIAL, ["1", "3"]))
        self.assertIn("unread: page 2;", err)
        code, _, err, _ = self.walk({1: card(1) + pager(2), 2: "<html>changed</html>"})     # 200, no card, no «no offer»
        self.assertEqual(code, self.mod.EXIT_PARTIAL)

    def test_three_unread_pages_in_a_row_stop_the_walk(self):
        code, recs, err, sent = self.walk({1: card(1) + pager(9)})
        self.assertEqual(sent[:-1], [url(1), url(2), url(3), url(4)])
        self.assertIn("stopped after 3 unread pages in a row: 5 page(s) of 9 not asked", err)
        self.assertEqual((code, len(recs)), (self.mod.EXIT_PARTIAL, 1))

    def test_cards_without_a_pager_are_partial(self):
        code, recs, err, _ = self.walk({1: WEEK + PAGER.replace("pagination__item--last", "pagination__end")})
        self.assertEqual((code, len(recs)), (self.mod.EXIT_PARTIAL, 1))
        self.assertIn("unread: the pager of page 1;", err)

    def test_a_card_without_id_title_or_link_is_misread_and_partial(self):
        for broken in (WEEK.replace("data-ad-id=", "data-x="), WEEK.replace("data-ad-title=", "data-x="),
                       WEEK.replace('class="listing-v2__title"', 'class="t"')):
            code, recs, err, _ = self.walk({1: broken + GERMANY + pager(1)})
            self.assertEqual((code, [r["id"] for r in recs]), (self.mod.EXIT_PARTIAL, ["8013393"]))
            self.assertIn("1 card(s) misread", err)


class TheDayShownIsReadInPolishTime(Base):
    def test_every_form(self):
        day = {"przed chwilą": "2026-12-10", "1 godzinę temu": "2026-12-10", "8 godzin temu": "2026-12-10",
               "9 godzin temu": "2026-12-09", "2 godziny temu": "2026-12-10", "20 minut temu": "2026-12-10",
               "wczoraj": "2026-12-09", "3 dni temu": "2026-12-07", "tydzień temu": "2026-12-03", "2 tygodnie temu": "2026-11-26",
               "miesiąc temu": "2026-11-10"}
        for label, want in day.items():
            self.assertEqual(self.mod.shown_day(label, NOW).isoformat(), want, label)
        for label in ("", "niedawno", "10.12.2026", "za 3 dni"):
            self.assertIsNone(self.mod.shown_day(label, NOW), label)

    def test_the_clock_changes_with_the_season(self):
        for utc, hours in (((2026, 12, 10, 7), 1), ((2026, 7, 1, 7), 2), ((2026, 3, 29, 0, 59), 1), ((2026, 3, 29, 1), 2),
                           ((2026, 10, 25, 0, 59), 2), ((2026, 10, 25, 1), 1)):
            u = datetime.datetime(*utc)
            self.assertEqual(self.mod.polish_now(u) - u, datetime.timedelta(hours=hours), utc)


class TheGuardIsTakenOnTheExactUrl(unittest.TestCase):
    def test_gate_asks_claude_user_and_refuses(self):
        spec = importlib.util.spec_from_file_location("_t2045_gate", os.path.join(SCRIPTS, "pracapl.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        asked = []
        for verdict, want in ((True, 0), (False, mod.EXIT_REFUSED), (None, mod.EXIT_UNKNOWN)):
            def stub(host, path, agents=None, v=verdict):
                asked.append((host, path, agents))
                return {"allowed": v, "reason": "bench"}
            mod.robots_allowed = stub
            code = 0
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    mod.gate(url(2))
                except SystemExit as e:
                    code = e.code
            self.assertEqual(code, want)
        self.assertEqual(set(asked), {("www.praca.pl", "/oferty-pracy_2.html", ("claude-user",))})


if __name__ == "__main__":
    unittest.main(verbosity=2)
