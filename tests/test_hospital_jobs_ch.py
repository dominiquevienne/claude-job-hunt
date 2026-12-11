"""hospital-jobs.ch (#2201): every field from the card, no closing date, newest first."""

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

import hospital_jobs_ch as board  # noqa: E402


def run(fn, table, **args):
    """`(code, rows, stderr, addresses asked)`; `table` maps an address to its page or its HTTP code."""
    sent = []

    def get(url):
        sent.append(url)
        v = table.get(url, 404)
        return (v, "") if isinstance(v, int) else (200, v)

    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            fn(argparse.Namespace(**args), get=get, today=datetime.date(2026, 12, 10))
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent



def card(slug, when, kind="Festanstellung", where="Klinikgruppe Valens in Valens SG", title="Fachfrau/-mann Service"):
    """The markup of page 1, read on 2026-12-10."""
    return f'''<div class="Box">
<div class="JobOffer">

<div class="Body">
<h1 class="JobTitle BulletItem"><a href="/Fachfrau-mann-Service-(50)~{slug}-J" class="Item"><span class="BulletIcon">&gt;</span>{title} <span class="ActivityLevel">(50%)</span></a></h1>
<p class="Info">Rehabilitationsklinik <span class="Separator">&#x25CF;</span> Nichtmedizinischer Bereich/Dienst<br>{kind} <span class="Separator">&#x25CF;</span> per sofort oder nach Vereinbarung<br>
{where} <span class="Separator">&#x25CF;</span> {when}</p>
</div>
</div>
</div>'''


def page(*cards, pages=()):
    links = "".join(f'<a href="/search?PageID={n}">{n}</a>' for n in pages)
    return f"<div>{links} 738 Stellenangebote</div>" + "".join(cards)


def lst(pages, **kw):
    table = {board.FIRST if n == 1 else board.PAGE.format(n=n): p for n, p in pages.items()}
    return run(board.cmd_list, table, **dict(dict(max_age=60, full=False, limit=None), **kw))


class TheCardGivesTheRow(unittest.TestCase):

    def test_every_field_is_read_from_the_card(self):
        code, rows, err, _ = lst({1: page(card("StKlVa0074B51E", "10.12.2026"))})
        r = rows[0]
        self.assertEqual((code, r["id"], r["title"], r["employer"], r["place"], r["region"], r["posted"], r["kind"]),
                         (0, "StKlVa0074B51E", "Fachfrau/-mann Service (50%)", "Klinikgruppe Valens", "Valens", "SG",
                          "2026-12-10", "Festanstellung"))
        self.assertEqual(r["url"], "https://www.hospital-jobs.ch/Fachfrau-mann-Service-(50)~StKlVa0074B51E-J")
        self.assertIn("the site states 738", err)

    def test_an_employer_whose_name_holds_in_keeps_it(self):
        _c, rows, _e, _ = lst({1: page(card("A1", "10.12.2026", where="Privatklinik in der Au in Oetwil am See ZH"))})
        self.assertEqual((rows[0]["employer"], rows[0]["place"]), ("Privatklinik in der Au", "Oetwil am See"))

    def test_a_study_place_is_named_as_training(self):
        _c, rows, err, _ = lst({1: page(card("A1", "10.12.2026", "Studienplatz"), card("A2", "10.12.2026"))})
        self.assertEqual([r["training"] for r in rows], [True, False])
        self.assertIn("1 of them study places", err)

    def test_a_card_of_another_shape_is_counted_and_the_run_is_partial(self):
        code, rows, err, _ = lst({1: page(card("A1", "10.12.2026"), '<div class="JobOffer">other</div>')})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("1 card(s) that do not read", err)


class TheWalkStopsWhenEverythingIsOld(unittest.TestCase):

    OLD = card("B1", "10.10.2026"), card("B2", "09.10.2026")

    def test_sixty_days_are_kept_and_sixty_one_are_not(self):
        _c, rows, _e, _ = lst({1: page(card("A1", "11.10.2026"), card("A2", "10.10.2026"))})
        self.assertEqual([r["id"] for r in rows], ["A1"])

    def test_it_stops_after_a_page_that_is_all_old_and_says_so(self):
        pages = {1: page(card("A1", "10.12.2026"), pages=(2, 3)), 2: page(*self.OLD, pages=(1, 3)), 3: page(card("C1", "01.10.2026"))}
        code, _r, err, sent = lst(pages)
        self.assertEqual((code, len(sent)), (0, 2))
        self.assertIn("stopped: page 2 held only adverts older than 60 days", err)
        self.assertEqual(len(lst(pages, full=True)[3]), 3)

    def test_it_does_not_stop_on_a_list_out_of_order(self):
        pages = {1: page(card("A1", "01.10.2026"), card("A2", "10.12.2026"), pages=(2, 3)), 2: page(*self.OLD, pages=(1, 3)),
                 3: page(card("C1", "05.12.2026"))}
        self.assertEqual([r["id"] for r in lst(pages)[1]], ["A2", "C1"])

    def test_a_page_that_fails_is_named_and_the_run_is_partial(self):
        code, rows, err, _ = lst({1: page(card("A1", "10.12.2026"), pages=(2,)), 2: 500})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("PageID=2 (HTTP 500)", err)


if __name__ == "__main__":
    unittest.main()
