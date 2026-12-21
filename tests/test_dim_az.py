"""DİM, Azerbaijan (#2659): the campaigns whose intake is open, then their posts."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import dim_az as board  # noqa: E402

TODAY = datetime.date(2026, 12, 21)
H = "https://exidmet.dim.gov.az"


def block(elan, announced="1 dekabr 2026-cı il", intake="15 dekabr 2026-cı il", kind="A", verb="tarixində başa çatmışdır"):
    """One campaign's block as `MsbElanlar` writes it (2026-12-21)."""
    k = f'-<span style="color: brown; font-weight: bold;">{kind} n&#246;v&#252;</span>' if kind else ""
    i = (f'<span style="color: red;font-weight: bold;">Sənəd qəbulu {intake} {verb}. </span>') if intake else ""
    return (f'<tr>\n<td>\n<p>\n<span style="font-weight: bold;">{announced} tarixdə elan edilmiş</span>\n'
            f'<span style="color: brown; font-weight: bold;">dövlət qulluğuna qəbul üçün müsabiqə üzrə müsahibə elanları</span>'
            f'{k} <br>\n{i}\n<br />\n</p>\n<ul>\n<li>\n<a href="/dqq/Elan/MsbMshElanList?ElanID={elan}" target="_blank">Elanlar</a>'
            f'</li>\n<li><a href="/dqq/MshReg?ElanID={elan}">Forma</a></li>\n<li>Sənəd qəbulu və müsabiqə vəziyyəti\n'
            f'<ul><li><a href="/dqq/Report/MsbMshDOUzreHesabat?ElanID={elan}">x</a></li></ul></li>\n</ul>\n</td>\n</tr>\n')


def campaigns(*blocks):
    return 200, ('<html><table class="table table-hover table-bordered">\n<tr>\n<td>\n<p>intro, no campaign</p>\n</td>\n</tr>\n'
                 + "".join(blocks) + "</table></html>")


def post(elan, vak, line="Azərbaycan Respublikasının Dövlət Ehtiyatları Agentliyi, H&#252;quq ş&#246;bəsi , sektor m&#252;diri  (1 yer)",
         tesh=129):
    return (f'<li>\n<span> {line} </span>\n<br />\n<a href="/dqq/Elan/MsbMshVezElanDetails?ElanID={elan}&amp;TeshKodu={tesh}'
            f'&amp;VakKodu={vak}" target="_blank">Vəzifə haqqında ətraflı məlumat</a>\n<br />\n'
            f'<a href="/dqq/Elan/VisMsbMshProqrami?ElanID={elan}&amp;TeshKodu={tesh}&amp;VakKodu={vak}">Proqram</a>\n</li>\n')


def body(name, *posts, n=1):
    return (f'<div class="panel panel-default">\n<div class="panel-heading" role="tab" id="heading{n}">\n<h4 class="panel-title">\n'
            f'<a class="collapsed" role="button" data-toggle="collapse" href="#collapse{n}">\n {n}.  {name}  '
            f'({len(posts)} vəzifə üzrə {len(posts)} yer)\n</a>\n</h4>\n</div>\n<div id="collapse{n}" class="panel-collapse collapse">'
            f'<div class="panel-body"><ol>' + "".join(posts) + "</ol></div></div>\n</div>\n")


def plist(*bodies):
    return 200, '<html><div class="panel-group" id="accordion">' + "".join(bodies) + "</div></html>"


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], closed=False, campaigns=4, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


L = f"{H}/dqq/Elan/MsbElanlar"
P = f"{H}/dqq/Elan/MsbMshElanList?ElanID="


class TheCampaigns(unittest.TestCase):
    def test_a_block_reads(self):
        (c,) = board.campaigns(campaigns(block(613))[1])
        self.assertEqual(c, {"id": "613", "kind": "A", "announced": datetime.date(2026, 12, 1),
                             "closes": datetime.date(2026, 12, 15)})

    def test_every_month_and_the_ci_suffixes(self):
        for i, m in enumerate(board.MONTHS):
            for suffix in ("cı", "ci", "cu", "cü"):
                (c,) = board.campaigns(campaigns(block(1, intake=f"5 {m} 2027-{suffix} il"))[1])
                self.assertEqual(c["closes"], datetime.date(2027, i + 1, 5), (m, suffix))

    def test_an_intake_that_does_not_read_is_none(self):
        self.assertEqual(board.campaigns(campaigns(block(1, intake=None), block(2, intake="31 fevral 2027-ci il"))[1]),
                         [None, None])

    def test_no_kind_no_announcement(self):
        (c,) = board.campaigns(campaigns(block(1, kind=None, announced="tezliklə"))[1])
        self.assertEqual((c["kind"], c["announced"]), (None, None))


