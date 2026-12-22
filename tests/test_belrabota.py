"""belrabota.py reads the first page of each category of BelRabota's catalogue (#2680).

Measured LIVE 2026-12-21: `/vacancy/` stated 31 categories, 23 with a count, 545 in all; a
category page showed 30 `div.list_item_wrapp` cards, newest first. `robots.txt` refuses the
pager `/*?PAGEN_*=*` in writing. Pages below are INVENTED in that shape.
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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

BASE = "https://www.belrabota.by"
TODAY = datetime.date(2026, 12, 22)


def catalogue(cats):
    items = []
    for slug, name, n in cats:
        grey = "" if n is None else f'&nbsp;<span class="grey">({n})</span>'
        items.append(f'<div class="section_item"><table class="section_item_inner"><tr><td class="section_info"><ul>\n'
                     f'<li class="name">\n<a href="/vacancy/{slug}/"><span>{name}{grey}</span></a> \n</li></ul>'
                     f'</td></tr></table></div>\n')
    return 200, f'<html><body><div class="catalog_section_list">{"".join(items)}</div></body></html>'


def card(n, cat="kadry-hr", title=None, place="Минск", pay="<b>2000</b> бел.руб.", employer="Пример, ООО",
         upd="Обновлено 21 декабря, 10:59"):
    title = title or f"Должность {n}"
    pay_ = f"<span>{pay}</span>" if pay else ""
    emp = (f'<p class="vacancy-company_name"><a href="/companies/9/" rel="nofollow">{employer}</a></p>'
           if employer else "")
    return (f'<div class="list_item_wrapp resume-block">\n<div class="list_item display-table" id="bx_1_{n}">\n'
            f'<div class="adaptive_name"><div class="desc_name"><a href="/vacancy/{cat}/{n}/"><span>{title}</span></a></div></div>\n'
            f'<div class="description"><div class="desc_name">\n<a href="/vacancy/{cat}/{n}/"><span>{title}</span></a>\n</div>\n'
            f'<p class="vacancy-info"><span class="vacancy-obl"><b>{place}</b></span>\n{pay_}\n'
            f'<span>Опыт работы: <b>от 1 года</b></span></p>\n'
            f'<p class="preview_text">Описание, которое не выходит.</p>\n{emp}\n</div>\n'
            f'<p class="resresh">{upd}</p>\n</div></div>\n')


def page(cards):
    return 200, f'<html><body>{"".join(cards)}<div class="footer"></div></body></html>'


class BelRabota(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2680_br", os.path.join(SCRIPTS, "belrabota.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, limit=None, today=TODAY):
        asked = []

        def get(url):
            asked.append(url)
            return pages[url]
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(argparse.Namespace(limit=limit), get=get, today=today)
            except SystemExit as e:
                rc = e.code
        rows = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
        return rc, rows, err.getvalue(), asked

    def test_each_counted_category_is_read_once_on_its_first_page(self):
        m = self._m()
        pages = {f"{BASE}/vacancy/": catalogue([("kadry-hr", "Кадры, HR", 2), ("strakhovanie", "Страхование", None),
                                                ("turizm", "Туризм", 1)]),
                 f"{BASE}/vacancy/kadry-hr/": page([card(11), card(12)]),
                 f"{BASE}/vacancy/turizm/": page([card(13, cat="turizm")])}
        rc, rows, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [f"{BASE}/vacancy/", f"{BASE}/vacancy/kadry-hr/", f"{BASE}/vacancy/turizm/"])
        self.assertEqual([r["id"] for r in rows], ["11", "12", "13"])
        self.assertIn("3 distinct advert(s) read on the FIRST PAGE of 2 categories", err)
        self.assertIn("**3 stated**", err)
        self.assertIn("partial sweep by design", err)
        self.assertIn("none does today", err)

    def test_a_record_carries_the_cards_fields_and_never_the_preview(self):
        m = self._m()
        pages = {f"{BASE}/vacancy/": catalogue([("kadry-hr", "Кадры, HR", 1)]),
                 f"{BASE}/vacancy/kadry-hr/": page([card(232246, cat="kadry-hr/drugoe-15", title="Инженер &quot;А&quot;",
                                                         place="д. Вишневка (Минский район)",
                                                         pay="<b>от 2600 на руки</b> бел.руб.",
                                                         employer="ОАО &quot;Пример&quot;",
                                                         upd="Обновлено 17 декабря, 11:44")])}
        rc, rows, err, _ = self._run(m, pages)
        self.assertEqual(rows, [{"source": "belrabota", "country": "BY", "ledger_id": "belrabota:232246", "id": "232246",
                                 "url": f"{BASE}/vacancy/kadry-hr/drugoe-15/232246/", "title": 'Инженер "А"',
                                 "place": "д. Вишневка (Минский район)", "pay": "от 2600 на руки бел.руб.",
                                 "employer": 'ОАО "Пример"', "updated": "2026-12-17"}])
        self.assertNotIn("Описание", json.dumps(rows, ensure_ascii=False))

    def test_absent_fields_are_none_and_a_footer_lends_none(self):
        m = self._m()
        footer = '<p class="vacancy-company_name">Чужая компания</p><span><b>9999</b> бел.руб.</span>'
        body = page([card(5, pay=None, employer=None)])[1].replace('<div class="footer">', footer + '<div class="footer">')
        pages = {f"{BASE}/vacancy/": catalogue([("kadry-hr", "Кадры, HR", 1)]), f"{BASE}/vacancy/kadry-hr/": (200, body)}
        rc, rows, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertIsNone(rows[0]["pay"])
        self.assertIsNone(rows[0]["employer"])

    def test_a_numeric_link_in_the_catalogue_is_not_a_category(self):
        m = self._m()
        cats = m.categories(catalogue([("232246", "Объявление", 5), ("kadry-hr", "Кадры, HR", 2), ("kadry-hr", "Кадры", 9)])[1])
        self.assertEqual(cats, [("kadry-hr", 2)])

    def test_an_advert_in_two_categories_is_emitted_once(self):
        m = self._m()
        pages = {f"{BASE}/vacancy/": catalogue([("kadry-hr", "Кадры, HR", 2), ("turizm", "Туризм", 1)]),
                 f"{BASE}/vacancy/kadry-hr/": page([card(1), card(2)]),
                 f"{BASE}/vacancy/turizm/": page([card(2, cat="turizm")])}
        rc, rows, err, _ = self._run(m, pages)
        self.assertEqual([r["id"] for r in rows], ["1", "2"])
        self.assertIn("2 distinct", err)

    def test_a_category_over_thirty_is_named_as_read_in_part(self):
        m = self._m()
        pages = {f"{BASE}/vacancy/": catalogue([("kadry-hr", "Кадры, HR", 122)]),
                 f"{BASE}/vacancy/kadry-hr/": page([card(i) for i in range(1, 31)])}
        rc, rows, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(len(rows), 30)
        self.assertIn("**122 stated**", err)
        self.assertIn(": kadry-hr (122).", err)

    def test_a_short_first_page_is_partial(self):
        m = self._m()
        pages = {f"{BASE}/vacancy/": catalogue([("kadry-hr", "Кадры, HR", 40)]),
                 f"{BASE}/vacancy/kadry-hr/": page([card(i) for i in range(1, 30)])}
        rc, rows, err, _ = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(rows), 29)
        self.assertIn("kadry-hr 29/40", err)
        pages[f"{BASE}/vacancy/"] = catalogue([("kadry-hr", "Кадры, HR", 3)])
        pages[f"{BASE}/vacancy/kadry-hr/"] = page([card(1), card(2), card(3)])
        self.assertIsNone(self._run(m, pages)[0])

    def test_limit_prints_fewer_and_says_so(self):
        m = self._m()
        pages = {f"{BASE}/vacancy/": catalogue([("kadry-hr", "Кадры, HR", 3)]),
                 f"{BASE}/vacancy/kadry-hr/": page([card(1), card(2), card(3)])}
        rc, rows, err, _ = self._run(m, pages, limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("(1 printed under --limit)", err)

    def test_a_broken_catalogue_or_category_stops_the_run(self):
        m = self._m()
        self.assertEqual(self._run(m, {f"{BASE}/vacancy/": (503, "")})[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, {f"{BASE}/vacancy/": (200, "<html></html>")})[0], m.EXIT_BROKEN)
        cat = catalogue([("kadry-hr", "Кадры, HR", 2)])
        self.assertEqual(self._run(m, {f"{BASE}/vacancy/": cat, f"{BASE}/vacancy/kadry-hr/": (404, "")})[0],
                         m.EXIT_BROKEN)
        rc, rows, err, _ = self._run(m, {f"{BASE}/vacancy/": cat, f"{BASE}/vacancy/kadry-hr/": page([])})
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertIn("states 2 and no card was read", err)

    def test_a_refused_page_is_broken_even_when_it_carries_the_shape(self):
        m = self._m()
        cat = catalogue([("kadry-hr", "Кадры, HR", 1)])
        rc, _, err, asked = self._run(m, {f"{BASE}/vacancy/": (503, cat[1])})
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertIn("/vacancy/: HTTP 503", err)
        self.assertEqual(len(asked), 1)
        rc, rows, err, _ = self._run(m, {f"{BASE}/vacancy/": cat,
                                         f"{BASE}/vacancy/kadry-hr/": (429, page([card(1)])[1])})
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertIn("kadry-hr/: HTTP 429", err)
        self.assertEqual(rows, [])

    def test_a_block_without_a_title_is_not_a_card(self):
        m = self._m()
        banner = '<div class="list_item_wrapp banner"><a href="/prices/">Разместить вакансию</a></div>'
        self.assertEqual([r["id"] for r in m.cards(banner + card(7) + banner, TODAY)], ["7"])

    def test_a_category_of_exactly_thirty_is_read_whole(self):
        m = self._m()
        pages = {f"{BASE}/vacancy/": catalogue([("kadry-hr", "Кадры, HR", 30)]),
                 f"{BASE}/vacancy/kadry-hr/": page([card(i) for i in range(1, 31)])}
        rc, rows, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertIn("none does today", err)

    def test_the_year_is_the_latest_that_is_not_in_the_future(self):
        m = self._m()
        self.assertEqual(m.updated("21", "декабря", datetime.date(2026, 12, 22)), "2026-12-21")
        self.assertEqual(m.updated("22", "декабря", datetime.date(2026, 12, 22)), "2026-12-22")
        self.assertEqual(m.updated("28", "декабря", datetime.date(2027, 1, 3)), "2026-12-28")
        self.assertEqual(m.updated("2", "января", datetime.date(2027, 1, 3)), "2027-01-02")
        self.assertIsNone(m.updated("2", "brumaire", TODAY))
        self.assertIsNone(m.updated("31", "февраля", TODAY))

    def test_only_the_catalogue_and_a_category_page_are_ever_sent(self):
        m = self._m()
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in (f"{BASE}/vacancy/kadry-hr/?PAGEN_1=2",
                    f"{BASE}/vacancy/?PAGEN_1=2",
                    f"{BASE}/vacancy/kadry-hr/232246/",
                    f"{BASE}/vacancy/232246/",
                    f"{BASE}/resume/kadry-hr/",
                    "https://belrabota.by/vacancy/kadry-hr/",
                    f"{BASE}/vacancy/kadry-hr"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)

    def test_the_rules_are_asked_before_any_request(self):
        m = self._m()
        asked = []
        m.robots_allowed = lambda host, path: asked.append((host, path)) or {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(f"{BASE}/vacancy/kadry-hr/")
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)
        self.assertEqual(asked, [("www.belrabota.by", "/vacancy/kadry-hr/")])
        m.robots_allowed = lambda host, path: {"allowed": None, "reason": "unread"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(f"{BASE}/vacancy/")
        self.assertEqual(e.exception.code, m.EXIT_UNKNOWN)


if __name__ == "__main__":
    unittest.main()
