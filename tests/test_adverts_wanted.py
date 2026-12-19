"""`_adverts.fold()` and `wanted()` (#2481): a query in any script matches, and a query that folds
to nothing is an error, never a filter that rejects every advert in silence."""

import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import io
import os
import sys
import types
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _adverts  # noqa: E402
import lebakonect  # noqa: E402


class EveryScriptMatches(unittest.TestCase):
    def test_hangul(self):
        self.assertTrue(_adverts.wanted("2026년 제2회 기간제 상시계약집배원 채용 공고", ["집배원 채용"]))
        self.assertFalse(_adverts.wanted("국립민속박물관 공무직(조경·방재·미화) 채용 공고", ["집배원 채용"]))

    def test_cyrillic(self):
        self.assertTrue(_adverts.wanted("Главный Бухгалтер (Москва)", ["бухгалтер"]))
        self.assertFalse(_adverts.wanted("Водитель погрузчика", ["бухгалтер"]))

    def test_arabic(self):
        self.assertTrue(_adverts.wanted("مطلوب محاسب مالي في عمّان", ["محاسب"]))
        self.assertFalse(_adverts.wanted("مطلوب مهندس مدني", ["محاسب"]))

    def test_an_address_written_in_percent_escapes_meets_its_query(self):
        """`walk()` filters on the advert's address, where a Hangul word travels percent-encoded."""
        url = "https://h.example/job/%EC%A7%91%EB%B0%B0%EC%9B%90-%EC%B1%84%EC%9A%A9/123"
        self.assertTrue(_adverts.wanted(url, ["집배원"]))
        self.assertFalse(_adverts.wanted(url, ["조리원"]))

    def test_a_hangul_syllable_stays_one_syllable(self):
        self.assertEqual(_adverts.fold("집배원"), "집배원")

    def test_every_word_of_the_query_is_needed(self):
        self.assertFalse(_adverts.wanted("기간제 집배원 공고", ["집배원 채용"]))


class TheLatinCasesStay(unittest.TestCase):
    def test_a_written_name_meets_its_address(self):
        self.assertEqual(_adverts.fold("Pflegefachfrau Zürich"), _adverts.fold("pflegefachfrau-zuerich"))
        self.assertTrue(_adverts.wanted("https://h.example/stelle/pflegefachfrau-zuerich-123", ["Pflegefachfrau Zürich"]))

    def test_diacritics_and_case_fold(self):
        self.assertEqual(_adverts.fold("Crème BRÛLÉE"), "creme brulee")

    def test_latin_letters_nfd_does_not_decompose_meet_their_plain_spelling(self):
        """Before #2481 «ł» was erased, so «łódź» folded to «odz» and met «lodz» by accident."""
        self.assertEqual(_adverts.fold("Łódź Tromsø Đakovo"), "lodz tromso dakovo")
        self.assertTrue(_adverts.wanted("https://h.example/praca/lodz/kierowca", ["Łódź"]))

    def test_an_underscore_separates_words(self):
        self.assertEqual(_adverts.fold("snake_case"), "snake case")

    def test_no_query_keeps_everything(self):
        self.assertTrue(_adverts.wanted("anything", []))


class AnEmptyQueryIsAnError(unittest.TestCase):
    def test_a_query_of_punctuation_is_named(self):
        self.assertEqual(_adverts.empty_queries(["집배원", "--", "!!"]), ["--", "!!"])
        self.assertEqual(_adverts.empty_queries(["бухгалтер"]), [])

    def test_wanted_raises_rather_than_rejecting_in_silence(self):
        with self.assertRaises(ValueError) as e:
            _adverts.wanted("기간제 집배원", ["-"])
        self.assertIn("'-'", str(e.exception))

    def test_walk_dies_before_any_request(self):
        asked = []
        reader = _adverts.Reader("test", "h.example", own=2.0)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
            _adverts.walk(reader, [("1", "https://h.example/1")], lambda *x: None, queries=["…"],
                          get=lambda u: asked.append(u) or (200, ""))
        self.assertEqual((e.exception.code, asked), (_adverts.EXIT_BROKEN, []))
        self.assertIn("keeps no letter or digit", err.getvalue())

    def test_lebakonect_dies_before_its_one_request(self):
        asked = []
        a = types.SimpleNamespace(query=["***"], max_age=60, limit=None)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
            lebakonect.cmd_list(a, get=lambda u: asked.append(u) or (200, ""))
        self.assertEqual((e.exception.code, asked), (_adverts.EXIT_BROKEN, []))


if __name__ == "__main__":
    unittest.main()
