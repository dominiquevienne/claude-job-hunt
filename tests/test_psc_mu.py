"""Public Service Commission of Mauritius (`psc_mu.py`, #2082): its guard, in its own file (#2096)."""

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


class PscMauritiusEmitsANoticeUntilItsClosingDate(unittest.TestCase):
    """#2082. Specimens LIVE 2026-12-10 07:27–07:31Z, VERBATIM: one line of the status list (2026_06420), one
    heading of the home page, one notice of each kind («Online», whose link is the PDF, and «Manual», whose link
    is a page), and the viewer of page 8247. The viewer's `_wpnonce` is replaced."""

    TODAY = datetime.date(2026, 12, 10)
    ROW = '<div class="container-fluid vacancy-row" style=\'margin-bottom:20px; text-align: left;\'>\n\t\t<div class="row">\n\t\t\t<div class="col-sm-1" style="font-size:12px;">24 Nov 2026</div>\n\n\t\t\t<div class="col-sm-3 post-title" style="font-size:12px;">\n\t\t\t\t<a class="vacanttitle" href="/psc/pscuploads/2026_06420_I.pdf" target="_blank">\n\t\t\t\t\tREGISTRATION OFFICER / SENIOR REGISTRATION OFFICER\t\t\t\t</a>\n\t\t\t</div>\n\n\t\t\t<div class="col-sm-3" style="font-size:12px;">REGISTRAR GENERAL\'S DEPARTMENT</div>\n\t\t\t<div class="col-sm-2" style="font-size:12px; color:#337ab7;">14 Dec 2026</div>\n\t\t\t<div class="col-sm-2" style="font-size:12px;">OPEN</div>\n\t\t</div>\n\t</div>'
    HEADING = '<h5 style="color: #ffffff; padding-left: 5px; background-color: #0473aa;">Public Advertisements &#8211; Online Application</h5>'
    ONLINE = '<div style="font-size: 13px; text-align:left;">\n\t\t\t\t\t<a class="vacanttitle" href="/psc/pscuploads/2026_06003_I.pdf" target="_blank"\n\t\t\t\t\t\n\t\t\t\t\t\t\t\t\t\t\n\t\t\t\t\t>\n\t\t\t\t\t\tDEVELOPMENT CONTROL OFFICER\t\t\t\t\t</a>\n\t\t\t\t</div>\n\t\t\t\t<div style="font-size: 12px; text-align:left;"><b>MINISTRY OF HOUSING AND LANDS</b></div>\n\t\t\t\t<div style="font-size: 12px; text-align:left; margin-bottom:20px; padding-bottom:3px;  border-bottom: 1px solid #ccc; text-transform: capitalize; \n\t\t\t\t\t\t\t\t">Closing date: 21 DEC 2026 15:00</div>'
    MANUAL = '<div style="font-size: 13px; text-align:left;">\n\t\t\t\t\n\t\t\t\t    <a class="vacanttitle" href="https://psc.govmu.org/psc/?p=8247" target="_blank">Registration Officer / Senior Registration Officer</a>\t\t\t\t\t\n\t\t\t\t</div>\n\t\t\t\t\n\t\t\t\t<div style="font-size: 12px; text-align:left; text-transform:uppercase;"><b>Registrar-General\'s Department</b></div>\n\t\t\t\t<div style="font-size: 12px; text-align:left; text-transform:capitalize;  \n\t\t\t\t\n\t\t\t\tcolor: #000000 !important;\t\t\t\t\n\t\t\t\t">Closing date: <span style="font-size: 12px; text-align:left; text-transform:uppercase;">14 DECEMBER 2026 15:00</span></div>'
    VIEWER = '<iframe width="100%" height="800" src="https://psc.govmu.org/psc/wp-content/plugins/pdfjs-viewer-shortcode/pdfjs/web/viewer.php?file=https://psc.govmu.org/psc/pscuploads/2026_06420_I.pdf&#038;attachment_id=8242&#038;dButton=true&#038;pButton=true&#038;oButton=false&#038;sButton=true&#038;pagemode=none&#038;_wpnonce=0000000000" title="Embedded PDF" class="pdfjs-iframe"></iframe>'
    PUBLIC, SERVING = "Public Advertisements", "For Serving Officers Only"

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2082_psc", os.path.join(SCRIPTS, "psc_mu.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _swap(self, s, *pairs):
        for old, new in pairs:
            self.assertIn(old, s)
            s = s.replace(old, new)
        return s

    def _row(self, ref, closes="14 Dec 2026", status="OPEN", title="REGISTRATION OFFICER / SENIOR REGISTRATION OFFICER"):
        return self._swap(self.ROW, ("2026_06420_I", ref), ("14 Dec 2026", closes), (">OPEN<", f">{status}<"),
                          ("REGISTRATION OFFICER / SENIOR REGISTRATION OFFICER", title))

    def _status(self, *rows):
        return "<h5>\n    Advertisements Status 2026\n  </h5>" + "".join(rows) + "<script>var r = 'vacancy-row';</script>"

    def _h(self, who):
        return self._swap(self.HEADING, (self.PUBLIC, who))

    def _online(self, ref, closes="21 DEC 2026 15:00"):
        return self._swap(self.ONLINE, ("2026_06003_I", ref), ("21 DEC 2026 15:00", closes))

    def _manual(self, n, closes="14 DECEMBER 2026 15:00"):
        return self._swap(self.MANUAL, ("?p=8247", f"?p={n}"), ("14 DECEMBER 2026 15:00", closes))

    def _viewer(self, ref):
        return self._swap(self.VIEWER, ("2026_06420_I", ref))

    def _run(self, pages, limit=None):
        mod, sent = self._mod(), []
        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        out, err = io.StringIO(), io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(limit=limit), get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        self.assertEqual(sent[:2], [mod.STATUS, mod.HOME])
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent[2:]

    S, H, P = "https://psc.govmu.org/psc/?page_id=28", "https://psc.govmu.org/psc/", "https://psc.govmu.org/psc/?p="

    def test_the_date_closes_a_notice_never_the_label_and_every_line_is_accounted_for(self):
        pages = {self.S: self._status(self._row("A", "09 Dec 2026"), self._row("B", "10 Dec 2026"), self._row("C", "14 Dec 2026", "COMPLETED"),
                                      self._row("D", "01 Feb 2026", "COMPLETED")),
                 self.H: self._h(self.PUBLIC) + self._online("B", "10 DEC 2026 15:00")}
        code, recs, err, sent = self._run(pages)
        self.assertEqual([(r["id"], r["closes"], r["status_as_shown"]) for r in recs],
                         [("B", "2026-12-10", "OPEN"), ("C", "2026-12-14", "COMPLETED")])
        self.assertIn("holds 4 line(s); the home page lists 1 notice(s), 0 of them not in the list. "
                      "**2 open emitted + 2 closed = 4 read.** 1 of the closed still say «OPEN».", err)
        self.assertIn("«Advertisements Status 2026»", err)
        self.assertEqual(code, 0)
        one = recs[0]
        self.assertEqual(set(one), set(self._mod().KEEP))
        self.assertEqual((one["title"], one["employer"], one["issued"], one["url"], one["closes_as_shown"], one["in_status_list"]),
                         ("REGISTRATION OFFICER / SENIOR REGISTRATION OFFICER", "REGISTRAR GENERAL'S DEPARTMENT", "2026-11-24",
                          "https://psc.govmu.org/psc/pscuploads/B.pdf", "10 DEC 2026 15:00", True))

    def test_two_notices_with_one_title_and_one_date_stay_two_and_the_pdf_tells_who_may_apply(self):
        pages = {self.S: self._status(self._row("2026_06420_I"), self._row("2026_06429_I"), self._row("2026_05151_I")),
                 self.H: self._h(self.PUBLIC) + self._manual(8247) + self._h(self.SERVING) + self._manual(8245),
                 self.P + "8247": self._viewer("2026_06420_I"), self.P + "8245": self._viewer("2026_06429_I")}
        code, recs, err, sent = self._run(pages)
        self.assertEqual(sent, [self.P + "8247", self.P + "8245"])
        self.assertEqual([(r["ledger_id"], r["serving_officers_only"], r["heading_on_home_page"], r["notice_page"]) for r in recs],
                         [("psc-mu:2026_06420_I", False, "Public Advertisements – Online Application", self.P + "8247"),
                          ("psc-mu:2026_06429_I", True, "For Serving Officers Only – Online Application", self.P + "8245"),
                          ("psc-mu:2026_05151_I", None, None, None)])
        self.assertIn("1 for the public, 1 for serving officers only, 1 the home page does not mark", err)
        self.assertEqual(code, 0)

    def test_a_notice_open_to_both_is_open_to_the_public(self):
        pages = {self.S: self._status(self._row("A")), self.H: self._h(self.SERVING) + self._online("A", "14 DEC 2026 15:00")
                 + self._h(self.PUBLIC) + self._online("A", "14 DEC 2026 15:00")}
        (r,), err = self._run(pages)[1:3]
        self.assertIs(r["serving_officers_only"], False)
        self.assertEqual(r["heading_on_home_page"], "For Serving Officers Only – Online Application | Public Advertisements – Online Application")

    def test_one_pdf_for_several_posts_gives_each_its_own_ledger_id(self):
        pages = {self.S: self._status(self._row("A", title="SPECIALIST (ONCOLOGY)"), self._row("A", title="SPECIALIST (RADIOLOGY)"),
                                      self._row("A", title="SPECIALIST (RADIOLOGY)"), self._row("B")), self.H: self._h(self.PUBLIC)}
        self.assertEqual([r["ledger_id"] for r in self._run(pages)[1]],
                         ["psc-mu:A-specialist-oncology", "psc-mu:A-specialist-radiology", "psc-mu:A-specialist-radiology-2", "psc-mu:B"])

    def test_a_notice_the_home_page_alone_lists_is_emitted_and_counted(self):
        pages = {self.S: self._status(self._row("A")),
                 self.H: self._h(self.SERVING) + self._manual(1, "30 DECEMBER 2026 15:00") + self._online("Z", "09 DEC 2026 15:00")
                 + self._online("A", "15 DEC 2026 15:00"), self.P + "1": self._viewer("N")}
        code, recs, err, sent = self._run(pages)
        self.assertEqual([(r["id"], r["closes"], r["issued"], r["status_as_shown"], r["in_status_list"], r["employer"]) for r in recs],
                         [("A", "2026-12-14", "2026-11-24", "OPEN", True, "REGISTRAR GENERAL'S DEPARTMENT"),
                          ("N", "2026-12-30", None, None, False, "Registrar-General's Department")])
        self.assertIn("2 of them not in the list. **2 open emitted + 1 closed = 3 read.**", err)
        self.assertIn("A.pdf: the status list closes it on 2026-12-14, the home page writes «15 DEC 2026 15:00»", err)
        self.assertEqual(code, 0)

    def test_what_does_not_read_is_named_and_never_passes_for_success(self):
        mod = self._mod()
        ok = self._status(self._row("A"))
        code, recs, err, _ = self._run({self.S: self._status(self._row("A"), self._row("B", "to be confirmed")), self.H: self._h(self.PUBLIC)})
        self.assertEqual((len(recs), code), (1, mod.EXIT_PARTIAL))
        self.assertIn("**1 open emitted + 0 closed + 1 that do not read = 2 read.**", err)
        code, recs, err, _ = self._run({self.S: ok, self.H: self._h(self.PUBLIC) + self._manual(5)})
        self.assertEqual((len(recs), code), (1, mod.EXIT_PARTIAL))
        self.assertIn("?p=5: HTTP 404, no PDF shown", err)
        code, recs, err, _ = self._run({self.S: ok, self.H: "<h5>Welcome</h5>" + self._online("A")})
        self.assertEqual((recs[0]["serving_officers_only"], code), (None, mod.EXIT_PARTIAL))
        code, recs, err, _ = self._run({self.H: self._h(self.PUBLIC) + self._online("A")})
        self.assertEqual((recs[0]["id"], recs[0]["in_status_list"], code), ("A", None, mod.EXIT_PARTIAL))
        self.assertEqual(self._run({})[0], mod.EXIT_PARTIAL)
        self.assertEqual(self._run({self.S: self._status(self._row("A", "09 Dec 2026")), self.H: self._h(self.PUBLIC)})[0], mod.EXIT_BROKEN)

    def test_a_link_to_another_host_is_named_and_never_followed(self):
        away = self._swap(self._manual(5), ("https://psc.govmu.org/psc/?p=5", "https://example.org/?p=5"))
        code, recs, err, sent = self._run({self.S: self._status(self._row("A")), self.H: self._h(self.PUBLIC) + away})
        self.assertEqual((sent, code), ([], self._mod().EXIT_PARTIAL))
        self.assertIn("https://example.org/?p=5: HTTP None", err)

    def test_what_the_page_keeps_in_a_comment_is_not_read(self):
        pages = {self.S: self._status(self._row("A"), "<!-- ", self._row("OLD"), " -->"),
                 self.H: self._h(self.PUBLIC) + "<!-- " + self._online("OLD2") + " -->"}
        code, recs, err, sent = self._run(pages)
        self.assertEqual(([r["id"] for r in recs], code), (["A"], 0))

    def test_the_rules_are_asked_as_claude_user_before_the_address_is_refused(self):
        spec = importlib.util.spec_from_file_location("_t2082_gate", os.path.join(SCRIPTS, "psc_mu.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        asked = []
        for url, allowed, expected in ((self.S, False, mod.EXIT_REFUSED), (self.S, None, mod.EXIT_UNKNOWN), ("https://example.org/x", True, mod.EXIT_REFUSED)):
            mod.robots_allowed = lambda h, p, agents: asked.append((h, p, agents)) or {"allowed": allowed, "reason": "r"}
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate(url)
            self.assertEqual(e.exception.code, expected)
        self.assertEqual(asked[0], ("psc.govmu.org", "/psc/?page_id=28", ("claude-user",)))
        self.assertEqual(len(asked), 3)

    def test_a_limit_is_counted_apart(self):
        code, recs, err, _ = self._run({self.S: self._status(self._row("A"), self._row("B")), self.H: self._h(self.PUBLIC)}, limit=1)
        self.assertEqual([r["id"] for r in recs], ["A"])
        self.assertIn("1 open emitted + 0 closed + 1 held by --limit = 2 read", err)


if __name__ == "__main__":
    unittest.main(verbosity=2)
