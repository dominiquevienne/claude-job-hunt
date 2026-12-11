"""#2265: Cubisima's adverts are read on their own page; the API its rules refuse is never called. No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import cubisima  # noqa: E402

B = "https://www.cubisima.com"
CONTACT = ('<ul class="c26-emp-clist">\n<li><svg><path d="M1"></path></svg><span>Ana</span></li>\n<li><a href="tel:5350000000">5350000000</a></li>'
           '<li><a href="/cdn-cgi/x"><span class="__cf_email__">x</span></a></li></ul>\n<div class="c26-emp-contact-btns"><a href="https://wa.me/5350000000?text=x">WhatsApp</a></div>')
FOOTER = '<footer><a href="mailto:site@example.org">Contacto</a><a href="https://wa.me/?text=share">x</a></footer>'


def page(title="Cocinero", closes="2027-02-07T23:59:59-05:00", posted="2026-12-09", contact=CONTACT, **more):
    d = dict({"@type": "JobPosting", "title": title, "industry": "Gastronom&#237;a", "datePosted": posted, "validThrough": closes,
              "description": "<p>Cocina fr&#237;a.</p><ul><li>Salario: 8 500 a 12 000 cup</li></ul><p>Escribe a ana@example.org o al +53 5000 0000.</p>",
              "hiringOrganization": {"name": "Paladar"}, "employmentType": "FULL_TIME",
              "jobLocation": {"address": {"addressRegion": "La Habana", "addressLocality": "Playa", "addressCountry": "CU"}}}, **more)
    return f'<script type="application/ld+json">{{"@type": "BreadcrumbList"}}</script><script type="application/ld+json">{json.dumps(d)}</script>{contact}{FOOTER}'


def card(n, slug):
    return (f'<li class="c26-emp-card" id="{n}!1"><a class="c26-emp-card-link" href="/empleos/oferta/{slug}-{n}">'
            f'<strong class="c26-emp-card-title">{slug}</strong></a></li>')


def play(argv, ads):
    site = {B + "/empleos/por-provincias": '<a href="/empleos/ofertas/-/la_habana">x</a>',
            B + "/empleos/ofertas/-/la_habana": f"<title>Empleos – {len(ads)} ofertas | Cubisima</title>" + "".join(card(n, s) for n, s, _ in ads)}
    site.update({f"{B}/empleos/oferta/{s}-{n}": p for n, s, p in ads})
    asked, out, err = [], io.StringIO(), io.StringIO()

    def get(url):
        asked.append(url)
        return (200, site[url]) if site.get(url) else (404, "")
    with mock.patch.object(cubisima, "get", get), mock.patch.object(cubisima, "_PACE", mock.Mock(**{"source.return_value": "1.5s"})), \
            mock.patch.object(cubisima, "today_utc", lambda: datetime.date(2026, 12, 10)), mock.patch.object(sys, "argv", ["cubisima.py", *argv]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            cubisima.main()
            code = 0
        except SystemExit as e:
            code = e.code
    return code, json.loads(out.getvalue()) if out.getvalue() else None, err.getvalue(), asked


class TheAdvertIsReadOnItsOwnPage(unittest.TestCase):
    LIST = ["list", "--place", "la_habana", "--fetch"]

    def test_the_sweep_reads_the_pages_and_never_the_refused_api(self):
        code, d, err, asked = play(self.LIST, [(1, "cocinero", page()), (2, "cerrado", page(closes="2026-12-09T23:59:59-05:00"))])
        self.assertEqual(code, 0, err)
        self.assertFalse([u for u in asked if "empleo-api" in u])
        self.assertEqual([r["ledger_id"] for r in d["ads"]], ["cubisima:1!1"])
        r = d["ads"][0]
        self.assertEqual((r["title"], r["employer"], r["category"], r["province"], r["municipality"], r["posted"], r["closes"], r["url"]),
                         ("Cocinero", "Paladar", "Gastronomía", "La Habana", "Playa", "2026-12-09", "2027-02-07", B + "/empleos/oferta/cocinero-1"))
        self.assertEqual(r["details"], "Cocina fría.\nSalario: 8 500 a 12 000 cup\nEscribe a [e-mail withheld] o al [telephone withheld].")
        self.assertIn("1 closed", err)

    def test_what_the_page_prints_of_the_poster_is_named_and_never_emitted(self):
        _, d, _, _ = play(self.LIST, [(1, "cocinero", page(description="Cocina.")), (2, "sin", page(description="Cocina.", contact=""))])
        self.assertEqual(d["ads"][0]["withheld_fields"], ["poster:e-mail", "poster:messaging", "poster:name", "poster:telephone"])
        self.assertIs(d["ads"][0]["contacts_withheld"], True)
        for secret in ("Ana", "5350000000"):
            self.assertNotIn(secret, json.dumps(d))
        self.assertIsNone(d["ads"][1]["withheld_fields"])     # the footer's own mailbox is not the poster's
        self.assertNotIn("contacts_withheld", d["ads"][1])

    def test_nothing_open_says_how_many_were_read_and_an_unreadable_page_is_partial(self):
        code, d, err, _ = play(self.LIST, [(1, "a", page(closes="2026-12-01")), (2, "b", page(closes=None, posted="2026-09-01"))])
        self.assertEqual((code, d["kept"]), (0, 0))
        self.assertIn("0 open today among the 2 read", err)
        code, d, err, _ = play(self.LIST, [(1, "a", page()), (2, "b", "<h1>otra cosa</h1>")])
        self.assertEqual((code, d["kept"], d["unreadable"]), (cubisima.EXIT_PARTIAL, 1, 1))
        self.assertIn("no JobPosting on the page", err)

    def test_one_advert_by_its_address_and_no_other_address(self):
        code, d, _, asked = play(["ad", "--url", B + "/empleos/oferta/cocinero-1"], [(1, "cocinero", page())])
        self.assertEqual((code, d["title"], d["id"], asked), (0, "Cocinero", "1", [B + "/empleos/oferta/cocinero-1"]))
        self.assertEqual(play(["ad", "--url", B + "/empleos/oferta/no-9"], [])[0], cubisima.EXIT_GONE)
        for bad in (B + "/empleos/empleo-api/1!1", "https://example.org/empleos/oferta/x-1"):
            code, _, _, asked = play(["ad", "--url", bad], [])
            self.assertEqual((code, asked), (cubisima.EXIT_BROKEN, []), bad)


if __name__ == "__main__":
    unittest.main()
