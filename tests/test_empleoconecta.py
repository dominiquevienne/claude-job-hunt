"""EmpleoConecta (#2134): nothing is ever taken down, so the age decides; only six fields are asked for."""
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
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TODAY = datetime.date(2026, 12, 10)
TOWNS = [{"id": 6, "name": "San Pedro Sula"}, {"id": 57, "name": "Danl&iacute;"}, {"id": 203, "name": "A nivel nacional"}]


def post(i, date="2026-12-07", title="T&eacute;cnico mec&aacute;nico &#8211; tornero", author="Honduras Dominicana International (Steel)", towns=(6,)):
    """The shape served on 2026-12-10 20:00:44Z for the six fields asked."""
    return {"id": i, "date": date + "T13:38:07", "link": f"https://empleoconecta.hn/advert-{i}/", "title": {"rendered": title},
            "categories": list(towns), "yoast_head_json": {"author": author}}


class NothingIsTakenDownSoTheAgeDecides(unittest.TestCase):
    def _mod(self, rules=True):
        spec = importlib.util.spec_from_file_location("_t2134", os.path.join(SCRIPTS, "empleoconecta.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.asked, self.left = [], []
        mod.robots_allowed = lambda host, path, agents=None: (
            self.asked.append((host, path, agents)) or {"allowed": rules, "reason": "synthetic rules"})
        held = mock.patch.object(mod._gated, "urlopen", side_effect=lambda *a, **k: self.left.append(a) or self.fail("a request left"))
        held.start()
        self.addCleanup(held.stop)
        return mod

    def run_list(self, pages, total=None, towns=TOWNS, **over):
        mod, self.sent = self._mod(), []
        total = sum(len(p) for p in pages if isinstance(p, list)) if total is None else total

        def get(url):
            self.sent.append(url)
            if url == mod.TOWNS:
                return towns if isinstance(towns, tuple) else (200, json.dumps(towns), len(towns))
            got = pages[int(url.partition("&page=")[2].partition("&")[0]) - 1]
            return got if isinstance(got, tuple) else (200, json.dumps(got), total)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(**dict({"limit": None, "max_age": 60}, **over)), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue()

    def test_the_served_post_reads_exactly(self):
        code, recs, err = self.run_list([[post(17798, towns=(6, 57, 203, 999))]])
        self.assertEqual(code, 0, err)
        self.assertEqual(recs, [{"source": "empleoconecta", "country": "HN", "ledger_id": "empleoconecta:17798", "id": "17798",
                                 "url": "https://empleoconecta.hn/advert-17798/", "title": "Técnico mecánico – tornero",
                                 "employer": "Honduras Dominicana International (Steel)", "places": ["San Pedro Sula", "Danlí"],
                                 "posted": "2026-12-07", "closes": None}])

    def test_only_the_six_fields_are_asked_and_never_the_accounts(self):
        self.run_list([[post(i) for i in range(1, 101)], [post(200)]])
        self.assertEqual(self.sent, [
            "https://empleoconecta.hn/wp-json/wp/v2/categories?per_page=100&_fields=id,name"] + [
            f"https://empleoconecta.hn/wp-json/wp/v2/posts?per_page=100&page={n}&orderby=date&order=desc"
            "&_fields=id,date,link,title.rendered,categories,yoast_head_json.author" for n in (1, 2)])
        self.assertFalse([u for u in self.sent if "/users" in u or "_embed" in u or "_fields=" not in u])

    def test_the_walk_stops_at_the_first_advert_too_old_and_one_of_sixty_days_leaves(self):
        code, recs, err = self.run_list([[post(3), post(2, "2026-10-11"), post(1, "2026-10-10")] + [post(0, "2024-06-03")] * 97, [post(9)]], total=646)
        self.assertEqual((code, [r["id"] for r in recs], len(self.sent)), (0, ["3", "2"], 2), err)
        self.assertIn("**2 emitted**, newest first, from 3 post(s) read over 1 page(s); the site states 646", err)
        self.assertIn("stopped at the first advert posted more than 60 days ago", err)

    def test_without_an_age_limit_the_whole_list_is_walked(self):
        code, recs, err = self.run_list([[post(i, "2024-06-03") for i in range(1, 101)], [post(200, "2024-06-02")]], max_age=0)
        self.assertEqual((code, len(recs)), (0, 101), err)
        self.assertIn("every post read was emitted", err)

    def test_the_board_is_not_an_employer(self):
        _c, recs, err = self.run_list([[post(1, author="Empleo Conecta"), post(2)]])
        self.assertEqual([r["employer"] for r in recs], [None, "Honduras Dominicana International (Steel)"])
        self.assertIn("1 posted by the board itself, without the employer's name", err)

    def test_an_answer_that_is_not_the_posts_is_a_misreading(self):
        for bad in ((200, "<html></html>", None), (200, "[]", 0), (200, '{"code":"x"}', None), (200, "[1]", None), (403, "", None), (None, "", None)):
            code, recs, err = self.run_list([bad])
            self.assertEqual((code, recs), (6, []), err)
            self.assertIn("A misreading, not an empty board", err)
        code, recs, err = self.run_list([[post(i) for i in range(1, 101)], (500, "", None)], total=150)
        self.assertEqual((code, len(recs)), (6, 100))
        self.assertIn("Pages 1 to 1 were read", err)

    def test_towns_not_read_a_broken_post_and_a_short_list_are_partial_runs(self):
        code, recs, err = self.run_list([[post(1)]], towns=(500, "", None))
        self.assertEqual((code, recs[0]["places"]), (6, []), err)
        self.assertIn("the names of the towns were not read", err)
        for broken in (post(2, title=""), post(2, date=""), dict(post(2), link="https://example.org/x/"), dict(post(2), title=None), dict(post(2), id=None)):
            code, recs, err = self.run_list([[post(1), broken]])
            self.assertEqual((code, len(recs)), (6, 1), err)
            self.assertIn("1 without an id, a date, a title or an address", err)
        code, _recs, err = self.run_list([[post(1)]], total=5)
        self.assertEqual(code, 6)
        self.assertIn("4 post(s) were not read", err)

    def test_a_repeat_leaves_once_and_a_contact_is_struck_and_declared(self):
        _c, recs, err = self.run_list([[post(1, title="Cajero, llamar 9555-0000 o proba@example.hn"), post(1), post(2, title="Vendedor 2026-2027")]])   # SYNTHETIC
        self.assertEqual([(r["title"], r.get("withheld_fields"), r.get("contacts_withheld")) for r in recs], [
            ("Cajero, llamar [telephone withheld] o [e-mail withheld]", ["title:e-mail", "title:telephone"], True), ("Vendedor 2026-2027", None, None)])
        self.assertIn("1 repeat(s)", err)

    def test_a_limit_is_printed_as_a_stop(self):
        code, recs, err = self.run_list([[post(1), post(2)]], total=646, limit=1)
        self.assertEqual((code, len(recs)), (0, 1), err)
        self.assertIn("Stopped by --limit 1", err)

    def test_the_rules_are_asked_on_the_exact_address_and_a_refusal_lets_nothing_leave(self):
        for rules, exit_code in ((False, 7), (None, 8)):
            mod = self._mod(rules)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(mod.TOWNS)
            self.assertEqual((e.exception.code, self.left), (exit_code, []))
            self.assertEqual(self.asked, [("empleoconecta.hn", "/wp-json/wp/v2/categories?per_page=100&_fields=id,name", ("claude-user",))])


if __name__ == "__main__":
    unittest.main()
