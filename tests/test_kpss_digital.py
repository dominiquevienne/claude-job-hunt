"""`kpss_digital.py`, KPSS Digital, Turkey (#2127). No test here reaches the network."""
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
TODAY = datetime.date(2026, 12, 10)


def load(name, gated=False):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not gated:
        mod.gate = lambda url: None
    return mod


def run(fn, *a, **k):
    """(rows, stderr, exit code)"""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **k)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), code


class TheRulesComeBeforeAnyRequest(unittest.TestCase):
    def _gate(self, allowed):
        mod = load("kpss_digital", gated=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": allowed, "reason": "the test's rule"}
        mod._gated.urlopen = lambda *a, **k: self.fail("a request left")
        mod._PACE.wait = lambda: None
        _, err, code = run(mod.fetch, "https://kpss.digital/kadro-bulucu/")
        self.assertEqual(asked, [("kpss.digital", "/kadro-bulucu/", ("claude-user",))])
        return code

    def test_a_refusal_stops_with_7_and_unknown_rules_with_8(self):
        saved = load("kpss_digital")._gated.urlopen
        try:
            self.assertEqual((self._gate(False), self._gate(None)), (7, 8))
        finally:
            load("kpss_digital")._gated.urlopen = saved


# Cards, the home page's figures, its sentence for readers without JavaScript, and a notice's head: LIVE 2026-12-10 13:14–13:26Z.
FIGURES = r'''<ul class="kb-sayac" aria-label="Özet">
<li><strong>68</strong><span>açık ilan</span></li>
<li><strong>16.765</strong><span>kişilik kontenjan</span></li>
<li><strong>9</strong><span>yakında açılacak</span></li>
<li><strong>249</strong><span>resmî kaynak</span></li>
<li class="kb-sayac-tarih">Güncelleme: <time datetime="2026-12-10">10 Aralık 2026</time></li>
</ul>
<p id="kb-ozet" class="kb-ozet" aria-live="polite"><strong>77</strong> ilan listeleniyor</p>'''
READY = r'''<noscript><p class="kb-not">Listenin tamamı için hazır listelere bak: <a href="/kadro-bulucu/memur-alimi/">memur</a>, <a href="/kadro-bulucu/sozlesmeli-personel-alimi/">sözleşmeli personel</a>, <a href="/kadro-bulucu/isci-alimi/">işçi</a>, <a href="/kadro-bulucu/akademik-personel-alimi/">akademik</a>.</p></noscript>'''
GUARDS = r'''<article class="kb-kart kb-d-acik" data-slug="eyyubiye-belediye-baskanligi-9-memur-alimi-20261207">
<div class="kb-logo kb-kt-belediye" aria-hidden="true">EB</div>
<div class="kb-kart-ust">
<p class="kb-kurum">Eyyübiye Belediye Başkanlığı</p>
<h3><a href="/kadro-bulucu/ilan/eyyubiye-belediye-baskanligi-9-memur-alimi-20261207/">9 zabıta memuru alımı</a></h3>
<p class="kb-unvan">Zabıta Memuru</p>
<div class="kb-rozetler"><span class="kb-rz kb-rz-kat">Memur</span><span class="kb-rz kb-rz-kpss">KPSS P3 · en az 60</span><span class="kb-rz">Lisans</span><span class="kb-rz kb-rz-il">Şanlıurfa</span></div>
</div>
<div class="kb-kart-yan">
<span class="kb-durum kb-durum-acik">Son gün bugün</span>
<span class="kb-tarih">7 Aralık – 10 Aralık 2026</span>
<span class="kb-kont"><strong>9</strong> kişi</span>
</div>
</article>'''
MUSIC = r'''<article class="kb-kart kb-d-acik" data-slug="isper-a-s-ibb-istiraki-muzik-alaninda-egitmen-alimi-20260609">
<div class="kb-logo kb-kt-belediye" aria-hidden="true">İ</div>
<div class="kb-kart-ust">
<p class="kb-kurum">İSPER A.Ş. (İBB iştiraki)</p>
<h3><a href="/kadro-bulucu/ilan/isper-a-s-ibb-istiraki-muzik-alaninda-egitmen-alimi-20260609/">Müzik Alanında Eğitmen alımı</a></h3>
<p class="kb-unvan">Müzik Alanında Eğitmen</p>
<div class="kb-rozetler"><span class="kb-rz kb-rz-kat">İşçi</span><span class="kb-rz kb-rz-yesil">KPSS şartı yok</span><span class="kb-rz">Lisans · Yüksek lisans · Doktora</span><span class="kb-rz kb-rz-il">İstanbul</span></div>
</div>
<div class="kb-kart-yan">
<span class="kb-durum kb-durum-acik">Son 21 gün</span>
<span class="kb-tarih">9 Haziran – 31 Aralık 2026</span>
</div>
</article>'''
AGENCY = r'''<article class="kb-kart kb-d-acik" data-slug="zafer-kalkinma-ajansi-2-sozlesmeli-personel-alimi-20261125">
<div class="kb-logo kb-kt-kalkinma-ajansi" aria-hidden="true">ZK</div>
<div class="kb-kart-ust">
<p class="kb-kurum">Zafer Kalkınma Ajansı</p>
<h3><a href="/kadro-bulucu/ilan/zafer-kalkinma-ajansi-2-sozlesmeli-personel-alimi-20261125/">2 uzman personel alımı</a></h3>
<p class="kb-unvan">Uzman Personel</p>
<div class="kb-rozetler"><span class="kb-rz kb-rz-kat">Sözleşmeli personel</span><span class="kb-rz kb-rz-kpss">KPSS P1, P2, P3, P12 · en az 80</span><span class="kb-rz">Lisans</span><span class="kb-rz kb-rz-dil">Dil puanı 70+</span><span class="kb-rz kb-rz-il">Afyonkarahisar, Kütahya, Manisa +1</span></div>
</div>
<div class="kb-kart-yan">
<span class="kb-durum kb-durum-acik">Son 4 gün</span>
<span class="kb-tarih">25 Kasım – 14 Aralık 2026</span>
<span class="kb-kont"><strong>2</strong> kişi</span>
</div>
</article>'''
SOON = r'''<article class="kb-kart kb-d-yakinda" data-slug="gundogmus-belediye-baskanligi-4-memur-alimi-20261221">
<div class="kb-logo kb-kt-belediye" aria-hidden="true">GB</div>
<div class="kb-kart-ust">
<p class="kb-kurum">Gündoğmuş Belediye Başkanlığı</p>
<h3><a href="/kadro-bulucu/ilan/gundogmus-belediye-baskanligi-4-memur-alimi-20261221/">4 memur alımı (mühendis, mimar, muhasebeci, memur)</a></h3>
<p class="kb-unvan">Mühendis, Mimar, Muhasebeci, Memur</p>
<div class="kb-rozetler"><span class="kb-rz kb-rz-kat">Memur</span><span class="kb-rz kb-rz-kpss">KPSS P3 · en az 60</span><span class="kb-rz">Lisans</span><span class="kb-rz kb-rz-il">Antalya</span></div>
</div>
<div class="kb-kart-yan">
<span class="kb-durum kb-durum-yakinda">11 gün sonra açılıyor</span>
<span class="kb-tarih">21 Aralık 2026 – 5 Ocak 2027</span>
<span class="kb-kont"><strong>4</strong> kişi</span>
</div>
</article>'''
STANDING = r'''<article class="kb-kart kb-d-acik" data-slug="milli-istihbarat-teskilati-baskanligi-doktor-alimi-surekli-ozgecmis-basvurusu-20261123">
<div class="kb-logo kb-kt-bagli-kurum" aria-hidden="true">Mİ</div>
<div class="kb-kart-ust">
<p class="kb-kurum">Millî İstihbarat Teşkilatı Başkanlığı</p>
<h3><a href="/kadro-bulucu/ilan/milli-istihbarat-teskilati-baskanligi-doktor-alimi-surekli-ozgecmis-basvurusu-20261123/">Doktor alımı (sürekli özgeçmiş başvurusu)</a></h3>
<p class="kb-unvan">Doktor</p>
<div class="kb-rozetler"><span class="kb-rz kb-rz-kat">Memur</span><span class="kb-rz kb-rz-yesil">KPSS şartı yok</span><span class="kb-rz">Lisans</span><span class="kb-rz kb-rz-il">Ankara, İstanbul</span></div>
</div>
<div class="kb-kart-yan">
<span class="kb-durum kb-durum-acik">Başvuru açık</span>
<span class="kb-tarih">Sürekli başvuru</span>
</div>
</article>'''
CANCELLED = r'''<article class="kb-kart kb-d-iptal" data-slug="bozkoy-belediye-baskanligi-iptal-ilani-20261127">
<div class="kb-logo kb-kt-belediye" aria-hidden="true">BB</div>
<div class="kb-kart-ust">
<p class="kb-kurum">Bozköy Belediye Başkanlığı</p>
<h3><a href="/kadro-bulucu/ilan/bozkoy-belediye-baskanligi-iptal-ilani-20261127/">İtfaiye eri alımı iptal ilanı</a></h3>
<div class="kb-rozetler"><span class="kb-rz kb-rz-kat">Memur</span><span class="kb-rz kb-rz-il">Niğde</span></div>
</div>
<div class="kb-kart-yan">
<span class="kb-durum kb-durum-iptal">İptal edildi</span>
<span class="kb-tarih">Tarih resmî ilanda</span>
</div>
</article>'''
CLOSED = r'''<article class="kb-kart kb-d-kapandi" data-slug="izmir-buyuksehir-belediye-baskanligi-90-zabita-memuru-alimi-20261130">
<div class="kb-logo kb-kt-belediye" aria-hidden="true">İB</div>
<div class="kb-kart-ust">
<p class="kb-kurum">İzmir Büyükşehir Belediye Başkanlığı</p>
<h3><a href="/kadro-bulucu/ilan/izmir-buyuksehir-belediye-baskanligi-90-zabita-memuru-alimi-20261130/">90 zabıta memuru alımı</a></h3>
<p class="kb-unvan">Zabıta Memuru</p>
<div class="kb-rozetler"><span class="kb-rz kb-rz-kat">Memur</span><span class="kb-rz kb-rz-kpss">KPSS P3, P93 · en az 65</span><span class="kb-rz">Ön lisans · Lisans</span><span class="kb-rz kb-rz-il">İzmir</span></div>
</div>
<div class="kb-kart-yan">
<span class="kb-durum kb-durum-kapandi">Başvuru kapandı</span>
<span class="kb-tarih">30 Kasım – 4 Aralık 2026</span>
<span class="kb-kont"><strong>90</strong> kişi</span>
</div>
</article>'''
CORRECTION = r'''<article class="kb-kart kb-d-acik" data-slug="bayburt-universitesi-ogretim-elemani-alim-ilaninda-duzeltme-10-ve-11-sira-no-lu-20261119">
<div class="kb-logo kb-kt-universite" aria-hidden="true">BÜ</div>
<div class="kb-kart-ust">
<p class="kb-kurum">Bayburt Üniversitesi</p>
<h3><a href="/kadro-bulucu/ilan/bayburt-universitesi-ogretim-elemani-alim-ilaninda-duzeltme-10-ve-11-sira-no-lu-20261119/">Öğretim elemanı alım ilanında düzeltme (10 ve 11. sıra no&#39;lu ilanlar)</a></h3>
<div class="kb-rozetler"><span class="kb-rz kb-rz-kat">Akademik personel</span><span class="kb-rz kb-rz-uyari">Düzeltme ilanı</span><span class="kb-rz kb-rz-il">Bayburt</span></div>
</div>
<div class="kb-kart-yan">
<span class="kb-durum kb-durum-acik">Başvuru açık</span>
<span class="kb-tarih">Yayım: 19 Kasım 2026</span>
</div>
</article>'''
SINCE = r'''<article class="kb-kart kb-d-acik" data-slug="kocaeli-saglik-ve-teknoloji-universitesi-ogretim-uyesi-alimi-20261109">
<div class="kb-logo kb-kt-universite" aria-hidden="true">KS</div>
<div class="kb-kart-ust">
<p class="kb-kurum">Kocaeli Sağlık ve Teknoloji Üniversitesi</p>
<h3><a href="/kadro-bulucu/ilan/kocaeli-saglik-ve-teknoloji-universitesi-ogretim-uyesi-alimi-20261109/">Öğretim üyesi alımı</a></h3>
<div class="kb-rozetler"><span class="kb-rz kb-rz-kat">Akademik personel</span><span class="kb-rz kb-rz-il">Kocaeli</span></div>
</div>
<div class="kb-kart-yan">
<span class="kb-durum kb-durum-acik">Başvuru açık</span>
<span class="kb-tarih">9 Kasım 2026 tarihinden itibaren</span>
</div>
</article>'''
P_GUARDS = r'''<p class="kb-ilan-ust"><span class="kb-durum kb-durum-acik">Son gün bugün</span> <span class="kb-rz kb-rz-kat">Memur</span></p>
<h1>Eyyübiye Belediye Başkanlığı: 9 zabıta memuru alımı</h1>
<p class="kb-meta">Son güncelleme: <time datetime="2026-11-23">23 Kasım 2026</time> · Kaynak: <a href="https://kamuilan.sbb.gov.tr/" rel="noopener nofollow">Kamu İlan Portalı (Cumhurbaşkanlığı Strateji ve Bütçe Başkanlığı)</a></p>
</div>
</header>
<main>
<dl class="kb-bilgiler">
<div class="kb-bilgi-kutu"><dt>Kontenjan</dt><dd>9 kişi</dd></div>
<div class="kb-bilgi-kutu"><dt>Başvuru tarihleri</dt><dd>7 Aralık 2026 – 10 Aralık 2026, saat 17:00</dd></div>
<div class="kb-bilgi-kutu"><dt>Başvuru yolu</dt><dd>Şahsen</dd></div>
<div class="kb-bilgi-kutu"><dt>Statü</dt><dd>657 4/A memur (zabıta memuru)</dd></div>
<div class="kb-bilgi-kutu"><dt>Öğrenim</dt><dd>Lisans</dd></div>
<div class="kb-bilgi-kutu"><dt>KPSS şartı</dt><dd>KPSS P3 · en az 60 puan · 2026 KPSS</dd></div>
<div class="kb-bilgi-kutu"><dt>Seçme yöntemi</dt><dd>Sözlü sınav, Uygulamalı sınav</dd></div>
<div class="kb-bilgi-kutu"><dt>Sınav</dt><dd>30 Aralık 2026 · Şanlıurfa · Sözlü sınav 30/12/2026 saat 09.30 (Millet Bahçesi Konferans Salonu); uygulamalı sınav 31/12/2026 saat 10.00 (Osmanbey Kampüsü BESYO Spor Salonu)</dd></div>
<div class="kb-bilgi-kutu"><dt>Görev yeri</dt><dd><a href="/kadro-bulucu/il/sanliurfa/">Şanlıurfa</a></dd></div>
</dl></main>'''
P_MUSIC = r'''<p class="kb-ilan-ust"><span class="kb-durum kb-durum-acik">Son 21 gün</span> <span class="kb-rz kb-rz-kat">İşçi</span></p>
<h1>İSPER A.Ş. (İBB iştiraki): Müzik Alanında Eğitmen alımı</h1>
<p class="kb-meta">Son güncelleme: <time datetime="2026-11-23">23 Kasım 2026</time> · Kaynak: <a href="https://kariyer.ibb.istanbul/ilanlar/2153" rel="noopener nofollow">KariyerİBB (kariyer.ibb.istanbul) – İBB kariyer portalı açık ilan API&#39;si</a></p>
</div>
</header>
<main>
<dl class="kb-bilgiler">
<div class="kb-bilgi-kutu"><dt>Başvuru tarihleri</dt><dd>9 Haziran 2026 – 31 Aralık 2026</dd></div>
<div class="kb-bilgi-kutu"><dt>Başvuru yolu</dt><dd>Kurumun çevrim içi başvuru sayfası</dd></div>
<div class="kb-bilgi-kutu"><dt>Statü</dt><dd>belediye şirketi personeli (İBB iştiraki; KariyerİBB ilanı)</dd></div>
<div class="kb-bilgi-kutu"><dt>Öğrenim</dt><dd>Lisans, Yüksek lisans, Doktora</dd></div>
<div class="kb-bilgi-kutu"><dt>KPSS şartı</dt><dd>KPSS puanı aranmıyor</dd></div>
<div class="kb-bilgi-kutu"><dt>Görev yeri</dt><dd><a href="/kadro-bulucu/il/istanbul/">İstanbul</a></dd></div>
</dl></main>'''


class TheReadyListsHoldTheWholeList(unittest.TestCase):
    LISTS = ("memur-alimi", "sozlesmeli-personel-alimi", "isci-alimi", "akademik-personel-alimi")

    def _run(self, home, lists=None, notice=P_GUARDS, limit=None, today=TODAY, code=200):
        """`lists`: {name: cards}; a name left out answers 404."""
        mod = load("kpss_digital")
        asked = []

        def get(url):
            path = url.replace(mod.BASE, "")
            asked.append(path)
            if path == mod.HOME:
                return code, home
            if path.startswith("/kadro-bulucu/ilan/"):
                return (200, notice(path) if callable(notice) else notice) if notice else (503, "")
            body = (lists or {}).get(path.split("/")[2])
            return (200, body) if body else (404, "")
        return (*run(mod.cmd_list, argparse.Namespace(limit=limit, max_age=60), get=get, today=today), asked, mod)

    def _all(self, *cards, **k):
        lists = {n: CLOSED for n in self.LISTS}
        lists["memur-alimi"] = "".join(cards)
        return self._run(FIGURES + READY + GUARDS, lists, **k)

    def test_the_real_notice_reads_exactly(self):
        rows, err, code, asked, mod = self._all(GUARDS)
        self.assertEqual((code, tuple(rows[0])), (0, mod.KEEP))
        slug = "eyyubiye-belediye-baskanligi-9-memur-alimi-20261207"
        self.assertEqual(rows, [{
            "source": "kpss_digital", "country": "TR", "ledger_id": "kpss_digital:" + slug, "id": slug,
            "url": "https://kpss.digital/kadro-bulucu/ilan/" + slug + "/", "title": "9 zabıta memuru alımı",
            "employer": "Eyyübiye Belediye Başkanlığı", "places": ["Şanlıurfa"], "category": "Memur", "posts": 9, "education": "Lisans",
            "status": "open", "opens": "2026-12-07", "closes": "2026-12-10", "posted": None, "aggregated_from": "kamuilan.sbb.gov.tr",
            "source_name": "Kamu İlan Portalı (Cumhurbaşkanlığı Strateji ve Bütçe Başkanlığı)", "source_url": "https://kamuilan.sbb.gov.tr/",
            "withheld_fields": None, "contacts_withheld": None}])
        self.assertEqual(asked[:5], ["/kadro-bulucu/"] + [f"/kadro-bulucu/{n}/" for n in self.LISTS])
        self.assertIn("against the 77 the site lists (68 open, 9 upcoming)", err)
        self.assertIn("3 repeat(s) counted once", err)

    def test_a_notice_without_a_number_of_posts_and_the_source_it_names(self):
        rows, err, *_ = self._all(MUSIC, notice=P_MUSIC)
        music = [r for r in rows if "muzik" in r["id"]][0]
        self.assertEqual((music["posts"], music["opens"], music["closes"], music["education"]), (None, "2026-06-09", "2026-12-31", "Lisans · Yüksek lisans · Doktora"))
        self.assertEqual((music["aggregated_from"], music["source_url"]), ("kariyer.ibb.istanbul", "https://kariyer.ibb.istanbul/ilanlar/2153"))

    def test_the_dates_take_their_year_and_an_upcoming_notice_is_said_so(self):
        rows, err, *_ = self._all(SOON, notice=None)
        soon = rows[0]
        self.assertEqual((soon["status"], soon["opens"], soon["closes"]), ("upcoming", "2026-12-21", "2027-01-05"))
        self.assertIn("1 open, 1 upcoming", err)
        mod = load("kpss_digital")
        self.assertEqual(mod.dates("26 Kasım – 10 Aralık 2026"), {"opens": "2026-11-26", "closes": "2026-12-10", "posted": None})
        self.assertEqual(mod.dates("Yayım: 19 Kasım 2026"), {"opens": None, "closes": None, "posted": "2026-11-19"})
        self.assertEqual(mod.dates("Tarih resmî ilanda"), {"opens": None, "closes": None, "posted": None})
        self.assertEqual(mod.dates("7 Aralık – 10 Aralık"), {"opens": None, "closes": None, "posted": None})

    def test_cancelled_closed_and_corrections_are_counted_apart(self):
        rows, err, code, *_ = self._all(GUARDS, CANCELLED, CORRECTION)
        self.assertEqual((len(rows), code), (1, 0))
        for said in ("1 cancelled", "1 closed", "1 correction to an earlier notice"):
            self.assertIn(said, err)

    def test_a_standing_call_is_emitted_undated_and_an_old_open_ended_one_is_not(self):
        rows, err, *_ = self._all(STANDING, SINCE)
        self.assertEqual([(r["opens"], r["closes"]) for r in rows], [(None, None), ("2026-11-09", None), ("2026-12-07", "2026-12-10")])
        self.assertIn("1 emitted with neither date", err)
        rows, err, *_ = self._all(STANDING, SINCE, today=datetime.date(2027, 1, 9))
        self.assertEqual(len(rows), 1)
        self.assertIn("1 closed by the advert's own date or word, 1 with no closing date and posted more than 60 days ago", err)

    def test_all_the_provinces_come_from_the_notice_and_the_cards_count_is_no_province(self):
        rows, *_ = self._all(AGENCY, notice=None)
        self.assertEqual(rows[0]["places"], ["Afyonkarahisar", "Kütahya", "Manisa"])
        page = P_GUARDS.replace("</a></dd></div> </dl>", "</a></dd></div></dl>").replace(
            '<a href="/kadro-bulucu/il/sanliurfa/">Şanlıurfa</a>', '<a href="/kadro-bulucu/il/manisa/">Manisa</a>, <a href="/kadro-bulucu/il/usak/">Uşak</a>')
        self.assertEqual(self._all(AGENCY, notice=page)[0][0]["places"], ["Manisa", "Uşak"])

    def test_without_the_ready_lists_the_home_cards_are_a_declared_partial(self):
        rows, err, code, asked, _ = self._run(FIGURES + GUARDS)
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("a PARTIAL", err)
        self.assertEqual(len(asked), 2)

    def test_an_unread_list_or_notice_is_named(self):
        rows, err, code, *_ = self._run(FIGURES + READY + GUARDS, {n: CLOSED for n in self.LISTS[:3]})
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("/kadro-bulucu/akademik-personel-alimi/: HTTP 404", err)
        rows, err, code, *_ = self._all(GUARDS, notice=None)
        self.assertEqual((rows[0]["title"], rows[0]["source_name"], rows[0]["places"], code), ("9 zabıta memuru alımı", None, ["Şanlıurfa"], 6))

    def test_a_changed_page_is_a_misreading_and_an_unknown_mark_is_said(self):
        for home, code in ((FIGURES + READY, 200), (FIGURES + READY + GUARDS, 503)):
            rows, err, exit_code, *_ = self._run(home, code=code)
            self.assertEqual((rows, exit_code), ([], 6))
            self.assertIn("a misreading, not an empty board", err)
        _, err, *_ = self._all(MUSIC.replace("kb-d-acik", "kb-d-yeni"))
        self.assertIn("of a status not known here, «yeni»", err)
        rows, err, code, *_ = self._all(MUSIC.replace("h3>", "h4>"))
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("1 without a title", err)

    def test_a_limit_is_said_and_a_contact_in_a_title_taken_out(self):
        rows, err, code, *_ = self._all(GUARDS.replace("9 zabıta memuru alımı", "Zabıta 0414 555 01 23 uno@example.com"), MUSIC, limit=1)
        self.assertEqual((rows[0]["title"], rows[0]["withheld_fields"], rows[0]["contacts_withheld"], code),
                         ("Zabıta [telephone withheld] [e-mail withheld]", ["title:e-mail", "title:telephone"], True, 0))
        self.assertIn("STOPPED by --limit 1: 1 notice(s) not opened", err)



class ARefusalEndsTheRequests(unittest.TestCase):
    def _run(self, refusal, refused_at):
        mod, asked = load("kpss_digital"), []

        def get(url):
            asked.append(url.replace(mod.BASE, ""))
            if asked[-1].startswith(refused_at):
                return refusal, ""
            return 200, FIGURES + READY + GUARDS + MUSIC if asked[-1] == mod.HOME else GUARDS + MUSIC
        return (*run(mod.cmd_list, argparse.Namespace(limit=None, max_age=60), get=get, today=TODAY), asked)

    def test_the_first_refusal_is_the_last_request(self):
        for refusal in (401, 403, 429):
            for where, requests in (("/kadro-bulucu/memur-alimi/", 2), ("/kadro-bulucu/ilan/", 6)):
                rows, err, code, asked = self._run(refusal, where)
                self.assertEqual((rows, code, len(asked)), ([], 6, requests))
                self.assertIn(f"the host refused (HTTP {refusal})", err)
        self.assertEqual(self._run(403, "/kadro-bulucu/")[2], 7)


if __name__ == "__main__":
    unittest.main()
