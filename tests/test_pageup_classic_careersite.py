"""PageUp's classic site on `*.careersite.pageuppeople.com` (#2383): the paths without `/cw/`, and the newer
careersite told apart by its rules before any listing or advert. Nothing here reaches the network."""

import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _robots  # noqa: E402
import pageup  # noqa: E402
import pageup_careersite  # noqa: E402

HOST = "abc123.0000000000000000000000000000ffff.careersite.pageuppeople.com"
# The classic site's rules as served on Flight Centre's careersite host on 2026-12-13 (shortened).
CLASSIC = "User-agent: *\nDisallow: /admin\nDisallow: /awake\nDisallow: /uat\nDisallow: /staging\n"
# The newer careersite's rules, as served on Airservices Australia's careersite host on 2026-12-12 (shortened).
RAILS = ("User-agent: bedrockbot\nDisallow: /\n\nUser-agent: *\nDisallow: /v1/candidate_details\nDisallow: /me/\n"
         "Disallow: /pages/*/blocks/\nDisallow: /jobs/search?query=\nCrawl-delay: 5\n")


def setUpModule():
    cut = mock.patch.object(_robots, "_fetch", side_effect=AssertionError("a test reached the network"))
    cut.start()
    unittest.addModuleCleanup(cut.stop)


def row(no, title):
    return (f'<tr> <td> <a class="job-link" href="/en/job/{no}/{title.lower().replace(" ", "-")}">{title}</a> </td>'
            f' <td> <span class="location">Auckland</span> </td> </tr>')


def listing(rows):
    return (f'<html><body><table><tbody id="search-results-content">{"".join(rows)}</tbody></table></body></html>')


AD = ('<html><head><meta property="og:site_name" content="Acme" /></head><body><div id="job-content"> <h2>Store Manager</h2>'
      ' <p><b>Job no:</b> <span class="job-externalJobNo">512</span><br> <span class="location">Auckland</span></p>'
      ' <div id="job-details"><p>Lead the store.</p></div> <p> <b>Advertised:</b> <span class="open-date"><time datetime="2026-12-01T00:00:00Z">1 Dec</time></span>'
      ' <b>Applications close:</b> <span class="close-date"><time datetime="2026-12-31T10:00:00Z">31 Dec</time></span> </p></div></body></html>')


def run(argv, rules, answers):
    sent = []

    def request(url):
        sent.append(url)
        return answers(url)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with mock.patch.object(pageup, "request", request), mock.patch.object(pageup, "rules_of", lambda host: rules), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            pageup.main(argv)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent


