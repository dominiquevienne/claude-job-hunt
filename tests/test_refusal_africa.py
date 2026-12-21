"""Two adapters serve several cards, and only the card that is refused, or the one that is asked for, may answer (#2273).

No test here makes a request: the rules reader is replaced, and nothing goes past it.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import _refusal  # noqa: E402


def load(stem):
    spec = importlib.util.spec_from_file_location("_africa_" + stem, os.path.join(SCRIPTS, stem + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


THIRTEEN = ("africatalents", "angoemprego", "asako", "careerjunction", "careersmu", "emploisburkina", "goafrica", "greatugandajobs",
            "jobinrwanda", "jobsbotswana", "ntchito", "seychellesyp", "sociumjob")


class NoneOfTheThirteenLosesItsDeclaration(unittest.TestCase):
    def test_each_script_still_states_the_refusal_it_was_given(self):
        for stem in THIRTEEN:
            with self.subTest(stem):
                r = getattr(load(stem), "REFUSED", {})
                self.assertEqual((r.get("by"), r.get("read")), ("terms", "2026-12-10"))


class OneCardAnswersForItself(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        _refusal._said.clear()
        self.addCleanup(_refusal._said.clear)
        self.yes = set()
        _refusal.board_value = lambda b, k: ("true" if b in self.yes and k == "terms_acknowledged" else None, f"boards.{b}.{k} in /w/config.yml")

    def gate(self, m, url):
        """`(exit code or None, stderr, whether the rules were asked)`"""
        asked, err = [], io.StringIO()
        m.robots_allowed = lambda *a, **k: asked.append(a) or {"allowed": True, "certain": True, "reason": ""}
        try:
            with contextlib.redirect_stderr(err):
                m.gate(url)
        except SystemExit as e:
            return e.code, err.getvalue(), bool(asked)
        return None, err.getvalue(), bool(asked)

    def test_goafrica_asks_for_the_card_of_the_country_and_one_answer_opens_one_country(self):
        m = load("goafrica")
        cards = {cc: "goafricaonline" + ("" if cc == "ga" else "-" + cc) for cc in m.COUNTRIES}
        self.assertEqual(sorted(m.REFUSED["boards"].values()), sorted(cards.values()), "a country the adapter reads has no card in the refusal")
        self.yes = {"goafricaonline-ne"}
        for cc, card in cards.items():
            with self.subTest(cc):
                code, err, asked = self.gate(m, f"https://www.goafricaonline.com/{cc}/emploi?p=1")
                self.assertEqual((code, asked), (None, True) if cc == "ne" else (7, False))
                self.assertIn(f"boards.{card}.terms_acknowledged", err)

    def test_the_thirteen_countries_are_one_line_of_the_warning(self):
        rows = [r for b, r in sorted(_refusal.declared().items()) if b.startswith("goafricaonline")]
        self.assertEqual(len(rows), 13)
        out = _refusal.warning(rows)
        self.assertIn("**13 board(s) are off", out)
        self.assertEqual(out.count("est strictement interdite"), 1)
        for r in rows:
            self.assertIn(f"`{r['board']}`", out)

    def test_goafrica_stops_on_an_address_of_no_known_country(self):
        for url in ("https://www.goafricaonline.com", "https://www.goafricaonline.com/", "https://www.goafricaonline.com/page/cgu", "https://goafricaonline.com/ne/emploi"):
            with self.subTest(url):
                self.assertEqual(self.gate(load("goafrica"), url)[::2], (7, False))

    def test_emploi_cf_and_ethiopiawork_each_stop_on_their_own_sentence(self):
        m = load("africatalents")
        french, english = "logiciels robot ou similaires", "Not to use bots or alike"
        for host, board, says, other in (("www.emploi.cf", "emploi-cf", french, english), ("emploi.cf", "emploi-cf", french, english),
                                         ("www.ethiopiawork.com", "ethiopiawork", english, french),
                                         ("ethiopiawork.com", "ethiopiawork", english, french)):
            with self.subTest(host):
                got, err, asked = self.gate(m, f"https://{host}/x")
                self.assertEqual((got, asked), (7, False))
                self.assertIn(f"boards.{board}.terms_acknowledged", err)
                self.assertIn(says, err)
                self.assertNotIn(other, err)


if __name__ == "__main__":
    unittest.main()
