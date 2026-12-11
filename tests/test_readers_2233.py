"""#2233: readers that lost a field, or let markup through, while their site answered (2026-12-10).

One case per cause, on the shape read that day. No network. `jobvision`'s members are tested beside
its other cases, in `test_core.py`."""
import _offline  # noqa: F401 — first: no test leaves the machine

import importlib
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def ld(**fields):
    return '<script type="application/ld+json">' + json.dumps(dict({"@context": "https://schema.org", "@type": "JobPosting"}, **fields)) + "</script>"


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


class AFieldTheSiteStillServesIsStillRead(unittest.TestCase):
    def test_jobly_reads_a_title_under_one_class_or_two(self):
        mod = importlib.import_module("jobly")
        for cls in ("node__title", "node__title node__title"):
            m = mod.TITLE_RE.search(f'<h2 class="{cls}">\n<a href="https://www.jobly.fi/tyopaikka/kokki-1" title="Kokki">\n Kokki </a></h2>')
            self.assertIsNotNone(m, cls)
            self.assertEqual(m.group(1).strip(), "Kokki")
        self.assertIsNone(mod.TITLE_RE.search('<h2 class="block__title"><a href="/x">Suositut</a></h2>'))

    # raw double quotes in `description`, and `identifier.value` never closed: both as the site writes them
    KUMARI = ('<script type="application/ld+json">\n{\n "@context": "https://schema.org/",\n "@type": "JobPosting",\n "title": "Office Assistant",\n'
              ' "description": "<p><span style="color:hsl(0,0%,0%);">Keep "files", daily.</span></p>\n\n<ul><li>Post</li></ul>",\n'
              ' "identifier": {\n  "@type": "PropertyValue",\n  "name": "Kumari Job",\n  "value": "KJ-JOB-1\n },\n'
              ' "datePosted": "2026-12-09",\n "validThrough": "2026-12-23T00:00:00+05:45",\n "employmentType": "FULL_TIME",\n'
              ' "hiringOrganization": {"@type": "Organization", "name": "Acme"},\n'
              ' "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Lalitpur"}}\n}\n</script>')

    def test_kumarijob_leaves_out_the_two_malformed_fields_and_reads_the_rest(self):
        mod = importlib.import_module("kumarijob")
        posting, why = mod.posting_on(self.KUMARI)
        self.assertIsNone(why)
        self.assertEqual((posting["title"], posting["datePosted"], posting["validThrough"][:10], posting["hiringOrganization"]["name"]),
                         ("Office Assistant", "2026-12-09", "2026-12-23", "Acme"))
        self.assertEqual(posting["jobLocation"]["address"]["addressLocality"], "Lalitpur")
        self.assertNotIn("description", posting)

    def test_kumarijob_takes_a_sound_block_whole_and_names_a_third_fault(self):
        mod = importlib.import_module("kumarijob")
        posting, _ = mod.posting_on(ld(title="Cook", description="Plain."))
        self.assertEqual(posting["description"], "Plain.")
        self.assertEqual(mod.posting_on(self.KUMARI.replace('"datePosted": "2026', '"datePosted": 2026')), (None, "ld+json present and unparseable"))


class MarkupDoesNotReachARecord(unittest.TestCase):
    def test_liberia_s_json_ld_is_unescaped(self):
        mod = importlib.import_module("liberiahrjobs")
        r = mod.record("https://h.example/job/a/", "a", ld(title="Specialist, Legal &#038; Regulatory &#8211; Corporate", hiringOrganization={"name": "A &amp; B"},
                                                          jobLocation={"address": {"addressLocality": "Monrovia &#8211; Sinkor"}}))
        self.assertEqual((r["title"], r["employer"], r["location"]), ("Specialist, Legal & Regulatory – Corporate", "A & B", "Monrovia – Sinkor"))

    def test_lavoroturismo_s_json_ld_is_unescaped(self):
        mod = importlib.import_module("lavoroturismo")
        r = mod.record("a", "https://h.example/a", None, ld(title="Housekeeping &amp; Pulizie", hiringOrganization={"name": "Hotel D&#039;Este"},
                                                         jobLocation={"address": {"addressLocality": "Forl&igrave;", "addressRegion": "Valle d&#039;Aosta"}}))
        self.assertEqual((r["title"], r["employer"], r["location"], r["region"]), ("Housekeeping & Pulizie", "Hotel D'Este", "Forlì", "Valle d'Aosta"))

    def test_employtt_drops_a_tag_that_appears_only_once_unescaped(self):
        mod = importlib.import_module("employtt")
        cls = mod.FIELD["company"]
        self.assertEqual(mod.field(f'<span class="{cls}">Ministry Of Homeland Security&lt;br&gt;Immigration Division</span>', cls), "Ministry Of Homeland Security Immigration Division")
        self.assertEqual(mod.field(f'<span class="{cls}">Pay &lt; 5 &amp; more</span>', cls), "Pay < 5 & more")     # a sign is not a tag


class TwoPagesOfThePostSitemapAreNoVacancy(unittest.TestCase):
    def test_the_archive_and_the_offer_to_employers_are_left_out(self):
        mod = importlib.import_module("guyanajobs")
        for path, out in (("blog/", True), ("post-jobs-in-guyana/", True), ("blogger-wanted/", False), ("post-jobs-in-guyana-mining/", False)):
            self.assertEqual(bool(mod.NOT_A_FLYER.match("https://guyanajobs.net/" + path)), out, path)


if __name__ == "__main__":
    unittest.main()