class ThePosts(unittest.TestCase):
    C = {"id": "613", "kind": "A", "announced": datetime.date(2026, 12, 1), "closes": datetime.date(2026, 12, 15)}

    def test_a_post_reads_whole(self):
        (r,) = board.posts(plist(body("D&#246;vlət Ehtiyatları Agentliyi", post(613, 378029)))[1], self.C)
        self.assertEqual(r, {"source": "dim-az", "country": "AZ", "ledger_id": "dim-az:613-378029", "id": "613-378029",
                             "url": f"{H}/dqq/Elan/MsbMshVezElanDetails?ElanID=613&TeshKodu=129&VakKodu=378029",
                             "title": "Azərbaycan Respublikasının Dövlət Ehtiyatları Agentliyi, Hüquq şöbəsi, sektor müdiri",
                             "employer": "Dövlət Ehtiyatları Agentliyi", "tags": ["müsabiqə A növü", "1 yer"],
                             "posted": "2026-12-01", "closes": "2026-12-15"})

    def test_each_post_under_its_own_body(self):
        rows = board.posts(plist(body("Agentlik A", post(613, 1), post(613, 2), n=1),
                                 body("Nazirlik B", post(613, 3), n=2))[1], self.C)
        self.assertEqual([(r["id"], r["employer"]) for r in rows],
                         [("613-1", "Agentlik A"), ("613-2", "Agentlik A"), ("613-3", "Nazirlik B")])

    def test_no_places_stated_keeps_the_line(self):
        (r,) = board.posts(plist(body("X", post(613, 1, line="Nazirlik, şöbə müdiri")))[1], dict(self.C, kind=None))
        self.assertEqual((r["title"], r["tags"]), ("Nazirlik, şöbə müdiri", None))

    def test_a_post_of_another_campaign_or_without_a_line_is_counted(self):
        self.assertEqual(board.posts(plist(body("X", post(999, 1), post(613, 2, line=" ")))[1], self.C), [None, None])


class TheWalk(unittest.TestCase):
    def test_only_open_campaigns_are_read(self):
        code, rows, err, sent = run({L: campaigns(block(620, intake="5 yanvar 2027-ci il"), block(613)),
                                     P + "620": plist(body("X", post(620, 1), post(620, 2)))})
        self.assertEqual((code, [r["id"] for r in rows], sent), (0, ["620-1", "620-2"], [L, P + "620"]))
        self.assertIn("2 campaign(s) listed, 1 with intake open on 2026-12-21; 1 read", err)

    def test_the_last_day_of_intake_is_open(self):
        code, rows, _, _ = run({L: campaigns(block(620, intake="21 dekabr 2026-ci il")), P + "620": plist(body("X", post(620, 1)))})
        self.assertEqual((code, len(rows)), (0, 1))

    def test_nothing_open_is_not_a_failure(self):
        code, rows, err, sent = run({L: campaigns(block(613), block(614, kind="B"))})
        self.assertEqual((code, rows, sent), (0, [], [L]))
        self.assertIn("0 with intake open", err)

    def test_closed_reads_the_newest_up_to_the_cap(self):
        code, rows, err, sent = run({L: campaigns(block(613), block(614, kind="B"), block(601)),
                                     P + "613": plist(body("X", post(613, 1))), P + "614": plist(body("X", post(614, 2)))},
                                    closed=True, campaigns=2)
        self.assertEqual((code, [r["id"] for r in rows], sent), (0, ["613-1", "614-2"], [L, P + "613", P + "614"]))
        self.assertIn("closed ones included", err)

    def test_the_list_misread(self):
        for ans in ((200, "<html></html>"), (503, ""), (404, campaigns(block(613))[1])):
            code, rows, err, _ = run({L: ans})
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("a misreading, not an empty board", err)

    def test_a_campaign_block_that_does_not_read_is_partial(self):
        code, _, _, _ = run({L: campaigns(block(1, intake=None), block(613))})
        self.assertEqual(code, board._adverts.EXIT_PARTIAL)

    def test_a_posts_page_lost_is_partial(self):
        for ans in ((502, ""), (200, "<html></html>"), (404, plist(body("X", post(620, 1)))[1])):
            code, rows, err, _ = run({L: campaigns(block(620, intake="5 yanvar 2027-ci il")), P + "620": ans})
            self.assertEqual((code, rows), (board._adverts.EXIT_PARTIAL, []), ans)
            self.assertIn("campaign 620", err)

    def test_a_post_that_does_not_read_is_partial(self):
        code, rows, _, _ = run({L: campaigns(block(620, intake="5 yanvar 2027-ci il")),
                                P + "620": plist(body("X", post(620, 1), post(999, 2)))})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))

    def test_met_twice(self):
        code, rows, err, _ = run({L: campaigns(block(620, intake="5 yanvar 2027-ci il")),
                                  P + "620": plist(body("X", post(620, 1), post(620, 1)))})
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 met twice", err)

    def test_the_query_reads_the_body_too(self):
        ans = {L: campaigns(block(620, intake="5 yanvar 2027-ci il")),
               P + "620": plist(body("Vergi Xidməti", post(620, 1, line="mütəxəssis (1 yer)"), n=1),
                                body("Gömrük Komitəsi", post(620, 2, line="baş mütəxəssis (1 yer)"), n=2))}
        code, rows, err, _ = run(ans, query=["vergi"])
        self.assertEqual([r["id"] for r in rows], ["620-1"])
        self.assertIn("1 not carrying the words asked for", err)
        code, rows, _, _ = run(ans, query=["baş"])
        self.assertEqual([r["id"] for r in rows], ["620-2"])

    def test_an_empty_query_dies_before_any_request(self):
        code, _, _, sent = run({}, query=["."])
        self.assertEqual((code, sent), (2, []))

    def test_the_limit(self):
        code, rows, _, _ = run({L: campaigns(block(620, intake="5 yanvar 2027-ci il")),
                                P + "620": plist(body("X", *(post(620, i) for i in range(5))))}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))

    def test_the_day_is_baku_s(self):
        self.assertEqual(board.BAKU.utcoffset(None), datetime.timedelta(hours=4))


if __name__ == "__main__":
    unittest.main()
