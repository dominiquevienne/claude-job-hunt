"""Läkarkarriär (`lakarkarriar.py`, #2278): its guard, in its own file (#2096)."""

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


def load(name):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(mod, site, when, **opts):
    """The exit code, the records, the run line and the addresses asked, in order."""
    sent, out, err, code = [], io.StringIO(), io.StringIO(), 0
    def get(url):
        sent.append(url)
        found = site.get(url, (404, ""))
        return found if isinstance(found, tuple) else (200, found)
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(argparse.Namespace(**opts), get=get, **when)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def swap(s, *pairs):
    for old, new in pairs:
        assert old in s, old
        s = s.replace(old, new)
    return s


OWN = '<a\nhref="https://lakarkarriar.se/jobb/cityortopedi-ab-soker-ortopedspecialister-stockholm/"\nclass="Teaser Teaser--hecto Teaser--horizontal Teaser--mediaRight Teaser--listing Teaser--boosted"\ndata-action="event#click"\ndata-content-item-id="2660"\ndata-content-item-type="listing"\ndata-content-item-variant="standard"\ndata-event-name="teaser_click"\ndata-event-data="{&quot;includeContentItemData&quot;:true}"\n>\n<div class="Teaser-body">\n<div class="Teaser-meta Teaser-meta--aboveHeading">\n<span class="Teaser-boost Teaser-boost--aboveHeading">\nJobb i fokus </span>\n<span class="Teaser-timestampGroup">\n<span class="Teaser-timestampPrefix">Ansök senast </span>\n<time class="Teaser-timestamp Teaser-timestamp--expiration" datetime="2026-12-31T14:29:08+01:00">tor 31 dec 2026</time>\n</span>\n</div>\n<h3 class="Teaser-heading">\nCityortopedi AB söker Ortopedspecialister, Stockholm </h3>\n<div class="Teaser-excerptAndMeta">\n<p class="Teaser-meta">\n<span class="Teaser-meta Teaser-inlineMeta">\n<span class="Teaser-context Teaser-context--belowHeading">\n<span class="Teaser-contextItem">Ortopedi</span>\n<span class="Teaser-contextItem">Sverige, Region Stockholm</span>\n</span>\n</span>\n</p>\n</div>\n</div>\n</a>'
AWAY = '<a\nhref="https://vgregion.varbi.com/what:job/jobID:989398/"\nclass="Teaser Teaser--hecto Teaser--horizontal Teaser--mediaRight Teaser--listing Teaser--boosted"\ndata-action="event#click"\nrel="sponsored noopener noreferrer"\ntarget="_blank"\ndata-event-name="listing_application_click"\ndata-event-data=\'{"listingId":2777}\'\n>\n<div class="Teaser-body">\n<div class="Teaser-meta Teaser-meta--aboveHeading">\n<span class="Teaser-boost Teaser-boost--aboveHeading">\nJobb i fokus </span>\n<span class="Teaser-new Teaser-new--aboveHeading">Nytt!</span>\n<span class="Teaser-timestampGroup">\n<span class="Teaser-timestampPrefix">Ansök senast </span>\n<time class="Teaser-timestamp Teaser-timestamp--expiration" datetime="2027-01-10T23:59:00+01:00">sön 10 jan 2027</time>\n</span>\n</div>\n<h3 class="Teaser-heading">\nSpec-läkare inom internmedicin till medicinavd, Södra Älvsborgs sjh, Borås </h3>\n<div class="Teaser-excerptAndMeta">\n<p class="Teaser-meta">\n<span class="Teaser-meta Teaser-inlineMeta">\n<span class="Teaser-context Teaser-context--belowHeading">\n<span class="Teaser-contextItem">Internmedicin</span>\n<span class="Teaser-contextItem">Sverige, Västra Götalandsregionen</span>\n</span>\n</span>\n</p>\n</div>\n</div>\n</a>'
GRANT = '<a\nhref="https://www.konsulbergh.se/ansokan"\nclass="Teaser Teaser--hecto Teaser--horizontal Teaser--mediaRight Teaser--listing"\ndata-action="event#click"\nrel="sponsored noopener noreferrer"\ntarget="_blank"\ndata-event-name="listing_application_click"\ndata-event-data=\'{"listingId":2385}\'\n>\n<div class="Teaser-body">\n<div class="Teaser-meta Teaser-meta--aboveHeading">\n<span class="Teaser-contextItem Teaser-contextItem--expiration">6 dagar kvar</span>\n<span class="Teaser-timestampGroup">\n<span class="Teaser-timestampPrefix">Ansök senast </span>\n<time class="Teaser-timestamp Teaser-timestamp--expiration" datetime="2026-12-16T23:59:00+01:00">ons 16 dec 2026</time>\n</span>\n</div>\n<h3 class="Teaser-heading">\nForskningsanslag allergiforskning, Konsul Berghs stiftelse </h3>\n<div class="Teaser-excerptAndMeta">\n<p class="Teaser-meta">\n<span class="Teaser-meta Teaser-inlineMeta">\n<span class="Teaser-context Teaser-context--belowHeading">\n<span class="Teaser-contextItem">Stipendier / anslag / bidrag</span>\n</span>\n</span>\n</p>\n</div>\n</div>\n</a>'

