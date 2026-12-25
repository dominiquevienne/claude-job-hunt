"""jobmajestic.py walks Job Majestic's job list the way its own pager does (#2854).

The markup is the shape of `/en/job-vacancy` and `/en/job-vacancy/2` as read on 2026-12-24 11:05–11:07Z; every name,
address and figure below is INVENTED.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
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
    spec = importlib.util.spec_from_file_location("_t2854_jm", os.path.join(SCRIPTS, "jobmajestic.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(i, external=False, title="Clinic Assistant", employer="Contoh Sdn Bhd",
         place="(On Site) 12, Jalan Contoh 3/4, 47810 Petaling Jaya, Selangor, Malaysia", salary="MYR 2,000.00 - 3,000.00/mth"):
    ext = "true" if external else "false"
    href = f"/en/job/e/{i}" if external else f"https://www.jobmajestic.com/en/clinic-job/clinic-assistant-{i}"
    emp = (f'<a href="/en/job/e/{i}" class="z-index-2 position-relative" target="_blank"> {employer} </a>' if external else
           f'<a href="/en/companies/contoh-1" class="z-index-2 position-relative" target="_blank"> {employer} <i class="bi '
           'bi-patch-check-fill text-info d-none ms-1 " title="verified"></i> </a>')
    logo = ('<a href="https://my.hiredly.com/jobs/x?utm_source=job_majestic&amp;utm_medium=websitexml" target="_blank" '
            'class="d-none company-logo-container"><img src="x"></a>' if external else "")
    return (f'<div class="card job-card card-hover-primary h-100 rounded-5" data-job-id="{i}" data-is-external="{ext}" '
            f'data-is-applied="false"> <a href="{href}" aria-label="{title}" class="stretched-link job-detail-link d-none"> </a> '
            f'<div class="card-body d-flex flex-column"> <div class="d-flex justify-content-between"> <p class="fw-bold mb-1 '
            f'text-break">{title}</p> <a href="javascript:void(0);" class="bookmark" data-job-id="{i}" data-is-external="{ext}"> '
            '</a> </div> <div class="details-row my-2 gap-1 align-items-center"> <div class="d-flex flex-column gap-2 fs-7"> '
            f'<div> {emp} </div> <div class="d-flex align-items-center mt-auto"> <i class="bi bi-geo-alt me-2 text-primary '
            f'fs-5"></i> <p class="card-text text-truncate-3"> {place} </p> </div> <div class="d-flex align-items-center"> '
            f'<i class="bi bi-cash-coin me-2 text-primary fs-5"></i> <p class="card-text text-truncate-3"> {salary} </p> </div> '
            f'</div> {logo} </div> </div> </div> ')


def pager(n, last=False):
    nxt = ("" if not last else " disabled")
    return (f'<div id="job-list-pagination" class="simplified d-flex" data-url="/en/job-vacancy"> <button type="button" '
            f'value="{n - 1}" class="prev-btn d-grid"> &lt; </button> <button type="button" value="{n}" aria-current="true" '
            f'class="current-btn paged-btn"></button> <button type="button" value="{0 if last else n + 1}" class="next-btn '
            f'd-grid place-items-center"{nxt}> &gt; </button> </div>')


def page(n, *cards_, last=False):
    return 200, '<div class="job-list-container">' + "".join(cards_) + pager(n, last) + "</div>"


def run(served, **kw):
    asked = []

    def get(u):
        asked.append(u)
        return served[u]
    a = argparse.Namespace(pages=kw.get("pages", 30), limit=kw.get("limit"))
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(a, get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


P1, P2, P3 = M.LIST, M.LIST + "/2", M.LIST + "/3"


class Addresses(unittest.TestCase):

    def test_only_pages_of_the_job_list_are_asked(self):
        for good in (P1, P2, P3, M.LIST + "/10", M.LIST + "/9999"):
            self.assertTrue(M.asked(good), good)
        for bad in ("https://www.jobmajestic.com/en/terms-of-use", "https://www.jobmajestic.com/zh/terms-of-use",
                    "https://www.jobmajestic.com/ms/privacy-policy", "https://www.jobmajestic.com/en/auth/login",
                    "https://www.jobmajestic.com/rf/abc", M.LIST + "/1", M.LIST + "/0", M.LIST + "/10000",
                    M.LIST + "?page=2", M.LIST + "/2?x=1", M.LIST + "/", "https://www.jobmajestic.com/en/job/e/630927",
                    "https://www.jobmajestic.com/en/companies/x-1", "http://www.jobmajestic.com/en/job-vacancy",
                    "https://sg.jobmajestic.com/en/job-vacancy", "https://my.hiredly.com/jobs/x", ""):
            self.assertFalse(M.asked(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        for bad in ("https://www.jobmajestic.com/en/terms-of-use", "https://www.jobmajestic.com/en/auth/login",
                    "https://www.jobmajestic.com/rf/x"):
            with mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                    mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                    contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
                M.fetch(bad)
            self.assertEqual(e.exception.code, 7, bad)
            self.assertIn("never sent", err.getvalue())
        self.assertEqual(sent, [])

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.gate(P1)
            self.assertEqual(e.exception.code, code)


class Cards(unittest.TestCase):

    def test_an_own_card_and_an_external_one(self):
        own, ext = M.cards(card(123, title="Kerani &amp; Admin") + card(630001, external=True, place="Perai, Pulau Pinang, Penang, Malaysia"))
        self.assertEqual(own, {"source": "jobmajestic", "country": "MY", "id": "123", "ledger_id": "jobmajestic:123",
                               "url": "https://www.jobmajestic.com/en/clinic-job/clinic-assistant-123", "external": False,
                               "title": "Kerani & Admin", "employer": "Contoh Sdn Bhd", "place": "Petaling Jaya, Selangor",
                               "work_mode": "on-site", "salary": "MYR 2,000.00 - 3,000.00/mth", "language": "en"})
        self.assertEqual((ext["external"], ext["ledger_id"], ext["url"], ext["place"], ext["work_mode"]),
                         (True, "jobmajestic:e630001", "https://www.jobmajestic.com/en/job/e/630001", "Pulau Pinang, Penang", None))
        self.assertNotIn("hiredly", json.dumps([own, ext]))

    def test_the_street_never_leaves(self):
        for raw, want in (("(On Site) 47, JALAN E1/2, KAW PERINDUSTRIAN X, KEPONG, 52100 Kepong, Kuala Lumpur, Malaysia", "Kepong, Kuala Lumpur"),
                          ("L4-E-2, Level 4, Enterprise 4,, Technology Park Malaysia, Bukit Jalil, Kuala Lumpur, Malaysia", "Bukit Jalil, Kuala Lumpur"),
                          ("Lot 40, Jalan Kota Raja E 27/E, Section 27", None),
                          ("No. 11, Jalan PJU 3/49", None),
                          ("Petaling Jaya, Selangor, Selangor, Malaysia", "Selangor"),
                          ("Putrajaya, Putrajaya, Malaysia", "Putrajaya"),
                          ("(Remote) Malaysia", None),
                          ("(Hybrid) Cyberjaya, Selangor, Malaysia", "Cyberjaya, Selangor"),
                          ("", None)):
            self.assertEqual(M.place_of(raw)[1], want, raw)
        self.assertEqual(M.place_of("(Remote) Malaysia")[0], "remote")
        self.assertEqual(M.place_of("(Hybrid) Cyberjaya, Selangor, Malaysia")[0], "hybrid")

    def test_an_own_card_whose_link_is_elsewhere_has_no_address(self):
        c = card(5).replace("https://www.jobmajestic.com/en/clinic-job/clinic-assistant-5", "https://evil.example/clinic-assistant-5")
        self.assertIsNone(M.cards(c)[0]["url"])
        c = card(5).replace("clinic-assistant-5", "clinic-assistant-6")
        self.assertIsNone(M.cards(c)[0]["url"])

    def test_an_own_link_over_http_or_with_a_query_has_no_address(self):
        good = "https://www.jobmajestic.com/en/clinic-job/clinic-assistant-5"
        for bad in ("http://www.jobmajestic.com/en/clinic-job/clinic-assistant-5", good + "?utm_source=x"):
            self.assertIsNone(M.cards(card(5).replace(good, bad))[0]["url"], bad)

    def test_the_pager_condition_by_condition(self):
        def raw(cur, nxt, disabled=False):
            return (f'<div id="job-list-pagination" data-url="/en/job-vacancy"> <button type="button" value="{cur}" '
                    f'aria-current="true" class="current-btn paged-btn"></button> <button type="button" value="{nxt}" '
                    f'class="next-btn d-grid place-items-center"{" disabled" if disabled else ""}> &gt; </button> </div>')
        self.assertEqual(M.next_page(raw(2, 3), 2), 3)
        self.assertIsNone(M.next_page(raw(2, 3, disabled=True), 2))    # disabled, though it names n + 1
        self.assertIsNone(M.next_page(raw(2, 4), 2))                   # names a page that is not the next
        self.assertIsNone(M.next_page(raw(5, 3), 2))                   # says it is another page

    def test_the_pager_names_the_next_page_only_when_it_is_the_next(self):
        self.assertEqual(M.next_page(pager(1), 1), 2)
        self.assertEqual(M.next_page(pager(2), 2), 3)
        self.assertIsNone(M.next_page(pager(2, last=True), 2))
        self.assertIsNone(M.next_page(pager(3), 2))          # the page says it is another page
        self.assertIsNone(M.next_page("<div>no pager</div>", 1))


class Walk(unittest.TestCase):

    def test_the_walk_follows_its_pager_and_dedupes(self):
        code, rows, err, asked = run({P1: page(1, card(1), card(1), card(2, external=True)),
                                      P2: page(2, card(3), card(2, external=True)),
                                      P3: page(3, card(4), last=True)})
        self.assertEqual((code, asked), (0, [P1, P2, P3]), err)
        self.assertEqual([r["id"] for r in rows], ["1", "2", "3", "4"])
        self.assertIn("4 job(s) read on 3 page(s), 1 of them external (syndicated, marked) — page 3's pager names no "
                      "next page; the board states no total.", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(all(r[k] for r in rows), k)

    def test_a_page_with_nothing_new_ends_the_walk(self):
        code, rows, err, asked = run({P1: page(1, card(1)), P2: page(2, card(1))})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("page 2 brought no new card", err)

    def test_pages_bounds_the_walk_and_limit_the_print(self):
        code, rows, err, asked = run({P1: page(1, card(1)), P2: page(2, card(2))}, pages=1)
        self.assertEqual((code, len(rows), asked), (0, 1, [P1]))
        self.assertIn("--pages 1 reached (the pager names page 2)", err)
        code, rows, err, _ = run({P1: page(1, card(1), card(2), last=True)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("2 job(s) read on 1 page(s)", err)
        self.assertIn("(1 printed under --limit)", err)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.cmd_list(argparse.Namespace(pages=0, limit=None), get=lambda u: (200, ""))
        self.assertEqual(e.exception.code, 2)

    def test_a_later_page_that_fails_ends_the_walk_and_says_so(self):
        code, rows, err, _ = run({P1: page(1, card(1)), P2: (503, "")})
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("page 2 answered HTTP 503", err)

    def test_a_broken_first_page_and_a_broken_card(self):
        for pages, want in (({P1: (403, "")}, 2), ({P1: (200, "<html>nothing</html>")}, 6)):
            code, rows, err, _ = run(pages)
            self.assertEqual((code, rows), (want, []), pages)
        code, rows, err, _ = run({P1: page(1, card(1), card(2, title=""), last=True)})
        self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]))
        self.assertIn("1 card(s) did not read", err)
        for broken in (card(2, employer=""), card(2).replace("https://www.jobmajestic.com/en/clinic-job/", "https://evil.example/")):
            code, rows, err, _ = run({P1: page(1, card(1), broken, last=True)})
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]))


if __name__ == "__main__":
    unittest.main()
