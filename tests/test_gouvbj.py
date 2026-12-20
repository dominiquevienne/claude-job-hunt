"""gouvbj.py reads the job items of the Benin government's «Opportunités» page, from one GET (#2575).

Measured LIVE 2026-12-20: `/opportunites/` carried 60 `<article>` items on one page (47 «Offres d'emploi»,
13 «Marchés publics»), every job item closed, the newest on 18 Nov 2026 à 12:00. The items below are
INVENTED on that markup: no title or id is copied.
"""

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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

LIST = "https://www.gouv.bj/opportunites/"
NOW = datetime.datetime(2026, 12, 20, 12, 0, tzinfo=datetime.timezone.utc)


def item(n, cat="Offres d&#039;emploi", kind="CDD", title="Recrutement d&#039;un comptable", close="10 Jan 2027 à 17:00"):
    href = f"https://www.gouv.bj/opportunite/{n}/recrutement-exemple-{n}/"
    return (f'<article class="flex row bg-gray news relative third-30 vt-25 "><div class="w100 relative flex col ">'
            f'<div class="w100 p-alt-2 bg-gray flex row middle left"><span class="upper success-alt medium">{cat}</span>'
            f'<i class="circle bg-black padding-4 hz-10"></i><span class="upper success medium">{kind}</span></div>'
            f'<div class="flex col left bg-white"><h3 class="p black medium lh-2x"><a href="{href}">{title}</a></h3>'
            f'<p class="p-alt-2 h100 top-5 bottom-15 ">Un résumé SENTINELLE-RESUME de l\'avis.</p>'
            f'<div class="flex col left space w100 top-15 "><div class="flex row p-alt bottom-15"><span class="upper p-alt-2">Clôture : </span>'
            f'<span class="error semibold left-5">{close}</span></div><a href="{href}" class="flex row">En savoir plus</a></div></div></div></article>')


def page(*items_):
    return 200, "<html><body><h1>Opportunités</h1>" + "".join(items_) + "</body></html>"


class GouvBj(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2575_gouvbj", os.path.join(SCRIPTS, "gouvbj.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, resp, now=NOW, limit=None):
        asked = []

        def get(url):
            asked.append(url)
            return resp
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get=get, now=now)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(line) for line in out.getvalue().splitlines() if line.strip()], err.getvalue(), asked

    def test_one_get_and_only_job_items(self):
        m = self._m()
        rc, rows, err, asked = self._run(m, page(item(3), item(2, cat="Marchés publics", kind="DRP"), item(1, kind="Avis général")))
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST])
        self.assertEqual([(r["id"], r["type"]) for r in rows], [("3", "CDD"), ("1", "Avis général")])
        self.assertIn("3 item(s) on the page: 2 «Offres d'emploi», 1 other (never emitted). **2 open**, 0 closed, 0 unread", err)

    def test_a_record_and_its_closing_time_in_utc(self):
        m = self._m()
        r = self._run(m, page(item(7)))[1][0]
        self.assertEqual(r, {"source": "gouvbj", "country": "BJ", "ledger_id": "gouvbj:7", "id": "7",
                             "url": "https://www.gouv.bj/opportunite/7/recrutement-exemple-7/",
                             "title": "Recrutement d'un comptable", "employer": None, "type": "CDD",
                             "closes": "2027-01-10T16:00:00Z", "closes_as_shown": "10 Jan 2027 à 17:00"})
        self.assertNotIn("SENTINELLE", json.dumps(r))

    def test_closed_items_are_counted_and_a_zero_is_said_with_the_newest_date(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, page(item(3, close="18 Nov 2026 à 12:00"), item(2, close="06 Nov 2026 à 17:00")))
        self.assertIsNone(rc, err)
        self.assertEqual(rows, [])
        self.assertIn("**0 open**, 2 closed", err)
        self.assertIn("the newest job item closes 18 Nov 2026 à 12:00", err)
        self.assertIn("zero open", err)

    def test_the_closing_minute_is_benin_time(self):
        m = self._m()
        at = datetime.datetime(2026, 12, 20, 11, 30, tzinfo=datetime.timezone.utc)   # 12:30 in Cotonou
        rows = self._run(m, page(item(1, close="20 Dec 2026 à 12:00"), item(2, close="20 Dec 2026 à 12:31")), now=at)[1]
        self.assertEqual([r["id"] for r in rows], ["2"])

    def test_an_item_closing_this_very_minute_is_still_open(self):
        m = self._m()
        at = datetime.datetime(2026, 12, 20, 11, 0, tzinfo=datetime.timezone.utc)   # 12:00 in Cotonou
        rows = self._run(m, page(item(1, close="20 Dec 2026 à 12:00")), now=at)[1]
        self.assertEqual([r["id"] for r in rows], ["1"])

    def test_closing_dates(self):
        m = self._m()
        self.assertEqual(m.closing("07 Aug 2026 à 17:00").isoformat(), "2026-08-07T17:00:00+01:00")
        self.assertEqual(m.closing("1 déc. 2026 à 09:05").month, 12)
        self.assertIsNone(m.closing("31 Feb 2027 à 10:00"))
        self.assertIsNone(m.closing("bientôt"))
        self.assertIsNone(m.closing("10 Foo 2027 à 10:00"))

    def test_an_unreadable_job_item_is_partial(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, page(item(3), item(2, close="à préciser"), item(1, cat="Marchés publics", close="?")))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in rows], ["3"])
        self.assertIn("1 unread", err)
        rc, rows, err, _ = self._run(m, page(item(3), item(2, title=" ")))
        self.assertEqual((rc, [r["id"] for r in rows]), (m.EXIT_PARTIAL, ["3"]))

    def test_a_page_without_items_or_refused_is_broken(self):
        m = self._m()
        self.assertEqual(self._run(m, (200, "<html>maintenance</html>"))[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, (503, ""))[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, (403, page(item(1))[1]))[0], m.EXIT_BROKEN)

    def test_limit_prints_fewer_and_counts_all(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, page(item(3), item(2)), limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("**2 open**", err)

    def test_only_the_opportunities_page_is_ever_sent(self):
        m = self._m()
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://www.gouv.bj/opportunite/193/x/", "https://www.gouv.bj/", "https://www.gouv.bj/opportunites/1",
                    "http://www.gouv.bj/opportunites/", "https://gouv.bj/opportunites/"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)

    def test_a_refused_path_is_never_asked(self):
        m = self._m()
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(LIST)
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)


if __name__ == "__main__":
    unittest.main()
