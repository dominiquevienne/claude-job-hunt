import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import narodne_novine as P  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
POSTED = datetime.date(2026, 12, 9)
BANNER = "STRANICA 4 – BROJ 142 SRIJEDA, 9. PROSINCA 2026."
# Wording of issue 142/2026, VERBATIM where quoted; a person's name is replaced by an invented one.
MAJUR = ["Na temelju članaka 17. i 19. Zakona o služ -", "benicima (Narodne novine broj 86/08), pročelnica Jedinstvenog", "upravnog odjela Općine Majur raspisuje",
         "JAVNI NATJEČAJ", "za prijam namještenika u službu, na radno mjesto", "– tehničar za održavanje; 1 izvršitelj/ica.",
         "Prijave se podnose u roku od 8 dana od objave javnog natječaja u Narodnim novinama.", "Urbroj: 2176-1 od 4. XII. 2026. (8674)"]
COURT = ["Na temelju članka 7. stavka 2. Uredbe (Narodne novine broj 124/2024), Općinski sud u Splitu objavljuje", "OBAVIJEST O JAVNOM", "NATJEČAJU",
         "Na mrežnim stranicama, u Centraliziranom sustavu za zapošljavanje", "(https://selekcija.gov.hr) 4. prosinca 2026. objavljen je javni",
         "natječaj za prijam u državnu službu, i to za radno mjesto: – spremač – 1 izvršitelj.", "Prijave se podnose u roku od 15 dana od objave javnog natječaja.", "(8771)"]


def flat(*lines):
    return " ".join(lines)


