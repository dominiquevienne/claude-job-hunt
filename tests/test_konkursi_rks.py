"""Konkursi, Kosovo (#2650): the portal's public list call, open procedures only, until its own count."""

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

import konkursi_rks as board  # noqa: E402

TODAY = datetime.date(2026, 12, 21)


def proc(ref="RN00020913", title="Asistent Administrativ", org="Komuna Gjilan ", for_org="Komuna Gjilan ",
         place=None, start="2026-12-19T00:00:00Z", close="2026-12-25T00:00:00Z", ads=None):
    """One procedure as the portal sends it (2026-12-21), the fields it reads and a few it does not."""
    ad = {"id": 39738, "recruitmentType": 6, "startDate": start, "closeDate": close,
          "applicationDeadline": "19/12/2026 - 25/12/2026", "state": 2, "canApply": 1,
          "referenceNumber": ref, "servantType": 2, "status": 7, "advertisementFileId": 3482530}
    return {"id": 15310, "code": "RPC0014452", "type": 2, "rpStatus": 1, "status": 2,
            "translate": {"al": title, "en": title, "sr": title, "jobPositionTitles": []},
            "organisation": {"id": 0, "al": org, "en": org, "sr": org},
            "forOrganisation": {"id": 0, "al": for_org, "en": for_org, "sr": for_org} if for_org is not None else None,
            "workplace": place, "advertisments": [ad] if ads is None else ads}


def answer(*procs, count=None):
    return 200, json.dumps({"status": 0, "message": None, "data": {"returnObject": {
        "data": list(procs), "count": len(procs) if count is None else count}}})


def run(answers, **kw):
    """`pages`: the answer to each successive POST; the bodies sent are returned."""
    sent = []

    def send(url, payload):
        sent.append((url, payload))
        return answers[len(sent) - 1] if len(sent) <= len(answers) else (404, "")

    a = dict(query=[], pages=5, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), send=send, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class TheBody(unittest.TestCase):
    def test_only_the_open_status_is_asked(self):
        b = board.body(50)
        self.assertEqual((b["first"], b["rows"], b["sorts"]), (50, board.PER, []))
        (item,) = b["items"]
        self.assertEqual((item["property"], item["operators"], item["value"]), ("Status", [0], 2))

    def test_the_pages_follow_one_another(self):
        code, rows, err, sent = run([answer(*(proc(ref=f"RN{i:08d}") for i in range(50)), count=60),
                                     answer(*(proc(ref=f"RN{i:08d}") for i in range(50, 60)), count=60)])
        self.assertEqual((code, len(rows)), (0, 60), err)
        self.assertEqual([p["first"] for _, p in sent], [0, 50])
        self.assertEqual({u for u, _ in sent}, {"https://konkursi.rks-gov.net/api/job/getJobPostings/Al"})
        self.assertIn("the board's own count, 60", err)


class TheRow(unittest.TestCase):
    def test_a_procedure_reads_whole(self):
        r = board.row(proc(place=" Prishtinë "))
        self.assertEqual(r, {"source": "konkursi-rks", "country": "XK", "ledger_id": "konkursi-rks:RN00020913",
                             "id": "RN00020913", "url": "https://konkursi.rks-gov.net/advertisement/details?refNumber=RN00020913",
                             "title": "Asistent Administrativ", "employer": "Komuna Gjilan", "place": "Prishtinë",
                             "posted": "2026-12-19", "closes": "2026-12-25"})

    def test_the_recruiting_institution_first_then_the_owner(self):
        self.assertEqual(board.row(proc(org="Ministria", for_org="Agjencia"))["employer"], "Agjencia")
        self.assertEqual(board.row(proc(org="Ministria", for_org=None))["employer"], "Ministria")
        self.assertEqual(board.row(proc(org="Ministria", for_org=" "))["employer"], "Ministria")
        self.assertIsNone(board.row(proc(org="", for_org=None))["employer"])

    def test_the_latest_advertisement_of_several(self):
        a1 = proc(ref="RN00000001", start="2026-11-01T00:00:00Z")["advertisments"][0]
        a2 = proc(ref="RN00000002", start="2026-12-01T00:00:00Z")["advertisments"][0]
        self.assertEqual(board.row(proc(ads=[a2, a1]))["id"], "RN00000002")
        self.assertEqual(board.row(proc(ads=[a1, a2]))["id"], "RN00000002")

    def test_what_does_not_read(self):
        self.assertIsNone(board.row(proc(title=" ")))
        self.assertIsNone(board.row(proc(ads=[])))
        self.assertIsNone(board.row(proc(ref="12345")))
        self.assertIsNone(board.row(proc(ref="RN0001/../x")))
        self.assertIsNone(board.row("not a dict"))
        p = proc(); p["translate"] = None
        self.assertIsNone(board.row(p))

    def test_days(self):
        self.assertIsNone(board.row(proc(close="2026-13-40T00:00:00Z"))["closes"])
        self.assertIsNone(board.row(proc(close=None))["closes"])
        self.assertIsNone(board.row(proc(start="19/12/2026"))["posted"])


