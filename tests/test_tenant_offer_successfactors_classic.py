"""tenant_offer.py does not take SuccessFactors' shared classic host for a tenant (#2761).

`career0NN.successfactors.eu|.com/career?company=<customer>` is SAP's CLASSIC format: one host
per data centre, shared by every customer, the customer in `company=`. Seen on a Banque Pictet ad
on 22.12.2026. Before the fix, `identify` returned the shared host as the tenant, and `scan` rated
it `tenant-missing` with `offer: true`: it offered the user SAP's data centre as their employer.
`career012.successfactors.eu/robots.txt`, read 2026-12-23 11:33:50Z, refuses `/` and `/*company`
to every agent, so no route reads this format. Offline: no request leaves the machine.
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

CLASSIC = ("https://career012.successfactors.eu/career?career_ns=job_listing"
           "&company=banquepict&career_job_req_id=125604")


class TheClassicHostIsNobodysTenant(unittest.TestCase):

    def test_the_company_is_named_and_the_shared_host_is_not_a_tenant(self):
        row = T.identify(CLASSIC)
        self.assertEqual(("successfactors", None, "banquepict"),
                         (row["provider"], row["tenant"], row["company"]))
        self.assertIn("CLASSIC", row["tenant_unresolved"])
        self.assertIn("/*company", row["tenant_unresolved"])

    def test_other_data_centres_and_dot_com_are_the_same_shape(self):
        for host in ("career5.successfactors.eu", "career41.successfactors.com"):
            row = T.identify(f"https://{host}/career?company=acme&career_ns=job_search")
            self.assertEqual((host, None, "acme"), (row["host"], row["tenant"], row["company"]))

    def test_a_classic_url_without_company_says_so(self):
        row = T.identify("https://career012.successfactors.eu/career?career_ns=job_search")
        self.assertIsNone(row["company"])
        self.assertIn("names no company=", row["tenant_unresolved"])

    def test_the_other_direction_per_tenant_hosts_keep_their_host_as_tenant(self):
        for host in ("performancemanager5.successfactors.eu", "career.successfactors.eu",
                     "xcareer012.successfactors.eu", "career012.successfactors.eu.example.com"):
            row = T.identify(f"https://{host}/career?company=acme")
            self.assertNotIn("company", row, host)
            self.assertNotIn("tenant_unresolved", row, host)

    def test_scan_never_offers_the_shared_host(self):
        d = tempfile.mkdtemp()
        urls, cfg = os.path.join(d, "u.txt"), os.path.join(d, "c.yml")
        with open(urls, "w", encoding="utf-8") as fh:
            fh.write(CLASSIC + "\n")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("boards:\n  successfactors:\n    enabled: true\n    employers: [\"jobs.bcv.ch\"]\n")
        a = argparse.Namespace(urls=urls, config=cfg, no_follow=True, probe=False)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            T.cmd_scan(a)
        [row] = [json.loads(l) for l in out.getvalue().splitlines() if l.strip()]
        self.assertEqual(("successfactors", None, "tenant-unresolved", False),
                         (row["provider"], row["tenant"], row["board_state"], row["offer"]))
        self.assertIn("banquepict", row["tenant_unresolved"])


if __name__ == "__main__":
    unittest.main()
