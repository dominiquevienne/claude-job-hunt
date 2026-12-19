"""나라일터 Narailteo (#1469): the portal's own list, a page at a time, no advert opened."""

import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime
import io
import json
import os
import sys
import types
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import gojobs as board  # noqa: E402

TODAY = datetime.date(2026, 12, 19)


def row(n, ident, title, org="문화체육관광부 국립민속박물관", posted="2026-12-19", closes="2026-12-31", level="국가",
        views="1267"):
    """The shape of a row of `/apmList.do` on 2026-12-19, its stray `</b>` after the posted date included."""
    return f'''
                                <tr
                                >
                                    <td align="center" scope="row">{n}</td>
                                    <td class="ta_l elip">
			                                               <div><img src="/images/icon/rec_img1.png" alt="{level}"/></div>
                                        <a style="text-overflow: inherit;" href="javascript:fn_apmView('020', '{ident}')">
                                                    {title}
                                        </a>
                                    </td>
                                    <td align="center">
                                                {org}
                                    </td>
                                    <td align="center">
                                                {posted}</b>
                                    </td>
                                        <td align="center">
	                                                    {closes}
                                        </td>
                                    <td align="center">
                                                {views}
                                    </td>
                                </tr>'''


def page(*rows, whole=True):
    head = ('<html><body><table><thead><tr><th scope="col">번호</th><th scope="col">공고명</th>'
            '<th scope="col">기관명</th><th scope="col">공고게시일</th><th scope="col">접수마감일</th>'
            '<th scope="col">조회</th></tr></thead><tbody>')
    return head + "".join(rows) + "</tbody></table>" + ("</body>\n</html>" if whole else '<input type="checkbox" id="searchAditin')


def run(book, **kw):
    """`book[n]` answers page n; a page not given answers an empty table. Returns (rows, urls asked, exit, note)."""
    asked = []

    def get(url):
        asked.append(url)
        n = int(url.split("pageIndex=")[1]) if "pageIndex=" in url else 1
        got = book.get(n, page())
        return got if isinstance(got, tuple) else (200, got)

    a = types.SimpleNamespace(query=kw.get("query", []), max_age=kw.get("max_age", 60), pages=kw.get("pages", 30),
                              limit=kw.get("limit"))
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(a, get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], asked, code, err.getvalue()


OLD = dict(posted="2026-09-01", closes="2026-09-15")


class TheRow(unittest.TestCase):
    def test_a_row_reads_title_organisation_dates_and_key(self):
        rows, *_ = run({1: page(row(1, "402422", "국립민속박물관 공무직(조경·방재·미화) 채용 공고")), 2: page(row(11, "1", "x", **OLD))})
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["id"]), ("gojobs:402422", "402422"))
        self.assertEqual(r["title"], "국립민속박물관 공무직(조경·방재·미화) 채용 공고")
        self.assertEqual(r["employer"], "문화체육관광부 국립민속박물관")
        self.assertEqual((r["posted"], r["closes"]), ("2026-12-19", "2026-12-31"))
        self.assertEqual(r["url"], "https://www.gojobs.go.kr/apmView.do?searchJobsecode=020&empmnsn=402422")
        self.assertEqual((r["country"], r["field"]), ("KR", "국가"))

    def test_the_view_counter_is_never_emitted(self):
        r = board.row_of(board.rows_of(page(row(1, "5", "공고", views="98765")))[0])
        self.assertEqual(r["id"], "5")
        self.assertNotIn("98765", json.dumps(r, ensure_ascii=False))

    def test_a_row_past_its_closing_date_is_set_aside(self):
        rows, *_ = run({1: page(row(1, "5", "열린 공고"), row(2, "6", "닫힌 공고", posted="2026-12-10", closes="2026-12-18")),
                        2: page(row(11, "1", "x", **OLD))})
        self.assertEqual([r["id"] for r in rows], ["5"])

    def test_a_row_closing_today_is_open(self):
        rows, *_ = run({1: page(row(1, "5", "오늘 마감", closes="2026-12-19")), 2: page(row(11, "1", "x", **OLD))})
        self.assertEqual([r["id"] for r in rows], ["5"])

    def test_a_results_notice_is_not_a_post(self):
        rows, _, _, note = run({1: page(row(1, "5", "환경미화 채용 공고"),
                                        row(2, "6", "청원경찰 경력경쟁채용시험 서류전형 합격자 발표 및 면접시험 공고"),
                                        row(3, "7", "개방형직위 경력경쟁채용 면접시험 결과 안내 공고")),
                                2: page(row(11, "1", "x", **OLD))})
        self.assertEqual([r["id"] for r in rows], ["5"])
        self.assertIn("2 results notices", note)

    def test_a_row_without_a_key_does_not_read(self):
        bad = row(2, "6", "열쇠 없음").replace("fn_apmView('020', '6')", "#")
        rows, _, code, note = run({1: page(row(1, "5", "공고"), bad), 2: page(row(11, "1", "x", **OLD))})
        self.assertEqual(([r["id"] for r in rows], code), (["5"], board._adverts.EXIT_PARTIAL))
        self.assertIn("1 row(s) or page(s) that do not read", note)

    def test_a_query_keeps_only_rows_carrying_its_words(self):
        rows, *_ = run({1: page(row(1, "5", "공무직 채용"), row(2, "6", "집배원 채용", org="우정사업본부")),
                        2: page(row(11, "1", "x", **OLD))}, query=["집배원"])
        self.assertEqual([r["id"] for r in rows], ["6"])

    def test_a_latin_query_still_matches_case_folded(self):
        rows, *_ = run({1: page(row(1, "5", "IT 전산 Developer 채용"), row(2, "6", "조리원")),
                        2: page(row(11, "1", "x", **OLD))}, query=["developer"])
        self.assertEqual([r["id"] for r in rows], ["5"])


    def test_an_empty_query_dies_before_any_request(self):
        rows, asked, code, note = run({1: page(row(1, "5", "a"))}, query=["·"])
        self.assertEqual((rows, asked, code), ([], [], board._adverts.EXIT_BROKEN))
        self.assertIn("keeps no letter or digit", note)


