"""greenjobs.de (`greenjobs.py`, #2143): its guard, in its own file (#2096)."""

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

LIST = "https://www.greenjobs.de/angebote/index.html?z=alle"
FEED = "https://www.greenjobs.de/angebote/index.html?feed=atom"
OLD, FRESH = "2026-10-10", "2026-10-11"          # 61 and 60 days before TODAY


class GreenjobsEmitsTheOpenAdvertsOfItsWholeListAndNeverAsksTheSisterSite(unittest.TestCase):
    """#2143. Specimens LIVE 2026-12-10 08:16–08:18Z, VERBATIM: three cards of `?z=alle` (100156324 on this host,
    100156246 on eejobs.de, 100155657 whose employer holds a «|»), the two headings, one feed entry, the pager's
    link, and one JobPosting whose description is cut."""

    TODAY = datetime.date(2026, 12, 10)
    INDEX = '<div class="box_bottom bg_lightgreen no_print"><a href="index.html?z=alle">alle %s Angebote zeigen</a>&nbsp;&nbsp;&nbsp;<a class="icon_link pic no_print" href="neueste.html?&amp;feed=atom" target="_blank">'
    HEAD = '<a class="icon_link no_print" href="?abo=email"></a><a class="icon_link no_print" href="?feed=atom"></a><h2 id="stellenangebote" style="display:inline-block;flex:1">Stellenangebote</h2>'
    OTHER = '<h2 id="praktika">Praktika, Azubistellen, Abschlussarbeiten etc.</h2>'
    OWN = '<div class="jobitem">\n\t\t\t\t\t\t\t\t\t<div><img src="/pic/logos/thumbs/th_lkn_sh.png" loading="lazy" width="60" height="30"  alt="Landesbetrieb f&uuml;r K&uuml;stenschutz, Nationalpark und Meeresschutz Schleswig-Holstein (LKN.SH)-Logo">\n\t\t\t\t\t\t\t\t\t</div>\n\t\t\t\t\t\t\t\t\t<div style="width:100%;"><strong><a href="/stellenanzeige/landespflegerin-er--100156324/">Landespflegerin/-er (m/w/d)</a></strong><br>Landesbetrieb f&uuml;r K&uuml;stenschutz, Nationalpark und Meeresschutz Schleswig-Holstein (LKN.SH) | 25813 Husum <br>\n\t\t\t\t\t\t\t\t\t<span class="grey"><i>Bewerbungsfrist: 11.01.2027</i></span>\n\t\t\t\t\t\t\t\t\t</div>\n\t\t\t\t\t\t\t\t</div>\n'
    EEJ = '<div class="jobitem">\n\t\t\t\t\t\t\t\t\t<div><img src="/pic/logos/thumbs/th_uka-orange.png" loading="lazy" width="60" height="30"  alt="UKA Umweltgerechte Kraftanlagen GmbH &amp; Co. KG-Logo">\n\t\t\t\t\t\t\t\t\t</div>\n\t\t\t\t\t\t\t\t\t<div style="width:100%;"><strong><a href="https://www.eejobs.de/angebote/index.html?id=100156246&amp;anz=html&amp;bl=gj" target="_blank">Projektmanager Sell Side M&amp;A / Transaktionen &ndash; Erneuerbare Energien (m/w/d)</a></strong><svg class="eej_icon"><title>Angebot von eejobs.de: Öffnet sich in neuem Fenster</title><use href="/pic/greenjobs_sprite_1756453072.svg#eej" /></svg><br>UKA Umweltgerechte Kraftanlagen GmbH &amp; Co. KG |  Mei&szlig;en, Dresden, Bielefeld / bundesweit <br>\n\t\t\t\t\t\t\t\t\t</div>\n\t\t\t\t\t\t\t\t</div>\n'
    PIPE = '<div class="jobitem">\n\t\t\t\t\t\t\t\t\t<div><img src="/pic/logos/thumbs/th_iwp-anwaelte.jpg" loading="lazy" width="60" height="30"  alt="Ikert-Tharun | W&auml;hling und Partner Rechtsanw&auml;lte-Logo">\n\t\t\t\t\t\t\t\t\t</div>\n\t\t\t\t\t\t\t\t\t<div style="width:100%;"><strong><a href="https://www.eejobs.de/angebote/index.html?id=100155657&amp;anz=html&amp;bl=gj" target="_blank">Rechtsanwalt / Rechtsanw&auml;ltin f&uuml;r Zivilrecht &amp; Netzinfrastruktur / Erneuerbare Energien (m/w/d)</a></strong><svg class="eej_icon"><title>Angebot von eejobs.de: Öffnet sich in neuem Fenster</title><use href="/pic/greenjobs_sprite_1756453072.svg#eej" /></svg><br>Ikert-Tharun | W&auml;hling und Partner Rechtsanw&auml;lte | 01662 Mei&szlig;en / Homeoffice - remote <br>\n\t\t\t\t\t\t\t\t\t</div>\n\t\t\t\t\t\t\t\t</div>\n'
    ENTRY = '<entry>\n    <title>Energieberater (m/w/d) (Korbach) - Regionale Energieagentur Waldeck-Frankenberg e.V.</title>\n    <link href="https://www.greenjobs.de/angebote/index.html?id=100156327&amp;anz=html" />\n    <id>https://www.greenjobs.de/angebote/index.html?id=100156327&amp;anz=html</id>\n    <updated>2026-12-10T08:46:44+01:00</updated>\n    <link rel="enclosure" href="https://www.greenjobs.de/pic/logos/regionale-energieagentur-waldeck-frankenberg.jpg" />\n  </entry>'
    JSONLD = '<script type="application/ld+json">{"@context":"https://schema.org/","@type":"JobPosting","datePosted":"2026-11-04","validThrough":"2027-01-27","hiringOrganization":{"@type":"Organization","name":"X"},"title":"Finance Manager","description":"<p>cut</p>","jobLocation":{"@type":"Place","address":{"@type":"PostalAddress","addressLocality":"Kampala","postalCode":"","addressCountry":"UG"}}}</script>'

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2143_gj", os.path.join(SCRIPTS, "greenjobs.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _run(self, mod, pages, full=False, limit=None, max_age=60):
        sent = []
        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        out, err = io.StringIO(), io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(full=full, limit=limit, max_age=max_age), get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def _own(self, i, ends=None):
        line = '<span class="grey"><i>Bewerbungsfrist: 11.01.2027</i></span>'
        self.assertIn(line, self.OWN)
        return self.OWN.replace("100156324", i).replace(line, line.replace("11.01.2027", ends) if ends else "")

    def _url(self, i):
        return f"https://www.greenjobs.de/stellenanzeige/landespflegerin-er--{i}/"

    def _pages(self, mod, jobs, others="", dated=(), stated=None, **more):
        body = self.HEAD + jobs + self.OTHER + others
        feed = "".join(self.ENTRY.replace("100156327", i).replace("2026-12-10", d) for i, d in dated)
        return dict({mod.INDEX: self.INDEX % (stated or body.count("jobitem")), LIST: body, FEED: "<feed>" + feed + "</feed>"}, **more)

    def test_the_cards_date_decides_and_both_hosts_are_emitted_from_the_list(self):
        mod = self._mod()
        pages = self._pages(mod, self.OWN + self._own("2", "10.12.2026") + self._own("3", "09.12.2026") + self.EEJ + self.PIPE,
                            self._own("6", "01.02.2027"),
                            [("100156324", "2013-03-27"), ("2", OLD), ("3", FRESH), ("100156246", FRESH), ("100155657", FRESH), ("6", FRESH)])
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual(sent, [mod.INDEX, LIST, FEED])
        self.assertEqual([r["id"] for r in recs], ["100156324", "2", "100156246", "100155657", "6"])      # 2 closes today; 3 closed yesterday
        one, _, eej, pipe, six = recs
        self.assertEqual(one, {"source": "greenjobs", "country": None, "ledger_id": "greenjobs:100156324", "id": "100156324", "url": self._url("100156324"),
                               "hosted_by": "www.greenjobs.de", "title": "Landespflegerin/-er (m/w/d)",
                               "employer": "Landesbetrieb für Küstenschutz, Nationalpark und Meeresschutz Schleswig-Holstein (LKN.SH)",
                               "place": "25813 Husum", "section": "Stellenangebote", "posted": "2013-03-27", "closes": "2027-01-11", "closes_from": "card"})
        self.assertEqual((eej["hosted_by"], eej["url"], eej["title"], eej["place"], eej["closes"], eej["closes_from"]),
                         ("www.eejobs.de", "https://www.eejobs.de/angebote/index.html?id=100156246&anz=html&bl=gj",
                          "Projektmanager Sell Side M&A / Transaktionen – Erneuerbare Energien (m/w/d)", "Meißen, Dresden, Bielefeld / bundesweit", None, None))
        self.assertEqual((pipe["employer"], pipe["place"]),
                         ("Ikert-Tharun | Wähling und Partner Rechtsanwälte", "01662 Meißen / Homeoffice - remote"))
        self.assertEqual(six["section"], "Praktika, Azubistellen, Abschlussarbeiten etc.")
        self.assertIn("6 adverts stated, 6 card(s) read (6 dated by the feed): **5 emitted** + 1 closed + 0 older", err)
        self.assertIn("Of the emitted, 4 job(s) and 1 internship(s), apprenticeship(s) or volunteer post(s); 2 on www.eejobs.de", err)
        self.assertIn("2 write no closing date. 0 advert(s) opened", err)
        self.assertEqual(code, 0)

    def test_an_old_card_without_a_date_is_opened_here_and_only_named_there(self):
        mod = self._mod()
        eej_old = self.EEJ.replace("100156246", "77")
        pages = self._pages(mod, self._own("1") + self._own("2") + self._own("3") + self._own("4", "01.11.2099") + eej_old + self._own("5"), "",
                            [("1", FRESH), ("2", OLD), ("3", OLD), ("4", OLD), ("77", OLD), ("5", OLD)],
                            **{self._url("2"): self.JSONLD, self._url("3"): self.JSONLD.replace("2027-01-27", "2222-01-01"),
                               self._url("4"): self.JSONLD.replace("2027-01-27", "2099-11-01"),
                               self._url("5"): self.JSONLD.replace("2027-01-27", "2026-12-09")})
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual(sent[3:], [self._url(i) for i in "2345"])           # never an address of eejobs.de
        self.assertEqual([(r["id"], r["closes"], r["closes_from"], r["country"], r["posted"]) for r in recs],
                         [("1", None, None, None, FRESH), ("2", "2027-01-27", "advert", "UG", OLD)])
        self.assertIn("**2 emitted** + 1 closed + 3 older than 60 days with no closing date + 0 unread", err)
        self.assertIn("set aside on www.eejobs.de, too old to keep without a closing date: 77\n", err)
        self.assertEqual(code, 0)

    def test_full_opens_every_advert_of_this_host_and_keeps_the_cards_date(self):
        mod = self._mod()
        pages = self._pages(mod, self.OWN + self._own("2") + self.EEJ, "", [("100156324", FRESH), ("2", FRESH), ("100156246", FRESH)],
                            **{self._url("100156324"): self.JSONLD.replace('"UG"', '"XX"'), self._url("2"): self.JSONLD})
        code, recs, err, sent = self._run(mod, pages, full=True)
        self.assertEqual(sent[3:], [self._url("100156324"), self._url("2")])
        self.assertEqual([(r["country"], r["closes"], r["closes_from"]) for r in recs],
                         [(None, "2027-01-11", "card"), ("UG", "2027-01-27", "advert"), (None, None, None)])

    def test_what_is_not_read_is_named_and_never_a_clean_exit(self):
        mod = self._mod()
        pages = self._pages(mod, self.OWN + self._own("2"), "", [("100156324", FRESH), ("2", OLD)])
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual(([r["id"] for r in recs], code), (["100156324"], mod.EXIT_PARTIAL))
        self.assertIn(f"{self._url('2')}: HTTP 404, no JobPosting", err)
        self.assertIn("+ 1 unread +", err)
        broken = self.OWN.replace("<strong>", "<b>")
        code, recs, err, sent = self._run(mod, self._pages(mod, self.OWN + broken, "", [("100156324", FRESH)], stated=3))
        self.assertEqual((len(recs), code), (1, mod.EXIT_PARTIAL))
        self.assertIn("1 that do not read", err)
        self.assertIn("3 stated against 2 read", err)
        for pages in ({mod.INDEX: "<p>x</p>"}, {mod.INDEX: self.INDEX % 5, LIST: self.HEAD}):
            self.assertEqual(self._run(mod, pages)[:2], (mod.EXIT_PARTIAL, []))
        self.assertEqual(self._run(mod, self._pages(mod, self._own("3", "09.12.2026")))[:2], (mod.EXIT_BROKEN, []))

    def test_without_the_feed_an_undated_card_is_not_called_fresh(self):
        mod = self._mod()
        pages = self._pages(mod, self.OWN + self.EEJ + self._own("2"), "", [], **{self._url("2"): self.JSONLD.replace("2027-01-27", "2222-01-01")})
        del pages[FEED]
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual([(r["id"], r["posted"], r["closes"]) for r in recs], [("100156324", None, "2027-01-11"), ("2", "2026-11-04", None)])
        self.assertIn("no day and no closing date, set aside: https://www.eejobs.de/angebote/index.html?id=100156246", err)
        self.assertEqual(code, mod.EXIT_PARTIAL)

    def test_a_limit_is_counted(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, self._pages(mod, self.OWN + self._own("2", "01.02.2027") + self.OWN), limit=1)
        self.assertEqual((len(recs), code), (1, 0))
        self.assertIn("+ 1 repeated", err)
        self.assertIn("+ 1 not reached (--limit)", err)

    def test_the_gate_asks_the_rules_first_and_then_refuses_another_host(self):
        spec = importlib.util.spec_from_file_location("_t2143_gate", os.path.join(SCRIPTS, "greenjobs.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        asked = []
        def rules(host, path, agents):
            asked.append((host, path, agents))
            return {"allowed": path != "/a/x", "reason": "r"}
        mod.robots_allowed = rules
        mod.gate(LIST)
        for url in ("https://www.greenjobs.de/a/x", "https://www.eejobs.de/"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.gate(url)
            self.assertEqual(e.exception.code, mod.EXIT_REFUSED)
        self.assertEqual(asked, [("www.greenjobs.de", "/angebote/index.html?z=alle", ("claude-user",)), ("www.greenjobs.de", "/a/x", ("claude-user",)),
                                 ("www.eejobs.de", "/", ("claude-user",))])


if __name__ == "__main__":
    unittest.main(verbosity=2)
