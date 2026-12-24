"""`tribuna_habana.py` (#2755): off by default (its policy forbids automated access in writing), and an invented section
page in the newspaper's Elementor form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
LIST = "https://www.tribuna.cu/tipo-de-oferta/empleo/"


def load():
    spec = importlib.util.spec_from_file_location("_t_tribuna_habana", os.path.join(SCRIPTS, "tribuna_habana.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Workspace:
    def __init__(self, acknowledged):
        self.d = tempfile.TemporaryDirectory()
        with open(os.path.join(self.d.name, "config.yml"), "w", encoding="utf-8") as fh:
            fh.write("boards:\n" + ("  tribuna-habana:\n    terms_acknowledged: true\n" if acknowledged else ""))

    def __enter__(self):
        self.p = mock.patch.dict(os.environ, {"JOB_HUNT_HOME": self.d.name})
        self.p.start()
        return self

    def __exit__(self, *exc):
        self.p.stop()
        self.d.cleanup()


def offer(slug, title):
    return (f'<div class="elementor-widget-heading"> <h5 class="elementor-heading-title elementor-size-default">{title}</h5>'
            f' </div> <div class="elementor-widget-button"> <a class="elementor-button" '
            f'href="https://www.tribuna.cu/oferta/{slug}/"> <span>Más información</span> </a> </div>\n')


# The real page opens with an h5 that never closes before the first offer's: the parser must not run across it.
HEAD = '<h5 class="elementor-heading-title elementor-size-default">¿Estás buscando talento? <div>style{x:1}</div>\n'


class OffByDefault(unittest.TestCase):
    def test_without_the_user_s_answer_nothing_is_sent_and_the_clause_is_said(self):
        m = load()
        sent = []
        with Workspace(False), mock.patch.object(m._gated, "urlopen", lambda *a, **k: sent.append(a)), \
                mock.patch.object(m, "robots_allowed", lambda h, p: sent.append(("robots", p))):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
                m.main(["list"])
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("boards.tribuna-habana.terms_acknowledged: true", err.getvalue())
        self.assertIn("utilizando medios automatizados", err.getvalue())


class ARun(unittest.TestCase):
    def run_list(self, page, code=200):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), (code, page))[1]
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), rc, asked

    def test_each_offer_once_its_title_and_no_date(self):
        page = HEAD + offer("radio-oferta-plazas", "Radio Inventada oferta plazas") + \
            offer("escuela-oferta-plaza", "Escuela Inventada oferta plaza") + offer("radio-oferta-plazas", "otra vez")
        recs, err, rc, asked = self.run_list(page)
        self.assertEqual((rc, asked), (0, [LIST]), err)
        self.assertEqual(recs, [{"source": "tribuna-habana", "country": "CU", "ledger_id": "tribuna-habana:radio-oferta-plazas",
                                 "id": "radio-oferta-plazas", "url": "https://www.tribuna.cu/oferta/radio-oferta-plazas/",
                                 "title": "Radio Inventada oferta plazas", "posted": None},
                                {"source": "tribuna-habana", "country": "CU",
                                 "ledger_id": "tribuna-habana:escuela-oferta-plaza", "id": "escuela-oferta-plaza",
                                 "url": "https://www.tribuna.cu/oferta/escuela-oferta-plaza/",
                                 "title": "Escuela Inventada oferta plaza", "posted": None}])
        self.assertIn("2 offer(s) on the section page: 2 emitted, all undated", err)

    def test_an_untitled_offer_a_failed_page_or_none_is_partial(self):
        self.assertEqual(self.run_list(offer("x-oferta", " "))[2], 6)
        self.assertEqual(self.run_list("", code=503)[2], 6)
        recs, err, rc, _ = self.run_list("<p>nada</p>")
        self.assertEqual((recs, rc), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)

    def test_nothing_but_the_section_is_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://www.tribuna.cu/oferta/radio-oferta-plazas/", "https://www.tribuna.cu/",
                    LIST + "feed/", LIST + "?x=1", "http://www.tribuna.cu/tipo-de-oferta/empleo/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