class TheWalk(unittest.TestCase):
    def test_pages_are_asked_by_get_with_page_index(self):
        _, asked, *_ = run({1: page(row(1, "5", "a")), 2: page(row(11, "6", "b")), 3: page(row(21, "1", "x", **OLD))})
        self.assertEqual(asked, ["https://www.gojobs.go.kr/apmList.do",
                                 "https://www.gojobs.go.kr/apmList.do?pageIndex=2",
                                 "https://www.gojobs.go.kr/apmList.do?pageIndex=3"])

    def test_the_walk_stops_at_a_page_where_every_row_is_older_than_max_age(self):
        rows, asked, code, note = run({1: page(row(1, "5", "a")), 2: page(row(11, "1", "x", **OLD)),
                                       3: page(row(21, "7", "never asked"))})
        self.assertEqual((len(asked), [r["id"] for r in rows], code), (2, ["5"], 0))
        self.assertIn("stopped at page 2, where every row was posted more than 60 days ago", note)

    def test_one_fresh_row_keeps_the_walk_going(self):
        _, asked, *_ = run({1: page(row(1, "5", "a")), 2: page(row(11, "1", "x", **OLD), row(12, "8", "fresh")),
                            3: page(row(21, "2", "y", **OLD))})
        self.assertEqual(len(asked), 3)

    def test_the_page_cap_bounds_the_walk(self):
        _, asked, _, note = run({n: page(row(n, str(100 + n), "a")) for n in range(1, 6)}, pages=3)
        self.assertEqual(len(asked), 3)
        self.assertIn("stopped at the page cap", note)

    def test_a_row_seen_on_two_pages_is_emitted_once(self):
        rows, *_ = run({1: page(row(1, "5", "a")), 2: page(row(11, "5", "a"), row(12, "1", "x", **OLD)),
                        3: page(row(21, "2", "y", **OLD))})
        self.assertEqual([r["id"] for r in rows], ["5"])

    def test_limit_stops_emitting(self):
        rows, *_ = run({1: page(row(1, "5", "a"), row(2, "6", "b"), row(3, "7", "c")), 2: page(row(11, "1", "x", **OLD))},
                       limit=2)
        self.assertEqual(len(rows), 2)


class TheCutPage(unittest.TestCase):
    """The page of 2026-12-08 stopped in the middle of a tag: a misreading, never an empty board."""

    def test_a_cut_first_page_dies(self):
        rows, _, code, note = run({1: page(row(1, "5", "a"), whole=False)})
        self.assertEqual((rows, code), ([], board._adverts.EXIT_BROKEN))
        self.assertIn("no complete result table read", note)

    def test_a_first_page_with_no_table_dies(self):
        _, _, code, _ = run({1: (200, "<html><body>점검 중</body></html>")})
        self.assertEqual(code, board._adverts.EXIT_BROKEN)

    def test_a_refused_first_page_dies(self):
        rows, _, code, _ = run({1: (403, page(row(1, "5", "a 403 that carries a whole page")))})
        self.assertEqual(rows, [])
        self.assertEqual(code, board._adverts.EXIT_BROKEN)

    def test_a_cut_later_page_ends_the_walk_as_partial(self):
        rows, asked, code, note = run({1: page(row(1, "5", "a")), 2: page(row(11, "6", "b"), whole=False)})
        self.assertEqual(([r["id"] for r in rows], len(asked), code), (["5"], 2, board._adverts.EXIT_PARTIAL))
        self.assertIn("page 2, which did not read", note)


if __name__ == "__main__":
    unittest.main()
