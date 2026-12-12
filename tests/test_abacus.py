"""Abacus Job Portal (#2119): one employer's publications, its contacts withheld. Nothing here reaches the network."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _robots  # noqa: E402
import abacus as board  # noqa: E402

TODAY = datetime.date(2026, 12, 12)
PORTAL = "3505fa5b-0c08-49ef-852b-1a20eab2630e"
OTHER = "90ecc09f-255c-4df2-b514-6f8ce5e4b216"
LIST = f"https://api.jobportal.abaservices.ch/api/publication/publications?job-portal-id={PORTAL}"
STYLES = f"https://api.jobportal.abaservices.ch/api/jobportals/styles/{PORTAL}"
PID = "c1ab9059-2283-7da2-af46-eb93940f1028"
AD = f"https://app.jobportal.abaservices.ch/job-advertisement/{PORTAL}/{PID}"
ONE = f"https://api.jobportal.abaservices.ch/api/publication/{PID}"
NAME, PHONE = "Muster", "+41 44 123 45 67"


def setUpModule():
    """The pacer reads a host's rules on its own: the one way out is cut for this whole file."""
    cut = mock.patch.object(_robots, "_fetch", side_effect=AssertionError("a test reached the network"))
    cut.start()
    unittest.addModuleCleanup(cut.stop)


def pub(pid=PID, title="Mandatsleiter (w/m/d) 80-100%", portal=PORTAL, start="2026-11-30", end=None, city="Zürich", **over):
    """A publication as the portal served it on 2026-12-12 at 08:43Z, shortened: the HTML of its texts escaped twice, and the
    HR person and the contact block filled in."""
    d = {"AbacusJobPortalId": portal, "PublicationId": pid, "JobId": "8124a8de-013b-04b1-6e11-57b18604dc56",
         "JobTitle": title, "PositionTitle": "Interne Bezeichnung 10015", "CompanyName": " BDO AG", "CompanyCity": "Bern",
         "PlaceOfWorkCity": city, "PlaceOfWorkZip": "8031", "PlaceOfWorkState": "ZH", "PlaceOfWorkCountry": "CH",
         "PublicationStartDate": start, "PublicationEndDate": end, "PositionLevelOfEmployment": "100",
         "PublicationUrlAbacusJobPortal": f"https://app.jobportal.abaservices.ch/job-advertisement/{portal}/{pid}?jp=ABACUS",
         "Tasks": "&lt;p&gt;Pr&amp;uuml;fen&lt;/p&gt;", "Requirements": "&lt;p&gt;Erfahrung&lt;/p&gt;",
         "Contact": f"&lt;p&gt;Erika {NAME}, {PHONE}&lt;/p&gt;", "HrResponsibleFirstName": "Erika", "HrResponsibleLastName": NAME}
    d.update(over)
    return d


def run(fn, answers, **args):
    out, err, code, sent = io.StringIO(), io.StringIO(), 0, []

    def get(url):
        sent.append(url)
        a = answers[url]
        return a if isinstance(a, tuple) else (200, a if isinstance(a, str) else json.dumps(a))

    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            fn(argparse.Namespace(**args), get=get, today=TODAY)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent, out.getvalue()


def listing(answers, **over):
    return run(board.cmd_list, answers, **dict({"portal": PORTAL, "place": None, "max_age": None, "limit": None}, **over))


