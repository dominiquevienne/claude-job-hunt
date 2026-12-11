"""`_open.py`: the one rule that says whether an advert is emitted (#2168, #2169). No network.

Mutated (`-B`, on a copy): `<` read as `<=` on the closing date -> the closing case; `>` read as `>=` on the age ->
the age case; a future closing date no longer protecting an old advert -> the future case; `closed=True` ignored ->
the word case; the test of `max_age` removed before the age -> the no-limit case."""
import _offline  # noqa: F401 — first: no test leaves the machine

import datetime
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import _open  # noqa: E402

TODAY = datetime.date(2026, 12, 10)


class AnAdvertIsEmittedOnlyWhileItMayBeOpen(unittest.TestCase):
    def keep(self, *a, max_age=60, **k):
        o = _open.Open(TODAY, max_age=max_age)
        return o.keep(*a, **k), (o.kept, o.closed, o.old, o.undated)

    def test_closing_today_is_open_and_closing_yesterday_is_closed(self):
        self.assertEqual(self.keep("2026-12-10"), (True, (1, 0, 0, 0)))
        self.assertEqual(self.keep("2026-12-09"), (False, (0, 1, 0, 0)))

    def test_without_a_closing_date_sixty_days_are_kept_and_sixty_one_are_not(self):
        self.assertEqual(self.keep(None, "2026-10-11"), (True, (1, 0, 0, 0)))
        self.assertEqual(self.keep(None, "2026-10-10"), (False, (0, 0, 1, 0)))

    def test_a_future_closing_date_keeps_an_advert_of_any_age(self):
        self.assertEqual(self.keep("2027-01-01", "2020-01-01"), (True, (1, 0, 0, 0)))

    def test_the_page_s_own_word_closes_it_whatever_the_dates(self):
        self.assertEqual(self.keep("2027-01-01", "2026-12-09", closed=True), (False, (0, 1, 0, 0)))

    def test_no_age_limit_under_none_or_zero(self):
        for m in (None, 0):
            self.assertEqual(self.keep(None, "2013-06-03", max_age=m), (True, (1, 0, 0, 0)))
            self.assertIn("no age limit", _open.Open(TODAY, max_age=m).said())
            self.assertFalse(self.keep("2026-12-09", "2026-12-01", max_age=m)[0])

    def test_a_date_that_does_not_read_is_absent_and_raises_nothing(self):
        for v in (None, "", "soon", "2026-13-45", "10/12/2026", 20261210, [], {}):
            self.assertEqual(self.keep(v, v), (True, (1, 0, 0, 1)), v)

    def test_dates_datetimes_and_strings_with_an_hour_read_alike(self):
        for v in (datetime.date(2026, 12, 9), datetime.datetime(2026, 12, 9, 23, 59), "2026-12-09T23:59:59-03:00", "2026-12-09 10:00"):
            self.assertFalse(self.keep(v)[0], v)

    def test_today_is_required_and_the_sentence_gives_every_count(self):
        with self.assertRaises(TypeError):
            _open.Open()
        with self.assertRaises(ValueError):
            _open.Open("soon")
        o = _open.Open(TODAY)
        for c, p in (("2026-01-01", None), (None, "2026-01-01"), (None, None)):
            o.keep(c, p)
        self.assertEqual(o.said(), "set aside, not emitted: 1 closed by the advert's own date or word, 1 with no closing date and "
                                   "posted more than 60 days ago (`--max-age`); 1 emitted with neither date.")

    def test_nothing_open_is_said_only_when_adverts_were_read(self):
        self.assertNotIn("0 open today", _open.Open(TODAY).said())          # nothing read: a silent zero stays a failure
        for c, p, end in (("2026-01-01", None, "."), (None, "2026-01-02", ", the newest posted 2026-01-02.")):
            o = _open.Open(TODAY)
            o.keep(c, p)
            self.assertTrue(o.said().endswith(" 0 open today among the 1 read" + end), o.said())
            o.keep("2025-01-01", "2025-06-01" if p else None)      # an older one read later is not the newest
            self.assertTrue(o.said().endswith(" 0 open today among the 2 read" + end), o.said())
            o.keep("2025-01-01", "2026-03-04")                     # a more recent one read last is
            self.assertIn("the newest posted 2026-03-04.", o.said())
            o.keep("2027-01-01")
            self.assertNotIn("0 open today", o.said())


if __name__ == "__main__":
    unittest.main()
