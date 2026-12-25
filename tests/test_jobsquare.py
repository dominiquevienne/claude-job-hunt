"""`jobsquare.py` (#2809): invented list pages in the site's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
JOBS = "https://www.jobsquare.ma/jobs/"
LAAYOUNE = "https://www.jobsquare.ma/cities/emploi-laayoune/"


def load():
    spec = importlib.util.spec_from_file_location("_t_jobsquare", os.path.join(SCRIPTS, "jobsquare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: dt.date(2026, 12, 23)
    return mod


def card(i, place="Casablanca, Casablanca-Settat, Maroc", shown="23/12/2026", title=None):
    u = f"https://www.jobsquare.ma/job/{i}/poste-invente-{i}-casablanca/"
    return (f'<div class="sj-job-card" id="{i}"> <div class="sj-card-content"> <div class="sj-card-title"> <a href="{u}"> '
            f'{title or f"Poste Inventé {i} (H/F)"} </a> </div> <div class="sj-card-company"> <a href="{u}"> Société Inventée </a> '
            f'<span class="sj-sep">&middot;</span> {place} </div> <div class="sj-card-desc"> longue description </div> '
            f'<div class="sj-card-tags"> <span class="sj-card-tag sj-loc">{place}</span> '
            f'<span class="sj-card-tag sj-type">Temps plein</span> </div> </div> <div class="sj-card-right"> '
            f'<span class="sj-card-date"> {shown} </span> <a href="{u}" class="sj-card-btn"> Voir Plus </a> </div> </div> ')


def page(n, *cards, next_page=None):
    pager = f'<a href="?page={next_page}">{next_page}</a>' if next_page else ""
    return f"<h1>Offres d'emploi</h1> <p>{n} offres disponibles</p> " + "".join(cards) + pager


class ARun(unittest.TestCase):
    def run_list(self, pages, *args):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", *args])
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), rc, asked

    def test_the_pager_is_followed_while_linked_the_place_decides_the_country_and_old_cards_are_counted(self):
        p1 = page(4, card(1), card(2, "Laâyoune, Laâyoune-Sakia El Hamra, Maroc"), next_page=2)
        p2 = page(4, card(3, "Dakhla, Dakhla-Oued Ed-Dahab, Maroc", "01/10/2026"), card(4), card(1))
        recs, err, rc, asked = self.run_list({JOBS: (200, p1), JOBS + "?page=2": (200, p2)})
        self.assertEqual((rc, asked), (0, [JOBS, JOBS + "?page=2"]), err)
        self.assertEqual(recs[0], {"source": "jobsquare", "country": "MA", "ledger_id": "jobsquare:1", "id": "1",
                                   "url": "https://www.jobsquare.ma/job/1/poste-invente-1-casablanca/",
                                   "title": "Poste Inventé 1 (H/F)", "company": "Société Inventée",
                                   "location": "Casablanca, Casablanca-Settat, Maroc", "employment_type": "Temps plein",
                                   "posted": "2026-12-23"})
        self.assertEqual([(r["id"], r["country"]) for r in recs], [("1", "MA"), ("2", "EH"), ("3", "EH"), ("4", "MA")])
        self.assertIn("2 page(s), 4 distinct offer(s) read, the list states 4 — equal. 4 emitted (1 shown more than 60 "
                      "days ago, likely stale; 0 undated), 0 card(s) that do not read; 2 placed in Western Sahara (EH)", err)

    def test_a_city_page_is_its_own_list(self):
        recs, err, rc, asked = self.run_list({LAAYOUNE: (200, page(1, card(7, "Laâyoune, Laâyoune-Sakia El Hamra, Maroc")))},
                                             "--city", "laayoune")
        self.assertEqual((rc, asked, [r["country"] for r in recs]), (0, [LAAYOUNE], ["EH"]), err)

    def test_short_counts_failed_pages_unreadable_cards_and_missing_counts_are_partial(self):
        self.assertEqual(self.run_list({JOBS: (200, page(3, card(1), card(2)))})[2], 6)
        self.assertEqual(self.run_list({JOBS: (200, page(2, card(1), next_page=2))})[2], 6)
        bad = card(5).replace("/job/5/", "/job/6/")
        self.assertEqual(self.run_list({JOBS: (200, page(1, bad))})[2], 6)
        recs, err, rc, asked = self.run_list({JOBS: (200, "<p>rien</p>")})
        self.assertEqual((recs, rc, asked), ([], 6, [JOBS]))
        self.assertIn("INDETERMINATE", err)

    def test_nothing_but_the_named_lists_and_their_pager_is_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://www.jobsquare.ma/job/1/x/", "https://www.jobsquare.ma/", JOBS + "?keyword=x",
                    JOBS + "?page=2&searchID=1", "https://www.jobsquare.ma/cities/emploi-rabat/", "http://www.jobsquare.ma/jobs/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