class OnlyTheVacanciesOfTheGazetteAreRead(unittest.TestCase):
    """#2250: the same PDF carries court notices that name private people."""

    def run_(self, held, today=TODAY, home=None, **k):
        asked = []

        def get(url):
            asked.append(url)
            if url.endswith(".hr/"):
                return 200, (home or "".join(f'<a href="https://narodne-novine.nn.hr/eli/oglasni/{i}/pdf">' for i in held)).encode(), {}
            got = held[url.split("/oglasni/")[1][:-4]]
            return (got, b"", {}) if isinstance(got, int) else (200, b"%PDF" + url.encode(), {})

        def pages(raw):
            return held[raw.decode().split("/oglasni/")[1][:-4]]
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                P.cmd_list(argparse.Namespace(**{"issues": 6, "issue": None, "word": None, **k}), get=get, today=today, pages=pages)
            except SystemExit as e:
                rc = e.code
        return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), rc, asked

    def issue(self, *notices, end=("SUDSKI OGLASI", "Ana Horvat, OIB 12345678901, poziva se na ročište (9001)")):
        return [["naslovnica"], [BANNER, "NATJEČAJI ZA", "RADNA MJESTA"] + [l for n in notices for l in n], [BANNER] + list(end)]

    def test_the_record(self):
        rows, line, rc, asked = self.run_({"2026/142": self.issue(MAJUR)})
        self.assertEqual((rows, rc), ([{
            "source": "narodne_novine", "country": "HR", "ledger_id": "narodne_novine:2026-8674", "id": "2026-8674",
            "url": "https://narodne-novine.nn.hr/eli/oglasni/2026/142/pdf#page=2", "title": "za prijam namještenika u službu, na radno mjesto – tehničar za održavanje",
            "issued_by": "Jedinstvenog upravnog odjela Općine Majur", "kind": "competition", "issue": "2026/142", "page": 2, "posted": "2026-12-09",
            "closes": "2026-12-17", "withheld_fields": []}], 0))
        self.assertEqual(asked, ["https://narodne-novine.nn.hr/", "https://narodne-novine.nn.hr/eli/oglasni/2026/142/pdf"])

    def test_nothing_after_the_vacancies_is_read_and_an_unknown_end_gives_nothing(self):
        rows, line, rc, _ = self.run_({"2026/142": self.issue(MAJUR)})
        self.assertNotIn("Horvat", json.dumps(rows, ensure_ascii=False) + line)
        self.assertIn("of 1 notices read", line)
        rows, line, rc, _ = self.run_({"2026/142": self.issue(MAJUR, end=("NOVA RUBRIKA", "Ana Horvat raspisuje NATJEČAJ za sve. (9001)"))})
        self.assertEqual((rows, rc), ([], P.EXIT_PARTIAL))
        self.assertIn("the end of the vacancies was not recognised, so nothing of it is given", line)

    def test_the_name_of_a_person_never_leaves(self):
        for s in ("v. d. ravnateljica Ana Horvat, dipl. def. soc. pedagog", "Ana Horvat, dipl. iur., koja po ovlasti gradonačelnika obavlja poslove pročelnice Gradskog ureda",
                  "ravnateljica Ana Horvat", "pročelnik", "Ana Horvat", "Ana Horvat, ravnateljica Doma za starije", "ravnatelj Ivan Horvat, dr. med.", "Na temelju članka 23. Statuta Zavoda ravnatelj"):
            self.assertIsNone(P.issuer(s), s)
        for s, b in (("ravnateljica Središnjeg registra osiguranika, Zagreb, Gajeva 5,", "Središnjeg registra osiguranika, Zagreb, Gajeva 5"),
                     ("(Narodne novine broj 124/24), Ministarstvo unutarnjih poslova", "Ministarstvo unutarnjih poslova"),
                     ("30. studenoga 2026. godine, Upravno vijeće Doma zdravlja", "Upravno vijeće Doma zdravlja"),
                     ("Županijski sud u Zagrebu", "Županijski sud u Zagrebu"), ("Ured predsjednika Republike Hrvatske", "Ured predsjednika Republike Hrvatske"),
                     ("Turistička zajednica Zadarske županije", "Turistička zajednica Zadarske županije"), ("župan Zadarske županije", None),
                     ("Zavod za prostorno uređenje, OIB: 12345678901", "Zavod za prostorno uređenje")):
            self.assertEqual(P.issuer(s), b)

    def test_the_state_portal_counts_from_its_own_day(self):
        rows, line, *_ = self.run_({"2026/142": self.issue(COURT)})
        self.assertEqual([(r["kind"], r["issued_by"], r["title"], r["closes"]) for r in rows],
                         [("state-portal", "Općinski sud u Splitu", "za prijam u državnu službu, i to za radno mjesto: – spremač – 1 izvršitelj", "2026-12-19")])
        self.assertIn("Of them 1 only point to the State portal", line)

    def test_cancelled_corrected_and_internal_are_counted_and_never_emitted(self):
        N = lambda n, *l: list(l) + [f"({n})"]
        rows, line, rc, _ = self.run_({"2026/142": self.issue(
            N(1, "Školski odbor donosi ODLUKU O PONIŠTENJU NATJEČAJA za imenovanje ravnatelja škole, uz obrazloženje koje je objavljeno na mrežnoj stranici škole i na oglasnoj ploči."),
            N(2, "Školski odbor donosi ODLUKU kojom se poništava natječaj za radno mjesto ravnatelja."),
            N(3, "Dom raspisuje ISPRAVAK JAVNOG NATJEČAJA za izbor."), N(4, "Sud objavljuje OBAVIJEST O INTERNOM OGLASU za prijam (https://selekcija.gov.hr)."),
            N(5, "Nešto posve drugo bez glagola i bez naslova."), MAJUR)})
        self.assertEqual([r["id"] for r in rows], ["2026-8674"])
        for s in ("1 open to civil servants only", "2 cancellation(s)", "1 correction(s)", "1 notice(s) unreadable"):
            self.assertIn(s, line)
        self.assertEqual(rc, P.EXIT_PARTIAL)

    def test_the_days_are_those_of_the_application_not_of_the_answer(self):
        base = "Dom za starije raspisuje NATJEČAJ za izbor kuhara. "
        for s, d in (("Rok je 8 dana od objave natječaja.", "2026-12-17"), ("u roku od petnaest (15) dana od dana objave", "2026-12-24"), ("u roku 8 dana od njihove objave", "2026-12-17"),
                     ("Kandidati će biti obaviješteni u roku od 45 dana od isteka roka za podnošenje prijava.", None), ("ispit u roku od godine dana od početka rada", None)):
            self.assertEqual(P.read(base + s, POSTED)["closes"], d, s)

    def test_a_notice_past_its_day_is_counted_and_an_undated_one_is_said(self):
        undated = ["Dom za starije raspisuje NATJEČAJ za izbor kuhara. (8600)"]
        rows, line, *_ = self.run_({"2026/142": self.issue(MAJUR, undated)}, today=datetime.date(2026, 12, 18))
        self.assertEqual([(r["id"], r["closes"]) for r in rows], [("2026-8600", None)])
        self.assertIn("1 past their last day", line)
        self.assertIn("1 give no closing day", line)
        self.assertEqual(len(self.run_({"2026/142": self.issue(MAJUR)}, today=datetime.date(2026, 12, 17))[0]), 1)

    def test_an_issue_without_vacancies_is_a_zero_and_a_failed_one_is_not(self):
        rows, line, rc, _ = self.run_({"2026/141": [[BANNER, "SUDSKI OGLASI", "x"]]})
        self.assertEqual((rows, rc), ([], 0))
        self.assertIn("Without vacancies: 2026/141", line)
        for bad in (503, [[BANNER, "x"]], [["x"]]):
            _, line, rc, _ = self.run_({"2026/142": self.issue(MAJUR), "2026/141": bad})
            self.assertEqual(rc, P.EXIT_PARTIAL, bad)
            self.assertIn("UNREAD: 2026/141", line)

    def test_the_latest_issues_are_taken_across_a_new_year_and_an_old_one_is_not_read(self):
        home = "".join(f'<a href="/eli/oglasni/{i}/pdf">' for i in ("2026/9", "2026/142", "2027/1", "2025/143"))
        got = {"2027/1": self.issue(MAJUR), "2026/142": self.issue(COURT), "2026/9": 200}
        self.assertEqual([u.split("oglasni/")[1] for u in self.run_(got, home=home, issues=2)[3][1:]], ["2027/1/pdf", "2026/142/pdf"])
        undated = self.issue(["Dom za starije raspisuje NATJEČAJ za izbor kuhara. (8600)"])
        self.assertEqual([len(self.run_({"2026/142": undated}, today=datetime.date(2027, 1, d))[0]) for d in (8, 9)], [1, 0])

    def test_the_end_of_the_notice_before_is_not_a_notice(self):
        _, line, rc, _ = self.run_({"2026/142": self.issue(["Klasa: 112-01/26-01/63", "Urbroj: 2178-17-1-26-1 od 30. XI. 2026.", "(8584)"], MAJUR)})
        self.assertEqual(rc, 0)
        self.assertIn("of 1 notices read", line)

    def test_arguments(self):
        for k in ({"issues": 0}, {"issues": 11}, {"issue": "142"}):
            self.assertEqual(self.run_({}, **k)[2:], (P.EXIT_BROKEN, []))
        self.assertEqual(self.run_({"2026/142": self.issue(MAJUR)}, issue="2026/142")[3], ["https://narodne-novine.nn.hr/eli/oglasni/2026/142/pdf"])
        self.assertEqual(self.run_({"2026/142": self.issue(MAJUR, COURT)}, word="splitu")[0][0]["id"], "2026-8771")
        self.assertEqual(self.run_({}, home="<html></html>")[2], P.EXIT_PARTIAL)

    def test_three_columns_are_read_one_after_the_other_whatever_the_margin(self):
        for left in (50.3, 32.1):
            runs = [(720.0, left, "BANNER", 9, 40.0)]
            for col in range(3):
                for k in range(13):
                    runs += [(680.0 - k * 10, left + col * 172.7, f"c{col}", 9, 10.0), (680.0 - k * 10, left + col * 172.7 + 14, f"l{k}", 9, 10.0)]
            self.assertEqual(P.columns(runs), ["BANNER"] + [f"c{c} l{k}" for c in range(3) for k in range(13)])

    def test_words_cut_at_the_end_of_a_line_are_joined(self):
        self.assertEqual(P.join(["Zakona o služ -", "benicima, PO -", "DUZETNIŠTVO Novigrad –", "Cittanova"]), "Zakona o službenicima, PODUZETNIŠTVO Novigrad – Cittanova")


if __name__ == "__main__":
    unittest.main()