class TheClassicSiteWithoutCw(unittest.TestCase):
    def test_the_listing_without_cw_is_walked_on_its_own_path(self):
        page = listing([row(512, "Store Manager"), row(513, "Sales Assistant")])
        code, rows, err, sent = run(["jobs", "--tenant", f"https://{HOST}/en/listing/"], CLASSIC,
                                    lambda url: (200, page))
        self.assertEqual(code, 0, err)
        self.assertEqual(sent, [f"https://{HOST}/en/listing/?page=1&page-items=100"])
        self.assertEqual([r["url"] for r in rows], [f"https://{HOST}/en/job/512/store-manager", f"https://{HOST}/en/job/513/sales-assistant"])
        self.assertEqual([r["ledger_id"] for r in rows], [f"pageup:{HOST}:512", f"pageup:{HOST}:513"])

    def test_the_cw_form_and_the_bare_id_keep_their_cw(self):
        self.assertEqual(pageup.tenant_of("541"), ("careers.pageuppeople.com", "/541/cw", "en"))
        self.assertEqual(pageup.tenant_of(f"https://{HOST}/cw/en/listing/"), (HOST, "/cw", "en"))
        self.assertEqual(pageup.tenant_of(f"https://{HOST}/en/listing/"), (HOST, "", "en"))

    def test_the_advert_without_cw_is_asked_at_its_own_address(self):
        code, rows, err, sent = run(["ad", "--url", f"https://{HOST}/en/job/512/store-manager"], CLASSIC, lambda url: (200, AD))
        self.assertEqual(code, 0, err)
        self.assertEqual(sent, [f"https://{HOST}/en/job/512/store-manager"])
        self.assertEqual((rows[0]["title"], rows[0]["company"], rows[0]["closes"]), ("Store Manager", "Acme", "2026-12-31T10:00:00Z"))

    def test_the_advert_keeps_the_id_its_listing_row_gave(self):
        """#2395: the shape read on Guild Group's host on 2026-12-13 -- the address says 494023, the page
        prints a job number of another form. One advert, one ledger_id, whichever command read it."""
        page = listing([row(494023, "Claims Specialist")])
        _, rows, err, _ = run(["jobs", "--tenant", f"https://{HOST}/en/listing/"], CLASSIC, lambda url: (200, page))
        ad = AD.replace('<span class="job-externalJobNo">512</span>', '<span class="job-externalJobNo">ELMO-00001375</span>')
        code, one, err2, _ = run(["ad", "--url", rows[0]["url"]], CLASSIC, lambda url: (200, ad))
        self.assertEqual(code, 0, err2)
        self.assertEqual((one[0]["id"], one[0]["ledger_id"]), (rows[0]["id"], rows[0]["ledger_id"]))
        self.assertEqual((one[0]["id"], one[0]["job_no"]), ("494023", "ELMO-00001375"))

    def test_a_job_number_equal_to_the_address_is_not_repeated(self):
        code, one, err, _ = run(["ad", "--url", f"https://{HOST}/en/job/512/store-manager"], CLASSIC, lambda url: (200, AD))
        self.assertEqual((code, one[0]["id"], one[0]["job_no"]), (0, "512", None), err)

    def test_an_address_without_a_locale_is_still_refused(self):
        code, _, err, sent = run(["jobs", "--tenant", f"https://{HOST}/listing/"], CLASSIC, lambda url: (200, ""))
        self.assertEqual((code, sent), (2, []))
        self.assertIn("not a PageUp careers listing", err)


class TheNewerCareersiteIsRefusedFirst(unittest.TestCase):
    def test_rails_rules_stop_the_listing_before_any_request_and_name_the_other_adapter(self):
        code, rows, err, sent = run(["jobs", "--tenant", f"https://{HOST}/en/listing/"], RAILS,
                                    lambda url: self.fail(f"asked {url}"))
        self.assertEqual((code, rows, sent), (2, [], []))
        self.assertIn("pageup_careersite.py list --host " + HOST, err)

    def test_rails_rules_stop_the_advert_too(self):
        code, _, err, sent = run(["ad", "--url", f"https://{HOST}/en/job/512/x"], RAILS, lambda url: self.fail(f"asked {url}"))
        self.assertEqual((code, sent), (2, []))
        self.assertIn("pageup_careersite.py", err)

    def test_the_signature_is_the_other_adapters(self):
        self.assertEqual(pageup.CAREERSITE, pageup_careersite.SIGNATURE)

    def test_unread_rules_do_not_refuse(self):
        page = listing([row(512, "Store Manager")])
        code, rows, err, _ = run(["jobs", "--tenant", f"https://{HOST}/en/listing/"], "", lambda url: (200, page))
        self.assertEqual((code, len(rows)), (0, 1), err)

    def test_rules_of_reads_the_guards_own_read(self):
        with mock.patch.object(_robots, "_fetch", lambda host: {"state": "read", "body": RAILS}):
            self.assertEqual(pageup.rules_of(HOST), RAILS)
        with mock.patch.object(_robots, "_fetch", lambda host: {"state": "absent"}):
            self.assertEqual(pageup.rules_of(HOST), "")


if __name__ == "__main__":
    unittest.main()
