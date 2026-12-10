"""Seven shipped readers that gave zero adverts on the sweep of 2026-12-10 while their site answered.

One class per board. Every fixture is cut from a page read that day, with names, mailboxes and
numbers replaced. Nothing here touches the network: each module's own fetch is replaced.
"""
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location(f"_{name}_sante_b", os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def play(mod, argv, answers, fetch="request"):
    """Run the adapter's own `main` on `argv`; `answers` is {url: (status, body)}. → (exit code, rows, stderr, urls asked)."""
    asked = []

    def fake(url, *_a):
        asked.append(url)
        if url not in answers:
            raise AssertionError(f"asked for {url}, which this case does not serve")
        return answers[url]
    setattr(mod, fetch, fake)
    out, err, code, kept = io.StringIO(), io.StringIO(), 0, sys.argv
    sys.argv = [mod.__name__] + argv
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.main()
            except SystemExit as e:
                code = e.code or 0
    finally:
        sys.argv = kept
    return code, [json.loads(l) for l in out.getvalue().splitlines() if l.startswith("{")], err.getvalue(), asked


class GreenJapanReadsTheJobFileTheRulesDeclareAndNotTheIndexThatIsGone(unittest.TestCase):
    """`/sitemap.xml` answers 404; `sitemap/jobs.xml` never moved. Mutants: the index asked again first;
    `--limit` reported as the number read."""

    JOBS = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url>\n<loc>https://www.green-japan.com/company/{c}/job/{i}</loc>\n<priority>0.8</priority>\n</url>\n"
                      for c, i in ((467, 2413), (467, 2414), (420, 3086))) + "</urlset>")
    SEARCH = '<meta content="求人を3件掲載。職種・エリア・年収など条件で絞り込んで検索" name="Description"/>'

    def served(self):
        return {"https://www.green-japan.com/sitemap.xml": (404, ""),
                "https://www.green-japan.com/sitemap/jobs.xml": (200, self.JOBS),
                "https://www.green-japan.com/search": (200, self.SEARCH)}

    def test_the_job_file_is_read_although_the_index_is_gone(self):
        code, rows, err, asked = play(load("greenjapan"), ["sitemap"], self.served(), fetch="get")
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["2413", "2414", "3086"]), err)
        self.assertEqual(asked, ["https://www.green-japan.com/sitemap/jobs.xml", "https://www.green-japan.com/search"])
        self.assertIn("3 emitted, site states 3 on", err)

    def test_a_limited_run_does_not_claim_to_have_emitted_what_it_only_read(self):
        code, rows, err, _ = play(load("greenjapan"), ["sitemap", "--limit", "1"], self.served(), fetch="get")
        self.assertEqual((code, len(rows)), (0, 1), err)
        self.assertIn("1 emitted by request (--limit) of 3 read, site states 3", err)
        self.assertNotIn("3 emitted", err)


if __name__ == "__main__":
    unittest.main()
