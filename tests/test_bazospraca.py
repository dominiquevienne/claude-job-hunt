"""Bazoš Práca (`bazospraca.py`, #2121): its guard, in its own file (#2096)."""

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
    spec = importlib.util.spec_from_file_location("bazospraca_under_test", os.path.join(SCRIPTS, "bazospraca.py"))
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
            mod.cmd_list(argparse.Namespace(**dict({"max_pages": None, "max_age": 60, "with_massage": False, "limit": None}, **args)), get=get, today=today)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent


# Specimens LIVE 2026-12-10 08:16Z: a card and the pager of the first page, VERBATIM but for the excerpt (cut) and the
# advertiser's nickname and numbers, which are invented. So is every telephone and e-mail address below.
CARD = ('<div class="inzeraty inzeratyflex">\n<div class="inzeratynadpis"><a href="/inzerat/198053988/hladame-cnc-programatora-sie'
    'mens-nemecko.php"><img src="https://www.bazos.sk/img/1t/988/198053988.jpg?t=1796032271" class="obrazek" alt="🇩🇪 HĽADÁME '
    'CNC PROGRAMÁTORA – SIEMENS – NEMECKO" width="170" height="128" loading="lazy"></a>\n<h2 class=nadpis><a href="/inzerat/19'
    '8053988/hladame-cnc-programatora-siemens-nemecko.php">🇩🇪 HĽADÁME CNC PROGRAMÁTORA – SIEMENS – NEMECKO</a></h2><span clas'
    's=velikost10> - <span title="TOP 7x Platí do 28.12. 2026" class="ztop">TOP</span> - [10.12. 2026]</span><br>\n<div class='
    'popis>Na dlhodobý projekt pri Mníchove hľadáme skúseného CNC pracovníka ...</div><br><br>\n</div>\n<div class="inzeratycen'
    'a"><b><span translate="no">  7 200 €</span></b></div>\n<div class="inzeratylok">Zahraničie<br>123 45</div>\n<div class="in'
    'zeratyview">658 x</div>\n<div class="inzeratyakce">\n<span onclick="odeslatakci(\'spam\',\'198053988\');return false;" class="'
    'akce paction">Označiť zlý inzerát</span> <span onclick="odeslatakci(\'category\',\'198053988\');return false;" class="akce p'
    'action">Chybnú kategóriu</span> <span onclick="odeslatakci(\'rating\',\'1\',\'2\',\'Vymyslene Meno\');return false;" class="akce'
    ' paction">Ohodnotiť užívateľa</span> <span onclick="odeslatakci(\'edit\',\'198053988\');return false;" class="akce paction">'
    'Zmazať/Upraviť/Topovať</span>\n</div>\n</div>\n')
PAGER = ('<div class="strankovani">Stránka: <b><span class=cisla>1</span></b> <a href="/40/">2</a> <a href="/80/">3</a> <a href="/'
    '120/">4</a> <a href="/160/">5</a> <a href="/200/">6</a> <a href="/240/">7</a> <a href="/280/">8</a> <a href="/40/"><b>Ďa'
    'lšia</b></a></div>')
STATED = ('<div class="listainzerat inzeratyflex">\n<div class="inzeratynadpis"> Zobrazených 1-40 inzerátov z 6 262</div></div>')
TODAY = datetime.date(2026, 12, 10)
P2 = "https://praca.bazos.sk/40/"


def card(i, title="Vodič C+E", excerpt="Prijmeme vodiča ...", posted="10.12. 2026", place="Nitra<br>949 01", slug="vodic-ce", pay="  7 200 €", top=True):
    c = CARD.replace("198053988", str(i)).replace("🇩🇪 HĽADÁME CNC PROGRAMÁTORA – SIEMENS – NEMECKO", title)
    c = c.replace("Na dlhodobý projekt pri Mníchove hľadáme skúseného CNC pracovníka ...", excerpt).replace("[10.12. 2026]", f"[{posted}]")
    c = c.replace("Zahraničie<br>123 45", place).replace("hladame-cnc-programatora-siemens-nemecko", slug).replace("  7 200 €", pay)
    return c if top else c.replace('class="ztop">TOP', 'class="x">')


