"""beta.py reads BETA Conseils' two recruitment lists, one server-rendered page each (#2569).

Measured LIVE 2026-12-20: `/beta/liste_offres/1` carried 31 cards and `/2` 5, no pager. A card links
`/beta/offre/<slug>/<id>` or `/beta/annonces_specials/<id>`. The cards below are INVENTED on that shape:
no title, id or employer is copied.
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

L1, L2 = "https://beta.mr/beta/liste_offres/1", "https://beta.mr/beta/liste_offres/2"
TODAY = datetime.date(2026, 12, 20)


def card(jid, title="Un Comptable", employer="Société Exemple", deadline="25 décembre 2026", place="Nouakchott", special=False):
    href = f"https://beta.mr/beta/annonces_specials/{jid}" if special else f"https://beta.mr/beta/offre/un-poste-exemple/{jid}"
    return (f'<div class="col-sm-12 col-md-6" style="margin-bottom:10px"> <div class="card post-card pb-1" style="height: 100%" >'
            f' <div class="card-body"> <div class="card-badge" > Offres d&#039;emploi </div> <img class="imgAnn" src="x.png">'
            f' <a href="{href}" class="titleAnn font-weight-bold"> <div class="post-card-content sizeBd align-self-center">{employer} </div>'
            f' <div class="post-card-heading text-beta mb-1 sizeBd"> <p>{title}&nbsp;</p></div>'
            f' <div class="post-card-limit small " > <span class="text-danger"> <i class="far fa-clock"></i> {deadline} </span>'
            f' <span class="ml-2"> <i class="fas fa-map-marker-alt"></i> {place} </span></div></a></div></div></div>')


def page(*cards_):
    return 200, '<html><body><h1 class="h3">Offres</h1><div class="row">' + "".join(cards_) + "</div><footer>© Beta</footer></body></html>"


class Beta(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2569_beta", os.path.join(SCRIPTS, "beta.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, limit=None):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get=get, today=TODAY)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(line) for line in out.getvalue().splitlines() if line.strip()], err.getvalue(), asked

    def test_the_two_lists_and_nothing_else(self):
        m = self._m()
        rc, rows, err, asked = self._run(m, {L1: page(card("11"), card("12", special=True)), L2: page(card("21"))})
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [L1, L2])
        self.assertEqual([(r["id"], r["consultancy"]) for r in rows], [("11", False), ("12", False), ("21", True)])
        self.assertIn("**3 open**", err)

    def test_a_record_as_the_card_shows_it(self):
        m = self._m()
        r = self._run(m, {L1: page(card("11")), L2: page(card("21"))})[1][0]
        self.assertEqual(r, {"source": "beta", "country": "MR", "ledger_id": "beta:11", "id": "11",
                             "url": "https://beta.mr/beta/offre/un-poste-exemple/11", "title": "Un Comptable",
                             "employer": "Société Exemple", "place": "Nouakchott", "closes": "2026-12-25",
                             "deadline_as_shown": "25 décembre 2026", "consultancy": False})

    def test_a_special_advert_keeps_its_own_address(self):
        m = self._m()
        r = self._run(m, {L1: page(card("12", special=True)), L2: page(card("21"))})[1][0]
        self.assertEqual(r["url"], "https://beta.mr/beta/annonces_specials/12")

    def test_a_past_deadline_is_counted_not_emitted_and_today_is_open(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {L1: page(card("11", deadline="19 décembre 2026"), card("12", deadline="20 décembre 2026")),
                                         L2: page(card("21", deadline="4 janvier 2027"))})
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in rows], ["12", "21"])
        self.assertIn("1 past their own deadline", err)

    def test_french_dates(self):
        m = self._m()
        self.assertEqual([m.french_date(s) for s in ("1er février 2027", "31 août 2026", "3 Décembre 2026", "31 février 2027", "demain")],
                         ["2027-02-01", "2026-08-31", "2026-12-03", None, None])

    def test_an_unreadable_card_or_a_pager_is_partial(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {L1: page(card("11"), card("12", deadline="bientôt")), L2: page(card("21"))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in rows], ["11", "21"])
        self.assertIn("1 card(s) with no readable id, title or deadline", err)
        code, body = page(card("11"))
        rc, rows, err, _ = self._run(m, {L1: (code, body + '<a href="https://beta.mr/beta/liste_offres/1?page=2">2</a>'), L2: page(card("21"))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("now writes a pager", err)

    def test_a_card_without_title_is_unread(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {L1: page(card("11", title=" ")), L2: page(card("21"))})
        self.assertEqual((rc, [r["id"] for r in rows]), (m.EXIT_PARTIAL, ["21"]))

    def test_a_list_without_cards_or_refused_is_broken(self):
        m = self._m()
        self.assertEqual(self._run(m, {L1: (200, "<html>maintenance</html>"), L2: page(card("21"))})[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, {L1: (503, ""), L2: page(card("21"))})[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, {L1: (403, page(card("11"))[1]), L2: page(card("21"))})[0], m.EXIT_BROKEN)

    def test_the_same_id_on_both_lists_is_emitted_once(self):
        m = self._m()
        rows = self._run(m, {L1: page(card("11")), L2: page(card("11"), card("21"))})[1]
        self.assertEqual([r["id"] for r in rows], ["11", "21"])

    def test_limit_prints_fewer_and_counts_all(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {L1: page(card("11"), card("12")), L2: page(card("21"))}, limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("**3 open**", err)

    def test_only_the_two_lists_are_ever_sent(self):
        m = self._m()
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://beta.mr/beta/liste_offres/3", "https://beta.mr/beta/offre/x/11", "https://beta.mr/",
                    "http://beta.mr/beta/liste_offres/1", "https://www.beta.mr/beta/liste_offres/1"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)

    def test_a_refused_path_is_never_asked(self):
        m = self._m()
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(L1)
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)


if __name__ == "__main__":
    unittest.main()
