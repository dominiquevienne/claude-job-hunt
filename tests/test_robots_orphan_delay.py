"""#2851: a `Crawl-delay` outside any group binds the whole host. Specimen: `www.iimjobs.com/robots.txt`, read
2026-12-23 17:51:26Z, in its own shape (the middle `Disallow` lines shortened). No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "skills", "job-scan", "scripts"))
import _robots  # noqa: E402

IIMJOBS = ("User-agent: *\nDisallow: /components/\nDisallow: /old/\nUser-agent: Yandex\nDisallow: / \n\n"
           "Sitemap: https://www.iimjobs.com/revamp_sitemap_index.xml\n\nCrawl-delay: 10\n")


class AnOrphanCrawlDelayBindsTheHost(unittest.TestCase):
    def test_the_iimjobs_specimen_gives_ten_seconds_to_us_and_to_star(self):
        self.assertEqual(_robots.delay_for(IIMJOBS), 10.0)
        self.assertEqual(_robots.delay_for(IIMJOBS, agents=("*",)), 10.0)

    def test_the_orphan_follows_a_sitemap_line_or_a_group_that_refuses_everything(self):
        after_sitemap = "User-agent: *\nDisallow: /x\nSitemap: https://h.example/s.xml\nCrawl-delay: 4\n"
        after_block_all = "User-agent: *\nDisallow: /x\nUser-agent: BadBot\nDisallow: /\nCrawl-delay: 6\n"
        before_any_group = "Crawl-delay: 3\nUser-agent: *\nDisallow: /x\n"
        self.assertEqual(_robots.delay_for(after_sitemap), 4.0)
        self.assertEqual(_robots.delay_for(after_block_all), 6.0)
        self.assertEqual(_robots.delay_for(before_any_group), 3.0)

    def test_the_orphan_does_not_change_what_the_rules_allow(self):
        self.assertEqual(_robots._groups(IIMJOBS)[1], ({"yandex"}, [("disallow", "/")]))

    def test_a_delay_inside_a_named_group_still_binds_only_that_group(self):
        body = "User-agent: *\nDisallow: /x\n\nUser-agent: Yandex\nDisallow: /y\nCrawl-delay: 10\n"
        self.assertIsNone(_robots.delay_for(body))
        self.assertEqual(_robots.delay_for(body, agents=("yandex",)), 10.0)

    def test_a_delay_followed_by_more_rules_of_its_group_is_the_group_s(self):
        body = "User-agent: *\nDisallow: /x\nUser-agent: Yandex\nDisallow: /\n\nCrawl-delay: 10\nDisallow: /z\n"
        self.assertIsNone(_robots.delay_for(body))

    def test_a_group_s_own_delay_wins_for_that_group(self):
        body = "User-agent: *\nCrawl-delay: 2\nDisallow: /x\nUser-agent: Yandex\nDisallow: /\n\nCrawl-delay: 10\n"
        self.assertEqual(_robots.delay_for(body), 2.0)

    def test_a_file_without_a_delay_still_gives_none(self):
        self.assertIsNone(_robots.delay_for("User-agent: *\nDisallow: /x\n\nSitemap: https://h.example/s.xml\n"))


if __name__ == "__main__":
    unittest.main()
