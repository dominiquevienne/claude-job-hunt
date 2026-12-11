"""NSZ (#2187): Serbia's public employment service, the list walked page by page."""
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TODAY = datetime.date(2026, 12, 10)
LIST = "https://nsz.gov.rs/employee/jobs/search"
VOL = LIST + "?labor_type_id%5B%5D=6"

# A row VERBATIM from the list served on 2026-12-10 13:14Z (advert 105252), the values put back by `row()`.
ROW = """                                                <div class="single-job d-sm-flex align-items-center justify-content-between" >
                            <div class="d-sm-flex justify-content-between align-items-center" onclick="document.location.href='https://nsz.gov.rs/employee/jobs/preview/%(id)s'">
                                <figure class="job-image">
                                    
                                    
                                                                    </figure>
                                <div class="d-flex justify-content-center d-sm-block">
                                    <div>
                                        <h3 class="job-title">
                                            %(title)s
                                        </h3>
                                        <p class="job-description m-0">
                                         %(employer)s <!--  - %(places)s   -->  
                                        </p>
                                    </div>
                                </div>
                            </div>
                            <div class="job-publish-date d-flex d-sm-block align-items-center justify-content-center">
                                
                                
                                %(closes)s
                            </div>
                        </div>
"""
OPTIONS = "".join(f'<option value="{i}" >{n}</option>' for i, n in (
    (117, "Ужице"), (92, "Ниш "), (103, "Блаце "), (76, "Куршумлија"), (104, "Прокупље"), (176, "Вучитрн"),
    (1239, "Иностранство"), (1242, "Није наведено"), (1241, "Сви градови")))
FORM = f'<select name="place" class="place"><option value="" data-display="Одабери">Одабери</option>{OPTIONS}</select>'


def row(ident, title="Монтер-инсталатер телекомуникационе опреме", employer="SET UP SYSTEMS DOO KRAGUJEVAC  Ужице",
        places=("Ужице; ",), closes="09.01.2027"):
    return ROW % {"id": ident, "title": title, "employer": employer, "places": "".join(f"<span>{p}</span>" for p in places),
                  "closes": f"<p> Оглас истиче: {closes}. </p>" if closes else ""}


def page(rows, total, cur=1, last=1, query="?"):
    links = "".join(f'<li class="page-item active" aria-current="page"><span class="page-link">{n}</span></li>' if n == cur else
                    f'<li class="page-item"><a class="page-link" href="{LIST}{query}page={n}">{n}</a></li>' for n in range(1, last + 1))
    return (f'{FORM}<h2 class="biography-results">\n   Послови <span>( {total} )</span>\n </h2><div class="jobs-list">'
            + "".join(rows) + (f'<nav><ul class="pagination">{links}</ul></nav>' if last > 1 else "") + "</div>")