def page(*cards, last=True):
    return STATED + "".join(cards) + ("" if last else PAGER)


class BazosPracaSortsNoticesByTheirOwnWordsAndLetsNoContactOut(unittest.TestCase):
    """#2121."""

    def _kinds(self, mod, *pairs):
        return [mod.kind(t, e) for t, e in pairs]

    def test_the_verbatim_card_is_one_row_and_the_nickname_stays_behind(self):
        mod = _mod()
        code, recs, err, sent = _run(mod, {mod.HOME: STATED + CARD}, TODAY)
        self.assertEqual(recs, [{"source": "bazospraca", "country": None, "abroad": True, "ledger_id": "bazospraca:198053988", "id": "198053988",
                                 "url": "https://praca.bazos.sk/inzerat/198053988/hladame-cnc-programatora-siemens-nemecko.php",
                                 "title": "🇩🇪 HĽADÁME CNC PROGRAMÁTORA – SIEMENS – NEMECKO", "place": "Zahraničie", "postcode": None,
                                 "pay_as_shown": "7 200 €", "posted": "2026-12-10", "promoted": True, "kind": None,
                                 "withheld_fields": None, "contacts_withheld": None}])
        self.assertNotIn("Vymyslene", json.dumps(recs) + err)
        self.assertIn("1 page(s) read, 1 distinct notice(s)", err)
        self.assertIn("the site states 6262. **1 emitted**", err)
        self.assertEqual((sent, code), ([mod.HOME], 0))

    def test_the_walk_follows_the_written_pager_and_counts_an_id_once(self):
        mod = _mod()
        pages = {mod.HOME: page(card(1), card(2, top=False, place="Česká republika<br>123 45"), last=False), P2: page(card(2), card(3))}
        code, recs, err, sent = _run(mod, pages, TODAY)
        self.assertEqual((sent, [r["id"] for r in recs], code), ([mod.HOME, P2], ["1", "2", "3"], 0))
        self.assertEqual([(r["country"], r["abroad"], r["postcode"], r["promoted"]) for r in recs[:2]],
                         [("SK", False, "949 01", True), ("CZ", True, None, False)])
        self.assertIn("3 distinct notice(s) (1 shown again and counted once", err)
        _, recs, err, sent = _run(mod, pages, TODAY, max_pages=1)
        self.assertEqual((len(sent), len(recs)), (1, 2))
        self.assertIn("the walk was bounded, not the board", err)

    def test_people_who_offer_their_own_work_are_told_by_their_words(self):
        mod = _mod()
        offers = [("Hľadám prácu", ""), ("Vodič C+E", "Dobrý deň, hľadám si stabilnú prácu vodiča"), ("Vodič sk. B hľadá brigádu", ""), ("Hledám práci v lese", ""),
                  ("Vedúci dopravy", "Ponúkam svoju odbornú spôsobilosť"), ("Partia tesárov", "hľadáme zákazky v stavebníctve")]
        self.assertEqual(self._kinds(mod, *offers), ["seeker"] * len(offers))
        jobs = [("Hľadám brigádnika", "hľadám na dlhodobú brigádu spoľahlivého človeka"), ("Opravár", "hľadáme človeka, ktorý hľadá prácu"),
                ("Hľadáme vodiča", "Hľadáte prácu? Ponúkame prácu"), ("Opatrovateľka", "Som Mária, hľadám opatrovateľku, mám 84 rokov")]
        self.assertEqual(self._kinds(mod, *jobs), [None] * len(jobs))

    def test_night_and_massage_notices_are_told_by_their_words(self):
        mod = _mod()
        self.assertEqual(self._kinds(mod, ("Ponuka práce", "Legálny nočný privát príjme"), ("NOČNÝ KLUB PRIJME", ""), ("Práca pre ženy", "do zabehnutého privátu vo Viedni"),
                                     ("Práca", "erotické služby")), ["night"] * 4)
        self.assertEqual(self._kinds(mod, ("Tantra masérka", ""), ("Kolegyňka", "na masáže, neposkytujeme žiadne erotické služby")), ["massage"] * 2)
        self.assertEqual(self._kinds(mod, ("Private concierge", ""), ("Upratovanie", "upratovanie privát domov"), ("Spoločníčka seniorke", ""),
                                     ("Pomocná sila na masakru", "")), [None] * 4)

    def test_what_is_not_a_vacancy_is_counted_apart(self):
        mod = _mod()
        pages = {mod.HOME: page(card(1, "Hľadám prácu"), card(2, "Nočný klub"), card(3, "Tantra masérka"), card(4))}
        code, recs, err, _ = _run(mod, pages, TODAY)
        self.assertEqual([r["id"] for r in recs], ["4"])
        self.assertIn("Set aside: 1 by people who offer their own work, 1 night-club or erotic, 1 massage", err)
        _, recs, err, _ = _run(mod, pages, TODAY, with_massage=True)
        self.assertEqual([(r["id"], r["kind"]) for r in recs], [("3", "massage"), ("4", None)])
        self.assertIn("0 massage", err)

    def test_the_age_is_the_cards_date_and_not_one_written_in_the_title(self):
        mod = _mod()
        pages = {mod.HOME: page(card(1, posted="11.10. 2026"), card(2, posted="10.10. 2026"), card(3, "Vodič - [9.9. 2026] ihneď"))}
        code, recs, err, _ = _run(mod, pages, TODAY)
        self.assertEqual([(r["id"], r["posted"]) for r in recs], [("1", "2026-10-11"), ("3", "2026-12-10")])
        self.assertIn("1 older than 60 days (--max-age)", err)

    def test_no_telephone_and_no_address_leaves(self):
        mod = _mod()
        pages = {mod.HOME: page(card(1, "Vodič 0900 123 456"), card(2, "Kuchár +421 900/123-456", slug="kuchar-421-900123456"),
                                card(3, "Čašník jan.vymysleny@example.sk", slug="casnik-jan-vymysleny-examplesk"), card(4, pay="0900123456"),
                                card(5, "Elektrikár nástup 30.10.2026-06.03.2027", slug="elektrikar-nastup-07122026-35eurhod"), card(6, "Vodič 35000-45000 Kč", slug="vodic-35000-45000-kc"),
                                card(7, "Píšte na jan.vymysleny@example.sk", slug="piste-na"))}
        code, recs, err, _ = _run(mod, pages, TODAY)
        self.assertEqual([(r["id"], r["title"], r["withheld_fields"], r["contacts_withheld"]) for r in recs],
                         [("1", "Vodič [telephone withheld]", ["telephone"], True), ("4", "Vodič C+E", ["telephone"], True),
                          ("5", "Elektrikár nástup 30.10.2026-06.03.2027", None, None), ("6", "Vodič 35000-45000 Kč", None, None),
                          ("7", "Píšte na [e-mail withheld]", ["e-mail"], True)])
        self.assertEqual(recs[1]["pay_as_shown"], "[telephone withheld]")
        for leak in ("123456", "123 456", "vymysleny", "example.sk"):
            self.assertNotIn(leak, json.dumps(recs) + err)
        self.assertIn("2 whose web address itself spells a contact", err)

    def test_an_unread_page_is_named_and_a_broken_card_is_counted(self):
        mod = _mod()
        code, recs, err, _ = _run(mod, {mod.HOME: page(card(1), last=False)}, TODAY)
        self.assertEqual((len(recs), code), (1, mod.EXIT_PARTIAL))
        self.assertIn(f"{P2}: HTTP 404", err)
        code, recs, err, _ = _run(mod, {mod.HOME: page(card(1), card(2).replace("<h2", "<h9"))}, TODAY)
        self.assertEqual((len(recs), code), (1, mod.EXIT_PARTIAL))
        self.assertIn("1 that do not read", err)
        self.assertEqual(_run(mod, {mod.HOME: page(card(1, "Hľadám prácu"))}, TODAY)[0], mod.EXIT_BROKEN)
        self.assertEqual([r["id"] for r in _run(mod, {mod.HOME: page(card(1), card(2))}, TODAY, limit=1)[1]], ["1"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
