"""Lento.pl — `lento.py`, #2047. No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import re
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

# Served 2026-12-10 07:16-07:19Z (Claude-User, `fetch-body.py`), VERBATIM except where said: a private
# person's name and the one telephone number are replaced by synthetic ones.
ABROAD = '<div class="tablelist-tr  gray hash" data-id="16401706" id="PnAC55SMukuAtTwjX8dH-at0Fyeb3yqwQ8y5Fy-pb7rGHim1I7l9mt7JpC2jB8qe57jskQyohRCc_d1qNkfqRfV1HVj4QGMUzuEbtKMNGiU="><div class="thumb-list-row thumb-list-row-small thumb-list-row-cover-show"><div class="data-list-item hidden-xs"><span>wczoraj  </span> 23:21</div><div class="thumb-list thumb-list-small"><div class="nphoto licon-category licon-10003"></div></div></div><div class="desc-list-row  desc-list-row-cover-show"><div class="nowrap visible-xs-block relative"><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="16401706" data-toggle="tooltip" data-placement="top"></div></div><a href="https://szczecin.lento.pl/elektryk-przemyslowy-austria-3000-netto,16401706.html" class="title-list-item">Elektryk Przemysłowy Austria 3000 € netto - weekend w domu !</a><p class="hidden-xs margin-bottom-5 text-14 hyphens-auto">️ ELEKTRYK PRZEMYSŁOWY - Austria, Gleisdorf\n\n Start pracy: 18.01.2027 r.\n Stałe zatrudnienie do: 30.06.2027 r.\n ...</p><div class="param-list-row"><div class="padding-top-2"><span class="text-15"> od <span class="text-b">14398 zł</span>  do <span class="text-b">16671 zł</span> </span>/mies. brutto</div><div class="param-list-item param-list-atrr-item"><span class="list-atrr-item-tab"><a href="https://reguly.lento.pl/praca/dam-prace/produkcja.html" class="nowrap">Produkcja</a></span><span class="list-atrr-item-tab">Pełny etat</span><span class="list-atrr-item-tab">Umowa o pracę</span></div><div class="param-list-item param-list-atrr-item"><span class="mark-pointer licon-house-l margin-right-5">Anna Przykładowa</span> <span class="inline-block"><a href="https://szczecin.lento.pl/praca/dam-prace/praca-za-granica.html" class="mark-pointer licon-pin-f">Szczecin</a></span></div><div class="visible-xs-block nowrap-tooltip param-list-item"><span class="data-list-xs-item licon-clock-l"><span>wczoraj  </span> 23:21</span></div></div></div><div class="atr-list-row nowrap-tooltip hidden-xs"><div class="atr-list-col"></div><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="16401706"  data-toggle="tooltip" data-placement="top"></div></div></div>'  # page 1; employer's name synthetic
UNLINKED = '<div class="tablelist-tr  gray hash" data-id="16204657" id="TnW7pxjXq6IHEx-F59KbtmTGxUHDgrxJGYAyciogPaUPMgj1Q9kSxjp8_GOyOQ3XzpV5rUgcP4Tm0OKsG6i_i5oidUTv0DCQpHF6WZ_fEMY="><div class="thumb-list-row thumb-list-row-small thumb-list-row-cover-show"><div class="data-list-item hidden-xs"><span>01 paź </span> 09:40</div><div class="thumb-list thumb-list-small"><div class="nphoto licon-category licon-10003"></div></div></div><div class="desc-list-row  desc-list-row-cover-show"><div class="nowrap visible-xs-block relative"><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="16204657" data-toggle="tooltip" data-placement="top"></div></div><span class="alike title-list-item">Technik inżynierii i utrzymania ruchu /k.,m.,x./</span><p class="hidden-xs margin-bottom-5 text-14 hyphens-auto">Zakres obowiązków:Zapewnienie utrzymania ciągłości i sprawności instalacji i urządzeń używanych w procesie ...</p><div class="param-list-row"><div class="padding-top-2"><span class="text-15">od<span class="text-b">&nbsp;5160&nbsp;zł</span> </span>/mies. brutto</div><div class="param-list-item param-list-atrr-item"><span class="mark-pointer licon-house-l margin-right-5">Toyota boshoku poland sp. z. o. o.</span> <span class="inline-block"><a href="https://wykroty.lento.pl/praca/dam-prace/inzynieria-technika.html" class="mark-pointer licon-pin-f">Wykroty</a></span></div><div class="visible-xs-block nowrap-tooltip param-list-item"><span class="data-list-xs-item licon-clock-l"><span>01 paź </span> 09:40</span></div></div></div><div class="atr-list-row nowrap-tooltip hidden-xs"><div class="atr-list-col"></div><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="16204657"  data-toggle="tooltip" data-placement="top"></div></div></div>'  # page 780
ADULT = '<div class="tablelist-tr   hash" data-id="16401405" id="TZCilV39GCwRlia_0dGFOb1rwhVQO7t5SoWaL95mXHIrpkfAi-GbqatQCBlFZBhD_qom4p0OjRNjdwQ9Rzx-89sfLYB1I_0sT8tFo6O8Ulo="><div class="thumb-list-row thumb-list-row-small thumb-list-row-cover-show"><div class="data-list-item hidden-xs"><span>dzisiaj  </span> 03:33</div><div class="thumb-list thumb-list-small"><div class="nphoto licon-category licon-10003"></div></div></div><div class="desc-list-row  desc-list-row-cover-show"><div class="nowrap visible-xs-block relative"><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="16401405" data-toggle="tooltip" data-placement="top"></div></div><a href="https://katowice.lento.pl/casting-aktorka-do-filmow-dla-doroslych,16401405.html" class="title-list-item">CASTING - Aktorka do filmów dla dorosłych 40+</a><p class="hidden-xs margin-bottom-5 text-14 hyphens-auto">Szukamy dojrzałych, pewnych siebie kobiet w wieku 40+ zainteresowanych udziałem w profesjonalnych produkcjach filmowych dla ...</p><div class="param-list-row"><div class="padding-top-2"><span class="text-15"> od <span class="text-b">10000 zł</span>  do <span class="text-b">45000 zł</span> </span>/mies. brutto</div><div class="param-list-item param-list-atrr-item"><span class="list-atrr-item-tab"><a href="https://reguly.lento.pl/praca/dam-prace/produkcja.html" class="nowrap">Produkcja</a></span><span class="list-atrr-item-tab">Dodatkowa</span><span class="list-atrr-item-tab">Umowa o dzieło</span></div><div class="param-list-item param-list-atrr-item"><span class="mark-pointer licon-house-l margin-right-5">PimkPRESS</span> <span class="inline-block"><a href="https://katowice.lento.pl/praca/dam-prace/inne.html" class="mark-pointer licon-pin-f">Katowice</a></span></div><div class="visible-xs-block nowrap-tooltip param-list-item"><span class="data-list-xs-item licon-clock-l"><span>dzisiaj  </span> 03:33</span></div></div></div><div class="atr-list-row nowrap-tooltip hidden-xs"><div class="atr-list-col"></div><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="16401405"  data-toggle="tooltip" data-placement="top"></div></div></div>'  # page 1
PROMO = '<div class="tablelist-tr  tablelist-tr-promo hash" data-id="12859374" id="70QNdqp89R9zQfX6JkQoE3U0L___I-uUTeKJkDt5sTGgtUS_cytX7l45B7plLn8d6jbqtWyiQsHKAHvS8O0_k0AQNmjk8uPjv2RgvrrUJm0="><div class="thumb-list-row thumb-list-row-small thumb-list-row-cover-show"><div class="data-list-item hidden-xs"><span>05 gru </span> 13:33</div><div class="thumb-list thumb-list-small"><div class="nphoto licon-category licon-10003"></div></div></div><div class="desc-list-row  desc-list-row-cover-show"><div class="nowrap visible-xs-block relative"><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="12859374" data-toggle="tooltip" data-placement="top"></div></div><a href="https://zakopane.lento.pl/zatrudnie-pomoc-do-pensjo-pokoje,12859374.html" class="title-list-item">Zatrudnię pomoc do pensjo ( pokoje , śniadania ) w Zakopanem</a><div class="visible-xs-block margin-bottom-5"><div class="promo-global" title="Ogłoszenie Ogólnopolskie"></div>  <div class="promo-label">Promowane</div><div class="clr"></div></div><p class="hidden-xs margin-bottom-5 text-14 hyphens-auto">Do pensjonatu w Zakopanem poszukujemy osoby do na stanowisko pokojowa - kelnerka. Praca  z możliwością noclegu.</p><div class="param-list-row"><div class="padding-top-2"><span class="text-15"> od <span class="text-b">32 zł</span>  do <span class="text-b">37 zł</span> </span>/godz. brutto</div><div class="param-list-item param-list-atrr-item"><span class="list-atrr-item-tab"><a href="https://zakopane.lento.pl/praca/dam-prace/gastronomia-hotelarstwo.html" class="nowrap">Gastronomia / Hotelarstwo</a></span><span class="list-atrr-item-tab">Pełny etat</span><span class="list-atrr-item-tab">Umowa zlecenie</span></div><div class="param-list-item param-list-atrr-item"><span class="mark-pointer licon-house-l margin-right-5">Anna M</span> <span class="inline-block"><span class="mark-pointer licon-pin-f"> Cała Polska (<span>Zakopane</span>)</span></span></div><div class="visible-xs-block nowrap-tooltip param-list-item"><span class="data-list-xs-item licon-clock-l"><span>05 gru </span> 13:33</span></div></div></div><div class="atr-list-row nowrap-tooltip hidden-xs"><div class="atr-list-col"><div class="promo-global" title="Ogłoszenie Ogólnopolskie"></div>  <div class="promo-label">Promowane</div></div><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="12859374"  data-toggle="tooltip" data-placement="top"></div></div></div>'  # page 2; name synthetic
PHONE = '<div class="tablelist-tr  tablelist-tr-promo hash" data-id="5751907" id="PnAC55SMukuAtTwjX8dH-fn3DxALt21KPiFUEThzbvdM8QdLPdKI-fabGTI6FsfaPBzAG8Rj0E68SZlo1PEsCglalJ0xCs6xiyArcfqFhtNP1PuXwI7MLfYe0Bed0CJN"><div class="thumb-list-row thumb-list-row-small thumb-list-row-cover-show"><div class="data-list-item hidden-xs"><span>07 gru </span> 07:36</div><div class="thumb-list thumb-list-small"><div class="nphoto licon-category licon-10003"></div></div></div><div class="desc-list-row  desc-list-row-cover-show"><div class="nowrap visible-xs-block relative"><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="5751907" data-toggle="tooltip" data-placement="top"></div></div><a href="https://szczecin.lento.pl/praca-masazystka-masazysta-zarobki-9000-mc,5751907.html" class="title-list-item">Praca masażystka masażysta zarobki 9000/mc Tel. 500 600 700</a><div class="visible-xs-block margin-bottom-5"><div class="promo-local" title="Ogłoszenie Lokalne"></div> <div class="promo-label">Promowane</div> <div class="clr"></div></div><p class="hidden-xs margin-bottom-5 text-14 hyphens-auto">Praca, stanowisko masażysta \n\nPraca polega na wykonaniu masażu :\n- klasycznego\n- relaksacyjnego\n- gorącymi ...</p><div class="param-list-row"><div class="param-list-item param-list-atrr-item"><span class="list-atrr-item-tab"><a href="https://szczecin.lento.pl/praca/dam-prace/zdrowie-uroda.html" class="nowrap">Zdrowie / Uroda</a></span><span class="list-atrr-item-tab">Pełny etat</span><span class="list-atrr-item-tab">Umowa o pracę</span></div><div class="param-list-item param-list-atrr-item"><span class="mark-pointer licon-house-l margin-right-5">Angell Massage</span> <span class="inline-block"><span class="mark-pointer licon-pin-f">Szczecin</span></span></div><div class="visible-xs-block nowrap-tooltip param-list-item"><span class="data-list-xs-item licon-clock-l"><span>07 gru </span> 07:36</span></div></div></div><div class="atr-list-row nowrap-tooltip hidden-xs"><div class="atr-list-col"><div class="promo-local" title="Ogłoszenie Lokalne"></div> <div class="promo-label">Promowane</div> </div><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="5751907"  data-toggle="tooltip" data-placement="top"></div></div></div>'  # page 310; number synthetic
COMPANY = '<div class="tablelist-tr  tablelist-tr-promo hash" data-id="16246654" id="MHyg1q4HII67Gf5KnfUjAzMfkR1LvUa8J36L--yWk3ZYzq86-D-3U7SCjL4RLsLQyx5VqVIlW4FJzmvbC5crOzZgTIoOi7PX_tWUR6cfnqE="><div class="thumb-list-row thumb-list-row-small thumb-list-row-cover-show"><div class="data-list-item hidden-xs"><span>07 gru </span> 16:11</div><div class="thumb-list thumb-list-small"><div class="nphoto licon-category licon-10003"></div></div></div><div class="desc-list-row  desc-list-row-cover-show"><div class="nowrap visible-xs-block relative"><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="16246654" data-toggle="tooltip" data-placement="top"></div></div><a href="https://warszawa.lento.pl/do-37-70-zl-h-na-magazynie-dojazd-z,16246654.html" class="title-list-item">Do 37,70 zł/h na magazynie Dojazd z Targówka lub z Wileński</a><div class="visible-xs-block margin-bottom-5"><div class="promo-regional" title="Ogłoszenie Regionalne"></div> <div class="promo-label">Promowane</div> <div class="clr"></div></div><p class="hidden-xs margin-bottom-5 text-14 hyphens-auto">Agencja Pracy Czasowej TEMPUS A (KRAZ 12861) poszukuje osób chętnych do pracy w renomowanej, międzynarodowej firmie ...</p><div class="param-list-row"><div class="padding-top-2"><span class="text-15"> od <span class="text-b">32 zł</span>  do <span class="text-b">37,70 zł</span> </span>/godz. brutto</div><div class="param-list-item param-list-atrr-item"><span class="list-atrr-item-tab"><a href="https://reguly.lento.pl/praca/dam-prace/produkcja.html" class="nowrap">Produkcja</a></span><span class="list-atrr-item-tab">Pełny etat</span><span class="list-atrr-item-tab">Umowa zlecenie</span></div><div class="param-list-item param-list-atrr-item"><span class="mark-pointer licon-house-l margin-right-5">Tempus A Agencja Pracy Czasowej Sp.  z .o.o Sp.k.</span> <span class="inline-block"><span class="mark-pointer licon-pin-f">Warszawa</span></span></div><div class="visible-xs-block nowrap-tooltip param-list-item"><span class="data-list-xs-item licon-clock-l"><span>07 gru </span> 16:11</span></div></div></div><div class="atr-list-row nowrap-tooltip hidden-xs"><div class="atr-list-col"><div class="promo-regional" title="Ogłoszenie Regionalne"></div> <div class="promo-label">Promowane</div> </div><div title="Dodaj do obserwowanych" class="favorite-adlist licon-heart-l favorite-ad" data-id="16246654"  data-toggle="tooltip" data-placement="top"></div></div></div>'  # page 1
COUNT = '<span>Znaleziono ogłoszeń <em>(<span class="cnt">27293</span>)</em></span>'  # page 1
PAGER = '<div class="pagination" role="navigation" aria-label="Pagination"><span class="empty-left"></span><span  class="current button">1 <span class="text-normal text-g visible-xs-inline">z 780</span></span><a href="https://www.lento.pl/praca/dam-prace.html?page=2" aria-label="Strona 2" class="number button">2</a><a href="https://www.lento.pl/praca/dam-prace.html?page=3" aria-label="Strona 3" class="number button">3</a><a href="https://www.lento.pl/praca/dam-prace.html?page=4" aria-label="Strona 4" class="number button">4</a><a href="https://www.lento.pl/praca/dam-prace.html?page=5" aria-label="Strona 5" class="number button">5</a><a href="https://www.lento.pl/praca/dam-prace.html?page=6" aria-label="Strona 6" class="number button">6</a><a href="https://www.lento.pl/praca/dam-prace.html?page=7" aria-label="Strona 7" class="number button">7</a><span class="dots">...</span><span class="hash number alike button"  aria-label="Strona 780" id="EWjjw_5I05mR3_5py3kAwxzYkpp6feZ2BXO-Yeu1GwP95qL4avePCd9sKvwE8dpkABNiJrjk05yc7uj5C-9HiQ==">780</span><a href="https://www.lento.pl/praca/dam-prace.html?page=2" aria-label="Następna" title="następna" class="next button  next-prev licon-right-m margin-left-5"></a></div>'  # page 1
PAGER_LAST = '<div class="pagination" role="navigation" aria-label="Pagination"><a href="https://www.lento.pl/praca/dam-prace.html" class="first next-prev licon-leftduble-m button visible-xs-inline-block margin-right-10"></a><a href="https://www.lento.pl/praca/dam-prace.html?page=779" aria-label="Poprzednia" title="poprzednia" class="prev next-prev button licon-left-m margin-right-5"></a><a href="https://www.lento.pl/praca/dam-prace.html"  aria-label="Strona 1" class="number button">1</a><span class="dots">...</span><a href="https://www.lento.pl/praca/dam-prace.html?page=776" aria-label="Strona 776" class="number button">776</a><a href="https://www.lento.pl/praca/dam-prace.html?page=777" aria-label="Strona 777" class="number button">777</a><a href="https://www.lento.pl/praca/dam-prace.html?page=778" aria-label="Strona 778" class="number button">778</a><a href="https://www.lento.pl/praca/dam-prace.html?page=779" aria-label="Strona 779" class="number button">779</a><span  class="current button">780 <span class="text-normal text-g visible-xs-inline">z 780</span></span><span class="empty-right"></span></div>'  # served for ?page=781
TODAY = datetime.date(2026, 12, 10)


def pager(current, last):
    """The page's own pager, moved to another page or another end."""
    return (PAGER.replace('class="current button">1 ', f'class="current button">{current} ')
            .replace("780", str(last)).replace("z 780", f"z {last}")
            if last >= 7 else f'<span  class="current button">{current} </span><a href="https://www.lento.pl/praca/dam-prace.html'
            f'?page={last}" aria-label="Strona {last}" class="number button">{last}</a>')


