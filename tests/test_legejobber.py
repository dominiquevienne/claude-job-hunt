"""Legejobber (`legejobber.py`, #2151): its guard, in its own file (#2096)."""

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


class LegejobberReadsTheDeadlineOfThePageAndCountsPremisesApart(unittest.TestCase):
    """#2151. Specimens LIVE 2026-12-10 08:16Z, VERBATIM but for runs of spaces: the facts, the side cards and the
    JSON-LD of a job (57624) and of a locum request (59527). The contact card and the description are invented."""

    TODAY = datetime.date(2026, 12, 10)
    LINK = '<a href="/Annonse/?wid=57624">Aker Brygge Legesenter</a><br />\n\t\t'
    JOB = '<link href="https://www.legejobber.no/Annonse/?wid=57624" rel="canonical" />\n<h1>Aker Brygge Legesenter</h1>\n<div class="specialities">Allmennmedisin, Forskjellige stillinger, Hud- og veneriske sykdommer</div>\n<ul class="list-overview">\n <li>\n <span>Stillingstype</span><br />\n Fast stilling\n </li>\n <li>\n <span>Søknadsfrist</span><br />\n31. desember 2026\n </li>\n\n <li>\n <span>Start</span><br />\n 01. juni 2026\n </li>\n\n\n <li>\n <span>Stillingsprosent</span><br />\n 80%\n\n </li>\n </ul>\n<h5 class="card--info__title">Stillingskategori</h5>\n <div class="card--info__content">\n Allmennlege\n </div>\n </div>\n<h5 class="card--info__title">Arbeidsgiver</h5>\n <div class="card--info__content">\n <strong>Aker Brygge Legesenter AS</strong><br />\n </div>\n </div>\n<h5 class="card--info__title">Kontaktperson</h5>\n <div class="card--info__content">\n <div class="contact">\n <strong>Navn:</strong> Navn Navnesen<br />\n <strong>Tittel:</strong> Daglig leder <br />\n <strong>Telefon:</strong> 90000000<br />\n <strong>E-post:</strong> <a href="mailto:navn@example.org">navn@example.org</a>\n </div>\n </div>\n </div>\n<h5 class="card--info__title">Arbeidssted</h5>\n <div class="card--info__content">\n <div>\nAker Brygge Legesenter<br />\n Stranden 89<br />\n 0250 OSLO<br />\n </div>\n </div>\n </div>\n<script type="application/ld+json">\n {\n \n "@context" : "http://schema.org",\n "@type" : "JobPosting",\n "datePosted": "2025-12-15",\n "title" : "Aker Brygge Legesenter",\n "description" : "Ring Navn Navnesen, 900 00 000, navn@example.org",\n "hiringOrganization": {\n "@type": "Organization",\n "name": "Aker Brygge Legesenter AS",\n "sameAs": "Ikke oppgitt"\n },\n "jobLocation": {\n "@type": "Place",\n "address": {\n "@type": "PostalAddress",\n "streetAddress": "Stranden 89",\n "addressLocality": "OSLO",\n "postalCode": "0250",\n "addressCountry": "Norway",\n "addressRegion": "Oslo"\n }\n },\n "validThrough" : "2027-01-03",\n \n "employmentType": ["FULL_TIME","PART_TIME"],\n "baseSalary": {\n "@type": "MonetaryAmount",\n "currency": "NOK",\n "value": {\n "@type": "QuantitativeValue",\n "value": "Ikke oppgitt",\n "unitText": "YEAR"\n }\n }\n }\n </script>'
    LOCUM = '<link href="https://www.legejobber.no/Annonse/?wid=59527" rel="canonical" />\n<h1>Vikariat i allmennpraksis</h1>\n<div class="specialities">Allmennmedisin</div>\n<ul class="list-overview">\n <li>\n <span>Stillingstype</span><br />\n Vikariat\n </li>\n <li>\n <span>Søknadsfrist</span><br />\n Snarest\n\n </li>\n\n <li>\n <span>Start</span><br />\n 01. mars 2027\n </li>\n\n <li>\n <span>Slutt</span><br />\n 04. april 2027\n </li>\n\n <li>\n <span>Stillingsprosent</span><br />\n 100%\n\n </li>\n </ul>\n<h5 class="card--info__title">Stillingskategori</h5>\n <div class="card--info__content">\n Vikariat i privat praksis\n </div>\n </div>\n<h5 class="card--info__title">Kontaktperson</h5>\n <div class="card--info__content">\n <div class="contact">\n <strong>Navn:</strong> Navn Navnesen<br />\n <strong>Tittel:</strong> Allm.prakt. fastlege <br />\n <strong>E-post:</strong> <a href="mailto:navn@example.org">navn@example.org</a>\n </div>\n </div>\n </div>\n<h5 class="card--info__title">Arbeidssted</h5>\n <div class="card--info__content">\n <div>\nTangen Legesenter<br />\n Tangstubakken 2<br />\n 2337 TANGEN<br />\n </div>\n </div>\n </div>\n \n </div>\n </div>\n </div>\n<script type="application/ld+json">\n {\n \n "@context" : "http://schema.org",\n "@type" : "JobPosting",\n "datePosted": "2026-06-30",\n "title" : "Vikariat i allmennpraksis",\n "description" : "Ring Navn Navnesen, 900 00 000, navn@example.org",\n "hiringOrganization": {\n "@type": "Organization",\n "name": "Legejobber API",\n "sameAs": "Ikke oppgitt"\n },\n "jobLocation": {\n "@type": "Place",\n "address": {\n "@type": "PostalAddress",\n "streetAddress": "Tangstubakken 2",\n "addressLocality": "TANGEN",\n "postalCode": "2337",\n "addressCountry": "Norway",\n "addressRegion": "Innlandet"\n }\n },\n "validThrough" : "2026-07-02",\n \n "employmentType": "TEMPORARY",\n "baseSalary": {\n "@type": "MonetaryAmount",\n "currency": "NOK",\n "value": {\n "@type": "QuantitativeValue",\n "value": "Ikke oppgitt",\n "unitText": "YEAR"\n }\n }\n }\n </script>'

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2151_legejobber", os.path.join(SCRIPTS, "legejobber.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _swap(self, s, *pairs):
        for old, new in pairs:
            self.assertIn(old, s)
            s = s.replace(old, new)
        return s

    def _job(self, n, *pairs):
        return self._swap(self.JOB, ("wid=57624", f"wid={n}"), *pairs)

    def _locum(self, n, *pairs):
        return self._swap(self.LOCUM, ("wid=59527", f"wid={n}"), *pairs)

    def _run(self, pages, home=None, **opts):
        mod, sent = self._mod(), []
        site = {f"https://www.legejobber.no/Annonse/?wid={n}": p for n, p in pages.items()}
        site[mod.LIST] = "".join(self.LINK.replace("57624", str(n)) for n in pages) if home is None else home
        def get(url):
            sent.append(url)
            found = site.get(url, (404, ""))
            return found if isinstance(found, tuple) else (200, found)
        a = dict(max_age=60, limit=None)
        a.update(opts)
        out, err = io.StringIO(), io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(**a), get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        self.assertEqual(sent[0], "https://www.legejobber.no/aktive-annonser/")
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent[1:]

    def test_a_contact_typed_in_the_title_is_taken_out_and_said(self):
        code, recs, err, _ = self._run({57624: self.JOB.replace('<div class="specialities">', '<div class="specialities">cv@text.invalid ')})
        self.assertEqual((code, len(recs)), (0, 1), err)
        self.assertNotIn("text.invalid", json.dumps(recs))
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["e-mail"], True))

    def test_a_job_leaves_with_the_deadline_of_the_page_and_without_its_contact(self):
        code, (r,), err, sent = self._run({57624: self.JOB})
        self.assertEqual((code, sent), (0, ["https://www.legejobber.no/Annonse/?wid=57624"]))
        self.assertEqual(set(r), set(self._mod().KEEP) | {"withheld_fields"})
        self.assertEqual((r["ledger_id"], r["title"], r["kind"], r["category"], r["employer"], r["workplace"], r["place"], r["postal_code"], r["region"]),
                         ("legejobber:57624", "Aker Brygge Legesenter", "job", "Allmennlege", "Aker Brygge Legesenter AS", "Aker Brygge Legesenter",
                          "OSLO", "0250", "Oslo"))
        self.assertEqual((r["contract"], r["share"], r["starts"], r["ends"], r["posted"], r["closes"], r["closes_as_written"], r["valid_through"]),
                         ("Fast stilling", "80%", "2026-06-01", None, "2025-12-15", "2026-12-31", "31. desember 2026", "2027-01-03"))
        self.assertEqual((r["country"], r["specialities"]), ("NO", "Allmennmedisin, Forskjellige stillinger, Hud- og veneriske sykdommer"))
        for leak in ("Navnesen", "90000000", "900 00 000", "example.org", "Stranden"):
            self.assertNotIn(leak, json.dumps(r))
        self.assertIn("the active list links 1 advert(s) and states no total: 1 opened. **1 emitted (1 job(s), 0 locum request(s))", err)

    def test_the_day_of_the_page_closes_an_advert_not_valid_through(self):
        day = lambda d: ("31. desember 2026", d)
        code, recs, err, _ = self._run({1: self._job(1, day("10. desember 2026")), 2: self._job(2, day("09. desember 2026")),
                                        3: self._job(3, day("31. mai 2027"))})                  # 2: `validThrough` still says 2027-01-03
        self.assertEqual([(r["id"], r["closes"]) for r in recs], [("1", "2026-12-10"), ("3", "2027-05-31")])
        self.assertIn("1 past the deadline", err)
        self.assertEqual(code, 0)

    def test_snarest_is_no_date_and_the_age_decides(self):
        soon = ("31. desember 2026", "Snarest")
        posted = lambda d: ('"datePosted": "2025-12-15"', f'"datePosted": "{d}"')
        through = ("2027-01-03", "2026-10-13")                                                      # past, and not believed
        code, recs, err, _ = self._run({1: self._job(1, soon, posted("2026-10-11"), through), 2: self._job(2, soon, posted("2026-10-10"), through)})
        self.assertEqual([(r["id"], r["closes"], r["closes_as_written"], r["valid_through"]) for r in recs], [("1", None, "Snarest", "2026-10-13")])
        self.assertIn("1 «Snarest» older than 60 days + 0 unread = 2 opened", err)
        self.assertEqual(len(self._run({2: self._job(2, soon, posted("2026-10-10"))}, max_age=61)[1]), 1)

    def test_premises_are_decided_by_the_category_never_by_the_title(self):
        code, recs, err, _ = self._run({1: self._job(1, (" Allmennlege\n", " Ledige lokaler\n")),
                                        2: self._job(2, ("Aker Brygge Legesenter", "Ledige lokaler i Oslo"))})
        self.assertEqual([r["title"] for r in recs], ["Ledige lokaler i Oslo"])
        self.assertIn("1 offer(s) of premises", err)

    def test_a_locum_request_names_the_practice_and_not_the_tool(self):
        fresh = ('"datePosted": "2026-06-30"', '"datePosted": "2026-12-01"')
        over = ("04. april 2027", "09. desember 2026")
        last = ("04. april 2027", "10. desember 2026")
        code, recs, err, _ = self._run({1: self._locum(1, fresh), 2: self._locum(2, fresh, over), 3: self._locum(3, fresh, last), 4: self._locum(4)})
        self.assertEqual([r["id"] for r in recs], ["1", "3"])
        self.assertEqual((recs[0]["kind"], recs[0]["employer"], recs[0]["workplace"], recs[0]["starts"], recs[0]["ends"]),
                         ("locum", None, "Tangen Legesenter", "2027-03-01", "2027-04-04"))
        self.assertNotIn("Navnesen", json.dumps(recs))
        self.assertIn("**2 emitted (0 job(s), 2 locum request(s)) + 0 offer(s) of premises + 0 past the deadline + 1 locum(s) already over + "
                      "1 «Snarest» older than 60 days + 0 unread = 4 opened.**", err)

    def test_the_country_is_the_adverts_own_and_entities_are_read(self):
        code, recs, err, _ = self._run({1: self._job(1, ('"addressCountry": "Norway"', '"addressCountry": "Iceland"')),
                                        2: self._job(2, ('"addressCountry": "Norway"', '"addressCountry": "Elbonia"')),
                                        3: self._job(3, ('"addressRegion": "Oslo"', '"addressRegion": "Tr&#248;ndelag"')),
                                        4: self._job(4, ('"addressRegion": "Oslo"', '"addressRegion": "Ikke oppgitt"'))})
        self.assertEqual([(r["country"], r["country_as_written"]) for r in recs], [("IS", "Iceland"), (None, "Elbonia"), ("NO", "Norway"), ("NO", "Norway")])
        self.assertEqual([r["region"] for r in recs[2:]], ["Trøndelag", None])
        self.assertIn("2 emitted are not in Norway", err)

    def test_a_workplace_is_never_the_street(self):
        code, recs, _, _ = self._run({1: self._job(1, ("\nAker Brygge Legesenter<br />", "")), 2: self._job(2, ("Stranden 89", ""), ("0250 OSLO<br />", ""))})
        self.assertEqual([r["workplace"] for r in recs], [None, None])

    def test_what_does_not_read_is_named_and_never_passes_for_success(self):
        mod = self._mod()
        bad = {1: self.JOB.replace("wid=57624", "wid=1"), 2: self._job(9), 3: (500, ""), 4: self._job(4, ("Søknadsfrist", "Frist")),
               5: self._job(5, ("application/ld+json", "text/plain"))}
        code, recs, err, _ = self._run(bad)
        self.assertEqual(([r["id"] for r in recs], code), (["1"], mod.EXIT_PARTIAL))
        for n, status in ((2, 200), (3, 500), (4, 200), (5, 200)):
            self.assertIn(f"Annonse/?wid={n}: HTTP {status}, not the page of this advert", err)
        self.assertIn("4 unread = 5 opened", err)
        self.assertEqual(self._run({}, home="<html></html>")[0], mod.EXIT_PARTIAL)
        self.assertEqual(self._run({1: self._job(1, ("31. desember 2026", "01. desember 2026"))})[0], mod.EXIT_BROKEN)
        odd = self.LINK.replace("57624", "1") + '<a class="x" href="/Annonse/?wid=2">En annen</a>'
        code, recs, err, _ = self._run({1: self._job(1)}, home=odd)
        self.assertEqual((len(recs), code), (1, mod.EXIT_PARTIAL))
        self.assertIn("1 link(s) of the list do not read", err)

    def test_the_limit_stops_the_walk_and_says_so(self):
        code, recs, err, sent = self._run({n: self._job(n) for n in (1, 2, 3)}, limit=1)
        self.assertEqual((len(recs), len(sent)), (1, 1))
        self.assertIn("1 opened, 2 not opened (--limit)", err)

    def test_a_contact_in_a_title_is_removed_and_a_year_is_not(self):
        code, (r,), err, _ = self._run({1: self._job(1, ('"title" : "Aker Brygge Legesenter"', '"title" : "Vikar 2026 2027, ring 900 00 000 navn@example.org"'))})
        self.assertEqual(r["title"], "Vikar 2026 2027, ring [telephone withheld] [e-mail withheld]")
        self.assertIn("1 have another title on the list", err)

    def test_the_rules_are_asked_as_claude_user_before_the_address_is_refused(self):
        spec = importlib.util.spec_from_file_location("_t2151_gate", os.path.join(SCRIPTS, "legejobber.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        asked = []
        for url, allowed, expected in ((mod.LIST, False, mod.EXIT_REFUSED), (mod.LIST, None, mod.EXIT_UNKNOWN), ("https://example.org/x", True, mod.EXIT_REFUSED)):
            mod.robots_allowed = lambda h, p, agents: asked.append((h, p, agents)) or {"allowed": allowed, "reason": "r"}
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate(url)
            self.assertEqual(e.exception.code, expected)
        self.assertEqual((asked[0], len(asked)), (("www.legejobber.no", "/aktive-annonser/", ("claude-user",)), 3))


if __name__ == "__main__":
    unittest.main(verbosity=2)