class TheWalk(unittest.TestCase):
    def test_a_closing_day_past_is_set_aside_today_is_kept(self):
        code, rows, err, _ = run([answer(proc(ref="RN00000001", close="2026-12-20T00:00:00Z"),
                                         proc(ref="RN00000002", close="2026-12-21T00:00:00Z"),
                                         proc(ref="RN00000003", close=None))])
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["RN00000002", "RN00000003"]))
        self.assertIn("1 past their closing day", err)

    def test_the_first_page_not_the_list_is_a_misreading(self):
        for ans in ((200, "<!DOCTYPE html><html></html>"), (503, ""), (0, ""), (200, '{"data":{"returnObject":{}}}'),
                    (200, '{"data":{"returnObject":{"data":[],"count":true}}}'), (404, answer(proc())[1]),
                    (200, '{"data":{"returnObject":{"data":"x","count":1}}}')):
            code, rows, err, _ = run([ans])
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("a misreading, not an empty board", err)

    def test_a_later_page_lost_is_partial(self):
        code, rows, err, _ = run([answer(*(proc(ref=f"RN{i:08d}") for i in range(50)), count=70), (502, "")])
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 50))
        self.assertIn("page 2, HTTP 502", err)

    def test_an_empty_page_short_of_the_count_is_partial(self):
        code, rows, err, _ = run([answer(*(proc(ref=f"RN{i:08d}") for i in range(50)), count=70), answer(count=70)])
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 50))
        self.assertIn("page 2, empty", err)

    def test_the_page_cap_is_not_partial(self):
        code, rows, err, sent = run([answer(*(proc(ref=f"RN{i:08d}") for i in range(50)), count=70)], pages=1)
        self.assertEqual((code, len(rows), len(sent)), (0, 50, 1))
        self.assertIn("the page cap", err)

    def test_a_procedure_that_does_not_read_is_partial(self):
        code, rows, _, _ = run([answer(proc(), proc(ref="RN00000009", title=""))])
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))

    def test_met_twice(self):
        code, rows, err, _ = run([answer(proc(), proc())])
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 met twice", err)

    def test_the_query_reads_the_institution_and_the_place_too(self):
        code, rows, err, _ = run([answer(proc(ref="RN00000001", title="Mësimdhënës", for_org="Komuna Istog"),
                                         proc(ref="RN00000002", title="Zyrtar", place="Prishtinë"),
                                         proc(ref="RN00000003", title="Auditor"))], query=["istog"])
        self.assertEqual([r["id"] for r in rows], ["RN00000001"])
        code, rows, _, _ = run([answer(proc(ref="RN00000002", title="Zyrtar", place="Prishtinë"))], query=["prishtine"])
        self.assertEqual(len(rows), 1)
        self.assertIn("2 not carrying the words asked for", err)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run([answer(proc())], query=[" "])
        self.assertEqual((code, sent), (2, []))

    def test_the_limit(self):
        code, rows, _, _ = run([answer(*(proc(ref=f"RN{i:08d}") for i in range(5)))], limit=2)
        self.assertEqual((code, len(rows)), (0, 2))


class TheGuard(unittest.TestCase):
    def test_another_host_is_never_sent(self):
        from unittest import mock
        with mock.patch.object(board, "robots_allowed", lambda h, p, agents: {"allowed": True}), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            board.gate("https://example.org/api/job/getJobPostings/Al")
        self.assertEqual(e.exception.code, board._adverts.EXIT_REFUSED)

    def test_the_rules_are_read_on_this_host(self):
        from unittest import mock
        for verdict, code in (({"allowed": False, "reason": "Disallow"}, board._adverts.EXIT_REFUSED),
                              ({"allowed": None, "reason": "unread"}, board._adverts.EXIT_UNKNOWN)):
            with mock.patch.object(board, "robots_allowed", lambda h, p, agents: verdict), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                board.gate(board.LIST)
            self.assertEqual(e.exception.code, code)
        with mock.patch.object(board, "robots_allowed", lambda h, p, agents: {"allowed": True, "host": h, "path": p}):
            self.assertEqual(board.gate(board.LIST), {"allowed": True, "host": "konkursi.rks-gov.net",
                                                     "path": "/api/job/getJobPostings/Al"})

    def test_the_day_is_kosovo_s(self):
        self.assertEqual(board.KOSOVO.utcoffset(None), datetime.timedelta(hours=1))

    def test_the_post_passes_the_guard_first(self):
        seen = []
        orig = board.gate
        board.gate = lambda url: seen.append(url) or (_ for _ in ()).throw(SystemExit(7))
        try:
            with self.assertRaises(SystemExit):
                board.post(board.LIST, board.body(0))
        finally:
            board.gate = orig
        self.assertEqual(seen, [board.LIST])


if __name__ == "__main__":
    unittest.main()
