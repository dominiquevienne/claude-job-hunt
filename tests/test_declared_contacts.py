"""Is what a script DECLARES withheld true of what it emits? Ten scripts whose declaration and output did not look alike.

The rule (#1959): a contact the employer writes in the text of an advert is for the candidate, and emitting it is not a leak.
What must hold is the declaration. One that names the place it was read in, `contact:e-mail`, speaks of that field and is true
beside an address in the text. One that names no place, `e-mail`, speaks of the whole record: no address may then be left in it.
A script that takes a contact out says so: `hogapage`, `jenprace`, `legejobber` and `researchjobs_cz` did not, and each has its case
in its own test file.

No request leaves: each advert is fabricated, with a structured contact at `.invalid` and another address in its text.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import glob
import importlib.util
import io
import json
import os
import re
import sys
import types
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

FIELD, TEXT = "recruiter@field.invalid", "apply@text.invalid"
MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PROSE = {"description", "body", "text", "title", "qualifications", "requirements"}


def load(name):
    spec = importlib.util.spec_from_file_location("_decl_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def printed(fn):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        fn()
    return json.loads(out.getvalue().strip().splitlines()[-1])


def about_the_text(name):
    """Does this witness speak of the advert's text: no place named, or a place that is the text?"""
    place, _, what = name.rpartition(":")
    return what in ("e-mail", "email") and (not place or place in PROSE)


def untrue(record):
    """What the record's declaration gets wrong about e-mail, in words; None when it is true."""
    names = record.get("withheld_fields") or []
    whole = json.dumps(record, ensure_ascii=False, default=str)
    left = MAIL.findall(whole)
    if left and any(about_the_text(n) for n in names):
        return f"declares {names} and still emits {len(left)} address(es)"
    if "[e-mail withheld]" in whole and not any(about_the_text(n) for n in names):
        return f"took an e-mail out of its text and declares {names}"
    if record.get("contacts_withheld") and not names:
        return "contacts_withheld without one name"
    return None


class TheInstrumentItself(unittest.TestCase):
    def test_both_directions(self):
        for rec, ok in (({"description": TEXT}, True), ({"description": TEXT, "withheld_fields": ["contact:e-mail"]}, True),
                        ({"description": TEXT, "withheld_fields": ["e-mail"]}, False),
                        ({"description": TEXT, "withheld_fields": ["description:e-mail"]}, False),
                        ({"description": "[e-mail withheld]", "withheld_fields": ["e-mail"]}, True),
                        ({"description": "[e-mail withheld]"}, False),
                        ({"description": "[e-mail withheld]", "withheld_fields": ["contact:e-mail"]}, False),
                        ({"contacts_withheld": True}, False)):
            self.assertEqual(untrue(rec) is None, ok, rec)


