"""Four readers that returned zero while their site answered — 2026-12-10.

`eleman` (an `id` added to the card), `jobindex` (the results block renamed),
`jobbkk` (the store's three keys renamed) and `eezy` (the whole site replaced).
Fixtures are cut from the pages read that day; names, addresses and numbers of
persons are invented. No network.
"""
import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location("_sante_a_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(fn, *args, **kw):
    """`(exit code or None, records, stderr)`."""
    out, err, code = io.StringIO(), io.StringIO(), None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*args, **kw)
        except SystemExit as e:
            code = e.code
    text = out.getvalue()
    rows = [json.loads(l) for l in text.splitlines() if l.startswith("{\"")]
    return code, rows, err.getvalue()


class ElemanCardsCarryAnIdAfterTheirClass(unittest.TestCase):
    CARD = ('<div class="c-box__body ilan_listeleme_bol %s" id="ilan_id_%d"> <a href="https://www.eleman.net/is-ilani/%s-i%d" title="x iş ilanı" target="_blank"> '
            '<h3 class="c-showcase-box__title u-gap-bottom-xsmall">%s <div class="ilantik-grubu"><div class="ilantik" title="Telefonla başvuru yapabilirsiniz."> '
            '<span class="ilantik-ikon"><i class="hgi"></i></span></div> <div class="ilantik" title="Maaş Bilgisi Olan"><span class="ilantik-ikon"><i class="hgi"></i></span></div></div></h3> '
            '<div class="l-flex"><span class="c-showcase-box__body c-showcase-box c-showcase-box--lite"> <span class="c-showcase-box__subtitle"><i class="hgi"></i> NWG SERVİS <br> '
            '<i class="hgi"></i> İstanbul Anadolu - Ataşehir</span> <span class="c-showcase-box__text u-equalize-line-height " style="x"><i class="hgi hgi-eraser-add"></i> '
            '<span style="line-height:1;">Yemek Kartı</span></span> <span class="c-showcase-box__text " style="line-height:1.5;">Temizlik personelleri alınacaktır...</span></span> '
            '<div class="u-flex"></div></div> </a></div>')
    PAGER = '<select><option value="0" selected="selected">1 / 1</option></select>'

    def test_a_card_with_an_id_is_read_whole(self):
        mod = load("eleman")
        page = self.PAGER + self.CARD % ("", 4823036, "temizlik-gorevlisi", 4823036, "Temizlik Görevlisi") \
            + self.CARD % ("renkli-ilan", 4823033, "merchandiser", 4823033, "Merchandiser")
        mod.request = lambda url: (200, page)
        code, rows, err = run(mod.cmd_list, argparse.Namespace(city=None, pages=10, limit=None))
        self.assertIsNone(code, err)
        self.assertEqual([(r["id"], r["title"], r["employer"], r["place"], r["benefits"], r["apply_by_telephone"], r["salary_stated"], r["highlighted"]) for r in rows],
                         [("4823036", "Temizlik Görevlisi", "NWG SERVİS", "İstanbul Anadolu - Ataşehir", "Yemek Kartı", True, True, False),
                          ("4823033", "Merchandiser", "NWG SERVİS", "İstanbul Anadolu - Ataşehir", "Yemek Kartı", True, True, True)])
        self.assertIn("2 emitted over 1 page(s)", err)

    def test_an_ad_past_its_own_closing_date_is_not_emitted(self):
        mod = load("eleman")
        ld = {"@type": "JobPosting", "title": "Garson", "datePosted": "2026-11-01", "validThrough": "2026-12-09", "description": "x"}
        page = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"
        mod.request = lambda url: (200, page)
        a = argparse.Namespace(url="https://www.eleman.net/is-ilani/garson-i1")
        mod.utc_today = lambda: datetime.date(2026, 12, 10)
        code, rows, err = run(mod.cmd_ad, a)
        self.assertEqual((code, rows), (3, []))
        self.assertIn("closed on 2026-12-09", err)
        mod.utc_today = lambda: datetime.date(2026, 12, 9)   # its last day still counts
        code, rows, err = run(mod.cmd_ad, a)
        self.assertEqual((code, rows[0]["valid_through"]), (None, "2026-12-09"))


if __name__ == "__main__":
    unittest.main()
