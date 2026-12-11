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
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


class RabotaBgWalksItsPagerAndReadsTheDatesOfTheCard(unittest.TestCase):
    """#2040, measured LIVE 2026-12-10 (Claude-User, `fetch-body.py`, windows-1251): `ROW` is a row of
    `/search.php`, `NEXT` and `END` are the pagers of page 1 and of a page past the end, `AD` is the field
    block of that advert, all VERBATIM but for the whitespace between tags. No person is named in them."""

    ROW = """<div class="r t" id='row18'><div class="c1"></div><div class="c2"><div class="offer-type">
			                &nbsp;			                </div><div class="c2_cont"><a href="/uslugi/2021/11/10/skladov-slujitel-bez-opit-plovdiv.369419" class='searchLink'><span style='cursor: pointer;'>СКЛАДОВ СЛУЖИТЕЛ - Пловдив</span></a><br clear='all' /></div><!-- <a href="#" title="Виж повече информация" class='toggleInfo' onClick='showOfferInfo(18); return false;'></a> --></div><div class="c3"><a href="/employer.php?id=45391">Менпауър България ООД</a></div><div class="c4">09.12.2026</div><div class="c5">06.01.2027</div><br clear="all"/></div><div class="clear"></div><div class="bill_text" style='display:none;' id='info18'><div><span><a href="/uslugi/2021/11/10/skladov-slujitel-bez-opit-plovdiv.369419">Менпауър България е световен лидер в управлението на Човешките ресурси, като създава и предоставя услуги, които дават възможност на клиентите й да бъдат печеливши в постоянно променящия се пазар на тр...</a></span><a class='more' href="/uslugi/2021/11/10/skladov-slujitel-bez-opit-plovdiv.369419">виж цялата обява</a><br class="clear" /></div></div>"""
    NEXT = """<div id="pagination"><a href="/search.php?page=2" id="next_a">следваща <img src="https://www.rabota.bg/templates/images/next_red.png" /></a><div id="prev">предишна</div><span>[1]</span> <a href="/search.php?page=2">2</a> <a href="/search.php?page=3">3</a> ... <a href="/search.php?page=37">37</a> <a href="/search.php?page=38">38</a> <a href="/search.php?page=39">39</a></div>			</div>"""
    END = """<div id="pagination"><div id="next">следваща</div><a href="/search.php?page=38" id="prev_a"><img src="https://www.rabota.bg/templates/images/prev_red.png" /> предишна</a><a href="/search.php?page=1">1</a> <a href="/search.php?page=2">2</a> <a href="/search.php?page=3">3</a> ... <a href="/search.php?page=37">37</a> <a href="/search.php?page=38">38</a> <span>[39]</span></div>			</div>"""
    AD = """<div class="ofr_subt">Категория:</div><div class="ofr_gray_bold">Проектиране<br/>Енергетика и Ютилитис (Ток/Вода/Парно/Газ) <br/>Инженери</div>
                        <div class="ofr_subt">Държава:</div>
                        <div class="ofr_gray_bold">България</div>
                                <div class="ofr_subt">Адрес:</div>
                            <div class="ofr_gray_bold">гр.София, ул.Никола Мирчев №33</div>
                        <div class="ofr_subt">Дата:</div>
                        <div class="ofr_gray_bold">9.Декември.2026</div>"""
    ID, PATH = "369419", "/uslugi/2021/11/10/skladov-slujitel-bez-opit-plovdiv.369419"
    TITLE = "СКЛАДОВ СЛУЖИТЕЛ - Пловдив"
    TODAY = datetime.date(2026, 12, 10)

    def _mod(self, gate=False):
        spec = importlib.util.spec_from_file_location("_t2040", os.path.join(SCRIPTS, "rabota_bg.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        return mod

    def _r(self, ident, title=None, closes=None):
        s = self.ROW.replace(self.ID, ident)
        return s.replace(self.TITLE, title or self.TITLE).replace("06.01.2027", "06.01.2027" if closes is None else closes)

    def _p(self, n, last):
        """The verbatim pager, moved to page `n` of `last`."""
        return (self.END.replace("[39]", f"[{n}]") if n == last else self.NEXT.replace("[1]", f"[{n}]"))

    def _run(self, mod, served, today=None, ad=None, **opts):
        sent = []

        def get(url):
            sent.append(url.replace(mod.BASE, ""))
            if sent[-1] in served:
                v = served[sent[-1]]
                return v if isinstance(v, tuple) else (200, v)
            return (404, "") if sent[-1].startswith("/search.php") else (200, ad or self.AD)
        args = dict(limit=None, pages=None, no_adverts=False)
        args.update(opts)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(**args), get=get, today=today or self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def test_the_real_row_and_its_advert_read_exactly(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {"/search.php": self.ROW + self._p(1, 1)})
        self.assertEqual(code, 0)
        self.assertEqual(recs, [{"source": "rabota_bg", "country": "BG", "ledger_id": "rabota_bg:369419", "id": self.ID,
                                 "url": "https://www.rabota.bg" + self.PATH, "title": self.TITLE,
                                 "employer": "Менпауър България ООД", "address_city": "София",
                                 "categories": ["Проектиране", "Енергетика и Ютилитис (Ток/Вода/Парно/Газ)", "Инженери"],
                                 "posted": "2026-12-09", "closes": "2027-01-06"}])
        self.assertEqual(tuple(recs[0]), mod.KEEP)
        self.assertEqual(sent, ["/search.php", self.PATH])
        self.assertIn("**1 emitted** over 1 page(s) of the 38 the pager names", err)   # END, moved to page 1
        self.assertEqual((mod.last_named(self.NEXT), mod.last_named(self.END), mod.last_named("")), (39, 39, 0))
        self.assertIn("No total is stated", err)

    def test_the_date_of_the_url_is_never_the_posting_date(self):
        recs, _ = self._mod().cards(self.ROW)
        self.assertIn("/2021/11/10/", recs[0]["url"])
        self.assertEqual(recs[0]["posted"], "2026-12-09")

    def test_windows_1251_bytes_decode(self):
        mod = self._mod()
        raw = b'<html><head><meta http-equiv="Content-Type" content="text/html; charset=windows-1251" />' + self.ROW.encode("cp1251")
        page, enc = mod.decode_body(raw, None)
        self.assertEqual(enc, "windows-1251")
        self.assertEqual(mod.cards(page)[0][0]["title"], self.TITLE)

    def test_the_walk_follows_the_next_link_and_ends_where_it_is_plain_text(self):
        mod = self._mod()
        pages = {"/search.php": self._r("1") + self._p(1, 3), "/search.php?page=2": self._r("2") + self._r("1") + self._p(2, 3),
                 "/search.php?page=3": self._r("3") + self._p(3, 3), "/search.php?page=4": self._r("4") + self._p(4, 4)}
        code, recs, err, sent = self._run(mod, pages, no_adverts=True)
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["1", "2", "3"]))
        self.assertEqual(sent, ["/search.php", "/search.php?page=2", "/search.php?page=3"])
        self.assertIn("1 repeat(s)", err)
        self.assertIn("**3 emitted** over 3 page(s) of the 38 the pager names", err)

    def test_a_page_past_the_end_is_an_end_and_not_a_misreading(self):
        mod = self._mod()
        pages = {"/search.php": self._r("1") + self._p(1, 2), "/search.php?page=2": self.END.replace("[39]", "[1]")}
        code, recs, err, _ = self._run(mod, pages, no_adverts=True)
        self.assertEqual((code, len(recs)), (0, 1))
        self.assertIn("over 1 page(s)", err)
        self.assertIn("no page unread", err)

    def test_an_expired_card_is_counted_and_never_opened_and_the_last_day_is_still_open(self):
        mod = self._mod()
        pages = {"/search.php": self.ROW + self._r("7", closes="09.12.2026") + self._r("8", closes="10.12.2026") + self._p(1, 1)}
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual((code, [r["id"] for r in recs]), (0, [self.ID, "8"]))
        self.assertIn("1 closed by their own date", err)
        self.assertFalse([u for u in sent if u.endswith(".7")])

    def test_a_date_that_is_missing_or_impossible_is_emitted_and_counted(self):
        mod = self._mod()
        pages = {"/search.php": self._r("7", closes="") + self._r("8", closes="31.02.2027") + self._p(1, 1)}
        _, recs, err, _ = self._run(mod, pages)
        self.assertEqual([r["closes"] for r in recs], [None, None])
        self.assertIn("2 with no readable closing date", err)

    def test_only_a_person_looking_for_work_is_set_aside(self):
        mod = self._mod()
        titles = ("Търся работа като шофьор", "Търся си работа", "Търся почасова работа", "Търси се работник", "Търсим шофьор", "Работа в склад", "Търся шофьор")
        pages = {"/search.php": "".join(self._r(str(i), title=t) for i, t in enumerate(titles, 1)) + self._p(1, 1)}
        _, recs, err, _ = self._run(mod, pages)
        self.assertEqual([r["id"] for r in recs], ["4", "5", "6", "7"])
        self.assertIn("3 looking for work", err)

    def test_a_country_comes_from_the_advert_and_an_unknown_name_is_counted_and_named(self):
        mod = self._mod()
        _, recs, err, _ = self._run(mod, {"/search.php": self.ROW + self._p(1, 1)}, ad=self.AD.replace("България", "Атлантида"))
        self.assertIsNone(recs[0]["country"])
        self.assertIn("1 with no country established (Атлантида: 1)", err)
        _, recs, err, sent = self._run(mod, {"/search.php": self.ROW + self._p(1, 1)}, no_adverts=True)
        self.assertEqual((recs[0]["country"], sent), (None, ["/search.php"]))
        self.assertIn("1 with no country established", err)

    def test_a_town_reads_only_after_its_own_abbreviation(self):
        mod = self._mod()
        ad = lambda a: mod.advert(self.AD.replace("гр.София, ул.Никола Мирчев №33", a))[2]
        self.assertEqual(ad("гр. Стара Загора, ул. Иван Вазов 1"), "Стара Загора")
        self.assertEqual(ad("с.Труд"), "Труд")
        self.assertIsNone(ad("бул. Васил Левски 5"))
        self.assertIsNone(ad(""))

    def test_an_unread_advert_is_emitted_from_its_card_and_makes_the_run_partial(self):
        mod = self._mod()
        for broken in ((500, ""), (200, "<html>друго</html>")):
            code, recs, err, _ = self._run(mod, {"/search.php": self.ROW + self._p(1, 1), self.PATH: broken})
            self.assertEqual((code, recs[0]["id"], recs[0]["country"]), (mod.EXIT_PARTIAL, self.ID, None))
            self.assertIn("1 advert(s) unread", err)

    def test_an_unread_page_stops_the_walk_and_is_named(self):
        mod = self._mod()
        for broken in ((429, ""), (200, "<html>друго</html>"), (200, self._p(2, 3))):
            pages = {"/search.php": self.ROW + self._p(1, 3), "/search.php?page=2": broken}
            code, recs, err, sent = self._run(mod, pages, no_adverts=True)
            self.assertEqual((code, len(recs), len(sent)), (mod.EXIT_PARTIAL, 1, 2))
            self.assertIn("every page from 2 on unread", err)

    def test_changed_markup_is_a_misreading_and_never_an_empty_board(self):
        mod = self._mod()
        code, recs, err, _ = self._run(mod, {"/search.php": "<html>Всички обяви</html>"})
        self.assertEqual((code, recs), (mod.EXIT_PARTIAL, []))
        self.assertIn("not an empty board", err)
        code, recs, err, sent = self._run(mod, {"/search.php": (429, "")})
        self.assertEqual((code, recs, len(sent)), (mod.EXIT_REFUSED, [], 1))
        self.assertIn("says nothing about the board", err)
        half = self.ROW + self._r("7").replace("searchLink", "other") + self._p(1, 1)
        code, recs, err, _ = self._run(mod, {"/search.php": half})
        self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))
        self.assertIn("1 row(s) unreadable", err)
        code, _, err, _ = self._run(mod, {"/search.php": self.ROW})
        self.assertEqual(code, mod.EXIT_PARTIAL)
        self.assertIn("every page from 2 on unread", err)

    def test_a_limit_and_a_page_cap_are_printed_as_a_stop(self):
        mod = self._mod()
        pages = {"/search.php": self._r("1") + self._r("2") + self._p(1, 3), "/search.php?page=2": self._r("3") + self._p(2, 3)}
        code, recs, err, _ = self._run(mod, pages, limit=1)
        self.assertEqual((code, len(recs)), (0, 1))
        self.assertIn("Stopped by --limit 1; the rest was not read", err)
        code, recs, err, sent = self._run(mod, pages, pages=2, no_adverts=True)
        self.assertEqual((code, len(recs), len(sent)), (0, 3, 2))
        self.assertIn("Stopped by --pages 2", err)

    def test_list_pages_are_spaced_and_a_429_is_never_retried(self):
        mod = self._mod()
        self.assertEqual(mod.list_gap(100.0, None), 0.0)
        self.assertEqual(mod.list_gap(110.0, 100.0), mod.LIST_GAP - 10)
        self.assertEqual(mod.list_gap(100.0 + mod.LIST_GAP, 100.0), 0.0)
        asked, slept = [], []

        class NoPace:
            def wait(self):
                pass

        def refuse(req, timeout=None):
            asked.append(req.full_url)
            raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", {}, None)
        mod._PACE, real = NoPace(), mod._gated.urlopen
        mod._gated.urlopen = refuse
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                got = mod.fetch(mod.BASE + "/search.php?page=2", _sleep=slept.append, _clock=lambda: 5.0)
                self.assertEqual((got, len(asked)), ((429, ""), 1))
                mod.fetch(mod.BASE + self.PATH, _sleep=slept.append, _clock=lambda: 5.0)
                self.assertEqual(slept, [0.0])                  # an advert does not wait for the list's gap
                mod.fetch(mod.BASE + "/search.php?page=3", _sleep=slept.append, _clock=lambda: 5.0)
                self.assertEqual(slept, [0.0, mod.LIST_GAP])    # the clock stands still: the whole gap is due
        finally:
            mod._gated.urlopen = real

    def test_the_gate_asks_the_rules_for_the_exact_path_as_claude_user(self):
        mod = self._mod(gate=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": "print" not in path, "reason": "r"}
        self.assertTrue(mod.gate(mod.BASE + "/search.php?page=2")["allowed"])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            mod.gate(mod.BASE + "/print.php")
        self.assertEqual(e.exception.code, mod.EXIT_REFUSED)
        self.assertEqual(asked, [("www.rabota.bg", "/search.php?page=2", ("claude-user",)), ("www.rabota.bg", "/print.php", ("claude-user",))])


if __name__ == "__main__":
    unittest.main(verbosity=2)
