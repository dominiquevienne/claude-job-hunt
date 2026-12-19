"""mkk.gov.kg (#2521): categories named first, then the posts of the window; news and empty titles set aside."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import mkk_gov_kg as board  # noqa: E402

TODAY = datetime.date(2026, 12, 19)
CATS = [{"id": 295, "name": "Ош областы боюнча сынактар"},
        {"id": 302, "name": "Борбордук мамлекеттик органдарга сынактар ​​(Бишкек шаары боюнча)"},
        {"id": 300, "name": "Күн тартибинде"}, {"id": 92, "name": "Жаңылыктар"},
        {"id": 311, "name": "Долгосрочные курсы в Японии"}]


def post(n, title="Жалпак-Таш айыл өкмөтү", cats=(295,), date="2026-12-18T15:47:32"):
    return {"id": n, "date": date, "link": f"https://mkk.gov.kg/slug-{n}/18/", "title": {"rendered": title},
            "categories": list(cats)}


def site(*pages, cats=(CATS,)):
    """URL → answer: the category pages, then the post pages; anything else 404."""
    after = "2026-10-20"
    got = {board.categories_url(i + 1): (200, json.dumps(c)) for i, c in enumerate(cats)}
    for i, p in enumerate(pages):
        got[board.posts_url(after, i + 1)] = p if isinstance(p, tuple) else (200, json.dumps(p))
    return got


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], max_age=60, pages=10, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class TheNotices(unittest.TestCase):
    def test_a_notice_reads_whole(self):
        code, rows, _, _ = run(site([post(59444)]))
        r = rows[0]
        self.assertEqual(code, 0)
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["region"], r["posted"], r["country"]),
                         ("mkk-gov-kg:59444", "https://mkk.gov.kg/slug-59444/18/", "Жалпак-Таш айыл өкмөтү",
                          "Ош областы боюнча сынактар", "2026-12-18", "KG"))

    def test_the_invisible_spaces_leave_the_name(self):
        _, rows, _, _ = run(site([post(1, cats=(302,))]))
        self.assertEqual(rows[0]["region"], "Борбордук мамлекеттик органдарга сынактар (Бишкек шаары боюнча)")

    def test_the_window_is_asked_of_the_server(self):
        _, _, _, sent = run(site([post(1)]), max_age=30)
        self.assertIn("https://mkk.gov.kg/wp-json/wp/v2/posts?after=2026-11-19T00:00:00&per_page=100&page=1"
                      "&_fields=id,date,link,title,categories", sent)

    def test_news_and_courses_are_set_aside(self):
        _, rows, err, _ = run(site([post(1), post(2, cats=(300,)), post(3, cats=(92, 300)), post(4, cats=(311,))]))
        self.assertEqual([r["id"] for r in rows], ["1"])
        self.assertIn("3 of the agency's news or courses", err)

    def test_a_competition_also_filed_as_news_is_kept(self):
        _, rows, _, _ = run(site([post(1, cats=(300, 295))]))
        self.assertEqual((len(rows), rows[0]["region"]), (1, "Ош областы боюнча сынактар"))

    def test_an_unnamed_category_is_kept_and_counted(self):
        _, rows, err, _ = run(site([post(1, cats=(999,))]))
        self.assertEqual((len(rows), rows[0]["region"]), (1, None))
        self.assertIn("1 kept with a category the list does not name", err)

    def test_an_empty_title_is_counted_apart_not_broken(self):
        code, rows, err, _ = run(site([post(1, title=""), post(2)]))
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["2"]))
        self.assertIn("1 published with an empty title", err)

    def test_a_post_off_the_host_is_broken(self):
        bad = post(1)
        bad["link"] = "https://elsewhere.kg/x/"
        code, rows, err, _ = run(site([bad, post(2)]))
        self.assertEqual((code, [r["id"] for r in rows]), (board._adverts.EXIT_PARTIAL, ["2"]))

    def test_the_query_filters(self):
        _, rows, _, _ = run(site([post(1, title="Өзгөн шаардык мэриясы"), post(2)]), query=["мэрия"])
        self.assertEqual([r["id"] for r in rows], ["1"])

    def test_a_repeated_post_is_emitted_once(self):
        _, rows, _, _ = run(site([post(1), post(1)]))
        self.assertEqual(len(rows), 1)


class TheWalk(unittest.TestCase):
    def test_a_full_page_asks_for_the_next(self):
        full = [post(i) for i in range(1, 101)]
        _, rows, _, sent = run(site(full, [post(500)]))
        self.assertEqual(len(rows), 101)
        self.assertTrue(sent[-1].endswith("&page=2&_fields=id,date,link,title,categories"))

    def test_a_short_page_ends_the_walk(self):
        _, _, _, sent = run(site([post(1)]))
        self.assertEqual(sum("/posts?" in u for u in sent), 1)

    def test_the_page_cap_holds(self):
        full = [post(i) for i in range(1, 101)]
        _, _, err, sent = run(site(full, full), pages=1)
        self.assertEqual(sum("/posts?" in u for u in sent), 1)
        self.assertIn("the page cap", err)

    def test_categories_are_read_to_a_short_page(self):
        many = [{"id": 1000 + i, "name": f"x{i}"} for i in range(100)]
        _, rows, _, sent = run(site([post(1)], cats=(many, CATS)))
        self.assertEqual(sum("/categories?" in u for u in sent), 2)
        self.assertEqual(rows[0]["region"], "Ош областы боюнча сынактар")

    def test_a_refused_second_page_is_partial(self):
        full = [post(i) for i in range(1, 101)]
        code, rows, err, _ = run(site(full, (403, "")))
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 100))
        self.assertIn("page 2, which did not read", err)


class AMisreading(unittest.TestCase):
    def test_no_category_list_is_no_empty_board(self):
        code, rows, err, _ = run({})
        self.assertEqual((code, rows), (board._adverts.EXIT_BROKEN, []))
        self.assertIn("no category list read", err)

    def test_no_post_list_is_no_empty_board(self):
        code, _, err, _ = run(site([]) | {board.posts_url("2026-10-20", 1): (200, "<html>")})
        self.assertEqual(code, board._adverts.EXIT_BROKEN)
        self.assertIn("no post list read", err)

    def test_an_empty_window_is_an_empty_board(self):
        code, rows, _, _ = run(site([]))
        self.assertEqual((code, rows), (0, []))


if __name__ == "__main__":
    unittest.main()
