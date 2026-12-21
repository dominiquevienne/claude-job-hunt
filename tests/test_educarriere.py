"""`educarriere.py` (#2609): invented pages in the board's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_educarriere", os.path.join(SCRIPTS, "educarriere.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://emploi.educarriere.ci"


def root(ids, count="906"):
    cards = "".join(f'<a href="{B}/offre-{i}-poste-invente.html" style="x">Poste</a><a href="{B}/offre-{i}-poste-invente.html">Voir</a>' for i in ids)
    return (f'<strong id="ec-hero-count" style="color:#fbbf24;">{count}</strong>{cards}'
            f'<a href="{B}/emploi/page/all">Toutes les Offres</a>')


def advert(rid, title="Comptable Inventé", closes="2099-01-31T23:59:59+00:00", **kw):
    jp = {"@context": "https://schema.org/", "@type": "JobPosting", "title": title,
          "identifier": {"@type": "PropertyValue", "name": "Educarriere.ci", "value": rid},
          "hiringOrganization": {"@type": "Organization", "name": "Société Inventée"},
          "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Abidjan", "addressCountry": "CI"}},
          "employmentType": ["FULL_TIME", "FULL_TIME"], "industry": "Comptabilité", "datePosted": "2099-01-01", "validThrough": closes,
          "description": "Envoyez votre CV à Personne Inventée, invente@example.org, +225 07 00 00 00 00"}
    jp.update(kw)
    return f'<script type="application/ld+json">{json.dumps(jp)}</script>'


class TheRecord(unittest.TestCase):
    def test_the_advert_s_own_fields_and_never_its_description(self):
        m = load()
        r = m.record("offre-11-poste-invente.html", m.job_posting(advert("11")))
        self.assertEqual(r, {"source": "educarriere", "country": "CI", "ledger_id": "educarriere:11", "id": "11",
                             "title": "Comptable Inventé", "employer": "Société Inventée", "place": "Abidjan", "sector": "Comptabilité",
                             "contract": "FULL_TIME", "posted": "2099-01-01", "closes": "2099-01-31",
                             "url": f"{B}/offre-11-poste-invente.html"})
        for leak in ("Personne Inventée", "example.org", "07 00 00"):
            self.assertNotIn(leak, json.dumps(r, ensure_ascii=False))

    def test_no_id_or_no_title_cannot_be_named(self):
        m = load()
        self.assertIsNone(m.record("p", m.job_posting(advert(""))))
        self.assertIsNone(m.record("p", m.job_posting(advert("12", title=" "))))


class TheFrontPage(unittest.TestCase):
    def test_adverts_once_each_in_order_and_the_stated_count(self):
        self.assertEqual(load().front_page(root(["21", "22"], count="1 906")),
                         ([("offre-21-poste-invente.html", "21"), ("offre-22-poste-invente.html", "22")], 1906))


class ARun(unittest.TestCase):
    def run_list(self, pages, *extra):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", *extra])
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def pages(self):
        return {B + "/": (200, root(["1", "2", "3"])), f"{B}/offre-1-poste-invente.html": (200, advert("1")),
                f"{B}/offre-2-poste-invente.html": (200, advert("2", closes="2001-01-01")),
                f"{B}/offre-3-poste-invente.html": (200, advert("3"))}

    def test_each_advert_read_once_a_closed_one_set_aside_and_the_all_list_never_asked(self):
        got, err, code, asked = self.run_list(self.pages())
        self.assertEqual(([r["id"] for r in got], code), (["1", "3"], 0))
        self.assertIn("2 emitted from 3 of the 3 adverts `/` writes, of the 906 stated; 1 past their closing date, 0 that do not read", err)
        self.assertEqual(len(asked), 4)
        self.assertNotIn(f"{B}/emploi/page/all", asked)

    def test_an_advert_with_no_jobposting_makes_the_run_partial_after_the_others(self):
        p = self.pages()
        p[f"{B}/offre-1-poste-invente.html"] = (200, "<html></html>")
        got, err, code, asked = self.run_list(p)
        self.assertEqual(([r["id"] for r in got], code), (["3"], 6))

    def test_limit_stops_reading(self):
        got, err, code, asked = self.run_list(self.pages(), "--limit", "1")
        self.assertEqual(([r["id"] for r in got], len(asked)), (["1"], 2))

    def test_a_front_page_without_adverts_is_a_changed_page_not_an_empty_board(self):
        got, err, code, asked = self.run_list({B + "/": (200, "<html></html>")})
        self.assertEqual((got, code), ([], 6))

    def test_every_request_is_sent_under_claude_user(self):
        m = load()
        sent = []

        class Stop(Exception):
            pass

        def fake_open(req, timeout=None):
            sent.append(req.get_header("User-agent"))
            raise Stop()
        m.gate = lambda url: {"allowed": True}
        m.Pace = lambda host, own=0.0: type("P", (), {"wait": lambda self: None})()
        self.addCleanup(setattr, m._gated, "urlopen", m._gated.urlopen)
        m._gated.urlopen = fake_open
        with self.assertRaises(Stop):
            m.request(f"{B}/")
        self.assertIn("Claude-User", sent[0])
        self.assertNotIn("ClaudeBot", sent[0])


if __name__ == "__main__":
    unittest.main()
