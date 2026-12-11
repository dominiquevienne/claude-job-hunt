"""Connect Nonprofit Jobs (#2224): the day a listing leaves the site is not its closing date."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import connectjobs_ca as board  # noqa: E402


def url(n):
    return f"https://connectjobs.ca/job/advert-{n}/"


def page(title="Director, Policy &amp; Community Action", closes="Jan 10, 2027", leaves="2027-03-07", posted="2026-11-27", place="All Ontario"):
    """The shape read on 2026-12-10 at 19:56:02Z: the address is one string, the closing date is in the page's head only."""
    line = f'<li class="application-deadline  "><label>Closes:</label> {closes}</li>' if closes else ""
    return f"<h2><ul>{line}</ul></h2>" + '<script type="application/ld+json">' + json.dumps({
        "@context": "http://schema.org/", "@type": "JobPosting", "datePosted": posted + "T16:09:44-05:00",
        "validThrough": leaves + "T23:59:59-05:00" if leaves else "", "title": title, "description": "<p>Text of the advert</p>",
        "hiringOrganization": {"@type": "Organization", "name": "Right To Food"},
        "jobLocation": {"@type": "Place", "address": place}, "directApply": True}) + "</script>"


def lst(*pages, sitemap=None, **over):
    urls = [url(n) for n in range(len(pages))]
    body = sitemap if sitemap is not None else "<urlset>" + "".join(
        f"<url>\n\t<loc>{u}</loc></url>" for u in ["https://connectjobs.ca/jobs/"] + urls) + "</urlset>"
    table, sent = dict(zip(urls, pages), **{board.SITEMAP: body}), []

    def get(u):
        sent.append(u)
        v = table.get(u, 404)
        return (v, "") if isinstance(v, int) else (200, v)

    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            board.cmd_list(argparse.Namespace(**dict(dict(query=[], max_ads=100, full=False, max_age=60, limit=None), **over)),
                           get=get, today=datetime.date(2026, 12, 10))
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


class TheDayAListingLeavesTheSiteIsNotItsClosingDate(unittest.TestCase):

    def test_the_served_shape_reads_and_the_last_changed_is_opened_first(self):
        code, rows, err, sent = lst(page(), page(title="Second"))
        self.assertEqual((code, sent[1:]), (0, [url(1), url(0)]), err)
        r = rows[1]
        self.assertEqual((r["title"], r["employer"], r["region"], r["place"], r["country"], r["posted"], r["closes"], r["ledger_id"]),
                         ("Director, Policy & Community Action", "Right To Food", "All Ontario", None, "CA", "2026-11-27", "2027-01-10",
                          "connectjobs_ca:advert-0"))

    def test_without_a_closes_line_there_is_no_closing_date(self):
        _c, rows, _e, _s = lst(page(closes=None), page(closes="Sept 3, 2027"), page(closes="Foo 3, 2027"), page(closes="Feb 31, 2027"))
        self.assertEqual([r["closes"] for r in rows], [None, None, "2027-09-03", None])

    def test_the_closing_date_of_one_page_is_never_given_to_the_next(self):
        code, rows, _e, _s = lst(page(closes=None), 500, page())
        self.assertEqual((code, [r["closes"] for r in rows]), (6, ["2027-01-10", None]))

    def test_a_listing_that_left_or_closed_is_set_aside_and_one_closing_today_leaves(self):
        code, rows, err, _s = lst(page(leaves="2026-12-09"), page(closes="Dec 9, 2026"), page(closes="Dec 10, 2026"), page(leaves=None))
        self.assertEqual((code, [r["closes"] for r in rows]), (0, ["2027-01-10", "2026-12-10"]), err)
        self.assertIn("2 past their closing date", err)

    def test_an_open_ended_advert_of_more_than_sixty_days_is_set_aside(self):
        _c, rows, err, _s = lst(page(closes=None, posted="2026-10-10"), page(closes=None, posted="2026-10-15"))
        self.assertEqual([r["posted"] for r in rows], ["2026-10-15"])
        self.assertIn("1 without one and posted more than 60 days ago", err)

    def test_the_advert_s_text_never_leaves(self):
        _c, rows, _e, _s = lst(page())
        self.assertNotIn("Text of the advert", json.dumps(rows))

    def test_a_sitemap_without_an_advert_is_a_misreading(self):
        code, rows, err, _s = lst(sitemap="<urlset><url><loc>https://connectjobs.ca/jobs/</loc></url></urlset>")
        self.assertEqual((code, rows), (2, []))
        self.assertIn("not an empty board", err)


if __name__ == "__main__":
    unittest.main()
