"""`weworkremotely.py` (#2615): invented feeds in the board's form. No test here reaches the network."""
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
    spec = importlib.util.spec_from_file_location("_t_weworkremotely", os.path.join(SCRIPTS, "weworkremotely.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://weworkremotely.com"
UK = "🇨🇦 Canada, 🇬🇧 United Kingdom of Great Britain and Northern Ireland, and 🇵🇱 Poland"


def item(slug, title="Invented Co: Invented Designer", expires="Tue, 19 Jan 2099 16:23:58 +0000", country="", region="Anywhere in the World"):
    return (f'<item> <media:content url="x"/> <title>{title}</title> <region>{region}</region> <country>{country}</country> '
            f'<state>New York</state> <skills></skills> <category>Design</category> <type>Contract</type> '
            f'<description>&lt;p&gt;Write to invented.person@example.org or +1 555 000 0000&lt;/p&gt;</description> '
            f'<pubDate>Sun, 20 Dec 2099 16:23:58 +0000</pubDate> <expires_at>{expires}</expires_at> '
            f'<guid>{B}/remote-jobs/{slug}</guid> <link>{B}/remote-jobs/{slug}?utm_source=rss</link> </item>')


def feed(*items):
    return '<?xml version="1.0"?><rss><channel><title>WWR</title>' + "".join(items) + "</channel></rss>"


class TheRecord(unittest.TestCase):
    def test_the_item_s_own_fields_the_employer_from_the_title_and_never_the_description(self):
        r = load().record(item("invented-co-designer", country=UK))
        self.assertEqual(r, {"source": "weworkremotely", "country": None, "ledger_id": "weworkremotely:invented-co-designer",
                             "id": "invented-co-designer", "title": "Invented Designer", "employer": "Invented Co",
                             "region": "Anywhere in the World",
                             "eligible": ["Canada", "United Kingdom of Great Britain and Northern Ireland", "Poland"],
                             "state": "New York", "category": "Design", "contract": "Contract",
                             "posted": "2099-12-20", "closes": "2099-01-19", "remote": True, "url": f"{B}/remote-jobs/invented-co-designer"})
        for leak in ("invented.person", "example.org", "555 000"):
            self.assertNotIn(leak, json.dumps(r))

    def test_eligibility_is_split_on_the_flags_and_a_flagless_name_is_kept_whole(self):
        m = load()
        self.assertEqual((m.eligible("🇺🇸 United States of America"), m.eligible(""), m.eligible("Bosnia and Herzegovina")),
                         (["United States of America"], [], ["Bosnia and Herzegovina"]))

    def test_no_board_guid_or_no_title_cannot_be_named(self):
        m = load()
        self.assertIsNone(m.record(item("x").replace(f"<guid>{B}/remote-jobs/x</guid>", "<guid>https://elsewhere.example/x</guid>")))
        self.assertIsNone(m.record(item("y", title="")))


class ARun(unittest.TestCase):
    def run_list(self, pages, *extra):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (200, feed())))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", *extra])
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_every_feed_merged_by_guid_an_expired_one_set_aside_and_the_pages_never_asked(self):
        m = load()
        pages = {f"{B}/remote-jobs.rss": (200, feed(item("a"), item("b", expires="Mon, 01 Jan 2001 00:00:00 +0000"))),
                 f"{B}/categories/remote-design-jobs.rss": (200, feed(item("a"), item("c")))}
        got, err, code, asked = self.run_list(pages)
        self.assertEqual(([r["id"] for r in got], code), (["a", "c"], 0))
        self.assertEqual(asked, [B + p for p in m.FEEDS])
        self.assertIn("2 emitted of the 3 distinct adverts in 12 feeds (4 items); 1 past `expires_at`, 0 that do not read", err)

    def test_a_feed_that_does_not_answer_is_said_and_the_run_is_partial(self):
        got, err, code, asked = self.run_list({f"{B}/remote-jobs.rss": (404, ""), f"{B}/categories/remote-design-jobs.rss": (200, feed(item("c")))})
        self.assertEqual(([r["id"] for r in got], code), (["c"], 6))
        self.assertIn("/remote-jobs.rss (HTTP 404)", err)

    def test_an_unreadable_item_makes_the_run_partial(self):
        got, err, code, asked = self.run_list({f"{B}/remote-jobs.rss": (200, feed(item("a"), item("z", title="")))})
        self.assertEqual(([r["id"] for r in got], code), (["a"], 6))

    def test_limit_caps_what_is_emitted(self):
        got, err, code, asked = self.run_list({f"{B}/remote-jobs.rss": (200, feed(item("a"), item("b"), item("c")))}, "--limit", "2")
        self.assertEqual([r["id"] for r in got], ["a", "b"])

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
            m.request(f"{B}/remote-jobs.rss")
        self.assertIn("Claude-User", sent[0])
        self.assertNotIn("ClaudeBot", sent[0])


if __name__ == "__main__":
    unittest.main()
