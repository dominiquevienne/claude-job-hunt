"""The L-FRII browser recipe (#2058) runs as written on the card.

The two ```js snippets are extracted from shared/boards/l-frii.md and run under
node against a stubbed DOM, so the card cannot drift from what is tested.
"""
import _offline  # noqa: F401
import json
import os
import re
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARD = os.path.join(ROOT, "shared", "boards", "l-frii.md")

STUB = r"""
const el = o => Object.assign({ getAttribute: k => (o.attrs || {})[k] ?? null,
                                querySelector: () => null, textContent: '', innerText: '' }, o);
function page(spec) {
  const arts = (spec.arts || []).map(a => Object.assign(el({
    querySelector: s => s.startsWith('h2 a') ? el({ attrs: { href: a.href } })
                      : s.startsWith('time') ? (a.time ? el({ attrs: { datetime: a.time } }) : null) : null }), { type: a.type || 'emploi' }));
  const pager = (spec.pager || []).map(n => el({ attrs: { href: 'https://yop.l-frii.com/offres-emploi/page/' + n + '/' } }));
  return {
    querySelectorAll: s => s.startsWith('main.site-main') ? arts.filter(a => !/\.type-/.test(s) || s.includes('.type-' + a.type)) : s.startsWith('a[href*') ? pager : [],
    querySelector: s => s === '.entry-content' ? (spec.body == null ? null : el({ innerText: spec.body }))
                      : s.startsWith('h1') ? el({ textContent: spec.title || '' })
                      : s.startsWith('article time') ? (spec.pub ? el({ attrs: { datetime: spec.pub } }) : null) : null };
}
const RealDate = Date;
globalThis.Date = class extends RealDate {
  constructor(...a) { super(...(a.length ? a : ['2026-12-18T09:00:00Z'])); }
  static now() { return RealDate.parse('2026-12-18T09:00:00Z'); }
  static parse(s) { return RealDate.parse(s); }
};
const specs = JSON.parse(require("fs").readFileSync(0, "utf8"));
const out = specs.map(sp => { globalThis.document = page(sp); return eval(SNIPPET); });
console.log(JSON.stringify(out));
"""


def snippets():
    with open(CARD, encoding="utf-8") as f:
        text = f.read()
    sec = text.split("## The browser recipe", 1)[1].split("\n## ", 1)[0]
    return re.findall(r"```js\n(.*?)\n```", sec, re.S)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TheLFriiRecipeRunsAsWrittenOnTheCard(unittest.TestCase):

    def run_js(self, snippet, specs):
        src = "const SNIPPET = " + json.dumps(snippet) + ";\n" + STUB
        # utf-8 both ways, through stdin: on Windows `text=True` alone decodes node's output as cp1252
        r = subprocess.run(["node", "-e", src], input=json.dumps(specs), capture_output=True,
                           text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_the_card_carries_exactly_two_snippets(self):
        self.assertEqual(len(snippets()), 2)

    def test_the_list_keeps_the_window_and_reads_the_written_pager(self):
        lst = snippets()[0]
        arts = [{"href": "https://yop.l-frii.com/a-%d/" % i, "time": "2026-12-%02dT08:00:00+00:00" % d}
                for i, d in enumerate([18, 17, 12, 9])]
        arts.append({"href": "/no-date/", "time": None})
        arts.append({"href": "/sport-headline/", "time": "2026-12-18T07:00:00+00:00", "type": "post"})
        [r] = self.run_js(lst, [{"arts": arts, "pager": [2, 3, 3791]}])
        self.assertEqual(r["posts"], 5)
        self.assertEqual(r["undated"], 1)
        self.assertEqual(r["inWindow"], 3, "DAYS = 7 on the card: the 12th is in, the 9th is out")
        self.assertEqual(r["older"], 1)
        self.assertEqual(r["lastPage"], 3791)
        self.assertEqual(r["rows"], [["/a-0/", "2026-12-18"], ["/a-1/", "2026-12-17"], ["/a-2/", "2026-12-12"]])

    def test_a_written_deadline_decides_and_a_passed_one_expires(self):
        post = snippets()[1]
        out = self.run_js(post, [
            {"title": "ACF", "pub": "2026-12-18",
             "body": "POSTE 1 : Coordinateur\nLieu : Mali\nPOSTE 2 : Chef\nDate limite de dépôt de candidature le 31 décembre 2026, et prise"},
            {"title": "Old", "pub": "2026-12-17", "body": "Date limite : 1er décembre 2026"},
        ])
        self.assertEqual((out[0]["deadline"], out[0]["kind"], out[0]["expired"]), ("2026-12-31", "written", False))
        self.assertEqual(out[0]["positions"], 2)
        self.assertEqual(out[0]["countries"], ["Mali"])
        self.assertEqual((out[1]["deadline"], out[1]["expired"]), ("2026-12-01", True))

    def test_numeric_dates_are_read_only_when_day_and_month_are_told_apart(self):
        post = snippets()[1]
        out = self.run_js(post, [
            {"title": "Embassy", "pub": "2026-12-18",
             "body": "Période d’ouverture : 17/12/2026 – 31/12/2026Format MM/JJ/AAAA"},
            {"title": "Ambiguous", "pub": "2026-12-01",
             "body": "Période d’ouverture : 01/02/2026 – 03/04/2026"},
            {"title": "Short", "pub": "2026-12-18", "body": "Date limite : 05/01/2027"},
            {"title": "Clear", "pub": "2026-12-18", "body": "Date limite : 15/01/2027"},
        ])
        self.assertEqual((out[2]["deadline"], out[2]["kind"]), (None, "ambiguous"))
        self.assertEqual((out[3]["deadline"], out[3]["kind"]), ("2027-01-15", "dd/mm"))
        self.assertEqual((out[0]["deadline"], out[0]["kind"]), ("2026-12-31", "dd/mm"))
        self.assertEqual((out[1]["deadline"], out[1]["kind"], out[1]["why"]), (None, "ambiguous", "window"))
        self.assertTrue(out[1]["expired"], "no deadline and published 17 days ago: outside a 7-day window")

    def test_one_post_for_n_positions_is_one_row_with_n(self):
        post = snippets()[1]
        [r] = self.run_js(post, [{"title": "Bénin : la SBEE recrute 10 agents et cadres techniques",
                                  "pub": "2026-12-18", "body": "Date limite : 22 décembre 2026"}])
        self.assertEqual(r["positions"], 10)
        self.assertEqual(r["countries"], ["Bénin"])
        [r] = self.run_js(post, [{"title": "On recrute 25 ans d'expérience", "pub": "2026-12-18", "body": "x"}])
        self.assertEqual(r["positions"], 1, "an age is not a number of positions")

    def test_a_page_without_the_post_body_says_so(self):
        [r] = self.run_js(snippets()[1], [{"title": "x", "body": None}])
        self.assertEqual(r, {"error": "no .entry-content"})


if __name__ == "__main__":
    unittest.main()
