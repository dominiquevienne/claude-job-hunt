"""manatal.py reads one client's jobs from Manatal's career-page route (#2785).

Measured LIVE 2026-12-23: `GET /api/v1.0/c/<client>/jobs/?page_size=50&page=N&ordering=…` answers
Django REST pagination; `cohep` stated 1 785 and returned 20 a page, `bedb` stated 0. Results
below are INVENTED in that shape.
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


def load():
    spec = importlib.util.spec_from_file_location("_t2785_manatal", os.path.join(SCRIPTS, "manatal.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def row(ident, h=None, title=None, desc="<p>Texto del puesto</p>", **kw):
    r = {"id": int(ident), "hash": h or ("HX" + str(ident).zfill(6))[-8:], "position_name": title if title is not None else f"Puesto {ident}",
         "description": desc, "location_display": "", "city": "", "state": "", "country": "", "address": "",
         "zipcode": "", "is_pinned_in_career_page": False, "is_salary_visible": False}
    r.update(kw)
    return r


def answer(rows, count, more):
    return 200, json.dumps({"count": count, "next": "https://www.careers-page.com/x?page=9" if more else None,
                            "previous": None, "results": rows})


def run(pages, client="acme", max_pages=120, limit=None):
    asked = []

    def get(url):
        asked.append(url)
        return pages[url]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(client=client, pages=max_pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


def u(n, client="acme"):
    return M.page_url(client, n)


class List(unittest.TestCase):

    def test_the_walk_follows_next_and_holds_the_ads_against_count(self):
        code, rows, err, asked = run({u(1): answer([row(1), row(2)], 3, True), u(2): answer([row(3)], 3, False)})
        self.assertEqual(code, 0, err)
        self.assertEqual([r["id"] for r in rows], ["1", "2", "3"])
        self.assertEqual(asked, [u(1), u(2)])
        self.assertIn("acme: 3 job(s) read on 2 page(s); the client states 3", err)

    def test_the_record_keeps_the_length_of_the_description_never_its_text(self):
        code, rows, err, _ = run({u(1): answer([row(4648245, h="7X78XR53", title=" Encargado  de Tienda ",
                                                    desc="<p>Diez</p><b>letras</b>", city="Tegucigalpa",
                                                    country="Honduras")], 1, False)})
        self.assertEqual(code, 0, err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["place"], r["country"], r["description_chars"]),
                         ("manatal:acme:4648245", "https://www.careers-page.com/acme/job/7X78XR53", "Encargado de Tienda",
                          "Tegucigalpa, Honduras", "Honduras", 10))
        self.assertNotIn("Diez", json.dumps(r))
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_location_display_wins_and_an_empty_place_is_none(self):
        _, rows, _, _ = run({u(1): answer([row(1, location_display="San Pedro Sula, Cortés", city="x"), row(2)], 2, False)})
        self.assertEqual([r["place"] for r in rows], ["San Pedro Sula, Cortés", None])

    def test_a_repeated_result_is_read_once_and_a_short_list_is_partial(self):
        code, rows, err, _ = run({u(1): answer([row(1), row(1)], 3, False)})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("1 read of the 3 the client states: 2 missing", err)

    def test_a_result_that_does_not_read_is_partial(self):
        for bad in (row(2, title=""), row(2, h="bad hash"), {"hash": "ABCDEF12", "position_name": "x"}, "not a dict"):
            code, rows, err, _ = run({u(1): answer([row(1), bad], 2, False)})
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]), repr(bad)[:60])
            self.assertIn("1 result(s) did not read", err)

    def test_a_client_with_no_job_is_a_zero_not_a_failure(self):
        code, rows, err, _ = run({u(1, "bedb"): answer([], 0, False)}, client="bedb")
        self.assertEqual((code, rows), (0, []))
        self.assertIn("bedb: 0 job(s) read on 1 page(s); the client states 0", err)

    def test_the_page_bound_is_said_and_is_not_partial(self):
        code, rows, err, asked = run({u(1): answer([row(1)], 1785, True)}, max_pages=1)
        self.assertEqual((code, len(rows), asked), (0, 1, [u(1)]))
        self.assertIn("stopped at the --pages bound (1) with `next` still set", err)

    def test_a_changed_route_is_broken(self):
        for got in ((200, "<html>"), (200, json.dumps({"results": []})), (200, json.dumps({"count": 1, "results": []})), (200, json.dumps({"count": "1", "next": None, "results": []})),
                    (200, json.dumps([1, 2])), (503, ""), (404, "")):
            code, rows, err, _ = run({u(1): got})
            self.assertEqual((code, rows), (2, []), got)
        code, _, err, _ = run({u(1): (404, "")})
        self.assertIn("no Manatal client 'acme'", err)
        code, _, err, _ = run({u(1): (503, '{"count": 1, "next": null, "results": []}')})
        self.assertIn("HTTP 503", err)

    def test_an_empty_page_with_next_set_is_broken(self):
        code, rows, err, _ = run({u(1): answer([row(1)], 3, True), u(2): answer([], 3, True)})
        self.assertEqual(code, 2)
        self.assertIn("the pager changed", err)

    def test_limit_prints_fewer_and_says_so(self):
        code, rows, err, _ = run({u(1): answer([row(1), row(2)], 2, False)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)

    def test_a_bad_client_slug_is_refused_before_any_request(self):
        for bad in ("", "Acme", "acme/x", "../x", "a b"):
            code, rows, err, asked = run({}, client=bad)
            self.assertEqual((code, asked), (7, []), bad)


class Addresses(unittest.TestCase):

    def test_only_a_page_of_a_clients_route_is_asked(self):
        self.assertTrue(M.is_list_page(u(1)))
        self.assertTrue(M.is_list_page(u(90, "cohep")))
        base = "https://www.careers-page.com/api/v1.0/c/acme/jobs/?"
        o = "ordering=-is_pinned_in_career_page%2C-last_published_at"
        for bad in (base + "page_size=50&page=0&" + o, base + "page_size=20&page=1&" + o,
                    base + "page=1&page_size=50&" + o, base + "page_size=50&page=1&ordering=-id",
                    base + "page_size=50&page=1&" + o + "&country_new__in=x",
                    "http://www.careers-page.com/api/v1.0/c/acme/jobs/?page_size=50&page=1&" + o,
                    "https://careers-page.com/api/v1.0/c/acme/jobs/?page_size=50&page=1&" + o,
                    "https://www.careers-page.com/api/v1.0/c/Acme/jobs/?page_size=50&page=1&" + o,
                    "https://www.careers-page.com/api/v1.0/c/acme/jobs/1/?page_size=50&page=1&" + o,
                    "https://www.careers-page.com/acme/job/7X78XR53"):
            self.assertFalse(M.is_list_page(bad), bad)


if __name__ == "__main__":
    unittest.main()