class TheDeclarationIsTrue(unittest.TestCase):
    def _structured(self, rec, *names):
        """The contact field is gone and named by its place, the text's own address is left to the candidate."""
        whole = json.dumps(rec, ensure_ascii=False, default=str)
        self.assertIsNone(untrue(rec), rec.get("withheld_fields"))
        self.assertNotIn(FIELD, whole)
        self.assertIn(TEXT, whole)
        for n in names:
            self.assertIn(n, rec["withheld_fields"])
        self.assertIs(rec["contacts_withheld"], True)

    def test_ats_join(self):
        m = load("ats")
        m.join_state = lambda url: {"job": {"description": f"CV to {TEXT}", "contactEmail": FIELD, "contactName": "A B"}}
        self._structured(m.join_card("t", {"id": 1, "title": "Cook", "contactEmail": FIELD}, with_description=True), "contact:e-mail")

    def test_francetravail(self):
        o = {"id": "1", "intitule": "Cook", "description": f"CV to {TEXT}", "contact": {"nom": "A B", "courriel": FIELD}}
        self._structured(load("francetravail").card(o, with_description=True), "contact:e-mail")

    def test_hellowork_jp(self):
        m = load("hellowork_jp")
        rows = {"求人番号": "13040-28009562", "職種": "調理", "仕事の内容": f"応募 {TEXT}", "Ｅメール": FIELD, "担当者": "A B",
                "就業場所": "東京都千代田区"}
        page = "<title>求人情報</title>" + "".join(f'<th scope="row">{k}</th><td>{v}</td>' for k, v in rows.items())
        m.first_page, m.request = (lambda a: None), (lambda *a, **k: (200, page))
        self._structured(printed(lambda: m.cmd_ad(types.SimpleNamespace(url=m.SEARCH + "?action=dispDetailBtn&kJNo=1304028009562"))),
                         "employer:e-mail")

    def test_hh(self):
        m = load("hh")
        j = {"id": "1", "name": "Cook", "description": f"CV to {TEXT}", "contacts": {"email": FIELD, "name": "A B"}}
        m.api = lambda url: (200, j)
        self._structured(printed(lambda: m.cmd_ad(types.SimpleNamespace(id="1"))), "contacts:e-mail")

    def test_hrge(self):
        m = load("hrge")
        ann = {"announcementId": 1, "title": "Cook", "description": f"CV to {TEXT}", "contactEmail": FIELD, "contactName": "A B"}
        m.check_robots = lambda h: None
        m.get = lambda *a, **k: (200, {"data": {"announcement": ann}}, {})
        a = types.SimpleNamespace(url=None, id="1", tenant=next(iter(m.TENANTS)), with_text=True)
        self._structured(printed(lambda: m.cmd_ad(a)), "contact:e-mail")

    def test_oraclecloud(self):
        d = {"ExternalDescriptionStr": f"<p>CV to {TEXT}</p>", "ExternalContactEmail": FIELD, "ExternalContactName": "A B"}
        self._structured(load("oraclecloud").card("x.fa.us2.oraclecloud.com", "CX", {"Id": "1", "Title": "Cook"}, d), "contact:e-mail")

    def test_tyomarkkinatori(self):
        m = load("tyomarkkinatori")
        j = {"id": "x", "title": {"en": "Cook"}, "description": {"en": f"CV to {TEXT}"}, "contactInfo": {"email": FIELD}}
        m.request = lambda *a, **k: (200, json.dumps(j))
        self._structured(printed(lambda: m.cmd_ad(types.SimpleNamespace(id="0b0e8a3c-1111-4222-8333-444455556666"))), "contactInfo:e-mail")

    def test_vieclam24h(self):
        m = load("vieclam24h")
        rec = m.card({"id": 1, "title": "Cook", "title_slug": "cook", "contact_email": FIELD, "contact_name": "A B"})
        rec["description"] = f"CV to {TEXT}"                 # what `ad --with-text` adds, as the advert writes it
        self._structured(rec, "contact:e-mail")

    def test_empregoxl_says_the_site_masked_it(self):
        """The site hides the address and this script does not undo it: `email_protected` says so, and nothing claims a withdrawal."""
        with open(os.path.join(SCRIPTS, "empregoxl.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn('"email_protected": bool(re.search(CF_EMAIL', src)
        self.assertNotIn("contacts_withheld", src)


class AScriptThatCleansItsTextSaysSo(unittest.TestCase):
    def test_the_marker_never_travels_without_the_declaration(self):
        cleans = []
        for p in sorted(glob.glob(os.path.join(SCRIPTS, "[a-z]*.py"))):
            with open(p, encoding="utf-8") as fh:
                src = fh.read()
            if re.search(r'"\[(?:e-?mail|telephone|phone) withheld\]"', src):
                cleans.append(os.path.basename(p))
                with self.subTest(os.path.basename(p)):
                    self.assertRegex(src, r"withheld_fields|\bdeclare\(")
        self.assertGreater(len(cleans), 100)


if __name__ == "__main__":
    unittest.main()
