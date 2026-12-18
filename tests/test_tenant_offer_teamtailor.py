"""tenant_offer.py names a Teamtailor site on an employer's own domain (#2433).

Measured 2026-12-18 on `emploi.evam.ch/jobs`: `teamtailor-cdn.com` ten times,
no `<tenant>.teamtailor.com` link, only `app.` and `www.`. Before the fix the
row read `provider: unknown`, `board_state: no-adapter`, because `--probe`
asked SuccessFactors alone. The fixtures below are synthetic: no employer
page and no personal data are copied.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import tenant_offer as T  # noqa: E402

# Shape of what the vanity host served: CDN assets, the platform's own links.
VANITY = ('<img src="https://images.teamtailor-cdn.com/images/s3/x.jpg">'
          '<link href="https://assets-aws.teamtailor-cdn.com/a.css">'
          '<a href="https://app.teamtailor.com/login">x</a>'
          '<a href="https://www.teamtailor.com/?utm_campaign=poweredby">y</a>')
NAMED = VANITY + '<a href="https://acme-sa.teamtailor.com/jobs">z</a>'
TWO = NAMED + '<a href="https://other.teamtailor.com/">w</a>'
PLAIN = '<html><a href="https://www.teamtailor.com/">a blog post</a></html>'

URL = "https://emploi.example.ch/jobs/123456-poste"


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class TheFingerprintReadsTheCdnAndNamesATenantOnlyWhenTheyAreShown(unittest.TestCase):

    def test_the_vanity_page_is_teamtailor_without_a_tenant(self):
        self.assertEqual((True, None), T.teamtailor_in(VANITY))

    def test_one_tenant_link_names_it(self):
        self.assertEqual((True, "acme-sa"), T.teamtailor_in(NAMED))

    def test_two_tenant_links_name_neither(self):
        self.assertEqual((True, None), T.teamtailor_in(TWO))

    def test_a_link_to_the_vendor_is_not_the_fingerprint(self):
        self.assertEqual((False, None), T.teamtailor_in(PLAIN))


class TheScanNamesTeamtailorInsteadOfUnknown(unittest.TestCase):

    CONFIG = ("boards:\n"
              "  teamtailor:\n"
              "    enabled: true\n"
              '    employers: ["investengine"]\n')

    def setUp(self):
        self.saved = {n: getattr(T, n) for n in
                      ("final_url", "probe_successfactors", "robots_allowed")}
        self.saved_open = T._gated.urlopen
        self.gets = []
        T.final_url = lambda u, follow=True: (u, [u])
        T.probe_successfactors = lambda host: None
        T.robots_allowed = lambda *a, **k: {"allowed": True, "reason": "test"}
        self.tmp = tempfile.mkdtemp()
        self.cfg = os.path.join(self.tmp, "config.yml")
        with io.open(self.cfg, "w", encoding="utf-8") as fh:
            fh.write(self.CONFIG)
        self.urls = os.path.join(self.tmp, "urls.txt")
        with io.open(self.urls, "w", encoding="utf-8") as fh:
            fh.write(URL + "\n")

    def tearDown(self):
        for n, v in self.saved.items():
            setattr(T, n, v)
        T._gated.urlopen = self.saved_open
        for f in os.listdir(self.tmp):
            os.unlink(os.path.join(self.tmp, f))
        os.rmdir(self.tmp)

    def _serve(self, body):
        def opener(req, timeout=None):
            self.gets.append(req.full_url)
            return _Resp(body.encode("utf-8"))
        T._gated.urlopen = opener

    def _scan(self, probe=True):
        a = argparse.Namespace(urls=self.urls, config=self.cfg,
                               no_follow=False, probe=probe)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            T.cmd_scan(a)
        return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()]

    def test_the_evam_case_reads_teamtailor_tenant_unresolved(self):
        self._serve(VANITY)
        [row] = self._scan()
        self.assertEqual("teamtailor", row["provider"])
        self.assertIsNone(row["tenant"])
        self.assertEqual("tenant-unresolved", row["board_state"])
        self.assertFalse(row["offer"])
        self.assertEqual("emploi.example.ch", row["host"])
        self.assertIn("teamtailor.com", row["tenant_unresolved"])
        self.assertEqual([URL], self.gets)

    def test_a_named_tenant_is_offered_like_any_other(self):
        self._serve(NAMED)
        [row] = self._scan()
        self.assertEqual(("teamtailor", "acme-sa"), (row["provider"], row["tenant"]))
        self.assertEqual("tenant-missing", row["board_state"])
        self.assertTrue(row["offer"])

    def test_a_page_without_the_fingerprint_stays_unknown(self):
        self._serve(PLAIN)
        [row] = self._scan()
        self.assertEqual("unknown", row["provider"])
        self.assertEqual("no-adapter", row["board_state"])

    def test_without_probe_nothing_is_fetched(self):
        self._serve(VANITY)
        [row] = self._scan(probe=False)
        self.assertEqual("unknown", row["provider"])
        self.assertEqual([], self.gets)

    def test_a_refusal_in_the_rules_sends_no_get(self):
        self._serve(VANITY)
        T.robots_allowed = lambda *a, **k: {"allowed": False, "reason": "Disallow"}
        [row] = self._scan()
        self.assertEqual("unknown", row["provider"])
        self.assertEqual([], self.gets)


if __name__ == "__main__":
    unittest.main()
