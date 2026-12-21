"""`chiletrabajos.py` (#2613): an invented feed in the board's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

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


def load():
    spec = importlib.util.spec_from_file_location("_t_chiletrabajos", os.path.join(SCRIPTS, "chiletrabajos.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://www.chiletrabajos.cl"
TODAY = datetime.date.today()
ROOT = f'<a href="{B}/encuentra-un-empleo">Ofertas</a><a href="{B}/rss.xml">RSS</a><a href="{B}/terminos-y-condiciones">T</a>'


def ago(n):
    return (TODAY - datetime.timedelta(days=n)).isoformat()


def item(gid, title="Cajer@ Inventad@ | Santiago", days=1, link=None, desc="Escribir a persona.inventada@example.org, +56 9 0000 0000"):
    link = link if link is not None else f"{B}/trabajo/cajer-inventad-{gid}"
    return (f"<item> <category>Ventas / Comercial</category><title>{title}</title> <link>{link}</link> "
            f"<description>{desc}</description> <author>chiletrabajos</author><pubDate>{ago(days)}T11:12:28Z</pubDate> <guid>{gid}</guid> </item>")


def feed(*items):
    return ('<?xml version="1.0"?><rss><channel><title>Chiletrabajos</title><lastBuildDate>Thu, 17 Dec 2099 10:34:01 -0300</lastBuildDate>'
            + "".join(items) + "</channel></rss>")


class TheRecord(unittest.TestCase):
    def test_the_item_s_own_fields_the_city_split_from_the_title_and_never_the_description(self):
        m = load()
        r = m.record(item("101"))
        self.assertEqual(r, {"source": "chiletrabajos", "country": "CL", "ledger_id": "chiletrabajos:101", "id": "101",
                             "title": "Cajer@ Inventad@", "place": "Santiago", "category": "Ventas / Comercial",
                             "posted": ago(1), "url": f"{B}/trabajo/cajer-inventad-101"})
        for leak in ("persona.inventada", "example.org", "0000 0000"):
            self.assertNotIn(leak, json.dumps(r))

    def test_a_title_with_no_city_keeps_the_whole_title(self):
        r = load().record(item("102", title="Vendedor &amp; Cajero"))
        self.assertEqual((r["title"], r["place"]), ("Vendedor & Cajero", None))

    def test_no_guid_title_or_board_link_cannot_be_named(self):
        m = load()
        for bad in (item(""), item("103", title=""), item("104", link="https://elsewhere.example/trabajo/x-104"), item("x1")):
            self.assertIsNone(m.record(bad))


class ARun(unittest.TestCase):
    def run_list(self, pages, *extra):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", *extra])
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def pages(self, *items):
        return {B + "/": (200, ROOT), f"{B}/rss.xml": (200, feed(*items))}

    def test_the_feed_the_root_writes_in_one_request_and_the_window(self):
        got, err, code, asked = self.run_list(self.pages(item("1", days=1), item("2", days=40), item("3", days=29), item("1", days=1)))
        self.assertEqual(([r["id"] for r in got], code, asked), (["1", "3"], 0, [B + "/", f"{B}/rss.xml"]))
        self.assertIn("2 emitted of the 4 items in the feed (built Thu, 17 Dec 2099 10:34:01 -0300); 1 published before", err)

    def test_a_wider_window(self):
        got, err, code, asked = self.run_list(self.pages(item("1"), item("2", days=40)), "--days", "60")
        self.assertEqual([r["id"] for r in got], ["1", "2"])

    def test_an_unreadable_item_makes_the_run_partial_after_the_others(self):
        got, err, code, asked = self.run_list(self.pages(item("1"), item("", title="x")))
        self.assertEqual(([r["id"] for r in got], code), (["1"], 6))

    def test_limit_caps_what_is_emitted(self):
        got, err, code, asked = self.run_list(self.pages(item("1"), item("2"), item("3")), "--limit", "2")
        self.assertEqual([r["id"] for r in got], ["1", "2"])

    def test_a_root_without_the_feed_and_an_empty_feed_are_changed_pages_not_an_empty_board(self):
        self.assertEqual(self.run_list({B + "/": (200, "<html></html>")})[2], 6)
        got, err, code, asked = self.run_list(self.pages())
        self.assertEqual((got, code), ([], 6))

    def test_every_request_is_sent_under_claude_user(self):
        m = load()
        sent = []

        class Stop(Exception):
            pass

        def fake_open(req, timeout=None):
            sent.append(req.get_header("User-agent"))
            raise Stop()
        m.gate = lambda url: {"allowed": True}
        m.Pace = lambda host, own=0.0: type("P", (), {"wait": lambda self: None})()
        self.addCleanup(setattr, m._gated, "urlopen", m._gated.urlopen)
        m._gated.urlopen = fake_open
        with self.assertRaises(Stop):
            m.request(f"{B}/rss.xml")
        self.assertIn("Claude-User", sent[0])
        self.assertNotIn("ClaudeBot", sent[0])


if __name__ == "__main__":
    unittest.main()
