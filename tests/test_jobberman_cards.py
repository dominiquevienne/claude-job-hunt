"""The cards of `jobberman.py` in the layout its hosts serve since 2026-12 (no test here reaches the network)."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import argparse
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


class TheTileCardGivesEachFieldFromItsOwnBlock(unittest.TestCase):
    """Cards LIVE 2026-12-10 07:23Z, reduced (images, icons, styles and the footer's buttons dropped). With the
    reader of the earlier layout, the first one gave the employer as the place, no salary, and the badges and
    the excerpt as the function.

    Mutated (`-B`, detached copy): the tile branch removed -> the naira and the recent cases redden; the place
    and the job type swapped -> the naira case; `salary_min` kept under «Less than» -> the shilling case; the
    function taken from a tile without a link -> the confidential case; the
    excerpt emitted unscrubbed -> the contact case."""

    NAIRA = 'aria-labelledby="job-1284635-title" > <div class="flex items-center gap-3 border-b border-surface-divider p-4 lg:gap-4 lg:p-6"> <span class="select-none text-xl shrink-0 rounded-full border-2 border-white object-contain" >A</span> <div class="flex min-w-0 flex-1 flex-col gap-2"> <h3 id="job-1284635-title" class="line-clamp-2 text-xl font-bold leading-6 text-text-primary"> <a href="https://www.jobberman.com/listings/product-manager-gmz7w0" class="hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-btn-tertiary" data-cy="listing-title-link" title="Product Manager" >Product Manager</a> </h3> <p class="flex items-center gap-1 text-sm font-normal leading-5 lg:text-base lg:leading-6"> <svg></svg> <span class="truncate text-text-secondary">App Global Technologies</span> </p> </div> </div> <div class="flex flex-wrap items-center gap-4 px-4 pb-2 pt-4 lg:px-6 lg:pb-3"> <span class="inline-flex items-center gap-2 text-sm font-semibold leading-5 lg:text-base lg:leading-6 text-brand-primary"> <span class="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded text-text-white bg-brand-primary"> <svg></svg> </span> Featured </span> <span class="inline-flex items-center gap-2 text-sm font-semibold leading-5 lg:text-base lg:leading-6 text-badge-new"> <span class="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded text-text-white bg-badge-new"> <svg></svg> </span> New (posted Today) </span> </div> <div class="px-4 py-2 lg:px-6 lg:py-3"> <div class="rounded-2xl bg-link-50 p-4" data-cy="description-tile"> <p class="line-clamp-3 text-sm leading-5 text-text-primary lg:text-base lg:leading-6"> <a href="https://www.jobberman.com/jobs/product-project-management" class="font-semibold text-text-link hover:underline">Product &amp; project management</a> - We seek to hire a suitable candidate for this role </p> </div> </div> <div class="flex flex-wrap items-end gap-4 px-4 pb-3 pt-2 text-sm leading-5 text-text-primary lg:px-6 lg:pb-4 lg:pt-3 lg:text-base lg:leading-6"> <span class="inline-flex items-center gap-1"><svg></svg>Lagos</span> <span class="inline-flex items-center gap-1"><svg></svg>Full Time</span> <span class="inline-flex items-center gap-1"><svg></svg>NGN 400,000 - 600,000</span> </div>'
    UNDER = 'aria-labelledby="job-1205759-title" > <div class="flex items-center gap-3 border-b border-surface-divider p-4 lg:gap-4 lg:p-6"> <span class="select-none text-xl shrink-0 rounded-full border-2 border-white object-contain" data-avatar-fallback >A</span> <div class="flex min-w-0 flex-1 flex-col gap-2"> <h3 id="job-1205759-title" class="line-clamp-2 text-xl font-bold leading-6 text-text-primary"> <a href="https://www.brightermonday.co.ke/listings/board-director-j6r666" class="hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-btn-tertiary" data-cy="listing-title-link" title="BOARD DIRECTOR" >BOARD DIRECTOR</a> </h3> <p class="flex items-center gap-1 text-sm font-normal leading-5 lg:text-base lg:leading-6"> <svg></svg> <span class="truncate text-text-secondary">Accurex Leadership and Management Consultants Ltd</span> </p> </div> </div> <div class="flex flex-wrap items-center gap-4 px-4 pb-2 pt-4 lg:px-6 lg:pb-3"> <span class="inline-flex items-center gap-2 text-sm font-semibold leading-5 lg:text-base lg:leading-6 text-brand-primary"> <span class="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded text-text-white bg-brand-primary"> <svg></svg> </span> Featured </span> <span class="inline-flex items-center gap-2 text-sm font-semibold leading-5 lg:text-base lg:leading-6 text-badge-new"> <span class="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded text-text-white bg-badge-new"> <svg></svg> </span> Posted 2 days ago </span> </div> <div class="px-4 py-2 lg:px-6 lg:py-3"> <div class="rounded-2xl bg-link-50 p-4" data-cy="description-tile"> <p class="line-clamp-3 text-sm leading-5 text-text-primary lg:text-base lg:leading-6"> <a href="https://www.brightermonday.co.ke/jobs/management-business-development" class="font-semibold text-text-link hover:underline">Management &amp; business development</a> - The Board Director – Commercial Strategy &amp; Growth provides independent strategic oversight and guidance on business growth, market expansion, customer strategy, pricing, partnerships, and revenue sustainability. The role contributes commercial expertise at Board level to support informed decision-making and long-term value creation. </p> </div> </div> <div class="flex flex-wrap items-end gap-4 px-4 pb-3 pt-2 text-sm leading-5 text-text-primary lg:px-6 lg:pb-4 lg:pt-3 lg:text-base lg:leading-6"> <span class="inline-flex items-center gap-1"><svg></svg>Kenya</span> <span class="inline-flex items-center gap-1"><svg></svg>Full Time</span> <span class="inline-flex items-center gap-1"><svg></svg>KSh Less than 15,000</span> </div>'
    NO_LINK = 'aria-labelledby="job-1205817-title" > <div class="flex items-center gap-3 border-b border-surface-divider p-4 lg:gap-4 lg:p-6"> <span class="select-none text-xl shrink-0 rounded-full border-2 border-white object-cover" data-avatar-fallback >A</span> <div class="flex min-w-0 flex-1 flex-col gap-2"> <h3 id="job-1205817-title" class="line-clamp-2 text-xl font-bold leading-6 text-text-primary"> <a href="https://www.brightermonday.co.ke/listings/logistics-manager-2kqk8e" class="hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-btn-tertiary" data-cy="listing-title-link" title="LOGISTICS MANAGER" >LOGISTICS MANAGER</a> </h3> <p class="flex items-center gap-1 text-sm font-normal leading-5 lg:text-base lg:leading-6"> <span class="truncate text-text-secondary">Anonymous employer</span> </p> </div> </div> <div class="flex flex-wrap items-center gap-4 px-4 pb-2 pt-4 lg:px-6 lg:pb-3"> <span class="inline-flex items-center gap-2 text-sm font-semibold leading-5 lg:text-base lg:leading-6 text-brand-primary"> <span class="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded text-text-white bg-brand-primary"> <svg></svg> </span> Featured </span> <span class="inline-flex items-center gap-2 text-sm font-semibold leading-5 lg:text-base lg:leading-6 text-badge-new"> <span class="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded text-text-white bg-badge-new"> <svg></svg> </span> Posted Yesterday </span> </div> <div class="px-4 py-2 lg:px-6 lg:py-3"> <div class="rounded-2xl bg-link-50 p-4" data-cy="description-tile"> <p class="line-clamp-3 text-sm leading-5 text-text-primary lg:text-base lg:leading-6"> To oversee and coordinate the company&#039;s logistics operations, fleet management, transportation of event equipment, drivers, and logistical resources. </p> </div> </div> <div class="flex flex-wrap items-end gap-4 px-4 pb-3 pt-2 text-sm leading-5 text-text-primary lg:px-6 lg:pb-4 lg:pt-3 lg:text-base lg:leading-6"> <span class="inline-flex items-center gap-1"><svg></svg>Nairobi</span> <span class="inline-flex items-center gap-1"><svg></svg>Full Time</span> <span class="inline-flex items-center gap-1"><svg></svg>Confidential</span> </div>'

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_jobberman_tiles", os.path.join(SCRIPTS, "jobberman.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _one(self, card, host):
        got = self._mod().cards(card + "</main>", host)
        self.assertEqual(len(got), 1)
        return got[0]

    def test_a_naira_range_the_place_the_type_the_function_and_the_badge(self):
        c = self._one(self.NAIRA, "www.jobberman.com")
        self.assertEqual((c["id"], c["title"], c["employer"], c["location"], c["job_type"], c["function"]),
                         ("gmz7w0", "Product Manager", "App Global Technologies", "Lagos", "Full Time", "Product & project management"))
        self.assertEqual((c["salary_currency"], c["salary_min"], c["salary_max"]), ("NGN", 400000, 600000))
        self.assertEqual(c["posted_label"], "New (posted Today)")
        self.assertEqual(c["excerpt"], "We seek to hire a suitable candidate for this role")

    def test_less_than_gives_no_minimum_and_the_host_gives_the_currency(self):
        c = self._one(self.UNDER, "www.brightermonday.co.ke")
        self.assertEqual((c["salary_currency"], c["salary_min"], c["salary_max"]), ("KES", None, 15000))
        self.assertEqual((c["location"], c["job_type"], c["posted_label"]), ("Kenya", "Full Time", "Posted 2 days ago"))

    def test_confidential_is_no_salary_and_a_tile_without_a_link_gives_no_function(self):
        c = self._one(self.NO_LINK, "www.brightermonday.co.ke")
        self.assertEqual((c["salary_currency"], c["salary_min"], c["salary_max"], c["function"]), (None, None, None, None))
        self.assertTrue(c["excerpt"].startswith("To oversee and coordinate"), c["excerpt"])
        self.assertNotEqual(c["location"], c["employer"])

    def test_a_contact_in_the_excerpt_leaves_and_is_declared_and_a_salary_stays(self):
        mod = self._mod()
        c = mod.cards(self.NAIRA + "</main>", "www.jobberman.com")[0]
        clean = mod.row("www.jobberman.com", dict(c, excerpt="Pay: 400,000 - 600,000 from 01/12/2026"))
        self.assertEqual((clean["excerpt"], clean["withheld_fields"]), ("Pay: 400,000 - 600,000 from 01/12/2026", []))
        self.assertNotIn("contacts_withheld", clean)
        r = mod.row("www.jobberman.com", dict(c, excerpt="Write to hr@example.org or call +234 803 555 0100 today"))
        self.assertEqual(r["excerpt"], "Write to [e-mail withheld] or call [telephone withheld] today")
        self.assertTrue(r["contacts_withheld"])
        self.assertEqual(len(r["withheld_fields"]), 2)

    def test_recent_prints_the_fields_of_the_tiles(self):
        mod = self._mod()
        mod.get = lambda url: (200, "<p>2 Jobs Found</p><main>" + self.NAIRA + "</main>")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            mod.cmd_recent(argparse.Namespace(host="www.jobberman.com", pages=1, limit=None))
        r = json.loads(out.getvalue())
        self.assertEqual((r["country"], r["location"], r["salary_max"], r["salary_unit_stated"]), ("NG", "Lagos", 600000, False))

    def test_ghana_is_the_fourth_host_and_reads_its_own_sitemap_and_listing(self):
        """#2063. Mutated: the `HOSTS` entry removed, or `AD_RE` back to three hosts -> this case."""
        mod = self._mod()
        host, asked = "www.jobberman.com.gh", []
        self.assertEqual(sorted(mod.HOSTS), ["www.brightermonday.co.ke", "www.brightermonday.co.ug", "www.jobberman.com", host])
        child = f"https://{host}/sitemap-listings-admin-en.xml"

        def get(url):
            asked.append(url)
            if url.endswith("index-en.xml"):
                return 200, f"<sitemapindex><sitemap><loc>{child}</loc><lastmod>2026-12-09T16:00:00+00:00</lastmod></sitemap></sitemapindex>"
            if url == child:
                return 200, f"<urlset><url><loc>https://{host}/listings/senior-mechanic-mgxnxr</loc><lastmod>2026-12-09T11:00:00+00:00</lastmod></url></urlset>"
            return 200, "<p>2,012 Jobs Found</p><main>" + self.NAIRA.replace("www.jobberman.com/", host + "/") + "</main>"
        mod.get = get
        for fn, ident in ((mod.cmd_sitemap, "mgxnxr"), (mod.cmd_recent, None)):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                fn(argparse.Namespace(host=host, pages=1, limit=None, since=None))
            r = json.loads(out.getvalue())
            self.assertEqual((r["country"], r["source"], r["ledger_id"]), ("GH", "jobberman-gh", "jobberman-gh:" + r["id"]))
            self.assertIn("2 012", err.getvalue())
            if ident:
                self.assertEqual(r["id"], ident)
        self.assertTrue(all(u.startswith(f"https://{host}/") for u in asked), asked)


if __name__ == "__main__":
    unittest.main()
