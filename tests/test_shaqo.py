"""shaqo.py reads the live list Shaqo's home page renders, from one GET of «/» (#2551).

Measured LIVE 2026-12-20: `/` carried 22 «Recent Jobs» cards, and a `__NUXT__` function whose
Apollo cache held `job(limit: 30, … closing_date > now, status = APPROVED, type ≠ Tender)` with 22
rows. A repeated value is written as a parameter name and resolved from the argument list. The pages
below are INVENTED on that shape: no title, uuid or employer is copied.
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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

HOME = "https://www.shaqo.com/"


def uid(n):
    return f"00000000-0000-4000-8000-{n:012d}"


def page(jobs, limit=30, broken_env=False):
    """`jobs`: (n, title, employer, place, type, created, closes). `closes` "@i" is written as the parameter `i`."""
    cardhtml = "".join(
        f'<div class="company-title-box"><p class="card-sub mb-1">Posted 1 day ago</p> '
        f'<h4 class="card-title mb-1"><a href="/job/{uid(n)}">{t}</a></h4> '
        f'<p class="card-sub"><span class="mr-2"><i class="la"></i>{e}</span> <span class="mr-2"><i class="la"></i>{p}</span> '
        f'<span class="mr-2"><i class="la"></i>{k}</span></p></div>'
        for n, t, e, p, k, c, d in jobs)
    rows = ",".join(f'{{type:a,generated:b,id:"job:{uid(n)}",typename:c}}' for n, *_ in jobs)
    key = '"job({\\"limit\\":%d,\\"order_by\\":{\\"created_at\\":\\"desc\\"},\\"where\\":{\\"status\\":{\\"_eq\\":\\"APPROVED\\"}}})"' % limit
    objs = ",".join(
        f'"job:{uid(n)}":{{writable:true,enumerable:true,value:{{location:{json.dumps(p)},status:f,'
        f'title:{json.dumps(t)},type:{json.dumps(k)},created_at:{json.dumps(c)},description:e,'
        f'closing_date:{d[1:] if d.startswith("@") else json.dumps(d)},id:"{uid(n)}",'
        f'company:{{type:a,generated:b,id:g,typename:d}},__typename:c}}}}'
        for n, t, e, p, k, c, d in jobs)
    params, args = "a,b,c,d,e,f,g,i", '"id",!1,"job","company",null,"APPROVED","x","2027-01-09T00:00:00+00:00"'
    if broken_env:
        args = '"id",!1'
    nuxt = (f'<script>window.__NUXT__=(function({params}){{return {{apollo:{{defaultClient:Object.create(null,'
            f'{{ROOT_QUERY:{{writable:true,enumerable:true,value:{{{key}:[{rows}]}}}},{objs},'
            f'"company:x":{{writable:true,enumerable:true,value:{{name:"Z"}}}}}})}}}}}}({args}));</script>')
    return 200, f"<html><body>{cardhtml}{nuxt}</body></html>"


J1 = (1, "Field Officer", "Example Relief", "Hargeisa", "Full-time", "2026-12-18T05:00:00.1+00:00", "2027-01-07T00:00:00+00:00")
J2 = (2, "Finance Officer", "Example Aid", "Mogadishu", "Consultancy", "2026-12-17T05:00:00+00:00", "@i")
J3 = (3, "Supply Associate", "Example Agency", "Djibouti", "Internship", "2026-12-16T05:00:00+00:00", "2026-12-27T00:00:00+00:00")


class Shaqo(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2551_shaqo", os.path.join(SCRIPTS, "shaqo.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, resp, limit=None):
        asked = []

        def get(url):
            asked.append(url)
            return resp
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get=get)
            except SystemExit as e:
                rc = e.code
        rows = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
        return rc, rows, err.getvalue(), asked

    def test_one_get_reads_every_row_under_the_limit(self):
        m = self._m()
        rc, rows, err, asked = self._run(m, page([J1, J2, J3]))
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [HOME])
        self.assertEqual([r["id"] for r in rows], [uid(1), uid(2), uid(3)])
        self.assertIn("under the limit (3 < 30)", err)

    def test_a_record_carries_the_cache_dates_and_the_card_employer(self):
        m = self._m()
        r = self._run(m, page([J1]))[1][0]
        self.assertEqual(r, {"source": "shaqo", "country": "SOL", "ledger_id": f"shaqo:{uid(1)}", "id": uid(1),
                             "url": f"https://www.shaqo.com/job/{uid(1)}", "title": "Field Officer",
                             "employer": "Example Relief", "place": "Hargeisa", "type": "Full-time",
                             "posted": "2026-12-18", "closes": "2027-01-07",
                             "consultancy": False, "internship": False, "training": False})

    def test_a_value_written_as_a_parameter_is_resolved(self):
        m = self._m()
        r = self._run(m, page([J2]))[1][0]
        self.assertEqual(r["closes"], "2027-01-09")
        self.assertTrue(r["consultancy"])
        self.assertEqual(r["country"], "SO")

    def test_the_type_flags_and_the_country_from_the_place(self):
        m = self._m()
        r = self._run(m, page([J3]))[1][0]
        self.assertTrue(r["internship"])
        self.assertEqual(r["country"], "DJ")
        self.assertIsNone(m.country("Multiple locations"))
        self.assertEqual(m.country("Awdal, Somaliland"), "SOL")

    def test_rows_reaching_the_limit_are_partial(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, page([J1, J2, J3], limit=3))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(rows), 3)
        self.assertIn("as many as its limit of 3", err)

    def test_each_object_is_cut_at_its_own_end(self):
        m = self._m()
        rows = self._run(m, page([J1, J3]))[1]
        self.assertEqual([r["closes"] for r in rows], ["2027-01-07", "2026-12-27"])
        self.assertEqual([r["place"] for r in rows], ["Hargeisa", "Djibouti"])

    def test_a_field_missing_from_its_own_object_is_not_taken_from_the_next(self):
        m = self._m()
        code, body = page([J1, J3])
        body = body.replace('closing_date:"2027-01-07T00:00:00+00:00",', "", 1)
        rows = self._run(m, (code, body))[1]
        self.assertEqual([r["closes"] for r in rows], [None, "2026-12-27"])

    def test_a_refused_status_is_broken_even_with_a_readable_body(self):
        m = self._m()
        self.assertEqual(self._run(m, (403, page([J1])[1]))[0], m.EXIT_BROKEN)

    def test_a_row_with_no_title_anywhere_is_partial(self):
        m = self._m()
        code, body = page([J1, J3])
        body = body.replace('title:"Supply Associate",', "", 1).replace(">Supply Associate</a>", "></a>", 1)
        rc, rows, err, _ = self._run(m, (code, body))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(rows), 1)
        self.assertIn("1 row(s) with no readable title", err)

    def test_a_page_without_query_or_data_is_broken(self):
        m = self._m()
        self.assertEqual(self._run(m, (200, "<html>maintenance</html>"))[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, page([J1], broken_env=True))[0], m.EXIT_BROKEN)
        self.assertEqual(self._run(m, (403, ""))[0], m.EXIT_BROKEN)

    def test_no_description_is_carried(self):
        m = self._m()
        r = self._run(m, page([J1]))[1][0]
        self.assertNotIn("description", r)

    def test_split_args_keeps_commas_inside_strings_and_brackets(self):
        m = self._m()
        self.assertEqual(m.split_args('"a,b",[1,2],{x:1,y:2},!1,void 0'), ['"a,b"', '[1,2]', '{x:1,y:2}', '!1', 'void 0'])
        self.assertEqual([m.literal(x) for x in ('"a\\"b"', "!0", "!1", "void 0", "12", "1.5")], ['a"b', True, False, None, 12, 1.5])

    def test_only_the_home_page_is_ever_sent(self):
        m = self._m()
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://www.shaqo.com/graphql/v1/graphql", f"https://www.shaqo.com/job/{uid(1)}",
                    "https://www.shaqo.com/explore", "https://shaqo.com/", "http://www.shaqo.com/"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)

    def test_a_refused_path_is_never_asked(self):
        m = self._m()
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(HOME)
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)


if __name__ == "__main__":
    unittest.main()
