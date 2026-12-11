"""SUK (#2190): Serbia's civil-service competitions, the table walked newest first."""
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
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TODAY = datetime.date(2026, 12, 10)
LIST = "https://www.suk.gov.rs/get-applications"
AD = "https://www.suk.gov.rs/konkurs/170/"

# A row VERBATIM from the answer of 2026-12-10 19:21:50Z (competition 6b19222108f80), the values put back by `row()`.
ROW = ("<tr><td>1.</td><td><img width='25' src='/img/administration/logo.png'></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>"
       "<td><i class='active-app'></i></td><td><a class='app-more' href='/konkurs/170/%s'></a></td></tr>")
# The box of that competition's page, its markup verbatim, 2026-12-10 19:21:59Z; the free text is cut. The footer's
# reCAPTCHA is on EVERY page of the site, in the contact form: its presence alone is not a challenge.
PAGE = """<div class="recaptcha" id="reid-1" tabindex="365" ></div>
<div class="col-lg-7 article-box application-box printable">
 <p class="paragraph">Датум објаве:     <strong>09.12.2026.</strong>&nbsp; Датум истека рока за пријављивање:  <strong>24.12.2026.</strong></p>
 <p class="paragraph"><strong class="uppercase">
                                        %s                                        конкурс за попуњавање                                        %s                                         радних места</strong></p>
%s
</div><script src='https://www.google.com/recaptcha/api.js?onload=onloadCallback&render=explicit&hl=sr' async defer></script>"""
POST = """<p class="paragraph">
   Радно место - виши буџетски инспектор,
       звање                                        Виши саветник
   <br><br>
   <strong>
       Број извршилаца:  1                                   </strong></p>
 <p class="paragraph"><strong>Место рада: </strong>
   Београд </p>"""
CHALLENGE = '<html><head><script type="text/javascript" src="/TSPD/synthetic?type=10"></script></head><body></body></html>'   # SYNTHETIC


def row(ident, closes="24.12.2026", posted="09.12.2026", title="Радно место - виши буџетски инспектор", employer="МИНИСТАРСТВО ФИНАНСИЈА"):
    return ROW % (employer, title, posted, closes, ident)


def answer(rows, total):
    return json.dumps([{"recordsCount": total}, {"html": "".join(rows)}])


def ad(kind="Јавни", group="Извршилачких", post=POST):
    return PAGE % (kind, group, post)


OLD = [row("f0", "01.10.2026", "16.09.2026")]


