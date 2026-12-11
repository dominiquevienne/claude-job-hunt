"""Six adapters of 2026-12-10 (#2209, #2211, #2213, #2214, #2215, #2234, #2235, #2236), the closing date they share, and two
repairs of the same day (#2169 for Alfred, #2301 for Jobinja). No request leaves: each page is the shape read that day, with
invented names, addresses and numbers."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
TODAY = datetime.date(2026, 12, 10)


def load(name):
    spec = importlib.util.spec_from_file_location("_mkg_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(mod, web, /, **args):
    """(records, stderr, exit code, addresses asked). An address outside `web` answers 404 and is listed."""
    asked = []

    def get(url):
        asked.append(url)
        page = web.get(url)
        return page if isinstance(page, tuple) else (200, page) if page is not None else (404, "")
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(argparse.Namespace(**{"max_age": 60, **args}), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked


def sitemap(*rows):
    return "<urlset>" + "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>" for u, d in rows) + "</urlset>"


def index(*urls):
    return "<sitemapindex>" + "".join(f"<sitemap><loc><![CDATA[{u}]]></loc></sitemap>" for u in urls) + "</sitemapindex>"


def posting(**k):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "JobPosting", **k}, ensure_ascii=False) + "</script>"


class TheClosingDateIsTheOneOfTheApplication(unittest.TestCase):
    def setUp(self):
        self.c = load("_closing")

    def test_the_forms_read(self):
        for text, want in (("CV to jobs@cfk.example by 23rd November 2026 . Only", (2026, 11, 23)),
                           ("to the address not later than 9 th November 2026", (2026, 11, 9)),
                           ("Applications close on or before Friday, 5th June, 2026", (2026, 6, 5)),
                           ("Closing date: 12/01/2027", (2027, 1, 12)), ("apply before December 20, 2026", (2026, 12, 20))):
            self.assertEqual(self.c.closing(text)[0], datetime.date(*want), text)

    def test_a_date_of_the_work_is_not_a_closing_date(self):
        text = ("First full draft of the technical proposal by 11th Dec 2026. Final proposal, with all forms and CVs, ready for "
                "sign-off by 15th Dec 2026. Send your daily rate to bid@ires.example by 9th Dec 2026 quoting the title.")
        self.assertEqual(self.c.closing(text), (datetime.date(2026, 12, 9), "by 9th Dec 2026"))

    def test_the_latest_of_two(self):
        self.assertEqual(self.c.closing("deadline 1 Dec 2026, extended: not later than 8 Dec 2026")[0], datetime.date(2026, 12, 8))
        self.assertEqual(self.c.closing("a tight deadline, by 30 February 2026"), (None, None))


class ReKruteReadsTheSitemapAndNeverTheSearch(unittest.TestCase):
    B = "https://www.rekrute.com/"

    def _page(self, country="Maroc", title="Comptable", closes="2027-02-10 14:29:54", employer="Acme"):
        return posting(title=title, datePosted="2026-12-10 14:29:54", validThrough=closes, description="Ecrire a rh@acme.example",
                       hiringOrganization={"name": employer}, jobLocation={"address": {"addressLocality": "Ville", "addressCountry": country}})

    def test_newest_first_by_number_the_country_read_and_no_search(self):
        u = {n: f"{self.B}offre-emploi-x-{n}.html" for n in (101, 205, 33)}
        pages = {self.B + "sitemap.xml": sitemap(*((v, "2026-12-10") for v in u.values()), (self.B + "emploi-agriculture", "2026-12-10")),
                 u[205]: self._page("Tunisie", employer="Confidential"), u[101]: self._page(title="Candidature spontanée"),
                 u[33]: self._page(closes="2026-12-09 00:00:00")}
        rows, err, code, asked = run(load("rekrute"), pages, full=True, max_read=None, country=None)
        self.assertEqual([(r["id"], r["country"], r["kind"]) for r in rows], [("205", "TN", "job"), ("101", "MA", "general_application")])
        self.assertEqual((rows[0]["employer"], rows[0]["employer_confidential"], rows[1]["employer"]), (None, True, "Acme"))
        self.assertEqual(asked, [self.B + "sitemap.xml", u[205], u[101], u[33]])
        self.assertFalse([x for x in asked if "offres.html" in x])
        self.assertIn("1 closed by the advert's own date", err)
        self.assertEqual((code, rows[0]["withheld_fields"], "acme.example" in json.dumps(rows)), (0, ["email"], False))
        rows, err, _, asked = run(load("rekrute"), pages, full=False, max_read=1, country="MA")
        self.assertEqual((rows, len(asked)), ([], 2))
        self.assertIn("1 of 3 advert(s) read — a SAMPLE", err)
        self.assertIn("1 open in another country than MA", err)

    def test_a_sitemap_that_does_not_read_is_not_an_empty_board(self):
        rows, err, code, _ = run(load("rekrute"), {self.B + "sitemap.xml": sitemap()}, full=False, max_read=None, country=None)
        self.assertEqual((rows, code), ([], 6))
        self.assertIn("not an empty board", err)


class MarocAnnoncesReadsOneSectionAndTrustsThePostingDate(unittest.TestCase):
    B = "https://www.marocannonces.com/"

    def test_one_section_seekers_closed_and_the_automatic_date(self):
        o = self.B + "categorie/309/Offres-emploi/annonce/"
        ok, old, seeker = o + "12/Stage-comptable.html", o + "11/Cuisinier.html", o + "13/DEMANDE-DEMPLOI.html"

        def page(posted):
            return posting(title="Stage comptable", datePosted=posted, validThrough="2027-06-07 22:00", description="Tel 0612 345 678",
                           hiringOrganization={"name": "Confidentiel"}, employmentType="A discuter",
                           baseSalary={"value": {"value": "A discuter"}}, jobLocation={"address": {"addressLocality": "Rabat"}})
        pages = {self.B + "sitemap.xml": index(self.B + "sitemap-categories.xml.gz", self.B + "sitemap-annonces-1.xml.gz"),
                 self.B + "sitemap-annonces-1.xml.gz": sitemap((ok, "2026-12-09T22:00:00+00:00"), (old, "2026-09-01T00:00:00+00:00"),
                                                               (seeker, "2026-12-10T00:00:00+00:00"),
                                                               (self.B + "categorie/310/Demandes-emploi/annonce/9/x.html", "2026-12-10T00:00:00+00:00")),
                 self.B + "categorie/309/Emploi/Offres-emploi.html": "<p>39 489 annonces Emploi dont 11 380 <b>d'Offres emploi</b></p>",
                 ok: page("2026-12-09 22:00"), old: page("2026-09-01 10:00"), seeker: page("2026-12-10 00:00")}
        rows, err, code, asked = run(load("marocannonces"), pages, full=True, max_read=None)
        self.assertEqual([(r["id"], r["kind"], r["closes"], r["site_valid_through"]) for r in rows], [("12", "internship", None, "2027-06-07")])
        self.assertEqual((rows[0]["employer"], rows[0]["employer_confidential"], rows[0]["contract"], rows[0]["salary_mad_month"]), (None, True, None, None))
        self.assertEqual((rows[0]["withheld_fields"], code), (["telephone"], 0))
        self.assertNotIn(seeker, asked)
        self.assertFalse([x for x in asked if "/310/" in x])
        self.assertIn("1 job-seeker notice(s) counted and not opened; 1 address(es) of other sections", err)
        self.assertIn("1 with no closing date and posted more than 60 days ago", err)
        self.assertIn("the section's page states 11380 offers; the sitemap holds 3, of 2026-09-01 to 2026-12-10", err)

    def test_an_employer_who_looks_for_someone_is_not_a_seeker(self):
        m = load("marocannonces")
        for slug, want in (("NOTAIRE-CHERCHE-UN-COMPTABLE", False), ("pharmacie-demande-stagiaire", False), ("RECHERCHE-DES-MENUISIERS-DE-BOIS", False),
                           ("DEMANDE-DEMPLOI", True), ("je-cherche-un-emploi-chauffeur", True), ("Recherche-poste-comptable", True)):
            self.assertEqual(bool(m.SEEKER.search(m.words(slug))), want, slug)


class AlwadifaTellsACallFromItsResults(unittest.TestCase):
    B = "https://alwadifa-maroc.com/"

    def test_the_title_decides_with_or_without_a_posting(self):
        m = load("alwadifa")
        o = self.B + "offre/show/id/"
        call = "جهة سوس: مباريات مشتركة لتوظيف أطباء وتقنيين - 83 منصب"
        results = "الشركة الجهوية: النتائج النهائية لمباراة توظيف 131 منصب"
        abroad = "الوكالة الوطنية لإنعاش التشغيل والكفاءات: مباراة توظيف 20 تقنيا بيطريا بالإمارات العربية المتحدة، آخر أجل: 11 دجنبر 2026"

        def page(title, closes="2026-12-21"):
            return posting(title=title, datePosted="2026-12-09", validThrough=closes, hiringOrganization={"name": "جهة سوس"},
                           jobLocation={"address": {"addressRegion": "سوس"}})
        pages = {self.B + "sitemap.xml": index(self.B + "sitemaps/summary.xml", self.B + "sitemaps/2026/sitemap_2026-9.xml",
                                               self.B + "sitemaps/2026/sitemap_2026-12.xml", self.B + "sitemaps/2026/sitemap_2026-11.xml"),
                 self.B + "sitemaps/2026/sitemap_2026-12.xml": sitemap((o + "4", "2026-12-09"), (o + "3", "2026-12-08"), (o + "2", "2026-12-02"),
                                                                       (o + "1", "2026-12-01"), (self.B + "actualite/show/id/9", "2026-12-01")),
                 o + "4": page(call), o + "3": page(results), o + "2": f"<title>{abroad}</title>", o + "1": page(call, "2026-12-09")}
        rows, err, code, asked = run(m, pages, months=1)
        self.assertEqual([(r["id"], r["country"], r["posts"], r["closes"], r["structured"]) for r in rows],
                         [("4", "MA", 83, "2026-12-21", True), ("2", None, 20, "2026-12-11", False)])
        self.assertEqual((asked[1], code), (self.B + "sitemaps/2026/sitemap_2026-12.xml", 0))
        self.assertNotIn(self.B + "actualite/show/id/9", asked)
        self.assertIn("for 103 posts written in the titles; set aside: results and lists 1, school entry 0", err)
        self.assertIn("1 closed by the advert's own date", err)

    def test_the_posts_of_a_title(self):
        m = load("alwadifa")
        for title, want in (("مباريات توظيف 3 مهندسي الدولة، 1 ممرض، 25 تقنيا و18 تقنيا. آخر أجل هو 15 يناير 2027", 47),
                            ("مباريات توظيف 07 مناصب في عدة تخصصات. آخر أجل للترشيح هو 11، 12 و24 دجنبر 2026", 7),
                            ("مباراة توظيف أطر إدارية. الترشيح قبل 24 دجنبر 2026", None)):
            self.assertEqual(m.posts_in(title), want, title)
        self.assertEqual(m.kind_of("دليل المترشح لمباريات ولوج سلك تأهيل أطر التدريس"), "school entry")


class NakuruBelievesAZeroOnlyWhenThePageStatesIt(unittest.TestCase):
    U = "https://recruitment.nakuru.go.ke/careers/vacancies"

    def _page(self, n, *cards):
        return f'<section><h2>AVAILABLE VACANCIES ({n})</h2><div class="jobs-grid">' + "".join(
            f'<div class="job-card"><h3>{t}</h3><p>( Job Group K)</p><span>📍 {p} Position{"s" if p > 1 else ""}</span><span>🕐 Contract</span>'
            f'<span>📢 External</span><span>⏰ {d}</span><div class="salary"> 41,420 - 57,230</div>'
            f'<a href="https://recruitment.nakuru.go.ke/jobs/{t.lower()}-212026">Details</a></div>' for t, p, d in cards) + "</div></section>"

    def test_posts_are_counted_apart_from_adverts(self):
        rows, err, code, asked = run(load("nakuru"), {self.U: self._page(3, ("NURSE", 40, "24-Dec-2026"), ("COOK", 1, "10-Dec-2026"), ("CLERK", 2, "09-Dec-2026"))})
        self.assertEqual([(r["title"], r["posts"], r["closes"], r["terms"], r["salary_max"], r["job_group"]) for r in rows],
                         [("NURSE", 40, "2026-12-24", "Contract", 57230, "K"), ("COOK", 1, "2026-12-10", "Contract", 57230, "K")])
        self.assertIn("**2 emitted** for 41 posts", err)
        self.assertEqual((code, len(asked)), (0, 1))

    def test_the_three_zeros(self):
        m = load("nakuru")
        rows, err, code, _ = run(m, {self.U: self._page(0)})
        self.assertEqual((rows, code), ([], 0))
        self.assertIn("states 0 vacancies", err)
        self.assertEqual(run(m, {self.U: "<h1>Login</h1>"})[2], 6)
        self.assertEqual(run(m, {self.U: self._page(5, ("NURSE", 1, "24-Dec-2026"))})[2], 6)


class CareerPointKenyaReadsTheNewestSitemap(unittest.TestCase):
    B = "https://www.careerpointkenya.co.ke/"

    def _post(self, title, text, cat="NGO Jobs In Kenya"):
        return (f'<body class="postid-7"><h1>{title}</h1><div class="entry-content element-single-replace single-content"><p>{text}</p>'
                f'Categories: <a href="{self.B}category/x/" rel="tag">{cat}</a></div></body>')

    def test_the_last_file_is_enough_and_an_article_is_no_advert(self):
        new = [self.B + x for x in ("2026/12/03/writer-job-ires/", "2026/11/20/auditor-job-acme/", "2026/11/17/sales-job-arca-tanzania/", "2026/11/16/how-to-write-a-cv/")]
        pages = {self.B + "sitemap_index.xml": index(*(self.B + f"post-sitemap{n}.xml" for n in ("", 2, 10)), self.B + "job-sitemap.xml"),
                 self.B + "post-sitemap10.xml": sitemap(*((u, "2026-12-04") for u in new), (self.B + "2026/02/11/old-job-acme/", "2026-02-11")),
                 new[0]: self._post("Writer Job IRES", "Write to hr@ires.example by 9th Dec 2026. Only"), new[1]: self._post("Auditor Job Acme", "Based in Nairobi."),
                 new[2]: self._post("Sales Job Arca", "Location: Dar es salaam, Tanzania Role Description Sell."), new[3]: self._post("How To Write A CV", "Tips.", "Career Advice")}
        rows, err, code, asked = run(load("careerpointkenya"), pages)
        self.assertEqual([(r["employer_in_title"], r["country"], r["location"], r["posted"]) for r in rows],
                         [("Acme", "KE", None, "2026-11-20"), ("Arca", "TZ", "Dar es salaam, Tanzania", "2026-11-17")])
        self.assertEqual((asked[:2], code), ([self.B + "sitemap_index.xml", self.B + "post-sitemap10.xml"], 0))
        self.assertEqual(len(asked), 6)
        self.assertIn("1 article(s) set aside", err)
        self.assertIn("1 closed by the advert's own date", err)
        self.assertFalse([r for r in rows if r["employer"]])


class TheGulfTwinsNeverOpenAPersonLookingForWork(unittest.TestCase):
    def _row(self, i, title, text="We are hiring", pay=""):
        return f'<div class="job"><h2><a href="https://1kuwaitjobs.com/a-{i}.htm" id="job{i}">{title}</a></h2><p>{text}</p>{pay}</div>'

    AD = ('<div class="jobdetails"><b>Posted: </b>22 days ago<br><b>Place: </b>Salmiya  </div><div class="job_description">Write to me@x.example <br>'
          '<img class="imgtel" data-secret="Zm9v" /></div></div><br class="clear" /><strong>Name: </strong>Someone<br>')

    def test_classes_dates_and_drawn_contacts(self):
        m = load("onejobs")
        B = "https://1kuwaitjobs.com/"
        pages = {B: "<div class='postingdate'>10 December 2026 <b>Today</b></div>" + self._row(1, "Cook", pay="<div><b>Salary:</b> KWD 270</div>")
                 + self._row(2, "House driver", "i'm a part time house driver with 5 years") + self._row(3, "Visa transfer Wanted in Kuwait", "Looking to transfer your Kuwait visa? We can help!")
                 + self._row(4, "Laundry worker", "I’m looking for employees who have experience") + f'<a href="{B}2">2</a><a href="{B}206">206</a>',
                 B + "2": "<div class='postingdate'>1 October 2026 </div>" + self._row(5, "Clerk") + f'<a href="{B}3">3</a>',
                 B + "a-1.htm": self.AD, B + "a-4.htm": self.AD}
        rows, err, code, asked = run(m, pages, site="kuwait", pages=None, full=True, no_open=False)
        self.assertEqual([(r["id"], r["listed"], r["posted"], r["location"], r["salary"]) for r in rows],
                         [("1", "2026-12-10", "2026-11-18", "Salmiya", 270.0), ("4", "2026-12-10", "2026-11-18", "Salmiya", None)])
        self.assertEqual(asked, [B, B + "a-1.htm", B + "a-4.htm", B + "2"])
        self.assertEqual(rows[0]["withheld_fields"], ["contact_details", "email", "telephone"])
        self.assertNotIn("Zm9v", json.dumps(rows) + err)
        self.assertNotIn("Someone", json.dumps(rows))
        self.assertIn("job seekers 1 (never opened), visa trade 1", err)
        self.assertIn("2 page(s) of 206 read (page 2 is wholly older than 60 days)", err)
        self.assertIn("1 with no closing date and posted more than 60 days ago", err)
        self.assertEqual(code, 0)

    def test_the_sentences_of_seekers_and_of_employers(self):
        m = load("onejobs")
        for text, want in (("I am looking for a job as a nurse", "job seeker"), ("Searching for part time job in Salmiya", "job seeker"), ("I need a job urgently", "job seeker"),
                           ("We are looking for a motivated cook", "advert"), ("I’m looking for an experienced nanny", "advert"), ("Looking for a Full Time Live in Female Maid", "advert"),
                           ("Are you looking exclusively for a Sales Associate position?", "advert"), ("URGENT JOB VACANCY – CLEANERS", "advert")):
            self.assertEqual(m.class_of({"title": "x", "text": text}), want, text)


class WazaeefSaysTheBoardIsAsleep(unittest.TestCase):
    L = "https://wazaeef.com/kw/jobs/"

    def _list(self, *rows):
        return ("<title>جميع الوظائف في الكويت (287) – محدّثة اليوم</title>" + "".join(
            f'<button type="button" data-save-button data-job-id="{i}" data-job-title="طباخ" data-job-organization="فندق" data-job-href="/kw/kuwait-city/cook-{i}" '
            f'data-job-city="مدينة الكويت" data-job-salary="500" data-job-employment="دوام كامل" data-job-posted="{d}T04:01:09.484Z">' for i, d in rows)
            + '<a href="/kw/jobs/page/15/">15</a>')

    def test_an_old_first_page_is_the_answer(self):
        rows, err, code, asked = run(load("wazaeef"), {self.L: self._list((1, "2026-09-16"), (2, "2026-09-15"))}, country="KW")
        self.assertEqual((rows, code, asked), ([], 0, [self.L]))
        self.assertIn("0 open today among the 2 read, the newest posted 2026-09-16", err)
        self.assertIn("2 advert(s) of 287 the list states", err)

    def test_a_recent_advert_is_opened_for_its_own_word(self):
        A = "https://wazaeef.com/kw/kuwait-city/cook-"
        pages = {self.L: self._list((1, "2026-12-09"), (2, "2026-12-08"), (3, "2026-09-15")), self.L + "page/2/": self._list((4, "2026-09-01")),
                 A + "1/": "<p>الإعلان الأصلي للوظيفة</p><p>Cook</p>·<p>Hotel</p><p>مقارنة الرواتب</p>", A + "2/": "<p>ربما تم شغل هذه الوظيفة</p>"}
        rows, err, code, _ = run(load("wazaeef"), pages, country="KW")
        self.assertEqual([(r["id"], r["title_original"], r["posted"]) for r in rows], [("1", "Cook", "2026-12-09")])
        self.assertFalse([k for k in rows[0] if "salary" in k])
        self.assertIn("1 marked «may have been filled»", err)
        self.assertEqual(code, 0)


class TwoRepairsOfTheSameDay(unittest.TestCase):
    def test_alfred_sets_old_adverts_without_a_deadline_aside(self):
        m = load("alfred")
        B = "https://alfred.is"

        def page(props):
            return '<script id="__NEXT_DATA__" type="application/json">' + json.dumps({"props": {"pageProps": props}}) + "</script>"

        def job(i, posted, deadline=None):
            return page({"initialJobData": {"job": {"id": i, "title": f"Starf {i}", "slug": f"starf-{i}", "deadline": deadline, "published": posted}}})
        fresh = datetime.date.today().isoformat() + "T08:00:00Z"
        pages = {B + "/": page({"jobs": {"totalCount": 3}}), B + "/sitemap-jobs.xml": "".join(f"<loc>{B}/starf/s{i}</loc>" for i in (1, 2, 3)),
                 B + "/starf/s1": job(1, fresh), B + "/starf/s2": job(2, "2020-03-01T08:00:00Z"), B + "/starf/s3": job(3, "2020-03-01T08:00:00Z", "2099-01-01")}
        m.get = lambda url: (200, pages[url])
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            m.cmd_list(argparse.Namespace(limit=None, max_age=60))
        self.assertEqual([json.loads(x)["id"] for x in out.getvalue().splitlines()], ["1", "3"])
        self.assertIn("not emitted (`--max-age`): 1 vacancies, 0 general application(s)", err.getvalue())
        self.assertIn("3 open vacancies, the board states 3 — equal.", err.getvalue())

    def test_jobinja_names_the_browser_check(self):
        m = load("jobinja")
        for body, code, word in (("<p>Checking your browser before accessing the website...</p>", 7, "browser check"), ("<p>another page</p>", 6, "changed shape")):
            m.request = lambda url, b=body: (200, b)
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
                m.cmd_jobs(argparse.Namespace(from_file=None, pages=1, all=False))
            self.assertEqual(e.exception.code, code)
            self.assertIn(word, err.getvalue())
            if code == 7:       # a tab met the same check: no browser route may be promised (Q40)
                self.assertIn("no browser route", err.getvalue())


if __name__ == "__main__":
    unittest.main()
