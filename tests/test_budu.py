"""budu.py reads every vacancy budu.jobs's sitemap lists, from each page's JobPosting, against the list's count (#2796).

Shapes read 2026-12-24 (list «Вакансии ( 24 )» with 10 cards rendered, sitemap 24 /vacancy/<uuid>, a vacancy page's
JSON-LD JobPosting); data INVENTED.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t2796_bu", os.path.join(SCRIPTS, "budu.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
A, B, C = ("11111111-2222-3333-4444-555555555555", "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
           "99999999-8888-7777-6666-555555555555")
V = lambda u: f"{M.BASE}/vacancy/{u}"


def listing(n):
    return 200, ('<div class="font-display text-28 leading-100" data-reactid="42"><span data-reactid="43">Вакансии</span>'
                 '<span class="text-black-9 px-4 text-24" data-reactid="44"><!-- react-text: 45 -->(<!-- /react-text -->'
                 f'<!-- react-text: 46 -->{n}<!-- /react-text --><!-- react-text: 47 -->)<!-- /react-text --></span></div>')


def sitemap(*uuids, companies=("azbukavkusa",)):
    locs = [f"{M.BASE}/c/{c}" for c in companies] + [V(u) for u in uuids]
    return 200, "<urlset>" + "".join(f"<url><loc>{l}</loc><lastmod>2026-12-20</lastmod></url>" for l in locs) + "</urlset>"


def ad(title="Проектный менеджер", employer="Агентство Сёстры", posted="2026-12-08", until="2099-01-07", city=None,
       country="Россия", kinds=(None,)):
    d = {"@context": "https://schema.org", "@type": "JobPosting", "title": title, "datePosted": posted, "validThrough": until,
         "hiringOrganization": {"@type": "Organization", "name": employer},
         "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": city,
                                                        "addressCountry": {"@type": "Country", "name": country}}},
         "employmentType": list(kinds), "description": "<p>…</p>"}
    return 200, ('<script type="application/ld+json">{"@type":"Organization","url":"https://budu.jobs"}</script>'
                 f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>')


def run(pages, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


class Parts(unittest.TestCase):

    def test_only_the_list_the_sitemap_and_vacancy_pages_are_asked(self):
        for good in (M.LIST, M.SITEMAP, V(A)):
            self.assertTrue(M.asked(good), good)
        for bad in (M.BASE + "/c/azbukavkusa", M.BASE + "/rest/vacancies", M.BASE + "/docs/agreement", M.BASE + "/cv/p/x",
                    M.BASE + "/vacancies?page=2", V(A) + "?vlid=1", V("not-a-uuid"), "https://h.careers/offer", ""):
            self.assertFalse(M.asked(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch(M.BASE + "/rest/vacancies")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.gate(M.LIST)
            self.assertEqual(e.exception.code, code)

    def test_the_count_and_the_sitemap(self):
        self.assertEqual((M.stated(listing(24)[1]), M.stated("<span>Вакансии</span>"), M.stated("")), (24, None, None))
        self.assertEqual(M.vacancies_in(sitemap(A, B, A)[1]), [V(A), V(B)])     # the company pages are never taken


class Records(unittest.TestCase):

    def test_the_record(self):
        r, why = M.record(V(A), M.posting(ad(city="Москва", kinds=("FULL_TIME", None))[1]))
        self.assertIsNone(why)
        self.assertEqual(r, {"source": "budu", "ledger_id": f"budu:{A}", "id": A, "url": V(A), "title": "Проектный менеджер",
                             "employer": "Агентство Сёстры", "posted": "2026-12-08", "valid_through": "2099-01-07",
                             "place": "Москва", "country_named": "Россия", "country": "RU", "employment_types": ["FULL_TIME"],
                             "language": "ru"})

    def test_another_country_is_kept_as_named_and_not_guessed(self):
        r, _ = M.record(V(A), M.posting(ad(country="Казахстан")[1]))
        self.assertEqual((r["country_named"], r["country"], r["place"]), ("Казахстан", None, None))

    def test_expired_and_broken(self):
        self.assertEqual(M.record(V(A), M.posting(ad(until="2020-01-01")[1])), (None, "expired"))
        for bad in (ad(title=""), ad(employer=""), ad(posted="soon")):
            self.assertEqual(M.record(V(A), M.posting(bad[1])), (None, "broken"))
        self.assertIsNone(M.posting('<script type="application/ld+json">{not json</script>'))


class List(unittest.TestCase):

    def test_every_vacancy_of_the_sitemap_against_the_stated_count(self):
        code, rows, err, asked = run({M.LIST: listing(3), M.SITEMAP: sitemap(A, B, C),
                                      V(A): ad(), V(B): ad(until="2020-01-01"), V(C): (410, "")})
        self.assertEqual((code, [r["id"] for r in rows]), (0, [A]), err)
        self.assertEqual(asked, [M.LIST, M.SITEMAP, V(A), V(B), V(C)])
        self.assertIn("1 vacancy(ies) read from 3 in the sitemap, against 3 stated by the list; counted apart and not "
                      "emitted: 1 expired, 1 gone.", err)
        self.assertNotIn("disagree", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(rows[0][k], k)

    def test_a_404_page_is_gone_too(self):
        code, rows, err, _ = run({M.LIST: listing(1), M.SITEMAP: sitemap(A), V(A): (404, "")})
        self.assertEqual((code, rows), (0, []))
        self.assertIn("counted apart and not emitted: 1 gone", err)

    def test_a_disagreement_is_said(self):
        code, rows, err, _ = run({M.LIST: listing(24), M.SITEMAP: sitemap(A), V(A): ad()})
        self.assertIn("the sitemap lists 1 vacancies and the list states 24: they disagree today", err)

    def test_limit_reads_only_the_first_pages(self):
        code, rows, err, asked = run({M.LIST: listing(24), M.SITEMAP: sitemap(A, B, C), V(A): ad(), V(B): ad()}, limit=2)
        self.assertEqual((code, len(rows), asked[-1]), (0, 2, V(B)))
        self.assertIn("(2 asked under --limit)", err)
        self.assertNotIn("disagree", err)

    def test_a_page_that_does_not_read_is_partial(self):
        for got in ((200, "<html>no ld</html>"), (500, ""), (500, ad()[1]), ad(title="")):
            code, rows, err, _ = run({M.LIST: listing(2), M.SITEMAP: sitemap(A, B), V(A): ad(), V(B): got})
            self.assertEqual((code, len(rows)), (6, 1), got)
            self.assertIn("1 vacancy page(s) did not read", err)
            self.assertNotIn("counted apart", err)

    def test_a_broken_list_or_sitemap(self):
        for pages, said in (({M.LIST: (403, "")}, "HTTP 403"), ({M.LIST: listing(1), M.SITEMAP: (503, "")}, "HTTP 503"),
                            ({M.LIST: listing(1), M.SITEMAP: sitemap()}, "no /vacancy/<uuid> address")):
            code, rows, err, _ = run(pages)
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)


if __name__ == "__main__":
    unittest.main()
