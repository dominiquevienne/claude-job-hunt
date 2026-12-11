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


class IntellectaReadsTheCardsOfStorfAndTheDeadlineOfEachAdvert(unittest.TestCase):
    """#2043, measured LIVE 2026-12-10 (Claude-User, `fetch-body.py`): `CARD` is a card of `/storf/`,
    VERBATIM but for its <svg> and the whitespace between tags. `AD` is the deadline sentence of that
    advert, verbatim, followed by a SYNTHETIC contact sentence (the real one names two consultants)."""

    CARD = '''<div data-elementor-type="loop-item" data-elementor-id="463" class="elementor elementor-463 e-loop-item e-loop-item-11482 post-11482 job type-job status-publish hentry" data-elementor-post-type="elementor_library" data-custom-edit-handle="1"><article class="elementor-element elementor-element-bc4b22f e-flex e-con-boxed e-con e-parent" data-id="bc4b22f" data-element_type="container" data-e-type="container"><div class="e-con-inner"><div class="elementor-element elementor-element-e7e2fff e-con-full e-flex e-con e-child" data-id="e7e2fff" data-element_type="container" data-e-type="container"><div class="elementor-element elementor-element-5d43416 e-con-full e-flex e-con e-child" data-id="5d43416" data-element_type="container" data-e-type="container"><div class="elementor-element elementor-element-60c56f2 elementor-widget__width-initial elementor-widget elementor-widget-image" data-id="60c56f2" data-element_type="widget" data-e-type="widget" data-widget_type="image.default"><img width="150" height="143" src="https://intellecta.is/wp-content/uploads/2026/12/ISOR-e1796390609480-1.avif" class="attachment-medium size-medium wp-image-11486" alt=""  loading="eager" fetchpriority="high" decoding="async"/>															</div><div class="elementor-element elementor-element-c81ce78 e-con-full e-flex e-con e-child" data-id="c81ce78" data-element_type="container" data-e-type="container"><div class="elementor-element elementor-element-27a3174 elementor-widget elementor-widget-heading" data-id="27a3174" data-element_type="widget" data-e-type="widget" data-widget_type="heading.default"><div class="elementor-heading-title elementor-size-default">&#xCD;SOR</div>				</div><div class="elementor-element elementor-element-edb6780 elementor-widget elementor-widget-heading" data-id="edb6780" data-element_type="widget" data-e-type="widget" data-widget_type="heading.default"><div class="elementor-heading-title elementor-size-default">Reykjav&#xED;k</div>				</div><div class="elementor-element elementor-element-0b25e9c elementor-widget elementor-widget-theme-post-title elementor-page-title elementor-widget-heading" data-id="0b25e9c" data-element_type="widget" data-e-type="widget" data-widget_type="theme-post-title.default"><h2 class="elementor-heading-title elementor-size-default">Fj&#xE1;rm&#xE1;la- og launafulltr&#xFA;i</h2>				</div></div></div><div class="elementor-element elementor-element-ee6e766 elementor-widget-divider--view-line elementor-widget elementor-widget-divider" data-id="ee6e766" data-element_type="widget" data-e-type="widget" data-widget_type="divider.default"><div class="elementor-divider"><span class="elementor-divider-separator"></span></div></div><div class="elementor-element elementor-element-0c90c2d elementor-widget elementor-widget-theme-post-excerpt" data-id="0c90c2d" data-element_type="widget" data-e-type="widget" data-widget_type="theme-post-excerpt.default">&#xCD;SOR &#xF3;skar eftir a&#xF0; r&#xE1;&#xF0;a &#xF6;flugan, reynslumikinn og n&#xE1;kv&#xE6;man einstakling &#xED; starf fj&#xE1;rm&#xE1;la- og launafulltr&#xFA;a. Um er a&#xF0; r&#xE6;&#xF0;a &#xE1;hugavert og fj&#xF6;lbreytt starf fyrir einstakling sem hefur g&#xF3;&#xF0;a &#xFE;ekkingu &#xE1; launavinnslu og				</div></div><div class="elementor-element elementor-element-303951f elementor-widget elementor-widget-button" data-id="303951f" data-element_type="widget" data-e-type="widget" data-widget_type="button.default"><a class="elementor-button elementor-button-link elementor-size-sm elementor-animation-skew-forward" href="https://intellecta.is/storf/17963879423840005207nnz/"><span class="elementor-button-content-wrapper"><span class="elementor-button-icon"></span><span class="elementor-button-text">Nánar um starfið</span></span></a></div></div></article>'''
    ID = "17963879423840005207nnz"
    AD = ('<p>Ums&#xF3;knarfrestur er til og me&#xF0; <b>17. desember 2026</b>. Ums&#xF3;kn &#xF3;skast fyllt</p>'
          '<p>N&#xE1;nari uppl&#xFD;singar veitir J&#xF3;na Pr&#xF3;fun (jona@example.is) &#xED; s&#xED;ma 000-0000.</p>')

    def _mod(self, gate=False):
        spec = importlib.util.spec_from_file_location("_t2043", os.path.join(SCRIPTS, "intellecta.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not gate:
            mod.gate = lambda url: None
        return mod

    def _c(self, ident):
        return self.CARD.replace(self.ID, ident)

    def _run(self, mod, pages, limit=None, today=datetime.date(2026, 12, 10)):
        sent = []

        def get(url):
            sent.append(url.replace(mod.BASE, ""))
            return (200, pages[sent[-1]]) if sent[-1] in pages else (404, "")
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(limit=limit), get=get, today=today)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def test_the_real_card_and_its_deadline_read_and_no_contact_leaves(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {"/storf/": self.CARD, f"/storf/{self.ID}/": self.AD})
        self.assertEqual(code, 0)
        self.assertEqual(recs, [{"source": "intellecta", "country": "IS", "ledger_id": f"intellecta:{self.ID}", "id": self.ID,
                                 "url": f"https://intellecta.is/storf/{self.ID}/", "title": "Fjármála- og launafulltrúi",
                                 "employer": "ÍSOR", "place": "Reykjavík", "closes": "2026-12-17"}])
        self.assertEqual(tuple(recs[0]), mod.KEEP)
        self.assertIn("**1 emitted**, 0 closed", err)
        self.assertIn("No total is stated", err)

    def test_a_deadline_split_by_a_tag_reads_and_one_without_a_year_or_a_real_day_does_not(self):
        mod = self._mod()
        self.assertEqual(mod.deadline("Umsóknarfrestur er til og með <b>20</b>. desember 2026 en"), datetime.date(2026, 12, 20))
        self.assertEqual(mod.deadline("Umsóknarfrestur er til og með 3. janúar 2027."), datetime.date(2027, 1, 3))
        self.assertIsNone(mod.deadline("Umsóknarfrestur er til og með 17. desember."))
        self.assertIsNone(mod.deadline("Umsóknarfrestur er til og með 31. febrúar 2027."))
        self.assertIsNone(mod.deadline("Fönn er stofnað 29. janúar 1960 og hefur starfað"))

    def test_a_passed_deadline_is_counted_and_not_emitted_and_the_last_day_is_still_open(self):
        mod = self._mod()
        pages = {"/storf/": self.CARD, f"/storf/{self.ID}/": self.AD}
        _, recs, err, _ = self._run(mod, pages, today=datetime.date(2026, 12, 18))
        self.assertEqual(recs, [])
        self.assertIn("**0 emitted**, 1 closed by their own deadline", err)
        _, recs, _, _ = self._run(mod, pages, today=datetime.date(2026, 12, 17))
        self.assertEqual(len(recs), 1)

    def test_a_repeat_is_read_once_an_undated_advert_is_counted_and_a_limit_is_printed(self):
        mod = self._mod()
        pages = {"/storf/": self.CARD + self._c("2bb") + self.CARD, f"/storf/{self.ID}/": self.AD, "/storf/2bb/": "<p>x</p>"}
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual((code, [r["closes"] for r in recs]), (0, ["2026-12-17", None]))
        self.assertEqual(sent, ["/storf/", f"/storf/{self.ID}/", "/storf/2bb/"])
        self.assertIn("1 with no readable deadline", err)
        _, recs, err, _ = self._run(mod, pages, limit=1)
        self.assertEqual(len(recs), 1)
        self.assertIn("stopped by --limit 1", err)

    def test_an_unread_advert_or_a_link_no_card_holds_is_partial_and_no_card_a_misreading(self):
        mod = self._mod()
        code, recs, err, _ = self._run(mod, {"/storf/": self.CARD})
        self.assertEqual((code, recs[0]["closes"]), (mod.EXIT_PARTIAL, None))
        self.assertIn("1 advert(s) unread", err)
        stray = self.CARD + '</div><a href="https://intellecta.is/storf/3cc/">x</a>'
        code, recs, err, _ = self._run(mod, {"/storf/": stray, f"/storf/{self.ID}/": self.AD})
        self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))
        self.assertIn("links 1 that no card holds", err)
        code, recs, _, _ = self._run(mod, {"/storf/": "<html>Almenn umsókn</html>"})
        self.assertEqual((code, recs), (mod.EXIT_PARTIAL, []))

    def test_the_english_section_is_refused_even_where_the_rules_allow_it(self):
        mod = self._mod(gate=True)
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((path, agents)) or {"allowed": True, "reason": "ok"}
        self.assertTrue(mod.gate("https://intellecta.is/storf/")["allowed"])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            mod.gate("https://intellecta.is/en/storf/")
        self.assertEqual(e.exception.code, mod.EXIT_REFUSED)
        self.assertEqual(asked, [("/storf/", ("claude-user",)), ("/en/storf/", ("claude-user",))])


if __name__ == "__main__":
    unittest.main(verbosity=2)