def moved(card, new, **swap):
    old = re.search(r'data-id="(\d+)"', card).group(1)
    card = card.replace(old, str(new))
    for a, b in swap.get("replace", ()):
        assert a in card, a
        card = card.replace(a, b)
    return card


class LentoReadsTheOffersSectionAloneToTheEndOfItsPager(unittest.TestCase):

    def _mod(self, gate=False):
        spec = importlib.util.spec_from_file_location("_t2047_lento", os.path.join(SCRIPTS, "lento.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        return mod

    def _run(self, bodies, total=None, last=None, status=None, **args):
        """`bodies`: the bodies of pages 1..n; a None is a page that answers `status` (default 500)."""
        mod, sent = self._mod(), []
        last = last or len(bodies)

        def get(url):
            sent.append(url)
            m = re.fullmatch(re.escape(mod.BASE + mod.SECTION) + r"(?:\?page=(\d+))?", url)
            n = int(m.group(1) or 1)
            body = bodies[n - 1]
            if body is None:
                return (status or 500), ""
            count = COUNT.replace("27293", str(total)) if total is not None else ""
            return 200, count + body + pager(n, last)
        ns = argparse.Namespace(**{"max_age": 60, "pages": None, "limit": None, **args})
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(ns, get=get, today=TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent

    def test_a_real_card_reads_exactly_and_a_private_name_is_withheld(self):
        code, recs, err, _ = self._run([ABROAD], total=1)
        self.assertEqual(recs, [{
            "source": "lento", "country": "AT", "ledger_id": "lento:16401706", "id": "16401706",
            "url": "https://szczecin.lento.pl/elektryk-przemyslowy-austria-3000-netto,16401706.html", "listed_on": None,
            "title": "Elektryk Przemysłowy Austria 3000 € netto - weekend w domu !", "employer": None, "place": "Szczecin",
            "category": "praca-za-granica", "employment": "Pełny etat, Umowa o pracę",
            "salary": "od 14398 zł do 16671 zł /mies. brutto", "posted": "2026-12-09", "doubtful": False,
            "withheld_fields": ["employer:name"], "contacts_withheld": None}])
        self.assertEqual(code, 0)
        self.assertNotIn("Przykładowa", err)

    def test_keep_is_exactly_what_leaves(self):
        mod = self._mod()
        _, recs, _, _ = self._run([ABROAD + UNLINKED + PROMO + PHONE + COMPANY], max_age=100)
        self.assertEqual(len(recs), 5)
        for r in recs:
            self.assertEqual(tuple(r), mod.KEEP)
        self.assertNotIn("Gleisdorf", json.dumps(recs, ensure_ascii=False))   # the excerpt

    def test_a_card_without_an_address_leaves_without_one_and_is_counted(self):
        _, recs, err, _ = self._run([UNLINKED], max_age=100)
        r = recs[0]
        self.assertEqual((r["id"], r["url"], r["listed_on"]),
                         ("16204657", None, "https://wykroty.lento.pl/praca/dam-prace/inzynieria-technika.html"))
        self.assertEqual((r["title"], r["employer"], r["place"], r["country"], r["salary"], r["posted"]),
                         ("Technik inżynierii i utrzymania ruchu /k.,m.,x./", "Toyota boshoku poland sp. z. o. o.", "Wykroty", "PL",
                          "od 5160 zł /mies. brutto", "2026-10-01"))
        self.assertIn("1 without an address", err)

    def test_a_promoted_card_names_no_category_so_no_country(self):
        _, recs, err, _ = self._run([PROMO + COMPANY])
        self.assertEqual([(r["category"], r["country"]) for r in recs], [(None, None)] * 2)
        self.assertEqual(recs[0]["place"], "Cała Polska (Zakopane)")
        self.assertEqual([r["employer"] for r in recs], [None, "Tempus A Agencja Pracy Czasowej Sp. z .o.o Sp.k."])
        self.assertIn("2 without an established country, 1 whose employer reads as a person", err)

    def test_a_telephone_in_a_title_is_scrubbed_and_declared(self):
        _, recs, _, _ = self._run([PHONE])
        r = recs[0]
        self.assertEqual(r["title"], "Praca masażystka masażysta zarobki 9000/mc Tel. [telephone withheld]")
        self.assertEqual((r["withheld_fields"], r["contacts_withheld"]), (["title:telephone"], True))
        slug = moved(PHONE, 7, replace=[("zarobki-9000-mc", "tel-500-600-700")])
        _, recs, _, _ = self._run([slug])
        self.assertIsNone(recs[0]["url"])
        self.assertEqual(recs[0]["withheld_fields"], ["title:telephone", "url:telephone"])
        self.assertNotIn("600", json.dumps(recs))
        # a slug whose digits are welding methods keeps its address
        weld = moved(PHONE, 8, replace=[("Praca masażystka masażysta zarobki 9000/mc Tel. 500 600 700", "Spawacz metoda 141, 135,136 , 111"),
                                        ("praca-masazystka-masazysta-zarobki-9000-mc", "spawacz-metoda-141-135-136-111")])
        _, recs, _, _ = self._run([weld])
        self.assertEqual((recs[0]["url"], recs[0]["withheld_fields"]),
                         ("https://szczecin.lento.pl/spawacz-metoda-141-135-136-111,8.html", []))
        number = moved(COMPANY, 9, replace=[("Tempus A Agencja Pracy Czasowej Sp.  z .o.o Sp.k.", "500600700")])
        _, recs, _, _ = self._run([number])
        self.assertEqual((recs[0]["employer"], recs[0]["withheld_fields"]), (None, ["employer:telephone"]))

    def test_scrub_takes_numbers_and_leaves_pay_and_dates(self):
        mod = self._mod()
        for s in ("500600700", "+48 500-600-700", "0601 234 567", "tel. 22 123 45 67", "+49 170 1234567"):
            self.assertEqual(mod.scrub(s)[1], ["telephone"], s)
        self.assertEqual(mod.scrub("pisz a.b@example.pl")[0], "pisz [e-mail withheld]")
        for s in ("5 000-10 000 zł", "15 000-25 000 ZŁ / MIES.", "od 01.12.2026 roku", "10.10.26 – 2250 € netto", "MAG 135/136/141"):
            self.assertEqual(mod.scrub(s), (s, []))

    def test_adult_content_is_counted_apart_and_a_doubtful_title_is_emitted(self):
        _, recs, err, _ = self._run([ADULT + PHONE + COMPANY])
        self.assertEqual([(r["id"], r["doubtful"]) for r in recs], [("5751907", True), ("16246654", False)])
        self.assertIn("**emitted 2, adult content counted apart 1, doubtful 1**", err)
        mod = self._mod()
        for s in ("Film erotyczny", "Sex kamerki", "Agencja towarzyska zatrudni"):
            self.assertTrue(mod.ADULT.search(s), s)
        for s in ("Edukator seksualny", "Sprzedawca sex shop", "Pani do towarzystwa starszej osoby", "Hostessa"):
            self.assertFalse(mod.ADULT.search(s), s)
            self.assertTrue(mod.DOUBTFUL.search(s), s)
        for s in ("Seksuolog", "Opiekunka dla dorosłych", "Psychoterapeuta osób dorosłych, par lub młodzieży", "Modelarz"):
            self.assertFalse(mod.ADULT.search(s) or mod.DOUBTFUL.search(s), s)

    def test_seeking_and_tenders_are_counted_apart(self):
        t = "Elektryk Przemysłowy Austria 3000 € netto - weekend w domu !"
        page = (moved(ABROAD, 1, replace=[(t, "Szukam pracy jako kierowca")]) + moved(ABROAD, 2, replace=[(t, "Przetarg na roboty")])
                + moved(ABROAD, 3, replace=[(t, "Szukam do pracy kucharza")])
                + moved(ABROAD, 4, replace=[(t, "PRACA W MONITORINGU | SZKOLENIE + STYPENDIUM + POMOC")]))
        _, recs, err, _ = self._run([page])
        self.assertEqual([r["id"] for r in recs], ["3", "4"])
        self.assertIn("1 looking for work, 1 tender(s) or grant(s)", err)

    def test_the_window_counts_the_old_and_an_unreadable_day_is_emitted_undated(self):
        page = UNLINKED + COMPANY + moved(COMPANY, 5, replace=[("07 gru", "wkrótce")])
        code, recs, err, _ = self._run([page])
        self.assertEqual([(r["id"], r["posted"]) for r in recs], [("16246654", "2026-12-07"), ("5", None)])
        self.assertIn("1 posted before 2026-10-11 (--max-age 60)", err)
        self.assertIn("1 undated", err)
        edge = [moved(COMPANY, 6, replace=[("07 gru", "11 paź")]) + moved(COMPANY, 8, replace=[("07 gru", "10 paź")])]
        self.assertEqual([r["id"] for r in self._run(edge)[1]], ["6"])

    def test_days_without_a_year(self):
        mod = self._mod()
        got = [str(mod.posted(s, TODAY)) for s in ("dzisiaj", "wczoraj", "04 gru", "12 gru", "19 sty", "04 gru 2025", "31 lut", "")]
        self.assertEqual(got, ["2026-12-10", "2026-12-09", "2026-12-04", "2025-12-12", "2026-01-19", "2025-12-04", "None", "None"])

    def test_the_walk_crosses_old_pages_because_a_second_block_follows(self):
        old = moved(UNLINKED, 9, replace=[("01 paź", "19 sty")])
        second = moved(UNLINKED, 10, replace=[("01 paź", "wczoraj")])
        code, recs, err, sent = self._run([ABROAD + COMPANY, COMPANY + old, COMPANY + second], total=4)
        self.assertEqual(sent, ["https://www.lento.pl/praca/dam-prace.html", "https://www.lento.pl/praca/dam-prace.html?page=2",
                                "https://www.lento.pl/praca/dam-prace.html?page=3"])
        self.assertEqual([r["id"] for r in recs], ["16401706", "16246654", "10"])
        self.assertIn("3 page(s) read of 3, 0 unread; 4 distinct advert(s), 2 repeat(s), 0 card(s) misread; the site states 4, 0 more", err)
        self.assertEqual(code, 0)

    def test_a_page_past_the_end_is_the_last_one_again(self):
        mod = self._mod()
        self.assertEqual(mod.CURRENT.search(PAGER_LAST).group(1), "780")
        pages = {1: ABROAD + pager(1, 3), 2: COMPANY + pager(2, 2), 3: COMPANY + pager(2, 2)}
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            mod.cmd_list(argparse.Namespace(max_age=60, pages=None, limit=None), today=TODAY,
                         get=lambda u: (200, pages[int((re.findall(r"page=(\d+)", u) or [1])[0])]))
        self.assertIn("2 page(s) read of 2, 0 unread; 2 distinct advert(s), 0 repeat(s)", err.getvalue())

    def test_the_real_pager_names_its_end(self):
        mod = self._mod()
        self.assertEqual(max(int(x) for x in mod.PAGES.findall(PAGER)), 780)
        self.assertEqual(mod.STATED.search(COUNT).group(1), "27293")

    def test_an_unread_page_is_named_and_the_walk_goes_on(self):
        code, recs, err, sent = self._run([ABROAD, None, COMPANY])
        self.assertEqual((code, len(recs), len(sent)), (6, 2, 3))
        self.assertIn("2 page(s) read of 3, 1 unread [2]", err)

    def test_a_refusal_stops_the_walk_at_once(self):
        code, recs, err, sent = self._run([ABROAD, None, COMPANY], status=403)
        self.assertEqual((code, len(recs), len(sent)), (6, 1, 2))
        self.assertIn("stopped at page 2 of 3 (the host refused)", err)
        self.assertEqual(self._run([None], status=403)[0], 7)
        self.assertEqual(len(self._run([ABROAD] + [None] * 9)[3]), 6)   # five unread in a row

    def test_a_changed_markup_is_a_misreading_never_an_empty_board(self):
        code, recs, err, _ = self._run([ABROAD.replace("tablelist-tr ", "row ")], total=1)
        self.assertEqual((code, recs), (6, []))
        self.assertIn("a misreading, not an empty board", err)
        code, recs, err, _ = self._run([COMPANY + ABROAD.replace("title-list-item", "ttl")])
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("1 card(s) misread", err)
        code, _, err, _ = self._run([COMPANY], total=27293)   # thousands stated, no pager read
        self.assertEqual(code, 6)
        self.assertIn("no pager was read", err)

    def test_a_cap_is_printed_as_a_stop(self):
        _, recs, err, sent = self._run([ABROAD, COMPANY], pages=1)
        self.assertEqual((len(recs), len(sent)), (1, 1))
        self.assertIn("stopped by --pages 1, the pager goes to 2", err)
        _, recs, err, _ = self._run([ABROAD + COMPANY], limit=1)
        self.assertEqual(len(recs), 1)
        self.assertIn("stopped by --limit 1 on page 1 of 1", err)

    def test_the_gap_with_the_stated_total_is_said(self):
        self.assertIn("the site states 5, 4 more than read", self._run([ABROAD, ABROAD], total=5)[2])
        self.assertIn("no total is stated", self._run([ABROAD])[2])

    def test_country_is_the_adverts_never_the_towns(self):
        c = self._mod().country
        self.assertEqual(c("Opieka nad seniorami Niemcy", "praca-za-granica"), "DE")
        self.assertEqual(c("Monter izolacji praca Finlandia", "inzynieria-technika"), "FI")
        self.assertIsNone(c("Pomocnik", "praca-za-granica"))
        self.assertIsNone(c("Praca Niemcy Austria", "praca-za-granica"))
        self.assertIsNone(c("Kierowca C+E Niemcy", "transport-spedycja"))
        self.assertEqual(c("Kierowca C+E", "transport-spedycja"), "PL")
        self.assertIsNone(c("Kierowca CE 3200-3350 € na rękę", "transport-spedycja"))
        self.assertIsNone(c("Kierowca zagraniczny C+E", "transport-spedycja"))
        self.assertIsNone(c("Tokarz- 2500 Euro netto", "biuro-administracja"))
        self.assertEqual(c("Zostań trenerem w HR Euro Group", "edukacja"), "PL")
        self.assertEqual(c("Kucharz - Dania regionalne", "gastronomia-hotelarstwo"), "PL")

    def test_employer_labels_that_are_people(self):
        mod = self._mod()
        for s in ("Anna Przykładowa", "Adrian", "Anna M", "Przykładowski", "A.Przykład"):
            self.assertTrue(mod.is_person(s), s)
        for s in ("Fundacja Algiz", "Zakład Stolarski Anna Przykładowa", "Metalbet", "SMART SCHOOL", "Szpital Bielański", "", None):
            self.assertFalse(mod.is_person(s), s)

    def test_gate_asks_the_rules_first_then_refuses_every_other_section(self):
        mod = self._mod(gate=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents=None: asked.append((host, path, agents)) or {"allowed": True, "reason": ""}
        for ok in ("https://www.lento.pl/praca/dam-prace.html", "https://www.lento.pl/praca/dam-prace.html?page=780"):
            mod.gate(ok)
        self.assertEqual(asked[-1], ("www.lento.pl", "/praca/dam-prace.html?page=780", ("claude-user",)))
        for bad in ("https://www.lento.pl/praca/szukam-pracy.html", "https://www.lento.pl/praca/szukam-pracy.html?page=2",
                    "https://www.lento.pl/praca/dam-prace/inne.html", "https://www.lento.pl/praca/dam-prace.html?hash=1",
                    "https://katowice.lento.pl/praca/dam-prace.html", "https://www.lento.pl/praca/dam-prace.html?page=2&k=x"):
            before = len(asked)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate(bad)
            self.assertEqual((e.exception.code, len(asked)), (7, before + 1), bad)
        for verdict, code in ((False, 7), (None, 8)):
            mod.robots_allowed = lambda *a, **k: {"allowed": verdict, "reason": "r"}
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate("https://www.lento.pl/praca/dam-prace.html")
            self.assertEqual(e.exception.code, code)


if __name__ == "__main__":
    unittest.main()
