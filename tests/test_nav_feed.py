"""nav_feed.py reads NAV's official job-vacancy feed with the user's own token (#2307).

Shapes from the public documentation read 2026-12-24 (navikt.github.io/pam-stilling-feed); data INVENTED. The token in
these tests is a fake string and the tests assert it never reaches the output.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t2307_nav", os.path.join(SCRIPTS, "nav_feed.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
TOK = "fake-token-not-a-secret-0123"
U1, U2, U3 = "11111111-2222-3333-4444-555555555555", "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", "99999999-8888-7777-6666-555555555555"


def item(uuid, status="ACTIVE", title="Sykepleier", biz="Bergen kommune", mun="BERGEN"):
    return {"id": "e-" + uuid[:4], "url": f"/api/v1/feedentry/{uuid}", "title": title, "date_modified": "2026-12-20T10:00:00Z",
            "_feed_entry": {"uuid": uuid, "status": status, "title": title, "businessName": biz, "municipal": mun,
                            "sistEndret": "2026-12-20T10:00:00Z"}}


def fpage(*items, nxt=None):
    return 200, {"items": list(items), "next_url": nxt, "next_id": None if nxt is None else "x"}


def run(pages, since=None, max_pages=200, limit=None):
    asked = []

    def get(u, tok, s):
        asked.append((u, tok, s))
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(since=since, pages=max_pages, limit=limit), get=get, tok=TOK)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


F1 = M.BASE + M.FEED
F2 = M.BASE + "/api/v1/feed/2"


class OnlyTheFeedHost(unittest.TestCase):

    def test_arbeidsplassen_is_never_asked_not_even_its_rules(self):
        """The pilot's condition of 2026-12-24: the website's host is never sent a request."""
        for url in ("https://arbeidsplassen.nav.no/stillinger/api/search", "https://arbeidsplassen.nav.no/vilkar-api",
                    "https://arbeidsplassen.nav.no/api/v1/feed", "https://www.nav.no/api/v1/feed", "https://nav.no/x"):
            sent = []
            with mock.patch.object(M, "robots_allowed", side_effect=lambda *a, **k: sent.append(a)), \
                    mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                    contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
                M.get_json(url, TOK)
            self.assertEqual((e.exception.code, sent), (7, []), url)
            self.assertIn("never sent", err.getvalue())

    def test_only_the_feed_paths_of_the_feed_host_leave(self):
        for url in ("http://pam-stilling-feed.nav.no/api/v1/feed", "https://pam-stilling-feed.nav.no.evil.example/api/v1/feed",
                    "https://pam-stilling-feed.nav.no/publicToken", "https://pam-stilling-feed.nav.no/api/publicToken",
                    "https://pam-stilling-feed.nav.no/api/publicToken/../../x", F1 + "?q=x"):
            opened = []
            with mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "s"}), \
                    mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: opened.append(a)), \
                    contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
                M.get_json(url, TOK)
            self.assertEqual((e.exception.code, opened), (7, []), url)
            self.assertIn("never sent", err.getvalue())

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            sent = []
            with mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.get_json(F1, TOK)
            self.assertEqual((e.exception.code, sent), (code, []))

    def test_a_next_url_elsewhere_is_not_followed(self):
        code, rows, err, asked, _ = run({F1: fpage(item(U1), nxt="https://arbeidsplassen.nav.no/api/v1/feed/2")})
        self.assertEqual((code, len(asked)), (2, 1))
        self.assertIn("not followed", err)

    def test_the_public_experiment_token_is_never_asked(self):
        src = open(os.path.join(SCRIPTS, "nav_feed.py"), encoding="utf-8").read()
        self.assertNotIn("api/publicToken", src)


class TheToken(unittest.TestCase):

    def test_no_token_says_how_to_ask_for_one_and_sends_nothing(self):
        sent = []
        with mock.patch.object(M, "secret_get", return_value=None), \
                mock.patch.object(M, "robots_allowed", side_effect=lambda *a, **k: sent.append(a)), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.cmd_list(argparse.Namespace(since=None, pages=1, limit=None))
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("NAV_FEED_TOKEN", err.getvalue())
        self.assertIn("nav.team.arbeidsplassen@nav.no", err.getvalue())

    def test_the_token_goes_in_the_header_and_nowhere_else(self):
        seen = {}

        class R:
            headers = {}

            def getcode(self):
                return 200

            def read(self):
                return json.dumps({"items": [item(U1)], "next_url": None}).encode()

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def opened(req, timeout):
            seen.update(auth=req.get_header("Authorization"), ims=req.get_header("If-modified-since"), url=req.full_url,
                        ua=req.get_header("User-agent"))
            return R()
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(M, "secret_get", return_value=TOK), mock.patch.object(M._PACE, "wait", return_value=None), \
                mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "s"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=opened), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            M.cmd_list(argparse.Namespace(since=dt.date(2026, 6, 1), pages=1, limit=None))
        self.assertEqual((seen["auth"], seen["url"]), (f"Bearer {TOK}", F1))
        self.assertEqual(seen["ims"], "Mon, 01 Jun 2026 00:00:00 GMT")
        self.assertTrue(seen["ua"])
        self.assertNotIn(TOK, out.getvalue() + err.getvalue())

    def test_a_later_page_carries_no_if_modified_since(self):
        seen = {}

        class R:
            headers = {}

            def getcode(self):
                return 200

            def read(self):
                return b'{"items": [], "next_url": null}'

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def opened(req, timeout):
            seen["ims"] = req.get_header("If-modified-since")
            return R()
        with mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "s"}), \
                mock.patch.object(M._PACE, "wait", return_value=None), mock.patch.object(M._gated, "urlopen", side_effect=opened):
            self.assertEqual(M.get_json(F2, TOK, None), (200, {"items": [], "next_url": None}))
        self.assertIsNone(seen["ims"])

    def test_a_refused_token_is_said_without_printing_it(self):
        for code in (401, 403):
            c, _, err, _, out = run({F1: (code, None)})
            self.assertEqual(c, 7)
            self.assertIn("refused the token", err)
            self.assertNotIn(TOK, err + out)


class List(unittest.TestCase):

    def test_the_last_state_wins_and_inactive_ones_are_counted(self):
        code, rows, err, asked, out = run({F1: fpage(item(U1), item(U2), nxt="/api/v1/feed/2"),
                                           F2: fpage(item(U1, status="INACTIVE"), item(U3))}, since=dt.date(2026, 7, 1))
        self.assertEqual((code, [r["id"] for r in rows]), (0, [U2, U3]), err)
        self.assertEqual([a[0] for a in asked], [F1, F2])
        self.assertEqual(asked[0][2], dt.datetime(2026, 7, 1, tzinfo=dt.timezone.utc))
        self.assertIsNone(asked[1][2])     # only the first page carries If-Modified-Since; next_url carries the rest
        self.assertIn("2 active advert(s), 1 inactive (to be removed wherever they were shown — NAV's terms), from 3 "
                      "distinct uuid(s) changed since 2026-07-01, over 2 page(s); stopped at the end of the feed", err)
        self.assertNotIn(TOK, out + err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(rows[0][k], k)

    def test_the_record(self):
        code, rows, *_ = run({F1: fpage(item(U2))})
        self.assertEqual(rows[0], {"source": "nav-feed", "ledger_id": f"arbeidsplassen:{U2}", "id": U2,
                                   "url": f"https://arbeidsplassen.nav.no/stillinger/stilling/{U2}", "title": "Sykepleier",
                                   "employer": "Bergen kommune", "place": "BERGEN", "changed": "2026-12-20T10:00:00Z",
                                   "status": "ACTIVE", "details": f"{M.BASE}/api/v1/feedentry/{U2}", "country": "NO"})

    def test_the_default_window_is_six_months(self):
        _, _, err, asked, _ = run({F1: fpage(item(U1))})
        start = asked[0][2]
        self.assertEqual((dt.datetime.now(dt.timezone.utc) - start).days, M.WINDOW_DAYS)

    def test_an_active_advert_whose_title_was_masked_is_not_emitted(self):
        code, rows, *_ = run({F1: fpage(item(U1, title=""))})
        self.assertEqual((code, rows), (0, []))

    def test_an_item_that_does_not_read_is_partial(self):
        bad = item(U2)
        bad["_feed_entry"]["status"] = "PENDING"
        for b in (bad, {"_feed_entry": {"uuid": "nope", "status": "ACTIVE"}}, {}):
            code, rows, err, *_ = run({F1: fpage(item(U1), b)})
            self.assertEqual((code, len(rows)), (6, 1), b)
            self.assertIn("1 item(s) did not read", err)

    def test_the_page_bound_and_a_broken_page(self):
        code, rows, err, asked, _ = run({F1: fpage(item(U1), nxt="/api/v1/feed/2"), F2: fpage(item(U2))}, max_pages=1)
        self.assertEqual((code, len(rows), len(asked)), (0, 1, 1))
        self.assertIn("stopped at --pages 1", err)
        for got in ((503, None), (200, ["not", "a", "page"])):
            code, *_ = run({F1: got})
            self.assertEqual(code, 2, got)
        code, *_ = run({}, max_pages=0)
        self.assertEqual(code, 7)

    def test_limit(self):
        code, rows, err, *_ = run({F1: fpage(item(U1), item(U2))}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


def entry(uuid=U1, status="ACTIVE", contacts=True):
    j = {"uuid": uuid, "title": "Sykepleier", "jobtitle": "Sykepleier", "published": "2026-12-01T08:00:00Z",
         "expires": "2027-01-15T00:00:00Z", "applicationDue": "15.01.2027", "engagementtype": "Fast", "extent": "Heltid",
         "sector": "Offentlig", "positioncount": "2", "starttime": "Snarest", "source": "IMPORTAPI",
         "applicationUrl": "https://ats.example/apply/1", "description": "<p>Om jobben</p>",
         "employer": {"name": "Bergen kommune", "orgnr": "964338531"},
         "workLocations": [{"address": "Rådhusgaten 10", "city": "BERGEN", "municipal": "BERGEN", "county": "VESTLAND",
                            "postalCode": "5014", "country": "NORGE"}],
         "occupationCategories": [{"level1": "Helse og sosial", "level2": "Sykepleier"}]}
    if contacts:
        j["contactList"] = [{"name": "Kari Nordmann", "email": "kari@example.no", "phone": "+47 55 00 00 00", "title": "Leder"}]
    return {"uuid": uuid, "json": j, "status": status, "sistEndret": "2026-12-20T10:00:00Z"}


class Ad(unittest.TestCase):

    def ad(self, got, details=None):
        out, err = io.StringIO(), io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                M.cmd_ad(argparse.Namespace(details=details or f"{M.BASE}/api/v1/feedentry/{U1}"),
                         get=lambda u, t, s: got, tok=TOK)
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def test_contacts_never_leave_and_the_street_is_dropped(self):
        code, out, err = self.ad((200, entry()))
        r = json.loads(out)
        self.assertEqual((code, r["employer"], r["orgnr"], r["status"]), (0, "Bergen kommune", "964338531", "ACTIVE"))
        for secret in ("Kari Nordmann", "kari@example.no", "+47 55 00 00 00", "Rådhusgaten", TOK):
            self.assertNotIn(secret, out + err)
        self.assertEqual(r["places"], [{"city": "BERGEN", "municipal": "BERGEN", "county": "VESTLAND", "postalCode": "5014",
                                        "country": "NORGE"}])
        self.assertEqual((r["withheld_fields"], r["contacts_withheld"]),
                         (["contact:email", "contact:name", "contact:phone", "premises:street"], True))

    def test_no_contact_no_flag(self):
        e = entry(contacts=False)
        e["json"]["workLocations"][0]["address"] = None
        code, out, _ = self.ad((200, e))
        r = json.loads(out)
        self.assertEqual((r["withheld_fields"], "contacts_withheld" in r), (None, False))

    def test_an_inactive_advert_is_said(self):
        code, out, err = self.ad((200, entry(status="INACTIVE")))
        self.assertIn("is INACTIVE: NAV's terms ask that it be removed", err)

    def test_only_a_details_address_of_the_feed_host(self):
        for bad in ("https://arbeidsplassen.nav.no/stillinger/stilling/" + U1, U1, "/api/v1/feedentry/" + U1):
            code, out, err = self.ad((200, entry()), details=bad)
            self.assertEqual((code, out), (7, ""), bad)

    def test_an_entry_for_another_uuid_is_not_read(self):
        for e in (entry(uuid=U2), {"json": {}}):
            code, out, _ = self.ad((200, e))
            self.assertEqual((code, out), (6, ""))

    def test_an_entry_whose_inner_uuid_disagrees_is_not_read(self):
        e = entry()
        e["json"]["uuid"] = U2
        code, out, _ = self.ad((200, e))
        self.assertEqual((code, out), (6, ""))

    def test_a_refused_or_broken_answer(self):
        self.assertEqual(self.ad((401, None))[0], 7)
        self.assertEqual(self.ad((500, None))[0], 2)


if __name__ == "__main__":
    unittest.main()
