"""#2933 / #2950: two AfricaTalents nodes join `africatalents.py` — `www.botswajob.com` (BW, the English
template) and `www.emploi.bi` (BI, the French template), each exercised over HTTP on 2026-12-26 and each
off by default on its own § 3. Cards INVENTED on the live shape; no test makes a request."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import _refusal  # noqa: E402


def load():
    spec = importlib.util.spec_from_file_location("_t2933_at", os.path.join(SCRIPTS, "africatalents.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def card(path, labels, desc="We hire."):
    lis = "".join(f"<li>{k} : <strong>{v}</strong></li>" for k, v in labels)
    return (f'<div class="card card-job" data-href="x"> <div class="card-job-detail"> <h3><a href="{path}" title="T">Field Officer </a></h3>'
            f'<a href="/r/1" class="card-job-company company-name">Acme Ltd</a><div class="card-job-description"><p> {desc} </p> <a href="#">+</a></div>'
            f'<ul>{lis}</ul><time datetime="2026-12-20">20.12.2026</time></div></div>')


EN = (("Education level", "Bachelor"), ("Proposed contract", "Permanent contract"), ("Region of", "Gaborone"), ("Key Skills", "Logistics"))
FR = (("Niveau d´études requis", "Bac+3"), ("Contrat proposé", "CDD"), ("Région de", "Bujumbura"), ("Compétences clés", "Comptabilité"))


class TwoNodesReadTheirOwnTemplate(unittest.TestCase):
    def run_board(self, host, pages):
        m = load()
        asked, it = [], iter(pages)
        m.fetch = lambda url: asked.append(url) or next(it)
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(host=host, limit=None))
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), rc, asked

    def test_botswajob_english_template(self):
        page = '<span>1</span> Job ads found' + card("/job-vacancies-botswana/field-officer-gaborone-41207", EN)
        rows, err, rc, asked = self.run_board("bw", [(200, page)])
        self.assertEqual((len(rows), rc), (1, 0), err)
        self.assertEqual(asked, ["https://www.botswajob.com/job-vacancies-search-botswana"])
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["country"], r["url"]),
                         ("botswajob:41207", "BW", "https://www.botswajob.com/job-vacancies-botswana/field-officer-gaborone-41207"))
        self.assertEqual((r["education"], r["contract"], r["regions"], r["skills"]), ("Bachelor", "Permanent contract", "Gaborone", "Logistics"))

    def test_emploi_bi_french_template(self):
        page = "<span>1</span> Offres d'emploi trouvées" + card("/offre-emploi-burundi/agent-de-terrain-bujumbura-9031", FR)
        rows, err, rc, asked = self.run_board("www.emploi.bi", [(200, page)])
        self.assertEqual((len(rows), rc), (1, 0), err)
        self.assertEqual(asked, ["https://www.emploi.bi/recherche-jobs-burundi"])
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["country"]), ("emploi-bi:9031", "BI"))
        self.assertEqual((r["education"], r["contract"], r["regions"], r["skills"]), ("Bac+3", "CDD", "Bujumbura", "Comptabilité"))

    def test_seven_digits_are_a_telephone_in_botswana_only(self):
        desc = "Call 391 2345 or write to jobs@acme.test"
        bw, _, _, _ = self.run_board("bw", [(200, '<span>1</span> Job ads found' + card("/job-vacancies-botswana/a-1", EN, desc))])
        bi, _, _, _ = self.run_board("bi", [(200, "<span>1</span> Offres d'emploi trouvées" + card("/offre-emploi-burundi/a-1", FR, desc))])
        self.assertEqual(bw[0]["excerpt"], "Call [telephone withheld] or write to [e-mail withheld]")
        self.assertTrue(bw[0]["contacts_withheld"])
        self.assertEqual(bi[0]["excerpt"], "Call 391 2345 or write to [e-mail withheld]")


class EachNodeIsOffOnItsOwnSentence(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        _refusal._said.clear()
        self.addCleanup(_refusal._said.clear)
        self.yes = set()
        _refusal.board_value = lambda b, k: ("true" if b in self.yes and k == "terms_acknowledged" else None, f"boards.{b}.{k} in /w/config.yml")

    def gate(self, m, url):
        asked, err = [], io.StringIO()
        m.robots_allowed = lambda *a, **k: asked.append(a) or {"allowed": True, "certain": True, "reason": ""}
        try:
            with contextlib.redirect_stderr(err):
                m.gate(url)
        except SystemExit as e:
            return e.code, err.getvalue(), bool(asked)
        return None, err.getvalue(), bool(asked)

    def test_nothing_is_sent_and_the_own_sentence_is_said(self):
        en, fr = "Not to use bots or alike", "logiciels robot ou similaires"
        for host, board, says, other, at in (
                ("www.botswajob.com", "botswajob", en, fr, "https://www.botswajob.com/terms-conditions-use"),
                ("botswajob.com", "botswajob", en, fr, "https://www.botswajob.com/terms-conditions-use"),
                ("www.emploi.bi", "emploi-bi", fr, en, "https://www.emploi.bi/conditions-generales-utilisation"),
                ("emploi.bi", "emploi-bi", fr, en, "https://www.emploi.bi/conditions-generales-utilisation")):
            with self.subTest(host):
                code, err, asked = self.gate(load(), f"https://{host}/x")
                self.assertEqual((code, asked), (7, False))
                self.assertIn(f"boards.{board}.terms_acknowledged", err)
                self.assertIn(says, err)
                self.assertNotIn(other, err)
                self.assertIn(at, err)
                self.assertIn("read 2026-12-25", err)

    def test_one_acknowledgement_opens_one_node(self):
        self.yes = {"botswajob"}
        m = load()
        self.assertEqual(self.gate(m, "https://www.botswajob.com/job-vacancies-search-botswana")[::2], (None, True))
        self.assertEqual(self.gate(m, "https://www.emploi.bi/recherche-jobs-burundi")[::2], (7, False))
        self.assertEqual(self.gate(m, "https://www.emploi.cf/recherche-jobs-centrafrique")[::2], (7, False))


if __name__ == "__main__":
    unittest.main()
