"""CV.lt (`cvlt.py`, #2281): its guard, in its own file (#2096)."""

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
sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(mod, site, when, **opts):
    """The exit code, the records, the run line and the addresses asked, in order."""
    sent, out, err, code = [], io.StringIO(), io.StringIO(), 0
    def get(url):
        sent.append(url)
        found = site.get(url, (404, ""))
        return found if isinstance(found, tuple) else (200, found)
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(argparse.Namespace(**opts), get=get, **when)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def swap(s, *pairs):
    for old, new in pairs:
        assert old in s, old
        s = s.replace(old, new)
    return s


CARD = '<article\ndata-component="jobad"\ndata-component-id="jobad_6b1aff2212cf6"\nclass="bg-white p-5 rounded-lg shadow w-full hover:shadow-md transition-transform flex flex-col lg:flex-row gap-3 lg:gap-6 relative group cursor-pointer"\ndata-props="{&quot;job_id&quot;:428809142,&quot;is_saved&quot;:0,&quot;minimal&quot;:0}"\n>\n<div class="absolute top-5 right-5 flex items-center gap-3">\n<div\nid="jobad_6b1aff2212cf6_Heart"\naria-label="Išsaugoti"\nclass="cursor-pointer"\n>\n</div>\n</div>\n<div class="flex lg:justify-center shrink-0 logo-block">\n<a href="/uab-iki-lietuva-imones-darbo-skelbimai-5" target="_blank">\n<img src="https://www.cv.lt/job_logos/thmb-160-160-2312904-099c4f05bc2996f6b67b3d674adb2a05.png" alt="IKI darbo skelbimai" loading="lazy" class="w-12 lg:w-20 h-12 lg:h-20 object-contain">\n</a>\n</div>\n<div\nclass="w-full overflow-hidden main-info"\ndata-salary-from="1380"\ndata-salary-to="1680"\ndata-salary-type="gross"\n>\n<div class="2xl:hidden">\n<div class="text-sm text-stone-600 whitespace-nowrap">\nprieš 10 val.\n</div>\n</div>\n<a href="/pamainos-vadovas-e-pupines-g-6-salininkai-vilnius-iki-428809142" target="_blank" class="block nohover" id="jobad_6b1aff2212cf6_Link">\n<h2 class="lg:text-lg xl:text-xl font-semibold lg:truncate lg:pr-24 job-title">\nPamainos vadovas (-ė), Pupinės g. 6, Salininkai\n</h2>\n</a>\n<div class="mt-1 lg:mt-0 flex flex-wrap lg:flex-nowrap gap-x-2 items-center lg:pr-24">\n<div class="truncate job-company">IKI</div>\n<div class="flex gap-x-2 items-center">\n<span>\n<span>\n</span></span>\n<span class="whitespace-nowrap job-location">Vilnius</span>\n</div>\n</div>\n<div class="flex justify-between items-center mt-3">\n<div class="flex flex-wrap items-center gap-2 lg:gap-3 pl-0.5 pb-0.5">\n<span\ndata-component="badge"\ndata-component-id="badge_6b1aff2212e2c"\nclass="bg-violet-50 text-sm lg:text-sm ring-violet-50 text-stone-950 px-3 py-1 ring-2 rounded-md h-fit items-center whitespace-nowrap flex gap-1 font-normal disabled-inline:bg-stone-200 disabled-inline:cursor-default disabled-inline:ring-stone-200 print:text-[10px] print:bg-stone-50 print:py-[2.5px] print:px-[8px] print:leading-[13px] print:rounded-[2.5px] min-w-0"\n>\n<div class="truncate text-ellipsis">1380 - 1680 €/mėn.</div>\n</span>\n<span class="text-xs sm:text-sm text-stone-600">\nPrieš mokesčius </span>\n</div>\n<div class="hidden 2xl:block">\n<div class="text-stone-600 whitespace-nowrap">\nprieš 10 val.\n</div>\n</div>\n</div>\n</div>\n</article>'
FACTS = '<div class="flex gap-2 justify-between flex-wrap">\n<div>Miestas:</div>\n<div class="font-semibold">\nVilnius</div>\n</div>\n<div class="flex gap-2 justify-between flex-wrap">\n<div>Nuotolinis darbas:</div>\n<div class="font-semibold">\nNe </div>\n</div>\n<div class="flex gap-2">\n<div class="grow">Laikas:</div>\n<div class="font-semibold text-end">Visa darbo diena</div>\n</div>\n<div class="flex gap-2 justify-between flex-wrap">\n<div>Galioja iki:</div>\n<div class="font-semibold">2027.01.09</div>\n</div>\n</div>'

