"""Gazette of the Maldives (#2487): the job notices from the gazette's own list, no notice opened."""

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

import gazette_mv as board  # noqa: E402

TODAY = datetime.date(2026, 12, 19)


def item(ident, title, office="maldives-police-service", office_name="މޯލްޑިވްސް ޕޮލިސް ސަރވިސް",
         said="18 ޑިސެންބަރު 2026", until="31 ޑިސެންބަރު 2026 16:00", english=False):
    """The shape of a notice of `/iulaan?type=vazeefaa` on 2026-12-19 (`until=None`: no deadline);
    a notice written in English labels its dates «Date:» and «Deadline:»."""
    on, by = ("Date", "Deadline") if english else ("ތާރީޚު", "ސުންގަޑި")
    deadline = f"{by}: {until}" if until else ""
    return f'''
                            <div class="col-md-12 bordered items ">
    <div class="col-md-12 no-padding">
        <div class="col-md-2 no-padding">
            <a class="iulaan-type" href="/iulaan?type=vazeefaa" title="view more from this type">
                 ވަޒީފާގެ ފުރުޞަތު             </a>
        </div>
        <div class="col-md-10 no-padding office-info">
            <a class="iulaan-office" title="view more from this office" href='/iulaan?office={office}'>
            {office_name}
            </a>
            <span class="info">
                . 22 ގަޑިއިރު ކުރިން
            </span>
        </div>
    </div>
    <div class="col-md-12 no-padding" style="margin-top: 15px !important;">
        <a class="iulaan-title" href="https://gazette.gov.mv/iulaan/{ident}" title="view details">{title}</a>
            </div>
    <hr style="clear: both; margin: 5px 0;"/>
    <div class="col-md-12 no-padding">
        <div class="col-md-4 no-padding  left  info">
                {on}:
                        {said}
        </div>
        <div class="col-md-4 no-padding  left  info">
                                    {deadline}
                                    </div>
    </div>
</div>'''


def page(*items, whole=True):
    return "<html><body><div class='list'>" + "".join(items) + "</div></body>" + ("\n</html>" if whole else "")


def run(book, **kw):
    """`book[n]` answers page n; a page not given answers an empty list. Returns (rows, asked, exit, note)."""
    asked = []

    def get(url):
        asked.append(url)
        n = int(url.split("page=")[1]) if "page=" in url else 1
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


OLD = dict(said="14 ސެޕްޓެންބަރު 2026", until="22 ސެޕްޓެންބަރު 2026 12:00")


class TheNotice(unittest.TestCase):
    def test_a_notice_reads_title_office_dates_and_key(self):
        rows, *_ = run({1: page(item("426509", "ސީނިއަރ ހިއުމަން ރިސޯސް އޮފިސަރ")), 2: page(item("1", "x", **OLD))})
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["id"]), ("gazette-mv:426509", "426509"))
        self.assertEqual(r["title"], "ސީނިއަރ ހިއުމަން ރިސޯސް އޮފިސަރ")
        self.assertEqual(r["employer"], "މޯލްޑިވްސް ޕޮލިސް ސަރވިސް")
        self.assertEqual((r["posted"], r["closes"]), ("2026-12-18", "2026-12-31"))
        self.assertEqual((r["url"], r["country"]), ("https://gazette.gov.mv/iulaan/426509", "MV"))

    def test_the_four_months_seen_read(self):
        for said, want in (("15 ޖަނަވަރީ 2026", "2026-01-15"), ("22 ސެޕްޓެންބަރު 2026", "2026-09-22"),
                           ("01 އޮކްޓޫބަރު 2026", "2026-10-01"), ("24 ޑިސެންބަރު 2026", "2026-12-24")):
            self.assertEqual(board.iso(said), want)

    def test_an_unknown_month_leaves_the_date_empty_and_the_row_whole(self):
        self.assertIsNone(board.iso("15 ޒޒޒ 2026"))
        r = board.row_of(board.items_of(page(item("5", "ޓީޗަރ", said="15 ޒޒޒ 2026", until=None)))[0])
        self.assertEqual((r["id"], r["posted"], r["closes"]), ("5", None, None))

    def test_a_notice_to_the_applicants_is_not_a_post(self):
        rows, _, _, note = run({1: page(item("5", "އިންޓީރިއަރ ޑިޒައިނަރ"),
                                        item("6", "ސީނިއަރ އެޑްމިނިސްޓްރޭޓިވް އޮފިސަރ- ވަޒީފާއަށް ކުރިމަތިލި ފަރާތްތަކަށް"),
                                        item("7", "ޕްރޮޖެކްޓް އޮފިސަރ- ވަޒީފާއަށް ކުރިމަތިލީ ފަރާތްތަކަށް"),
                                        item("8", "ޑިރެކްޓަރ، މަޤާމުގެ ސްކްރީނިންގ މަރުޙަލާގެ ނަތީޖާ")),
                                2: page(item("1", "x", **OLD))})
        self.assertEqual([r["id"] for r in rows], ["5"])
        self.assertIn("3 notices to the applicants", note)

    def test_a_notice_without_a_deadline_is_kept(self):
        rows, *_ = run({1: page(item("5", "ޓީޗަރ", until=None)), 2: page(item("1", "x", **OLD))})
        self.assertEqual([r["id"] for r in rows], ["5"])

    def test_a_notice_written_in_english_reads_its_dates(self):
        """«Manager-Networking …», 2026-09-14: «Date: 14 September 2026», «Deadline: 20 September 2026 00:00»."""
        r = board.row_of(board.items_of(page(item("5", "Senior Data Engineer", english=True, said="16 December 2026",
                                                  until="28 December 2026 16:00")))[0])
        self.assertEqual((r["posted"], r["closes"]), ("2026-12-16", "2026-12-28"))

    def test_a_notice_past_its_deadline_is_set_aside(self):
        rows, *_ = run({1: page(item("5", "ކޮންސްޓްރަކްޝަން"),
                                item("6", "ޓީޗަރ", said="10 ޑިސެންބަރު 2026", until="18 ޑިސެންބަރު 2026 14:00")),
                        2: page(item("1", "x", **OLD))})
        self.assertEqual([r["id"] for r in rows], ["5"])

    def test_a_thaana_query_matches(self):
        rows, *_ = run({1: page(item("5", "ވޭޖް ޓީޗަރ (ޕްރައިމަރީ)"), item("6", "ކޭޝިއަރ")),
                        2: page(item("1", "x", **OLD))}, query=["ޓީޗަރ"])
        self.assertEqual([r["id"] for r in rows], ["5"])

    def test_a_query_on_the_office_slug_matches(self):
        rows, *_ = run({1: page(item("5", "a"), item("6", "b", office="the-maldives-national-university")),
                        2: page(item("1", "x", **OLD))}, query=["university"])
        self.assertEqual([r["id"] for r in rows], ["6"])

    def test_a_notice_without_an_id_does_not_read(self):
        bad = item("6", "b").replace("gazette.gov.mv/iulaan/6", "gazette.gov.mv/iulaan/x")
        rows, _, code, note = run({1: page(item("5", "a"), bad), 2: page(item("1", "x", **OLD))})
        self.assertEqual(([r["id"] for r in rows], code), (["5"], board._adverts.EXIT_PARTIAL))
        self.assertIn("1 notice(s) or page(s) that do not read", note)