class OnePortal(unittest.TestCase):

    def test_no_contact_leaves_and_the_record_says_one_was_withheld(self):
        code, rows, _err, _sent, raw = listing({LIST: [pub()]})
        self.assertEqual(code, 0)
        self.assertNotIn(NAME, raw)
        self.assertNotIn("123 45 67", raw)
        self.assertTrue(rows[0]["contacts_withheld"])
        self.assertEqual(rows[0]["withheld_fields"], ["contact:contact_details"])

    def test_no_contact_is_not_declared_when_there_was_none(self):
        _c, rows, *_ = listing({LIST: [pub(Contact="", HrResponsibleFirstName=None, HrResponsibleLastName="")]})
        self.assertFalse(rows[0]["contacts_withheld"])

    def test_the_published_title_the_place_of_work_and_the_texts_length(self):
        _c, rows, *_ = listing({LIST: [pub()]})
        r = rows[0]
        self.assertEqual((r["title"], r["employer"], r["place"], r["postal_code"], r["region"], r["country"]),
                         ("Mandatsleiter (w/m/d) 80-100%", "BDO AG", "Zürich", "8031", "ZH", "CH"))
        self.assertEqual(r["description_chars"], len("Prüfen") + len("Erfahrung"))     # unescaped twice, tags gone
        self.assertEqual(r["ledger_id"], f"abacus:{PORTAL}:{PID}")
        self.assertIsNone(r["hours"])

    def test_unsolicited_entries_are_counted_and_set_aside(self):
        _c, rows, err, *_ = listing({LIST: [pub(), pub(pid="f8077619-d832-1073-11df-c72b27b9b530",
                                                         title="Spontanbewerbungen Deutschschweiz")]})
        self.assertEqual(len(rows), 1)
        self.assertIn("1 unsolicited-application entr(ies)", err)

    def test_an_apprenticeship_is_emitted_as_training(self):
        _c, rows, *_ = listing({LIST: [pub(title="Lehrstelle Informatiker/in EFZ")]})
        self.assertTrue(rows[0]["training"])

    def test_a_publication_past_its_end_is_set_aside(self):
        _c, rows, err, *_ = listing({LIST: [pub(end="2026-12-11"), pub(pid="86e00b07-f0bc-0a9d-fb31-abb2c0fbdadf", end="2026-12-12")]})
        self.assertEqual([r["closes"] for r in rows], ["2026-12-12"])
        self.assertIn("1 past their closing date", err)

    def test_place_and_age_reduce(self):
        two = [pub(), pub(pid="86e00b07-f0bc-0a9d-fb31-abb2c0fbdadf", city="Brig", start="2026-06-01")]
        self.assertEqual(len(listing({LIST: two}, place="brig")[1]), 1)
        self.assertEqual(len(listing({LIST: two}, max_age=60)[1]), 1)

    def test_an_entry_of_another_portal_or_without_a_title_is_not_read(self):
        code, rows, err, *_ = listing({LIST: [pub(), pub(pid="86e00b07-f0bc-0a9d-fb31-abb2c0fbdadf", portal=OTHER),
                                              pub(pid="5ad6b3d4-0000-0000-0000-000000000001", title="")]})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("2 entr(ies) not read", err)

    def test_only_the_visitors_route_is_asked(self):
        *_, sent, _raw = listing({LIST: [pub()]})
        self.assertEqual(sent, [LIST])


class AnEmptyListIsNotYetAnAnswer(unittest.TestCase):

    def test_an_unknown_portal_is_an_error(self):
        code, rows, err, sent, _ = listing({LIST: [], STYLES: (404, "")})
        self.assertEqual((code, rows, sent), (2, [], [LIST, STYLES]))
        self.assertIn("no such portal", err)

    def test_a_portal_that_exists_and_publishes_nothing_is_a_zero(self):
        code, rows, err, *_ = listing({LIST: [], STYLES: (200, ".background-color {}")})
        self.assertEqual((code, rows), (0, []))
        self.assertIn("**0 emitted**", err)

    def test_when_the_styles_do_not_answer_nothing_is_concluded(self):
        self.assertEqual(listing({LIST: [], STYLES: (503, "")})[0], 6)

    def test_an_answer_that_is_not_a_list_is_a_misreading(self):
        for answer in ((200, "<html>Portal</html>"), (200, "{}"), (500, "")):
            self.assertEqual(listing({LIST: answer})[0], 6, answer)


class TheAddress(unittest.TestCase):

    def test_an_id_or_a_page_of_the_portal(self):
        self.assertEqual(board.portal_of(PORTAL.upper()), PORTAL)
        self.assertEqual(board.portal_of(f"https://app.jobportal.abaservices.ch/job-overview/{PORTAL}/de_DE"), PORTAL)
        self.assertEqual(board.portal_of(AD), PORTAL)

    def test_a_portal_name_is_not_turned_into_an_id(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            board.portal_of("https://app.jobportal.abaservices.ch/job-overview/LISTA-Jobportal")
        self.assertIn("is the portal's name, not its id", err.getvalue())


class OneAdvert(unittest.TestCase):

    def test_ad_gives_the_facts_and_never_the_contact(self):
        code, rows, _e, sent, raw = run(board.cmd_ad, {ONE: pub()}, url=AD)
        self.assertEqual((code, sent, rows[0]["title"]), (0, [ONE], "Mandatsleiter (w/m/d) 80-100%"))
        self.assertNotIn(NAME, raw)

    def test_an_empty_record_is_a_closed_advert(self):
        code, *_ = run(board.cmd_ad, {ONE: {}}, url=AD)
        self.assertEqual(code, 2)
        _c, _r, _e, _s, raw = run(board.cmd_check, {ONE: {}}, url=AD)
        self.assertEqual(json.loads(raw)["state"], "closed")

    def test_check_open_ended_and_of_another_portal(self):
        def state(answer):
            return json.loads(run(board.cmd_check, {ONE: answer}, url=AD)[4])["state"]
        self.assertEqual(state(pub()), "open")
        self.assertEqual(state(pub(end="2026-12-01")), "closed")
        self.assertEqual(state(pub(portal=OTHER)), "unverified")
        self.assertEqual(state((503, "")), "unverified")


if __name__ == "__main__":
    unittest.main()
