"""publicjobs.ch (#2198), and the rules `_adverts.py` holds for the boards read by sitemap."""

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

import _adverts  # noqa: E402
import publicjobs_ch as board  # noqa: E402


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


ROOT = "https://publicjobs.ch/jobs/"
NURSE = ROOT + "luzern/sozialwesen-sozialarbeit/160182-sozialpaedagogin-sozialpaedagoge-wohnen-vielfalt"
BUILDER = ROOT + "bern/architektur-bauwesen/163261-technische-r-mitarbeiter-in-tiefbau-100"
CLERK = ROOT + "zuerich/kaufmaennisch-verwaltung/171000-sachbearbeiter-in"


def sitemap(*urls):
    return "<urlset>" + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>"


def page(title="Sozialpädagogin / Sozialpädagoge Wohnen Vielfalt", posted="2026-12-10T00:00:00.000Z",
         closes="2026-12-31T23:59:59.000Z", **more):
    """The shape of advert 160182, read on 2026-12-10; the contact is replaced."""
    d = {"@context": "https://schema.org", "@type": "JobPosting", "title": title, "datePosted": posted,
         "description": "<p>Frau Muster, boss@example.org</p>", "employmentType": ["FULL_TIME", "PART_TIME"],
         "workHours": "24.6-36.9 Stunden pro Woche",
         "hiringOrganization": {"@type": "Organization", "name": "SSBL Stiftung", "email": "boss@example.org"},
         "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "streetAddress": "Rathausen 2",
                         "addressRegion": "LU", "postalCode": "6032", "addressCountry": "CH"}},
         "applicationContact": {"@type": "ContactPoint", "email": "boss@example.org", "telephone": "+41 41 000 00 00"}}
    if closes:
        d["validThrough"] = closes
    d.update(more)
    return f'<script type="application/ld+json">{json.dumps(d)}</script>'


def lst(table, **kw):
    args = dict(query=[], max_ads=100, full=False, max_age=60, limit=None)
    return run(board.cmd_list, table, **dict(args, **kw))


class OnlyOpenAdvertsLeave(unittest.TestCase):

    def test_a_row_says_what_the_advert_states(self):
        code, rows, err, _ = lst({board.SITEMAP: sitemap("https://publicjobs.ch/blog", NURSE), NURSE: page()})
        r = rows[0]
        self.assertEqual((code, len(rows), r["ledger_id"], r["employer"], r["region"], r["posted"], r["closes"]),
                         (0, 1, "publicjobs-ch:160182", "SSBL Stiftung", "LU", "2026-12-10", "2026-12-31"))
        self.assertIn("1 advert(s) in the sitemap", err)

    def test_the_closing_day_itself_is_open_and_the_day_after_is_not(self):
        for closes, n in (("2026-12-10T23:59:59.000Z", 1), ("2026-12-09T23:59:59.000Z", 0)):
            _c, rows, err, _ = lst({board.SITEMAP: sitemap(NURSE), NURSE: page(closes=closes)})
            self.assertEqual(len(rows), n, closes)
            self.assertIn(f"{1 - n} past their closing date", err)

    def test_without_a_closing_date_sixty_days_decide(self):
        for posted, n in (("2026-10-11", 1), ("2026-10-10", 0)):
            _c, rows, err, _ = lst({board.SITEMAP: sitemap(NURSE), NURSE: page(posted=posted, closes=None)})
            self.assertEqual(len(rows), n, posted)

    def test_an_old_advert_that_states_a_future_closing_date_is_open(self):
        _c, rows, _e, _ = lst({board.SITEMAP: sitemap(NURSE), NURSE: page(posted="2026-08-01")})
        self.assertEqual(len(rows), 1)

    def test_no_contact_and_no_text_leaves_and_the_row_says_so(self):
        _c, rows, err, _ = lst({board.SITEMAP: sitemap(NURSE), NURSE: page(title="Leitung, Tel. 041 000 00 00")})
        whole = json.dumps(rows, ensure_ascii=False) + err
        for secret in ("boss@example.org", "000 00 00", "Muster", "Rathausen"):
            self.assertNotIn(secret, whole)
        self.assertTrue(rows[0]["contacts_withheld"])
        self.assertIn("applicationContact:e-mail", rows[0]["withheld_fields"])

    def test_no_contact_on_the_page_is_not_declared(self):
        bare = page(applicationContact=None, hiringOrganization={"name": "X"}, jobLocation={})
        _c, rows, _e, _ = lst({board.SITEMAP: sitemap(NURSE), NURSE: bare})
        self.assertEqual((rows[0]["contacts_withheld"], rows[0]["withheld_fields"]), (False, []))


class ARunIsBoundedAndSaysSo(unittest.TestCase):

    ALL = {board.SITEMAP: sitemap(NURSE, CLERK, BUILDER), NURSE: page(), CLERK: page("A"), BUILDER: page("B")}

    def test_the_newest_ids_are_opened_first_and_the_rest_is_counted(self):
        _c, _r, err, sent = lst(self.ALL, max_ads=2)
        self.assertEqual(sent[1:], [CLERK, BUILDER])
        self.assertIn("2 opened, 1 NOT opened", err)

    def test_full_opens_every_advert(self):
        self.assertEqual(len(lst(self.ALL, max_ads=1, full=True)[1]), 3)

    def test_words_are_matched_without_their_umlauts_and_all_of_them(self):
        self.assertEqual(lst(self.ALL, query=["Sozialpädagogin Wohnen"])[3][1:], [NURSE])
        self.assertEqual(lst(self.ALL, query=["Sozialpädagogin Tiefbau"])[3][1:], [])
        self.assertEqual(len(lst(self.ALL, query=["Sozialpädagogin", "Tiefbau"])[1]), 2)

    def test_no_match_is_said_and_is_not_a_failure(self):
        code, rows, err, _ = lst(self.ALL, query=["astronaut"])
        self.assertEqual((code, rows), (0, []))
        self.assertIn("no address carries these words", err)

    def test_an_unreadable_advert_makes_the_run_partial_and_is_named(self):
        code, rows, err, _ = lst(dict(self.ALL, **{CLERK: "<html></html>"}))
        self.assertEqual((code, len(rows)), (_adverts.EXIT_PARTIAL, 2))
        self.assertIn(CLERK, err)

    def test_a_sitemap_without_adverts_is_a_failure(self):
        for body in (sitemap("https://publicjobs.ch/blog"), 500):
            self.assertEqual(lst({board.SITEMAP: body})[0], _adverts.EXIT_BROKEN)

    def test_another_host_is_never_asked(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            board.READER.gate("https://publicjobs.ch.example.org/jobs")
        self.assertEqual(e.exception.code, _adverts.EXIT_REFUSED)


class ATrainingPlaceIsNamedAndAJobIsNot(unittest.TestCase):

    def test_titles_read_on_the_boards(self):
        for t in ("Start 2027 - Lernende/r Assistent/in Gesundheit und Soziales EBA", "Lernende Hotel-Kommunikationsfachperson EFZ",
                  "Lehrstelle als Koch / Köchin EFZ", "Praktikantin Kindertagesstätte", "Marketing Intern (m/f/d)"):
            self.assertTrue(_adverts.TRAINING.search(t), t)
        for t in ("Koch EFZ 100%", "Ausbildungsverantwortliche/r Pflege", "Betreuer/in Lernende 80%", "Internist/in",
                  "International Sales Manager", "Leiter Interne Dienste"):
            self.assertFalse(_adverts.TRAINING.search(t), t)


if __name__ == "__main__":
    unittest.main()
