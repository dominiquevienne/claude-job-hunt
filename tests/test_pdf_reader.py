"""The shared PDF reader in `employmentgovsc.py` (#2600): two forms a writer may use, on PDFs built here.

The South African Public Service Vacancy Circular of 4 December 2026 (PDF-1.6) read as 0 pages: it ends
its lines with a lone CR (`stream\\r … \\rendstream`), and the reader wanted `\\n`. PDF 1.5 also lets a
writer pack its page and font dictionaries into a compressed object stream (`/Type /ObjStm`). Both are
built below with the standard library, around invented text; no real document is kept in the repository
(its posts name people). No test here reaches the network.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import importlib.util
import os
import sys
import unittest
import zlib

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_pdf_reader", os.path.join(SCRIPTS, "employmentgovsc.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TEXT = b"BT /F1 12 Tf 72 700 Td (POST 9/99: INVENTED CLERK) Tj 0 -20 Td (CLOSING DATE: 1 January 2099) Tj ET"
PAGE = b"<</Type/Page/Resources<</Font<</F1 5 0 R>>>>/Contents 4 0 R>>"
FONT = b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"


def obj(num, body, eol=b"\n"):
    return b"%d 0 obj%s%s%sendobj%s" % (num, eol, body, eol, eol)


def stream(num, data, eol=b"\n", length=None):
    z = zlib.compress(data)
    ln = b"%d" % len(z) if length is None else length
    return obj(num, b"<</Filter/FlateDecode/Length " + ln + b">>" + eol + b"stream" + eol + z + eol + b"endstream", eol)


def lines(mod, raw):
    return [line for page in mod.pdf_lines(raw) for _x, _y, line in page]


class TheReaderTakesALoneCarriageReturn(unittest.TestCase):
    def test_a_lone_cr_around_the_stream_still_reads_the_page(self):
        m = load()
        cr = b"\r"
        raw = b"%PDF-1.6" + cr + obj(3, PAGE, cr) + stream(4, TEXT, cr) + obj(5, FONT, cr) + b"%%EOF"
        self.assertEqual(lines(m, raw), ["POST 9/99: INVENTED CLERK", "CLOSING DATE: 1 January 2099"])

    def test_without_a_direct_length_the_data_runs_to_endstream_less_the_lone_cr(self):
        m = load()
        cr = b"\r"
        raw = b"%PDF-1.6" + cr + obj(3, PAGE, cr) + stream(4, TEXT, cr, length=b"9 0 R") + obj(5, FONT, cr) + obj(9, b"0", cr)
        self.assertEqual(lines(m, raw), ["POST 9/99: INVENTED CLERK", "CLOSING DATE: 1 January 2099"])

    def test_an_unfiltered_stream_without_a_direct_length_ends_before_its_end_of_line(self):
        m = load()
        for eol in (b"\r", b"\n", b"\r\n"):
            with self.subTest(eol=eol):
                body = b"<</Length 9 0 R>>" + eol + b"stream" + eol + TEXT + eol + b"endstream"
                self.assertEqual(m._stream(body), TEXT)

    def test_the_usual_crlf_and_lf_still_read(self):
        m = load()
        for eol in (b"\n", b"\r\n"):
            with self.subTest(eol=eol):
                raw = b"%PDF-1.4\n" + obj(3, PAGE, eol) + stream(4, TEXT, eol) + obj(5, FONT, eol)
                self.assertEqual(len(lines(m, raw)), 2)


class TheReaderOpensObjectStreams(unittest.TestCase):
    def objstm(self, members):
        head = b" ".join(b"%d %d" % (n, off) for n, off in self._offsets(members)) + b" "
        body = b"".join(b for _n, b in members)
        z = zlib.compress(head + body)
        return obj(7, b"<</Type/ObjStm/N %d/First %d/Filter/FlateDecode/Length %d>>\nstream\n" % (len(members), len(head), len(z))
                   + z + b"\nendstream")

    @staticmethod
    def _offsets(members):
        out, at = [], 0
        for n, b in members:
            out.append((n, at))
            at += len(b)
        return out

    def test_the_page_and_its_font_packed_in_an_object_stream_are_read(self):
        m = load()
        raw = b"%PDF-1.5\n" + stream(4, TEXT) + self.objstm([(3, PAGE + b" "), (5, FONT + b" ")])
        self.assertEqual(lines(m, raw), ["POST 9/99: INVENTED CLERK", "CLOSING DATE: 1 January 2099"])

    def test_each_packed_object_ends_where_the_next_begins(self):
        m = load()
        objs = m._objects(b"%PDF-1.5\n" + self.objstm([(3, PAGE), (5, FONT)]))
        self.assertEqual((objs[3], objs[5]), (PAGE, FONT))

    def test_a_number_defined_at_top_level_keeps_that_body(self):
        m = load()
        objs = m._objects(b"%PDF-1.5\n" + obj(5, b"<</Top 1>>") + self.objstm([(3, PAGE), (5, FONT)]))
        self.assertEqual(objs[5].strip(), b"<</Top 1>>")


class TheTextMatrixScales(unittest.TestCase):
    """#2654: `10 0 0 10 x y Tm` with a one-point font is ten-point text, and its `Td` moves ten points a unit."""

    @staticmethod
    def page(text):
        return b"%PDF-1.4\n" + obj(3, PAGE) + stream(4, text) + obj(5, FONT)

    def test_a_scaled_matrix_moves_in_scaled_units(self):
        m = load()
        text = (b"BT /F1 1 Tf 10 0 0 10 50 700 Tm (LEFT COLUMN) Tj 0 -1.2 Td (SECOND LINE) Tj ET "
                b"BT /F1 1 Tf 10 0 0 10 300 700 Tm (RIGHT COLUMN) Tj 2.5 -1.2 Td (INDENTED) Tj ET")
        objs = m._objects(self.page(text))
        (_n, contents, fonts), = m._page_objects(objs)
        runs = m._runs(m._stream(objs[contents[0]]), {}, fonts, m._metrics(objs))
        self.assertEqual([(y, x, t, s) for y, x, t, s, _w in runs],
                         [(700.0, 50.0, "LEFT COLUMN", 10.0), (688.0, 50.0, "SECOND LINE", 10.0),
                          (700.0, 300.0, "RIGHT COLUMN", 10.0), (688.0, 325.0, "INDENTED", 10.0)])
        # widths in page points: the default 500 units a character, at ten points — not a tenth of that
        self.assertEqual([w for *_r, w in runs], [55.0, 55.0, 60.0, 40.0])

    def test_a_vertical_scale_of_its_own(self):
        m = load()
        text = b"BT /F1 2 Tf 3 0 0 5 10 500 Tm (A) Tj 4 -2 Td (B) Tj ET"
        objs = m._objects(self.page(text))
        (_n, contents, fonts), = m._page_objects(objs)
        runs = m._runs(m._stream(objs[contents[0]]), {}, fonts, m._metrics(objs))
        self.assertEqual([(y, x, s) for y, x, _t, s, _w in runs], [(500.0, 10.0, 10.0), (490.0, 22.0, 10.0)])

    def test_the_unscaled_matrix_reads_as_before(self):
        m = load()
        text = b"BT /F1 12 Tf 1 0 0 1 72 700 Tm (ONE) Tj 0 -20 Td (TWO) Tj ET"
        self.assertEqual([(x, y, line) for page in m.pdf_lines(self.page(text)) for x, y, line in page],
                         [(72.0, 700.0, "ONE"), (72.0, 680.0, "TWO")])


if __name__ == "__main__":
    unittest.main()
