"""Hipo.ro (`hipo.py`, #1994): its guard, in its own file (#2096)."""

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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


class HipoReadsTheOneListItsPagerWrites(unittest.TestCase):
    """#1994. Specimens LIVE 2026-12-10 07:44:43Z, VERBATIM but for the indentation: two cards of the list (273927,
    with a salary and a hidden employer; 274680, «Hybrid» where a town would be), the stated total, the pager's link."""

    TODAY = datetime.date(2026, 12, 10)
    PAID = '''<div class="job-item p-3 mb-4">
 <div class="row g-4">
 <div class="col-12 col-sm-9 d-flex ">
 <div class="company-img mr-3 align-items-center">
 <img class="flex-shrink-0 img-fluid" src="https://www.hipo.ro/public/resources/imagini/logofirma/company_fara_logo.png" alt="Confidential" title="Confidential" />
 </div>
 <div class="text-start ps-4">
 <a title="Instructor Pilates - Greenfield Băneasa, București" class="job-title" href="/locuri-de-munca/locuri_de_munca/273927/Instructor-Pilates---Greenfield-Băneasa,-București">
 <h5 class="mb-3" >Instructor Pilates - Greenfield Băneasa, București </h5>
 </a>
 <p class="company-name">
 Confidential
 </p>
 <div class="d-flex mb-1">
 <span class="text-truncate me-0"><i class="far fa-money-bill-alt text-primary me-2"></i> <span> 3500 - 5000</span> <span> RON</span> NET / luna </span>
 </div>
 <div class="d-flex mb-1">
 <small class="text-truncate"><i class="far fa-calendar-alt text-primary me-2"></i> 10-12-2026 </small>
 </div>
 <div class="d-flex mb-1">
 <span>
 <span>
 <span class="text-truncate me-3 badge-type "><i class="fa fa-map-marker-alt text-primary me-2"></i>
 BUCURESTI </span>
 </span>
 </span>
 </div>
 </div>
 </div>
 <div class="col-12 col-sm-3 d-flex flex-column align-items-end mt-auto">
 <a href="/locuri-de-munca/locuri_de_munca/273927/Instructor-Pilates---Greenfield-Băneasa,-București" class="">
 <span class="text-truncate me-3 badge-aplica">
<!-- <i class="fa fa-address-book text-primary me-2" ></i> -->
 Aplica
 </span>
 </a>
 </div>
 </div>
 </div>'''
    HYBRID = '''<div class="job-item p-3 mb-4">
 <div class="row g-4">
 <div class="col-12 col-sm-9 d-flex ">
 <div class="company-img mr-3 align-items-center">
 <a href="/locuri-de-munca/locuri_de_munca/274680/ABC-Human-Capital/Sales-Manager-Truck-Trailer-Services">
 <img class="flex-shrink-0 img-fluid" src="https://www.hipo.ro/public/resources/imagini/logofirma/b0c9eac4095415f2962239aa875dd011.jpg" alt="ABC Human Capital" title="ABC Human Capital" />
 </a>
 </div>
 <div class="text-start ps-4">
 <a title="Sales Manager Truck Trailer Services" class="job-title" href="/locuri-de-munca/locuri_de_munca/274680/ABC-Human-Capital/Sales-Manager-Truck-Trailer-Services">
 <h5 class="mb-3" >Sales Manager Truck Trailer Services </h5>
 </a>
 <p class="company-name">
 <span>ABC Human Capital</span>
 </p>
 <div class="d-flex mb-1">
 <small class="text-truncate"><i class="far fa-calendar-alt text-primary me-2"></i> 10-12-2026 </small>
 </div>
 <div class="d-flex mb-1">
 <span>
 <span>
 <span class="text-truncate me-3"><i class="fa fa-map-marker-alt text-primary me-2"></i> Hybrid</span>
 </span>
 </span>
 </div>
 </div>
 </div>
 <div class="col-12 col-sm-3 d-flex flex-column align-items-end mt-auto">
 <a href="/locuri-de-munca/locuri_de_munca/274680/ABC-Human-Capital/Sales-Manager-Truck-Trailer-Services" class="">
 <span class="text-truncate me-3 badge-cv">
<!-- <i class="fa fa-address-book text-primary me-2" ></i> -->
 Aplica fara CV
 </span>
 </a>
 </div>
 </div>
 </div>'''
    TOTAL = '<h2 style="font-size: 15px;">2009 Joburi   </h2>'
    NEXT = '<a class="page page-next" rel="next" href="https://www.hipo.ro/locuri-de-munca/cautajob/2" title="next page" alt ="next page">'
    TRADE = '<a title="Joburi Internship"  href="https://www.hipo.ro/locuri-de-munca/cautajob/Internship/Toate-Orasele/?utm_source=hipoh&utm_medium=widget&utm_campaign=hipojobs2023">'
    P1, P2 = "https://www.hipo.ro/locuri-de-munca/cautajob", "https://www.hipo.ro/locuri-de-munca/cautajob/2"

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t1994_h", os.path.join(SCRIPTS, "hipo.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _card(self, i, *swaps):
        c = self.HYBRID.replace("274680", str(i))
        for old, new in swaps:
            self.assertIn(old, c)
            c = c.replace(old, new)
        return c

    def _page(self, *cards, total=2009, nxt=None):
        # the filter block and the total are drawn as `job-item` cards on the site too, and an old card sits in a comment
        return ('<div class="job-item p-3 mb-4">Filtre de job-uri</div>' + "".join(cards) + "<!-- " + self._card(1) + " -->"
                + '<div class="job-item p-3 mb-4">' + self.TOTAL.replace("2009", str(total)) + "</div>"
                + (self.NEXT.replace("cautajob/2", f"cautajob/{nxt}") if nxt else ""))

    def _run(self, mod, pages, **over):
        sent = []

        def get(url):
            sent.append(url)
            self.assertLess(len(sent), 20, "the walk does not stop")
            return (200, pages[url]) if url in pages else (503, "")
        a = argparse.Namespace(**dict(dict(full=False, max_pages=None, max_age=60, limit=None), **over))
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(a, get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        self.out = out.getvalue()
        return code, [json.loads(l) for l in self.out.splitlines()], err.getvalue(), sent

    def test_the_verbatim_cards_give_every_field(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {self.P1: self._page(self.PAID, self.HYBRID, total=2)})
        self.assertEqual(recs, [
            {"source": "hipo", "country": "RO", "ledger_id": "hipo:273927", "id": "273927",
             "url": "https://www.hipo.ro/locuri-de-munca/locuri_de_munca/273927/Instructor-Pilates---Greenfield-Băneasa,-București",
             "title": "Instructor Pilates - Greenfield Băneasa, București", "employer": None, "employer_confidential": True,
             "place": "BUCURESTI", "work_mode": None, "salary_as_shown": "3500 - 5000 RON NET / luna", "updated": "2026-12-10", "closes": None},
            {"source": "hipo", "country": "RO", "ledger_id": "hipo:274680", "id": "274680",
             "url": "https://www.hipo.ro/locuri-de-munca/locuri_de_munca/274680/ABC-Human-Capital/Sales-Manager-Truck-Trailer-Services",
             "title": "Sales Manager Truck Trailer Services", "employer": "ABC Human Capital", "employer_confidential": False,
             "place": None, "work_mode": "hybrid", "salary_as_shown": None, "updated": "2026-12-10", "closes": None}])
        self.assertEqual((set(recs[0]), sent, code), (set(mod.KEEP), [self.P1], 0))
        self.assertIn("the main list: 1 page(s) read, stop: the pager ends. **2 emitted**, the site states 2. 2 distinct advert(s) read; set aside: 0", err)

    def test_the_written_pager_is_followed_repeats_fold_and_the_gap_is_said(self):
        mod = self._mod()
        pages = {self.P1: self._page(self._card(10), self._card(11), total=5, nxt=2), self.P2: self._page(self._card(11), self._card(12), total=5)}
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual((sent, [r["id"] for r in recs], code), ([self.P1, self.P2], ["10", "11", "12"], 0))
        self.assertIn("**3 emitted**, the site states 5. 3 distinct advert(s) read, 2 fewer than stated: the pages repeat some adverts and skip others", err)
        self.assertIn("1 repeat(s), 0 that do not read", err)
        code, recs, err, sent = self._run(mod, pages, max_pages=1)
        self.assertEqual((sent, len(recs)), ([self.P1], 2))
        self.assertIn("stop: --max-pages 1", err)
        self.assertNotIn("fewer than stated", err)          # a bound is not a gap
        code, recs, err, sent = self._run(mod, pages, limit=1)
        self.assertEqual((sent, len(recs)), ([self.P1], 1))
        self.assertIn("1 over --limit", err)

    def test_full_reads_the_trade_lists_the_home_page_links(self):
        mod = self._mod()
        trade = "https://www.hipo.ro/locuri-de-munca/cautajob/Internship/Toate-Orasele/"
        home = self.TRADE + self.TRADE + '<a href="https://www.hipo.ro/locuri-de-munca/cautajob/Toate-Domeniile/Arad/?utm_source=hipoh">'
        pages = {self.P1: self._page(self._card(1), total=3), mod.HOME: home, trade: self._page(self._card(1), self._card(2))}
        code, recs, err, sent = self._run(mod, pages, full=True)
        self.assertEqual((sent, [r["id"] for r in recs], code), ([self.P1, "https://www.hipo.ro/locuri-de-munca/", trade], ["1", "2"], 0))
        self.assertIn("1 trade list(s), 1 page(s): 1 advert(s) the main list had skipped", err)
        self.assertIn("2 distinct advert(s) read, 1 fewer than stated", err)
        # the home page links one trade under two spellings, and the second one's pager leads into the first one's list
        twin = trade.replace("Internship", "Internships")
        both = dict(pages, **{mod.HOME: home + self.TRADE.replace("/Internship/", "/Internships/"), twin: self._page(self._card(1), nxt=2), trade: self._page(self._card(2), nxt=2), self.P2: self._page(self._card(3))})
        code, recs, err, sent = self._run(mod, both, full=True)
        self.assertEqual((sent[2:], [r["id"] for r in recs], code), ([trade, self.P2, twin], ["1", "2", "3"], 0))
        self.assertEqual(self._run(mod, pages)[3], [self.P1])
        self.assertEqual(self._run(mod, dict(pages, **{mod.HOME: "<p>x</p>"}), full=True)[0], mod.EXIT_PARTIAL)
        self.assertEqual(self._run(mod, pages, full=True, limit=1)[3], [self.P1])

    def test_the_last_update_is_the_age_and_it_is_strict(self):
        mod = self._mod()
        page = self._page(self._card(1, ("10-12-2026", "11-10-2026")), self._card(2, ("10-12-2026", "10-10-2026")))
        code, recs, err, _ = self._run(mod, {self.P1: page})
        self.assertEqual([(r["id"], r["updated"]) for r in recs], [("1", "2026-10-11")])
        self.assertIn("1 not updated since 2026-10-11 (--max-age 60)", err)

    def test_the_sites_own_survey_is_not_a_vacancy(self):
        mod = self._mod()
        mine = self._card(2, ("<span>ABC Human Capital</span>", "<span>Cei Mai Doriti Angajatori</span>"))
        code, recs, err, _ = self._run(mod, {self.P1: self._page(self._card(1), mine)})
        self.assertEqual([r["id"] for r in recs], ["1"])
        self.assertIn("1 of the site's own survey", err)

    def test_towns_stay_towns_and_abroad_has_no_country(self):
        mod = self._mod()
        page = self._page(self._card(1, ("Hybrid", "BUCURESTI, Ilfov")), self._card(2, ("Hybrid", "Strainatate")), self._card(3, ("Hybrid", "Remote")))
        _, recs, _, _ = self._run(mod, {self.P1: page})
        self.assertEqual([(r["place"], r["work_mode"], r["country"]) for r in recs],
                         [("BUCURESTI, Ilfov", None, "RO"), ("Strainatate", None, None), (None, "remote", "RO")])

    def test_what_does_not_read_is_named_and_never_passes_for_success(self):
        mod = self._mod()
        code, recs, err, _ = self._run(mod, {self.P1: self._page(self._card(1), nxt=2)})
        self.assertEqual(([r["id"] for r in recs], code), (["1"], mod.EXIT_PARTIAL))
        self.assertIn(f"{self.P2}: HTTP 503, no advert read", err)
        code, recs, err, _ = self._run(mod, {self.P1: self._page(self._card(1), self._card(2, ("10-12-2026", "31-02-2026")))})
        self.assertEqual(([r["id"] for r in recs], code), (["1"], mod.EXIT_PARTIAL))
        self.assertIn("1 that do not read", err)
        self.assertEqual(self._run(mod, {self.P1: self._page()})[0], mod.EXIT_PARTIAL)
        self.assertEqual(self._run(mod, {self.P1: self._page(self._card(1, ("10-12-2026", "10-12-2024")))})[0], mod.EXIT_BROKEN)
        code, recs, err, sent = self._run(mod, {self.P1: self._page(self._card(1), nxt=2), self.P2: self._page(self._card(2), nxt=2)})
        self.assertEqual((len(sent), code), (2, mod.EXIT_PARTIAL))
        self.assertIn("already read — this list stops here", err)


if __name__ == "__main__":
    unittest.main(verbosity=2)