class TheWalk(unittest.TestCase):
    def test_pages_are_asked_by_get(self):
        _, asked, *_ = run({1: page(item("5", "a")), 2: page(item("6", "b")), 3: page(item("1", "x", **OLD))})
        self.assertEqual(asked, ["https://gazette.gov.mv/iulaan?type=vazeefaa",
                                 "https://gazette.gov.mv/iulaan?type=vazeefaa&page=2",
                                 "https://gazette.gov.mv/iulaan?type=vazeefaa&page=3"])

    def test_the_walk_stops_at_a_page_older_than_max_age(self):
        rows, asked, code, note = run({1: page(item("5", "a")), 2: page(item("1", "x", **OLD)), 3: page(item("7", "z"))})
        self.assertEqual((len(asked), [r["id"] for r in rows], code), (2, ["5"], 0))
        self.assertIn("stopped at page 2, where every notice was published more than 60 days ago", note)

    def test_an_undated_notice_keeps_the_walk_going(self):
        _, asked, *_ = run({1: page(item("5", "a")), 2: page(item("1", "x", **OLD), item("8", "y", said="1 ޒޒ 2026")),
                            3: page(item("2", "z", **OLD))})
        self.assertEqual(len(asked), 3)

    def test_the_page_cap_bounds_the_walk(self):
        _, asked, _, note = run({n: page(item(str(100 + n), "a")) for n in range(1, 6)}, pages=3)
        self.assertEqual(len(asked), 3)
        self.assertIn("stopped at the page cap", note)

    def test_a_notice_seen_on_two_pages_is_emitted_once(self):
        rows, *_ = run({1: page(item("5", "a")), 2: page(item("5", "a"), item("1", "x", **OLD)),
                        3: page(item("2", "y", **OLD))})
        self.assertEqual([r["id"] for r in rows], ["5"])

    def test_limit_stops_emitting(self):
        rows, *_ = run({1: page(item("5", "a"), item("6", "b"), item("7", "c")), 2: page(item("1", "x", **OLD))}, limit=2)
        self.assertEqual(len(rows), 2)

    def test_an_empty_query_dies_before_any_request(self):
        rows, asked, code, _ = run({1: page(item("5", "a"))}, query=["-"])
        self.assertEqual((rows, asked, code), ([], [], board._adverts.EXIT_BROKEN))


class TheMisreading(unittest.TestCase):
    def test_a_first_page_without_a_notice_dies(self):
        rows, _, code, note = run({1: page()})
        self.assertEqual((rows, code), ([], board._adverts.EXIT_BROKEN))
        self.assertIn("no notice read", note)

    def test_a_cut_first_page_dies(self):
        _, _, code, _ = run({1: page(item("5", "a"), whole=False)})
        self.assertEqual(code, board._adverts.EXIT_BROKEN)

    def test_a_refused_first_page_dies_even_with_a_whole_body(self):
        rows, _, code, _ = run({1: (403, page(item("5", "a")))})
        self.assertEqual((rows, code), ([], board._adverts.EXIT_BROKEN))

    def test_a_later_page_that_does_not_read_ends_the_walk_as_partial(self):
        rows, asked, code, note = run({1: page(item("5", "a")), 2: (500, "")})
        self.assertEqual(([r["id"] for r in rows], len(asked), code), (["5"], 2, board._adverts.EXIT_PARTIAL))
        self.assertIn("page 2, which did not read", note)


if __name__ == "__main__":
    unittest.main()