class NszIsWalkedToItsLastPageAndVolunteeringIsSetApart(unittest.TestCase):
    """The markup is verbatim from the pages served on 2026-12-10; no person's contact is in it: the telephone and the
    e-mail of the scrub test are SYNTHETIC."""

    def _mod(self, rules=True):
        spec = importlib.util.spec_from_file_location("_t2187", os.path.join(SCRIPTS, "nsz_rs.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.asked, self.left = [], []
        mod.robots_allowed = lambda host, path, agents=None: (
            self.asked.append((host, path, agents)) or {"allowed": rules, "reason": "synthetic rules"})
        self.addCleanup(setattr, mod._gated, "urlopen", mod._gated.urlopen)  # shared by every test: put it back
        mod._gated.urlopen = lambda *a, **k: self.left.append(a) or (_ for _ in ()).throw(AssertionError("a request left"))
        return mod

    def run_list(self, site, **over):
        mod = self._mod()
        self.sent = []

        def get(url):
            self.sent.append(url)
            got = site[url]
            return got if isinstance(got, tuple) else (200, got)
        site.setdefault(VOL, page([], 0))
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(**dict({"limit": None, "max_age": 60}, **over)), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue()

    def test_the_served_row_reads_exactly_and_the_trailing_town_is_not_the_employer_s(self):
        code, recs, err = self.run_list({LIST: page([row(105252)], 1)})
        self.assertEqual(code, 0, err)
        self.assertEqual(recs, [{"source": "nsz_rs", "country": "RS", "ledger_id": "nsz_rs:105252", "id": "105252",
                                 "url": "https://nsz.gov.rs/employee/jobs/preview/105252",
                                 "title": "Монтер-инсталатер телекомуникационе опреме", "employer": "SET UP SYSTEMS DOO KRAGUJEVAC",
                                 "place": "Ужице", "closes": "2027-01-09"}])
        self.assertEqual(self._mod().KEEP, ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "closes",
                                            "withheld_fields", "contacts_withheld"))

    def test_an_employer_holding_two_spaces_and_an_entity_is_kept_whole(self):
        _code, recs, _err = self.run_list({LIST: page([row(1, employer="&quot;ШРАФ  ШОП&quot;  ДОО СМЕДЕРЕВО  Смедерево")], 1)})
        self.assertEqual(recs[0]["employer"], '"ШРАФ ШОП" ДОО СМЕДЕРЕВО')

    def test_the_pager_is_walked_to_the_last_page_it_names_and_a_repeat_leaves_once(self):
        code, recs, err = self.run_list({
            LIST: page([row(5), row(4)], 4, 1, 2), LIST + "?page=2": page([row(4), row(3), row(2)], 4, 2, 3),
            LIST + "?page=3": page([row(2)], 4, 3, 3)})
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["5", "4", "3", "2"]), err)
        self.assertEqual(self.sent, [LIST, VOL, LIST + "?page=2", LIST + "?page=3"])
        self.assertIn("**4 emitted** from 4 distinct advert(s) read over 3 page(s); the site states 4. ", err)
        self.assertIn("2 repeat(s)", err)

    def test_volunteering_is_named_by_the_form_s_own_filter_and_counted_apart(self):
        code, recs, err = self.run_list({LIST: page([row(5), row(4), row(3)], 3), VOL: page([row(4)], 1)})
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["5", "3"]), err)
        self.assertIn(" 1 volunteering, by the form's own employment type", err)

    def test_the_volunteering_filter_is_walked_too(self):
        q = "?labor_type_id%5B0%5D=6&amp;"
        code, recs, err = self.run_list({LIST: page([row(5), row(4), row(3)], 3), VOL: page([row(4)], 2, 1, 2, q),
                                         VOL + "&page=2": page([row(3)], 2, 2, 2, q)})
        self.assertEqual((code, [r["id"] for r in recs]), (0, ["5"]), err)

    def test_a_volunteering_filter_that_filters_nothing_or_does_not_answer_sets_nothing_aside_and_says_so(self):
        for answer, said in ((page([row(5), row(4)], 2), "it did not filter"), ((500, ""), "HTTP 500, not read"),
                             (page([], 1), "states 1 and shows 0")):
            code, recs, err = self.run_list({LIST: page([row(5), row(4)], 2), VOL: answer})
            self.assertEqual((code, len(recs)), (6, 2), err)
            self.assertIn(said, err)
            self.assertIn("NOT READ", err)

    def test_a_closed_advert_is_counted_one_closing_today_leaves_and_an_undated_one_leaves_counted(self):
        code, recs, err = self.run_list({LIST: page([row(1, closes="09.12.2026"), row(2, closes="10.12.2026"), row(3, closes=None)], 3)})
        self.assertEqual((code, [(r["id"], r["closes"]) for r in recs]), (0, [("2", "2026-12-10"), ("3", None)]), err)
        self.assertIn("1 closed by the advert's own date", err)
        self.assertIn("1 emitted with neither date", err)

    def test_a_list_wholly_closed_says_zero_open(self):
        code, recs, err = self.run_list({LIST: page([row(1, closes="09.12.2026")], 1)})
        self.assertEqual((code, recs), (0, []))
        self.assertIn("0 open today among the 1 read", err)

    def test_the_country_is_serbia_only_for_the_form_s_serbian_municipalities(self):
        ads = [row(1, places=("Блаце ; ", "Куршумлија; ", "Прокупље; ")), row(2, places=("Вучитрн; ",)), row(3, places=("Иностранство; ",)),
               row(4, places=()), row(5, places=("Ниш; ", "Вучитрн; ")), row(6, places=("Беч; ",))]
        _code, recs, err = self.run_list({LIST: page(ads, 6)})
        self.assertEqual([(r["country"], r["place"]) for r in recs], [
            ("RS", "Блаце; Куршумлија; Прокупље"), (None, "Вучитрн"), (None, "Иностранство"), (None, None), (None, "Ниш; Вучитрн"), (None, "Беч")])
        self.assertIn("5 emitted without an established country", err)

    def test_a_telephone_or_an_e_mail_in_a_title_is_struck_and_declared(self):
        ads = [row(1, title="Рад у мењачници и уплата рачуна Браће 40 Панчево 0600000000"), row(2, title="Кувар 011/555-0000, proba@example.rs"),
               row(3, title="Возач +381 60 555 00 00"), row(4, title="Помоћни радник 2026/2027, 3 извршиоца, ВП 3947 и 012")]
        _code, recs, err = self.run_list({LIST: page(ads, 4)})
        self.assertEqual([r["title"] for r in recs], [
            "Рад у мењачници и уплата рачуна Браће 40 Панчево [telephone withheld]", "Кувар [telephone withheld], [e-mail withheld]",
            "Возач [telephone withheld]", "Помоћни радник 2026/2027, 3 извршиоца, ВП 3947 и 012"])
        self.assertEqual([(r.get("withheld_fields"), r.get("contacts_withheld")) for r in recs], [
            (["title:telephone"], True), (["title:e-mail", "title:telephone"], True), (["title:telephone"], True), (None, None)])
        self.assertIn("3 with a contact struck", err)

    def test_an_unread_page_is_named_and_is_a_partial_run(self):
        for broken in ((500, ""), (200, "<html></html>"), page([row(5)], 3, 1, 3)):      # the last one: the page did not turn
            code, recs, err = self.run_list({LIST: page([row(5)], 3, 1, 3), LIST + "?page=2": broken, LIST + "?page=3": page([row(3)], 3, 3, 3)})
            self.assertEqual((code, [r["id"] for r in recs]), (6, ["5", "3"]), err)
            self.assertIn("no row of page 2 — not read", err)
            self.assertIn("1 page(s) unread", err)
            self.assertIn("the site states 3, 1 more than read", err)

    def test_a_host_that_starts_refusing_is_not_asked_again(self):
        code, _recs, _err = self.run_list({LIST: page([row(5)], 3, 1, 3), LIST + "?page=2": (429, "")})
        self.assertEqual((code, self.sent), (6, [LIST, VOL, LIST + "?page=2"]))

    def test_a_stated_total_not_reached_is_a_partial_run(self):
        code, _recs, err = self.run_list({LIST: page([row(5)], 2)})
        self.assertEqual(code, 6)
        self.assertIn("the site states 2, 1 more than read", err)

    def test_a_changed_markup_is_a_misreading_and_never_an_empty_board(self):
        good = page([row(5), row(4)], 2)
        for bad in (good.replace("single-job ", "offer "), good.replace("Послови <span>", "Огласи <span>"), "<html></html>"):
            code, recs, err = self.run_list({LIST: bad})
            self.assertEqual((code, recs), (6, []), err)
            self.assertIn("a misreading, not an empty board", err)
        for was, name in (("истиче", "closes"), ("job-description", "employer, place")):
            code, _recs, err = self.run_list({LIST: good.replace(was, "x")})
            self.assertEqual(code, 6)
            self.assertIn(f"NO ROW HAS: {name}", err)
        code, recs, err = self.run_list({LIST: page([row(5), row(4).replace("job-title", "x")], 2)})
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("1 row(s) without id or title", err)

    def test_a_limit_is_printed_as_a_stop(self):
        code, recs, err = self.run_list({LIST: page([row(5), row(4)], 3, 1, 2)}, limit=1)
        self.assertEqual((code, len(recs), self.sent), (0, 1, [LIST, VOL]))
        self.assertIn("Stopped by --limit 1, the rest was not asked", err)

    def test_the_rules_are_asked_on_the_exact_address_and_a_refusal_lets_nothing_leave(self):
        for rules, exit_code in ((False, 7), (None, 8)):
            mod = self._mod(rules)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(LIST + "?page=2")
            self.assertEqual((e.exception.code, self.left), (exit_code, []))
            self.assertEqual(self.asked, [("nsz.gov.rs", "/employee/jobs/search?page=2", ("claude-user",))])


if __name__ == "__main__":
    unittest.main()