MENU = "<option>Alla specialiteter</option><option>Ortopedi (%d)</option><option>Alla regioner</option><option>Sverige, Region Skåne (9)</option>"


class TheHomePageHoldsTheWholeBoardAndNotOnlyJobs(unittest.TestCase):
    """Tiles LIVE 2026-12-10, 19:0xZ, without their drawings. The e-mail and the number are invented."""

    def go(self, *tiles, count=None, limit=None):
        page = MENU % (len(tiles) if count is None else count) + "".join(tiles)
        return run(load("lakarkarriar"), {"https://lakarkarriar.se/": page}, {"today": datetime.date(2026, 12, 10)}, limit=limit)

    def test_a_notice_leaves_with_its_day_and_its_own_address(self):
        code, (a, b), err, sent = self.go(OWN, AWAY)
        self.assertEqual((code, sent), (0, ["https://lakarkarriar.se/"]))
        self.assertEqual(set(a), set(load("lakarkarriar").KEEP) | {"withheld_fields"})
        self.assertEqual((a["ledger_id"], a["title"], a["speciality"], a["region_as_written"], a["country"], a["closes"], a["on_this_site"]),
                         ("lakarkarriar:2660", "Cityortopedi AB söker Ortopedspecialister, Stockholm", "Ortopedi", "Sverige, Region Stockholm", "SE", "2026-12-31", True))
        self.assertEqual((b["id"], b["url"], b["on_this_site"]), ("2777", "https://vgregion.varbi.com/what:job/jobID:989398/", False))
        self.assertIn("lists 2 notice(s), its specialty menu counts 2. **2 emitted", err)
        self.assertIn("1 emitted lead to another site; 0 do not say Sweden", err)

    def test_the_speciality_says_what_is_not_a_job_never_the_title(self):
        odd = [swap(OWN, ("Ortopedi<", s + "<"), ("2660", str(n))) for n, s in enumerate(
            ("Uthyres/önskas hyra", "Möten och sammankomster", "Kurser/Symposier/Seminarier", "Etableringar och överlåtelser", "Säljes"), 1)]
        named = swap(OWN, ("Cityortopedi AB söker Ortopedspecialister, Stockholm", "Läkare till kurser och möten"))
        code, recs, err, _ = self.go(GRANT, *odd, named)
        self.assertEqual([r["title"] for r in recs], ["Läkare till kurser och möten"])
        self.assertIn("1 emitted + 6 not a job", err)

    def test_the_last_day_is_still_open_and_the_next_is_not(self):
        code, recs, err, _ = self.go(swap(OWN, ("2026-12-31T", "2026-12-10T")), swap(OWN, ("2026-12-31T", "2026-12-09T"), ("2660", "1")))
        self.assertEqual([r["closes"] for r in recs], ["2026-12-10"])
        self.assertIn("1 past the closing date", err)

    def test_a_region_outside_sweden_names_no_country(self):
        code, recs, _, _ = self.go(swap(OWN, ("Sverige, Region Stockholm", "Övriga Norden")))
        self.assertEqual((recs[0]["country"], recs[0]["region_as_written"]), (None, "Övriga Norden"))

    def test_the_menu_is_the_witness_and_a_gap_is_not_a_success(self):
        mod = load("lakarkarriar")
        code, recs, err, _ = self.go(OWN, count=2)
        self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))
        self.assertIn("counts 2", err)
        code, recs, err, _ = self.go(OWN, swap(AWAY, ("Teaser-timestamp--expiration", "Teaser-timestamp")))
        self.assertEqual((code, len(recs)), (mod.EXIT_PARTIAL, 1))
        self.assertIn("1 unread = 2", err)
        self.assertEqual(self.go()[0], mod.EXIT_PARTIAL)
        self.assertEqual(self.go(GRANT)[0], mod.EXIT_BROKEN)

    def test_a_contact_in_a_title_is_withheld(self):
        _, (r,), _, _ = self.go(swap(OWN, ("söker Ortopedspecialister", "söker 2027, namn@example.org 070-000 00 00")))
        self.assertEqual(r["title"], "Cityortopedi AB söker 2027, [e-mail withheld] [telephone withheld], Stockholm")
        self.assertEqual((r["withheld_fields"], r["contacts_withheld"]), (["e-mail", "telephone"], True))

    def test_a_notice_shown_twice_and_the_limit_are_counted(self):
        code, recs, err, _ = self.go(OWN, OWN, AWAY, limit=1)
        self.assertEqual(len(recs), 1)
        self.assertIn("1 shown twice + 1 beyond --limit + 0 unread = 3", err)

if __name__ == "__main__":
    unittest.main()
