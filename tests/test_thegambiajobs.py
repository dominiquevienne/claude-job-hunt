"""`thegambiajobs.py` (#2714): invented pages in the board's form — a Next.js page whose job cards travel in its
React Server Components payload. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
DAY = dt.date(2026, 12, 22)
B = "https://www.thegambiajobs.com"


def load():
    spec = importlib.util.spec_from_file_location("_t_thegambiajobs", os.path.join(SCRIPTS, "thegambiajobs.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: DAY
    return mod


def card(slug, title="Invented Officer", closed=False, org="Invented Org", place="Banjul, The Gambia",
         kind="Full Time", when="Posted 8 Dec 2026", pay="Salary: Competitive", lazy=None):
    """One card as the payload carries it; `lazy` names a row id the place is moved to (a `$L` reference)."""
    el = lambda tag, cls, kids: ["$", tag, None, {"className": cls, "children": kids}]
    badge = [el("span", "text-2xs bg-red-100 text-red-700 px-2 py-0.5", "Closed")] if closed else []
    where = f"$L{lazy}" if lazy else el("span", "truncate max-w-[80px] sm:max-w-[100px]", place)
    kids = [el("h3", "font-semibold text-text", title)] + badge + [
        el("span", "text-sm text-muted font-medium truncate", org), el("span", "text-2xs bg-success/10", "✓"),
        el("p", "hidden sm:block", "An invented description."), where, el("span", "truncate", kind),
        el("span", "", when), el("div", "text-base font-bold text-primary tracking-tight", pay)]
    return ["$", "$L26", slug, {"href": f"/jobs/{slug}", "className": "job-card block bg-white", "children": kids}]


def page(cards, stated, pages=(), extra_rows=""):
    rows = "".join(f"{i + 0x40:x}:{json.dumps(c, ensure_ascii=False)}\n" for i, c in enumerate(cards))
    blob = "\u00e9" * 7                                        # a T row: its length counts BYTES, not characters
    payload = f"20:T{len(blob.encode()):x},{blob}" + rows + extra_rows
    push = json.dumps(payload, ensure_ascii=False)[1:-1]
    half = len(push) // 2
    while push[half - 1] == "\\":                              # never split an escape between two pushes
        half += 1
    nav = "".join(f'<a href="/jobs?page={n}">{n}</a>' for n in pages)
    return (f"<html><body><p>All Jobs in The Gambia</p><p>{stated} jobs found</p>{nav}"
            f'<script>self.__next_f.push([1,"{push[:half]}"])</script>'
            f'<script>self.__next_f.push([1,"{push[half:]}"])</script></body></html>')


class ThePayload(unittest.TestCase):
    def test_rows_a_byte_counted_text_row_and_a_lazy_reference(self):
        m = load()
        lazy = '7a:["$","span",null,{"className":"truncate max-w-[80px]","children":"Brikama, The Gambia"}]\n'
        rows = m.flight_rows(page([card("a"), card("b", lazy="7a")], 2, extra_rows=lazy))
        self.assertEqual(rows["20"], "\u00e9" * 7)
        got = {h: m.record(h, t)[0]["place"] for h, t in m.cards(rows)}
        self.assertEqual(got, {"/jobs/a": "Banjul, The Gambia", "/jobs/b": "Brikama, The Gambia"})

    def test_the_card_s_fields(self):
        m = load()
        (h, t), = m.cards(m.flight_rows(page([card("x-1", when="Posted 8 Sept 2026", pay="D 4,000 - D 8,000/month")],
                                             1)))
        self.assertEqual(m.record(h, t), ({
            "source": "thegambiajobs", "country": "GM", "ledger_id": "thegambiajobs:x-1", "id": f"{B}/jobs/x-1",
            "title": "Invented Officer", "employer": "Invented Org", "place": "Banjul, The Gambia",
            "contract": "Full Time", "posted": "2026-09-08", "salary": "D 4,000 - D 8,000/month",
            "url": f"{B}/jobs/x-1"}, False))
        self.assertTrue(m.record(h, [("span.x", "Closed")] + t)[1])
        self.assertIsNone(m.record(h, [c for c in t if not c[0].startswith("h3.")]))
        self.assertIsNone(m.record("/jobs/../admin", t))
        self.assertEqual([m.posted(s) for s in ("Posted 22 Oct 2026", "Posted 31 Feb 2026", "Posted soon")],
                         ["2026-10-22", None, None])


class ARun(unittest.TestCase):
    def run_list(self, pages):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["ledger_id"].split(":")[1] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_two_pages_closed_set_aside_stale_said_and_the_count_met(self):
        p1 = page([card("new"), card("shut", closed=True), card("old", when="Posted 8 Sept 2026")], 4, pages=(1, 2))
        p2 = page([card("new"), card("last")], 4, pages=(1, 2))
        ids, err, code, asked = self.run_list({f"{B}/jobs": (200, p1), f"{B}/jobs?page=2": (200, p2)})
        self.assertEqual((code, asked, ids), (0, [f"{B}/jobs", f"{B}/jobs?page=2"], ["new", "old", "last"]))
        self.assertIn("«4 jobs found» stated; 4 distinct read over 2 page(s): 1 closed (not emitted), 3 emitted, of "
                      "which 1 posted more than 60 days ago (likely stale) and 0 undated; 0 card(s) that do not read",
                      err)

    def test_short_of_the_count_unstated_a_failed_page_or_an_empty_list_is_partial(self):
        p = page([card("a")], 2)
        ids, err, code, _ = self.run_list({f"{B}/jobs": (200, p)})
        self.assertEqual((ids, code), (["a"], 6))
        self.assertIn("read 1 against 2 stated", err)
        self.assertEqual(self.run_list({f"{B}/jobs": (200, page([card("a")], 1).replace("1 jobs found", ""))})[2], 6)
        ids, err, code, _ = self.run_list({f"{B}/jobs": (200, page([card("a")], 1, pages=(2,)))})
        self.assertEqual((ids, code), (["a"], 6))
        self.assertIn("page 2 (404)", err)
        ids, err, code, _ = self.run_list({f"{B}/jobs": (200, "<p>0 jobs found</p>" * 50)})
        self.assertEqual((ids, code), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)
        self.assertEqual(self.run_list({f"{B}/jobs": (503, "")})[2], 6)


class TheRequest(unittest.TestCase):
    def test_another_host_path_or_query_is_never_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://thegambiajobs.com/jobs", "http://www.thegambiajobs.com/jobs", f"{B}/api/jobs",
                    f"{B}/jobs/medical-officer", f"{B}/jobs?page=1", f"{B}/jobs?page=0", f"{B}/jobs?page=2&q=x",
                    f"{B}/jobs?category=ngo", f"{B}/ngo-jobs", "https://elsewhere.example/jobs"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
