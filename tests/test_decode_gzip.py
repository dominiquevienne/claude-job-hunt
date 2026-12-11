"""A gzip body nobody asked for is undone where bodies are decoded, and never read as a charset fault (#2158)."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import gzip
import io
import os
import sys
import unittest
from email.message import Message

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _decode  # noqa: E402

TEXT = '<?xml version="1.0" encoding="UTF-8"?><loc>Vânzări și servicii</loc>' * 20


class AGzipBodyNobodyAskedForIsUndone(unittest.TestCase):

    def setUp(self):
        saved = set(_decode._WARNED)
        _decode._WARNED.clear()
        self.addCleanup(lambda: (_decode._WARNED.clear(), _decode._WARNED.update(saved)))

    def read(self, raw, encoding=None):
        h, err = Message(), io.StringIO()
        h["Content-Type"] = "application/xml; charset=utf-8"
        if encoding:
            h["Content-Encoding"] = encoding
        with contextlib.redirect_stderr(err):
            return _decode.decode_body(raw, h), err.getvalue()

    def test_gzip_is_undone_whether_or_not_the_headers_say_so(self):
        for encoding in (None, "gzip"):
            with self.subTest(encoding):
                self.assertEqual(self.read(gzip.compress(TEXT.encode()), encoding), ((TEXT, "utf-8"), ""))
        self.assertEqual(_decode.decode_body(gzip.compress(TEXT.encode()))[0], TEXT, "a caller without headers")

    def test_a_body_the_caller_already_decompressed_is_left_alone(self):
        self.assertEqual(self.read(TEXT.encode(), "gzip"), ((TEXT, "utf-8"), ""))

    def test_a_cut_gzip_body_is_named_as_such_and_never_raises(self):
        (text, _enc), err = self.read(gzip.compress(TEXT.encode())[:-30], "gzip")
        self.assertNotIn("servicii", text)
        self.assertIn("the body is gzip and does not decompress", err)
        self.assertIn("not a change of the page", err)

    def test_the_readable_arbiter_gets_it_too(self):
        self.assertEqual(_decode.decode_body_readable(gzip.compress(TEXT.encode()))[0], TEXT)


if __name__ == "__main__":
    unittest.main()
