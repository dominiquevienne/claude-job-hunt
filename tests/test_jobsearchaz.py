"""JobSearch.az (#2287). No request leaves: the pages have the shape read on 2026-12-10, with invented names and numbers."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import jobsearchaz as m  # noqa: E402

U = "https://jobsearch.az/vacancies"


def screen(*slugs):
    return "".join(f'<a href="/vacancies/{s}" class="list__item__text d-block"><h3>x</h3></a>' for s in slugs)


def advert(ident, deadline='"2027-01-10T00:00:00+04:00"', phones="[]", hidden="b", mail="a", text='"Salam"'):
    """a = null, b = false, c = the title, d = the posting day, e = the employer."""
    return (f'{screen("other-999")}<script>window.__NUXT__=(function(g,a,b,c,d,e,f){{return {{title:"The page",state:{{list:[{{id:7,title:"Another, (one)",created_at:"2020-01-01T00:00:00+04:00"}}],'
            f'vacancy:{{id:f,title:c,is_new:b,created_at:d,slug:"x",company:{{id:3,title:e,summary:a,phones:{phones},address:a,email:{mail}}},category:{{id:1,title:"Other"}},'
            f'deadline_at:{deadline},salary:"700",phone:a,hide_company:{hidden},text:{text}}}}}}}}}([3,{{h:4,i:5}}],null,false,"Aşpaz, \\"baş\\" (Bakı)","2026-12-09T00:00:00+04:00","Nümunə {{MMC}}",{ident})));</script>')


def run(web):
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        return (200, web[url]) if url in web else (404, "")
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            m.cmd_list(argparse.Namespace(max_age=60), get=get, today=datetime.date(2026, 12, 10))
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked


class TheFirstScreenAndItsAdverts(unittest.TestCase):
    def test_the_values_named_once_are_found(self):
        got, err, code, asked = run({U: screen("aspaz-11", "surucu-12", "gone-13"), f"{U}/aspaz-11": advert(11), f"{U}/surucu-12": advert(12, '"2026-12-01T00:00:00+04:00"')})
        self.assertEqual((len(got), code, len(asked)), (1, 0, 4))
        self.assertEqual({k: got[0][k] for k in ("id", "title", "employer", "salary", "posted", "closes", "withheld_fields")},
                         {"id": "11", "title": 'Aşpaz, "baş" (Bakı)', "employer": "Nümunə {MMC}", "salary": "700", "posted": "2026-12-09", "closes": "2027-01-10", "withheld_fields": []})
        self.assertIn("1 closed by", err)
        self.assertIn("1 gone", err)

    def test_the_contacts_stay_out_and_are_named_only_when_they_are_there(self):
        page = advert(11, phones='["012 345 67 89"]', mail='"hr@example.org"', hidden="true")
        got = run({U: screen("a-11"), f"{U}/a-11": page})[0]
        self.assertEqual((got[0]["withheld_fields"], got[0]["employer"]), (["email", "telephone"], None))
        self.assertNotIn("example.org", json.dumps(got))
        got = run({U: screen("a-11"), f"{U}/a-11": advert(11, phones='["",a]')})[0]
        self.assertEqual(got[0]["withheld_fields"], [])

    def test_the_list_served_in_place_of_an_advert_is_not_read_and_not_asked_again(self):
        got, err, code, asked = run({U: screen("a-11", "b-12"), f"{U}/a-11": screen("a-11"), f"{U}/b-12": advert(12)})
        self.assertEqual(([r["id"] for r in got], code, len(asked)), (["12"], 6, 3))
        self.assertIn("11 (HTTP 200, no advert in the page)", err)

    def test_another_advert_than_the_one_asked_is_not_emitted(self):
        self.assertEqual(run({U: screen("a-11"), f"{U}/a-11": advert(12)})[::2], ([], 6))
        self.assertEqual(run({U: "<p>x</p>"})[::2], ([], 6))


if __name__ == "__main__":
    unittest.main()
