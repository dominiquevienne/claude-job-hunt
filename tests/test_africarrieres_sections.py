"""`africarrieres.py`: the Zimbabwe (#2027) and Senegal (#2052) sections. No test here reaches the network."""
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


def load(name):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.gate = lambda url: None
    return mod


def run(fn, *a, **k):
    """(rows, stderr, exit code)"""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **k)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), code


class TheTwoSectionsOf20261210ReadTheirOwnPath(unittest.TestCase):
    """The list and the advert have the shape of the sections already shipped; both were run live on 2026-12-10
    (108 of 108, 143 of 143). Mutated (`-B`, detached copy): the two section values swapped -> the first case."""

    def _run(self, cc, pages, limit=None):
        mod = load("africarrieres")
        asked = []

        def get(url):
            asked.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        mod.get = get
        return (*run(mod.cmd_list, argparse.Namespace(country=cc, section=None, limit=limit)), asked)

    @staticmethod
    def _ad(country, closes="2099-01-01"):
        return '<script type="application/ld+json">' + json.dumps(
            {"@type": "JobPosting", "title": "Chef de projet", "validThrough": closes + "T00:00:00+00:00", "datePosted": "2026-12-04",
             "hiringOrganization": {"name": "Confidentiel"}, "jobLocation": {"address": {"addressCountry": country}}}) + "</script>"

    def test_each_country_reads_its_section_and_its_written_pager(self):
        for cc, sec, words in (("ZW", "zimbabwe/en", "jobs found"), ("SN", "senegal/fr", "offres trouvées")):
            with self.subTest(cc=cc):
                B = f"https://africarrieres.com/{sec}/emplois"
                rows, err, code, asked = self._run(cc, {
                    B: f'<p>3 {words}</p><a href="{B}/a">a</a><a href="{B}/b">b</a><a href="{B}?page=2">2</a>',
                    B + "?page=2": f'<a href="{B}/c">c</a>',
                    B + "/a": self._ad(cc), B + "/b": self._ad(cc, "2020-01-01"), B + "/c": self._ad(cc)})
                self.assertEqual([(r["id"], r["country"], r["section"]) for r in rows], [("a", cc, sec), ("c", cc, sec)])
                self.assertIn("1 closed (validThrough past), **2 emitted**", err)
                self.assertIn("3 distinct offer(s) read, the list states 3 — equal.", err)
                self.assertTrue(all(u.startswith(B) for u in asked), asked)


if __name__ == "__main__":
    unittest.main()