class SukIsReadNewestFirstAndAChallengeEndsTheRun(unittest.TestCase):
    def _mod(self, rules=True):
        spec = importlib.util.spec_from_file_location("_t2190", os.path.join(SCRIPTS, "suk_rs.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.asked, self.left = [], []
        mod.robots_allowed = lambda host, path, agents=None: (
            self.asked.append((host, path, agents)) or {"allowed": rules, "reason": "synthetic rules"})
        # `_gated` is shared by every adapter loaded in this process: it is put back after each test
        held = mock.patch.object(mod._gated, "urlopen", side_effect=lambda *a, **k: self.left.append(a) or self.fail("a request left"))
        held.start()
        self.addCleanup(held.stop)
        return mod

    def run_list(self, pages, ads=None, **over):
        mod, self.sent = self._mod(), []

        def get(url, form=None):
            self.sent.append(form["pageNumber"] if form else url[len(AD):])
            got = pages[form["pageNumber"] - 1] if form else (ads or {}).get(url[len(AD):], ad())
            return got if isinstance(got, tuple) else (200, got)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(**dict({"limit": None, "max_age": 60, "internal": False}, **over)), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue()

    def test_the_served_row_and_page_read_exactly(self):
        code, recs, err = self.run_list([answer([row("6b19222108f80")], 2), answer(OLD, 2)])
        self.assertEqual(code, 0, err)
        self.assertEqual(recs, [{
            "source": "suk_rs", "country": "RS", "ledger_id": "suk_rs:6b19222108f80", "id": "6b19222108f80", "url": AD + "6b19222108f80",
            "title": "Радно место - виши буџетски инспектор", "employer": "МИНИСТАРСТВО ФИНАНСИЈА", "place": "Београд", "kind": "public",
            "rank": "Виши саветник", "openings": 1, "posted": "2026-12-09", "closes": "2026-12-24"}])

    def test_one_closing_today_leaves_a_closed_one_does_not_and_its_page_is_not_opened(self):
        code, recs, err = self.run_list([answer([row("a1", "10.12.2026"), row("a2", "09.12.2026")], 3), answer(OLD, 3)])
        self.assertEqual((code, [r["id"] for r in recs], self.sent), (0, ["a1"], [1, "a1", 2]), err)
        self.assertIn("2 closed by the advert's own date", err)

    def test_the_site_s_own_open_filter_is_not_sent(self):
        f = self._mod().form(3)
        self.assertEqual((f["filters[active]"], f["pageNumber"], f["pageSize"]), ("false", 3, 10))

    def test_the_walk_goes_past_a_page_wholly_closed_and_stops_at_one_wholly_old(self):
        closed = [row("b1", "03.12.2026", "18.11.2026")]
        code, recs, err = self.run_list([answer([row("a1")], 9), answer(closed, 9), answer([row("c1", "31.12.2026", "01.11.2026")], 9),
                                         answer(OLD, 9), answer([row("d1")], 9)])
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["a1", "c1"]), err)
        self.assertEqual([x for x in self.sent if isinstance(x, int)], [1, 2, 3, 4])
        self.assertIn("from 4 distinct competition(s) read over 4 page(s)", err)

    def test_an_internal_competition_is_set_aside_and_counted_unless_asked_for(self):
        site = [answer([row("a1"), row("a2")], 3), answer(OLD, 3)]
        code, recs, err = self.run_list(site, {"a2": ad("Интерни")})
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["a1"]), err)
        self.assertIn(" 1 internal, open only to people the State already employs", err)
        _code, recs, _err = self.run_list(site, {"a2": ad("Интерни")}, internal=True)
        self.assertEqual([(r["id"], r["kind"]) for r in recs], [("a1", "public"), ("a2", "internal")])

    def test_a_body_outside_the_administration_names_no_post_and_no_place(self):
        code, recs, err = self.run_list([answer([row("a1", title="")], 2), answer(OLD, 2)], {"a1": ad(group="Конкурси органа ван државне управе", post="")})
        self.assertEqual((code, [(r["title"], r["place"], r["rank"], r["openings"], r["country"]) for r in recs]), (0, [(None, None, None, None, "RS")]))
        self.assertIn("1 emitted without the name of the post and 1 without a place", err)

    def test_the_sector_that_follows_the_rank_is_not_the_rank(self):
        # VERBATIM spacing of competition 6b06ba43272db, 2026-12-10 19:27:05Z
        post = POST.replace("Виши саветник", "Саветник" + " " * 111 + "Сектор за управљање животном средином, у звању саветник")
        _code, recs, _err = self.run_list([answer([row("a1")], 2), answer(OLD, 2)], {"a1": ad(post=post)})
        self.assertEqual((recs[0]["rank"], recs[0]["openings"]), ("Саветник", 1))

    def test_an_international_competition_gets_no_country(self):
        _code, recs, _err = self.run_list([answer([row("a1")], 2), answer(OLD, 2)], {"a1": ad(group="Међународни конкурси")})
        self.assertIsNone(recs[0]["country"])

    def test_a_challenge_instead_of_the_list_ends_the_run_at_once_and_is_never_a_zero(self):
        for bad in (CHALLENGE, (403, CHALLENGE), (403, ""), (429, ""), '<div class="g-recaptcha"></div>',
                    "<html>Request Rejected. Your support ID is: 1</html>"):
            code, recs, err = self.run_list([bad, answer([row("a1")], 1)])
            self.assertEqual((code, recs, self.sent), (7, [], [1]), err)
            self.assertIn("a challenge or a refusal instead of page 1 of the list", err)
            self.assertIn("not an empty board", err)
            self.assertNotIn("emitted", err)

    def test_a_challenge_on_the_second_page_or_on_a_competition_ends_the_run_too(self):
        code, recs, _err = self.run_list([answer([row("a1")], 9), CHALLENGE, answer(OLD, 9)])
        self.assertEqual((code, len(recs), self.sent), (7, 1, [1, "a1", 2]))
        code, recs, err = self.run_list([answer([row("a1"), row("a2")], 3), answer(OLD, 3)], {"a1": CHALLENGE})
        self.assertEqual((code, recs, self.sent), (7, [], [1, "a1"]), err)
        self.assertIn("instead of the competition's page", err)

    def test_an_unexpected_body_is_a_misreading_and_never_an_empty_board(self):
        for bad in ("", "{}", "[]", "<html></html>", json.dumps([{"recordsCount": 5}, {"html": None}]), (500, "x"), (None, ""),
                    answer([], 0), answer([], 5), answer([row("a1").replace("app-more' href", "x' name")], 5)):
            code, recs, err = self.run_list([bad, answer(OLD, 5)])
            self.assertEqual((code, recs, self.sent), (6, [], [1]), err)
            self.assertIn("not an empty board", err)
        code, recs, err = self.run_list([answer([row("a1")], 2), answer(OLD, 2)], {"a1": "<html>recast</html>"})
        self.assertEqual((code, recs, self.sent), (6, [], [1, "a1"]), err)

    def test_a_row_not_read_is_a_partial_run(self):
        code, recs, err = self.run_list([answer([row("a1"), row("a2", posted="")], 3), answer(OLD, 3)])
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("1 row(s) not read", err)

    def test_a_contact_in_a_title_is_struck_and_declared(self):
        _code, recs, err = self.run_list([answer([row("a1", title="Возач 011/555-0000, proba@example.rs")], 2), answer(OLD, 2)])   # SYNTHETIC
        self.assertEqual((recs[0]["title"], recs[0]["withheld_fields"], recs[0]["contacts_withheld"]),
                         ("Возач [telephone withheld], [e-mail withheld]", ["title:e-mail", "title:telephone"], True))
        self.assertIn("1 with a contact struck", err)

    def test_a_limit_and_the_page_cap_are_printed_as_stops(self):
        code, recs, err = self.run_list([answer([row("a1"), row("a2")], 9)], limit=1)
        self.assertEqual((code, len(recs), self.sent), (0, 1, [1, "a1"]))
        self.assertIn("Stopped by --limit 1", err)
        code, _recs, err = self.run_list([answer([row("a1")], 999)] * 70)
        self.assertEqual((code, len([x for x in self.sent if isinstance(x, int)])), (6, 60))
        self.assertIn("Stopped after 60 pages", err)

    def test_the_rules_are_asked_on_the_exact_address_and_a_refusal_lets_nothing_leave(self):
        for rules, exit_code in ((False, 7), (None, 8)):
            mod = self._mod(rules)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(LIST, mod.form(1))
            self.assertEqual((e.exception.code, self.left), (exit_code, []))
            self.assertEqual(self.asked, [("www.suk.gov.rs", "/get-applications", ("claude-user",))])


if __name__ == "__main__":
    unittest.main()
