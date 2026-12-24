"""Q92 (owner, 2026-12-24, « ok pour a », #2807): AES128-SHA is accepted for `merkava.mrp.gov.il` ONLY.

Two directions: that one host gets a context whose sole cipher is AES128-SHA, with verification intact; every
other host keeps exactly what it had (the default, or its own embedded chain), and no name near it inherits it.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import os
import ssl
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import _tls  # noqa: E402

HOST = "merkava.mrp.gov.il"


def names(ctx):
    return {c["name"] for c in ctx.get_ciphers()}


class TheOneHost(unittest.TestCase):

    def test_merkava_gets_aes128_sha_and_nothing_weaker_than_the_default_checks(self):
        ctx = _tls.context_for(HOST)
        self.assertIsNotNone(ctx)
        self.assertIn("AES128-SHA", names(ctx))
        # below TLS 1.3 (whose suites set_ciphers does not touch, and maximum_version disables), the ONE
        # cipher, not a widened list; OpenSSL labels AES128-SHA's protocol «SSLv3», where it was defined
        legacy = {c["name"] for c in ctx.get_ciphers() if c["protocol"] != "TLSv1.3"}
        self.assertEqual(legacy, {"AES128-SHA"})
        self.assertEqual(ctx.maximum_version, ssl.TLSVersion.TLSv1_2)
        self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)      # verification untouched
        self.assertTrue(ctx.check_hostname)
        self.assertEqual(_tls.LEGACY_CIPHERS, {HOST: "AES128-SHA"})


class EveryOtherHost(unittest.TestCase):

    def test_no_other_name_inherits_it(self):
        for other in ("mrp.gov.il", "www.merkava.mrp.gov.il", "x.merkava.mrp.gov.il", "merkava.mrp.gov.il.example",
                      "notmerkava.mrp.gov.il", "MERKAVA.MRP.GOV.IL", "merkava.mrp.gov.il:443", "gov.il",
                      "www.jobup.ch", "www.hays.com", ""):
            self.assertIsNone(_tls.context_for(other), other)

    def test_the_default_context_still_excludes_aes128_sha(self):
        self.assertNotIn("AES128-SHA", names(ssl.create_default_context()))

    def test_hosts_with_their_own_chain_keep_it_and_get_no_legacy_cipher(self):
        for host in _tls.CHAINS:
            ctx = _tls.context_for(host)
            self.assertIsNotNone(ctx, host)
            self.assertNotIn("AES128-SHA", names(ctx), host)
            self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED, host)
        self.assertNotIn(HOST, _tls.HOSTS)                         # the chain table is not touched


if __name__ == "__main__":
    unittest.main()