JOBS, SLUG = "https://www.cv.lt/jobs", "pamainos-vadovas-e-pupines-g-6-salininkai-vilnius-iki-"


def card(n, *pairs):
    return swap(CARD, ("428809142", str(n)), *pairs)


def page(cards, total, *starts):
    return f"<span>Rastų skelbimų skaičius: {total}</span>" + "".join(cards) + "".join(f'<a href="?start={s}">{s}</a>' for s in starts)


def url(n):
    return f"https://www.cv.lt/{SLUG}{n}"


class TheClosingDateIsOnTheAdvertAndTheWalkFollowsThePager(unittest.TestCase):
    """The card and the facts are LIVE, 2026-12-10 18:5xZ, but for runs of spaces and the drawings."""
    NOW = datetime.datetime(2026, 12, 10, 21, 0)

    def go(self, lists, ads=None, now=None, **opts):
        site = {JOBS + (f"?start={s}" if s else ""): p for s, p in lists.items()}
        site.update({url(n): (p if isinstance(p, tuple) else f"{n} {p}") for n, p in (ads or {}).items()})
        a = dict(max_pages=4, full=False, no_open=False, max_age=60, limit=None)
        a.update(opts)
        return run(load("cvlt"), site, {"now": now or self.NOW}, **a)

    def test_an_advert_leaves_with_what_its_card_and_its_page_say(self):
        code, (r,), err, sent = self.go({0: page([card(7)], 1)}, {7: FACTS})
        self.assertEqual((code, sent), (0, [JOBS, url(7)]))
        self.assertEqual(set(r), set(load("cvlt").KEEP) | {"withheld_fields"})
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["closes"], r["closing_date_read"]),
                         ("cvlt:7", url(7), "Pamainos vadovas (-ė), Pupinės g. 6, Salininkai", "IKI", "Vilnius", "2027-01-09", True))
        self.assertEqual((r["salary_as_shown"], r["salary_from"], r["salary_to"], r["salary_type"], r["remote_as_written"], r["hours_as_written"]),
                         ("1380 - 1680 €/mėn.", 1380, 1680, "gross", "Ne", "Visa darbo diena"))
        self.assertEqual((r["posted"], r["posted_as_written"]), ("2026-12-10", "prieš 10 val."))
        self.assertIn("to the last: 1 card(s). **1 emitted (0 without a closing date)", err)

    def test_a_past_day_is_counted_and_the_last_day_is_open(self):
        day = lambda d: FACTS.replace("2027.01.09", d)
        _, recs, err, _ = self.go({0: page([card(1), card(2)], 2)}, {1: day("2026.12.10"), 2: day("2026.12.09")})
        self.assertEqual([r["id"] for r in recs], ["1"])
        self.assertIn("1 past the closing date", err)

    def test_weeks_and_months_name_no_day(self):
        mod = load("cvlt")
        d = lambda m, n: datetime.date(2026, m, n)
        for words, posted, age in (("prieš 30 min.", d(12, 10), 0), ("prieš 22 val.", d(12, 9), 1), ("prieš 6 d.", d(12, 4), 6), ("prieš 1 sav.", None, 13),
                                   ("prieš 1 mėn.", None, 59), ("prieš 2 mėn.", None, 89), ("vakar", None, None), (None, None, None)):
            self.assertEqual(mod.age_of(words, self.NOW), (posted, age), words)

    def test_without_a_closing_date_the_age_decides(self):
        none = FACTS.replace("Galioja iki", "Kita")
        ago = lambda s: ("prieš 10 val.", s)
        _, recs, err, _ = self.go({0: page([card(1, ago("prieš 1 mėn.")), card(2, ago("prieš 2 mėn.")), card(3, ago("seniai"))], 3)}, {n: none for n in (1, 2, 3)})
        self.assertEqual([(r["id"], r["closes"], r["posted"], r["posted_as_written"]) for r in recs], [("1", None, None, "prieš 1 mėn.")])
        self.assertIn("1 without one and older than 60 days", err)
        self.assertIn(f"{url(3)} (no date that reads)", err)

    def test_the_closing_date_is_read_in_both_its_shapes_and_a_third_is_unread(self):
        day = lambda d: FACTS.replace("2027.01.09", d)
        lists = {0: page([card(n) for n in (1, 2, 3, 4)], 4)}
        code, recs, err, _ = self.go(lists, {1: day("17/12/2026"), 2: day("09/12/2026"), 3: day("2027 m. sausio 9 d."), 4: day("12/17/2026")})
        self.assertEqual((code, [(r["id"], r["closes"], r["closing_date_read"]) for r in recs]), (load("cvlt").EXIT_PARTIAL, [("1", "2026-12-17", True)]))
        self.assertIn("1 past the closing date", err)
        self.assertIn("2 unread", err)

    def test_what_is_left_on_a_card_counts_today(self):
        left = lambda s: ("prieš 10 val.", s)
        lists = {0: page([card(1, left("liko 1 d.")), card(2, left("liko 5 d."))], 2)}
        code, recs, _, _ = self.go(lists, no_open=True)
        self.assertEqual((code, [(r["closes"], r["closing_date_read"], r["posted_as_written"]) for r in recs]), (0, [("2026-12-10", False, None), ("2026-12-14", False, None)]))
        self.assertEqual([r["closes"] for r in self.go(lists, {1: FACTS, 2: FACTS})[1]], ["2027-01-09"] * 2)       # the advert has the last word

    def test_the_title_of_the_advert_gives_the_day_it_was_published(self):
        ad = lambda d: f"<title>IKI Pamainos vadovas, {d}</title>" + FACTS.replace("Galioja iki", "Kita")
        _, recs, err, _ = self.go({0: page([card(1), card(2)], 2)}, {1: ad("2026-10-11"), 2: ad("2026-10-10")})
        self.assertEqual([(r["id"], r["posted"]) for r in recs], [("1", "2026-10-11")])
        self.assertIn("1 without one and older than 60 days", err)

    def test_the_walk_takes_the_next_address_the_page_writes(self):
        lists = {0: page([card(1)], 4, 25, 50, 75, 25), 25: page([card(1), card(2)], 4, 0, 50, 75), 50: page([card(3)], 4, 25, 75), 75: page([card(4)], 4, 25, 50)}
        ads = {n: FACTS for n in (1, 2, 3, 4)}
        code, recs, err, sent = self.go(lists, ads, full=True)
        self.assertEqual([u for u in sent if u.startswith(JOBS)], [JOBS, JOBS + "?start=25", JOBS + "?start=50", JOBS + "?start=75"])
        self.assertEqual((code, len(recs), sent.count(url(1))), (0, 4, 1))
        self.assertIn("4 list page(s) read, to the last: 5 card(s)", err)
        self.assertIn("1 shown twice", err)
        _, recs, err, sent = self.go(lists, ads, max_pages=2)
        self.assertEqual(len(recs), 2)
        self.assertIn("2 list page(s) read, NOT the whole list", err)

    def test_no_open_says_that_no_closing_date_was_read(self):
        code, (r,), err, sent = self.go({0: page([card(1)], 1)}, no_open=True)
        self.assertEqual((sent, r["closes"], r["closing_date_read"]), ([JOBS], None, False))
        self.assertIn("1 emitted (1 whose card does not say when they close)", err)
        self.assertIn("--no-open: no advert was opened", err)

    def test_a_country_as_the_place_is_the_country(self):
        at = lambda p: (">Vilnius</span>", f">{p}</span>")
        lists = {0: page([card(1, at("Latvija")), card(2, at("Užsienyje")), card(3, at("Kretinga"))], 3)}
        self.assertEqual([(r["place"], r["country"]) for r in self.go(lists, no_open=True)[1]], [("Latvija", "LV"), ("Užsienyje", None), ("Kretinga", "LT")])
        ads = {n: FACTS.replace("Vilnius", "Vokietija") for n in (1, 2, 3)}
        self.assertEqual({r["country"] for r in self.go(lists, ads)[1]}, {"DE"})                       # the advert's own page has the last word

    def test_a_salary_can_have_cents_and_zero_is_none(self):
        pay = lambda a, b: ('data-salary-from="1380"', f'data-salary-from="{a}"', 'data-salary-to="1680"', f'data-salary-to="{b}"')
        def one(a, b):
            x = pay(a, b)
            (r,) = self.go({0: page([card(1, x[:2], x[2:])], 1)}, no_open=True)[1]
            return r["salary_from"], r["salary_to"]
        self.assertEqual(one("1983.33", "2970.83"), (1983.33, 2970.83))
        self.assertEqual(one("2000", "0"), (2000, None))

    def test_what_does_not_read_is_named_and_partial(self):
        mod = load("cvlt")
        lists = {0: page([card(1), card(2), card(3), card(4, ("job-title", "title"))], 4, 25), 25: (500, "")}
        code, recs, err, _ = self.go(lists, {1: FACTS, 2: "<html></html>", 3: (404, "")})
        self.assertEqual((code, [r["id"] for r in recs]), (mod.EXIT_PARTIAL, ["1"]))
        for said in (f"{url(2)} (HTTP 200)", f"{url(3)} (HTTP 404)", "a card of https://www.cv.lt/jobs", "jobs?start=25: not read", "4 unread"):
            self.assertIn(said, err)
        self.assertEqual(self.go({0: "<html></html>"})[0], mod.EXIT_PARTIAL)
        code, recs, err, _ = self.go({0: page([card(700001)], 1)}, {700001: (200, "700002 " + FACTS)})       # the page of another advert
        self.assertEqual((code, recs), (mod.EXIT_PARTIAL, []))
        odd = card(1, ("&quot;job_id&quot;:1", "&quot;job_id&quot;:9"))                                     # a card whose link is not its own
        self.assertEqual(self.go({0: page([odd], 1)}, {1: FACTS})[:2], (mod.EXIT_PARTIAL, []))

    def test_a_contact_in_a_title_is_withheld_and_a_salary_is_not(self):
        _, (r,), _, _ = self.go({0: page([card(1, ("Pupinės g. 6, Salininkai\n</h2>", "tel. +370 600 00000, vardas@example.org\n</h2>"))], 1)}, {1: FACTS})
        self.assertEqual(r["title"], "Pamainos vadovas (-ė), tel. [telephone withheld], [e-mail withheld]")
        self.assertEqual((r["withheld_fields"], r["contacts_withheld"]), (["e-mail", "telephone"], True))
        self.assertEqual(r["salary_as_shown"], "1380 - 1680 €/mėn.")

    def test_the_limit_stops_the_walk(self):
        _, recs, err, sent = self.go({0: page([card(1), card(2)], 2)}, {1: FACTS, 2: FACTS}, limit=1)
        self.assertEqual((len(recs), len(sent)), (1, 2))

if __name__ == "__main__":
    unittest.main()
