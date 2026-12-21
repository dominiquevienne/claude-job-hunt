"""`lesopportunites.py` (#2629): invented pages in the site's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_lesopportunites", os.path.join(SCRIPTS, "lesopportunites.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://www.lesopportunites.com"
L = f"{B}/type/avis-de-recrutement/"
FEED = f"{L}feed/"
ROOT = f'<a href="{B}/tchad">Tchad</a><a href="{L}">Avis de recrutement</a>'


def url(slug, pays="tchad", dom="administration"):
    return f"{B}/opportunite/{pays}/avis-de-recrutement/{dom}/{slug}/"


def card(slug, title="Une ONG inventée recrute un comptable", pays="Tchad", **kw):
    return ('<div class="banner row bg-grey m-bottom-2"><div class="post-feature"><a href="' + url(slug, **kw) + '"><img/></a></div>'
            f'<div class="post-detail"><h3 class="title text-primary"><a href="{url(slug, **kw)}">{title}</a></h3>'
            f'<div class="post-pays text-right col-md-6"><a href=\'{B}/tchad\' class=\'text-black\'><i class=\'fa fa-map-marker\'></i> <i>{pays}</i></a></div>'
            f'<a href=\'{L}\' class=\'btn\'>Avis de recrutement</a></div></div>')


def page(slugs, links=(), feed=True, **kw):
    head = f'<link rel="alternate" type="application/rss+xml" title="Flux" href="{FEED}" />' if feed else ""
    pager = "".join(f'<a href="{L}page/{n}/">{n}</a>' for n in links)
    return head + f'<a href="{L}">Avis</a>' + "".join(card(s, **kw) for s in slugs) + pager


def rss(*dated):
    items = "".join(f"<item><title>x</title><link>{url(s)}?utm_source=rss&#038;utm_medium=rss</link><pubDate>{d}</pubDate></item>"
                    for s, d in dated)
    return f"<rss><channel><link>{L}</link>{items}</channel></rss>"


class TheRecord(unittest.TestCase):
    def test_the_card_s_title_country_and_address_and_the_feed_s_day(self):
        m = load()
        r = m.record(card("ong-recrute-comptable"), m.feed_dates(rss(("ong-recrute-comptable", "Sat, 19 Dec 2099 08:52:19 +0000"))))
        self.assertEqual(r, {"source": "lesopportunites", "country": "TD", "pays": "Tchad",
                             "ledger_id": "lesopportunites:ong-recrute-comptable", "id": "ong-recrute-comptable",
                             "title": "Une ONG inventée recrute un comptable", "employer": None, "domain": "administration",
                             "posted": "2099-12-19", "url": url("ong-recrute-comptable")})

    def test_a_card_older_than_the_feed_has_no_day_and_a_region_no_code(self):
        r = load().record(card("vieux", pays="Afrique"), {})
        self.assertEqual((r["posted"], r["country"], r["pays"]), (None, None, "Afrique"))

    def test_a_card_with_no_title_or_another_type_s_address_cannot_be_named(self):
        m = load()
        other = card("x").replace("/avis-de-recrutement/administration/", "/bourses/master/")
        self.assertEqual([m.record(card("x", title=" "), {}), m.record(other, {})], [None, None])


class ARun(unittest.TestCase):
    def run_list(self, pages, *argv):
        m = load()
        asked = []
        m.request = lambda u: (asked.append(u), pages.get(u, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", *argv])
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def full(self, start):
        return [f"a{start + i}" for i in range(10)]

    def test_the_root_s_list_its_feed_then_the_linked_pages_lowest_first_up_to_pages(self):
        pages = {f"{B}/": (200, ROOT), L: (200, page(self.full(0), links=(2, 3, 99))),
                 FEED: (200, rss(("a0", "Sat, 19 Dec 2099 08:52:19 +0000"))),
                 f"{L}page/2/": (200, page(self.full(10), links=(3, 99))), f"{L}page/3/": (200, page(self.full(20), links=(4, 99)))}
        recs, err, code, asked = self.run_list(pages, "--pages", "2")
        self.assertEqual((len(recs), code, asked), (20, 0, [f"{B}/", L, FEED, f"{L}page/2/"]))
        self.assertEqual([r["posted"] for r in recs if r["posted"]], ["2099-12-19"])
        self.assertIn("of the 99 the list links", err)

    def test_a_short_page_before_the_last_is_a_partial_run_and_the_last_page_may_be_short(self):
        short = {f"{B}/": (200, ROOT), L: (200, page(self.full(0)[:7], links=(2,))), FEED: (200, rss(("a0", "Sat, 19 Dec 2099 08:52:19 +0000"))),
                 f"{L}page/2/": (200, page(["b1"], links=(1,)))}
        self.assertEqual(self.run_list(short)[2], 6)
        last = dict(short, **{L: (200, page(self.full(0), links=(2,)))})
        recs, err, code, asked = self.run_list(last)
        self.assertEqual((len(recs), code), (11, 0))

    def test_a_root_without_the_list_a_list_without_its_feed_or_an_empty_feed_stops(self):
        feed = (200, rss(("a0", "Sat, 19 Dec 2099 08:52:19 +0000")))
        for pages in ({f"{B}/": (200, f'<a href="{B}/tchad">x</a>')},
                      {f"{B}/": (200, ROOT), L: (200, page(self.full(0), feed=False)), FEED: feed},
                      {f"{B}/": (200, ROOT), L: (200, page(self.full(0))), FEED: (200, rss())}):
            recs, err, code, asked = self.run_list(pages)
            self.assertEqual((recs, code), ([], 6))

    def test_a_root_that_no_longer_links_the_list_is_not_followed_to_it(self):
        feed = (200, rss(("a0", "Sat, 19 Dec 2099 08:52:19 +0000")))
        pages = {f"{B}/": (200, f'<a href="{B}/tchad">x</a>'), L: (200, page(self.full(0))), FEED: feed}
        recs, err, code, asked = self.run_list(pages)
        self.assertEqual((recs, code, asked), ([], 6, [f"{B}/"]))

    def test_a_list_with_no_card_and_no_pager_is_a_partial_run_not_an_empty_success(self):
        pages = {f"{B}/": (200, ROOT), L: (200, page([])), FEED: (200, rss(("a0", "Sat, 19 Dec 2099 08:52:19 +0000")))}
        self.assertEqual(self.run_list(pages)[1:3][1], 6)

    def test_an_unreadable_card_is_a_partial_run(self):
        pages = {f"{B}/": (200, ROOT), L: (200, page(self.full(0)[:9]) + card("z", title="")),
                 FEED: (200, rss(("a0", "Sat, 19 Dec 2099 08:52:19 +0000")))}
        self.assertEqual(self.run_list(pages)[2], 6)


class TheRequest(unittest.TestCase):
    def test_another_host_another_path_or_a_query_is_never_sent(self):
        m = load()
        m.gate = lambda u: self.fail(f"gated {u}")
        for u in ("https://lesopportunites.example/", f"http://www.lesopportunites.com/", url("x"), f"{B}/type/bourses/",
                  f"{L}?s=x", f"{L}page/2/?x=1", f"{B}/wp-json/", f"{L}page/x/", f"{B}/conditions-generales-dutilisation/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(u)
            self.assertEqual(e.exception.code, 7, u)

    def test_the_rules_are_asked_before_the_request(self):
        m = load()
        order = []
        m.gate = lambda u: order.append(("gate", u))
        m._gated = type("G", (), {"urlopen": staticmethod(lambda *a, **k: (order.append(("sent",)), (_ for _ in ()).throw(OSError("x")))[1])})
        m._PACES[m.HOST] = type("P", (), {"wait": lambda self: None})()
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            m.request(f"{L}page/2/")
        self.assertEqual(order, [("gate", f"{L}page/2/"), ("sent",)])


if __name__ == "__main__":
    unittest.main()
