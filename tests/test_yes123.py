"""yes123求職網 (`yes123.py`, #1956): its guard, in its own file (#2096)."""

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


class Yes123WalksTheAddressThePagesOwnFunctionNavigatesTo(unittest.TestCase):
    """#1956. Specimens LIVE 2026-12-10 07:35–07:36Z, VERBATIM: three cards, the page's own `jumpto_page()`,
    `goto_strrec()` and `joblist_search()`, the end of its form (the hidden fields that hold a value are all there) and
    its stated total. In two cards the telephone number and the insurance agent's name are REPLACED by invented ones."""

    TODAY = datetime.date(2026, 12, 10)
    CARD = '<div id="c20261202163456_8325921-20261204111629_48015837" class="Job_opening box_detail_list" onclick="get_company_jobdetail(\'c20261202163456_8325921\', \'20261204111629_48015837\', 0,1, \'\')">\n                                <div class="Job_opening_item">\n                                    <div class="Job_opening_item_date">\n                                        <div class="d-flex">\n                                            <div class="exclusive_icon"></div>\n                                            <div>12.10</div>\n                                        </div>\n                                    </div>\n                                    <div class="d-flex">\n                                        <div class="Job_opening_item_title">\n                                            <h5><a href="job.asp?p_id=c20261202163456_8325921&job_id=20261204111629_48015837" target=_blank>西工 學徒/半技/師傅</a></h5>\n\t\t\t\t\t\t\t\t\t\t\t<h6><a href="comp_info.asp?p_id=c20261202163456_8325921" target=_blank>奕珅工程有限公司</a></h6>\n                                            <div class="Job_opening_item_title_payment">\n                                                <div class="icon_commonStyle payment_icon"></div>\n                                                <span>日薪\u30001,800元以上</span>\n                                            </div>\n                                        </div>\n                                        <div class="Job_opening_item_info">\n                                            <div>\n                                                <div>\n                                                    <div class="icon_commonStyle location_icon"></div>\n                                                </div>\n                                                <span>高雄市楠梓區&nbsp;</span>\n                                            </div>\n                                            <div>\n                                                <div>\n                                                    <div class="icon_commonStyle user_icon"></div>\n                                                </div>\n                                                <span>全職</span>\n                                            </div>\n                                            <div class="hashTag d-flex flex-wrap">\n\t\t\t\t\t\t\t\t\t\t\t    \n                                                <p class="hashTag_commute">#免經驗</p>\n\t\t\t\t\t\t\t\t\t\t\t\t\n                                            </div>\n                                        </div>\n                                    </div>\n                                </div>\n                            <div class="more_btn">\n                                <div class="icon_commonStyle_M more_icon"></div>\n                            </div>\n                            <div class="icon_poppu" onclick="hidden_p(\'c20261202163456_8325921\');">不想看到這個企業</div>\n                        </div>'
    PHONE = '<div id="n20261204142447_9742853-20261207091400_2538337" class="Job_opening box_detail_list" onclick="get_company_jobdetail(\'n20261204142447_9742853\', \'20261207091400_2538337\', 0,1, \'\')">\n                                <div class="Job_opening_item">\n                                    <div class="Job_opening_item_date">\n                                        <div class="d-flex">\n                                            <div class="exclusive_icon"></div>\n                                            <div>12.10</div>\n                                        </div>\n                                    </div>\n                                    <div class="d-flex">\n                                        <div class="Job_opening_item_title">\n                                            <h5><a href="job.asp?p_id=n20261204142447_9742853&job_id=20261207091400_2538337" target=_blank>送貨員(具駕照3.5-5噸貨車.堆高機)＊＊意者請電洽04-5550123＊＊</a></h5>\n\t\t\t\t\t\t\t\t\t\t\t<h6><a href="comp_info.asp?p_id=n20261204142447_9742853" target=_blank>育新商行</a></h6>\n                                            <div class="Job_opening_item_title_payment">\n                                                <div class="icon_commonStyle payment_icon"></div>\n                                                <span>月薪\u300034,000元以上</span>\n                                            </div>\n                                        </div>\n                                        <div class="Job_opening_item_info">\n                                            <div>\n                                                <div>\n                                                    <div class="icon_commonStyle location_icon"></div>\n                                                </div>\n                                                <span>彰化縣福興鄉&nbsp;</span>\n                                            </div>\n                                            <div>\n                                                <div>\n                                                    <div class="icon_commonStyle user_icon"></div>\n                                                </div>\n                                                <span>全職</span>\n                                            </div>\n                                            <div class="hashTag d-flex flex-wrap">\n\t\t\t\t\t\t\t\t\t\t\t    \n                                            </div>\n                                        </div>\n                                    </div>\n                                </div>\n                            <div class="more_btn">\n                                <div class="icon_commonStyle_M more_icon"></div>\n                            </div>\n                            <div class="icon_poppu" onclick="hidden_p(\'n20261204142447_9742853\');">不想看到這個企業</div>\n                        </div>'
    AGENT = '<div id="20200210101508_27935073-20261027094650_4086270" class="Job_opening box_detail_list" onclick="get_company_jobdetail(\'20200210101508_27935073\', \'20261027094650_4086270\', 0,1, \'\')">\n                                <div class="Job_opening_item">\n                                    <div class="Job_opening_item_date">\n                                        <div class="d-flex">\n                                            <div class="exclusive_icon"></div>\n                                            <div>12.10</div>\n                                        </div>\n                                    </div>\n                                    <div class="d-flex">\n                                        <div class="Job_opening_item_title">\n                                            <h5><a href="job.asp?p_id=20200210101508_27935073&job_id=20261027094650_4086270" target=_blank>行銷專員CA(正職)</a></h5>\n\t\t\t\t\t\t\t\t\t\t\t<h6><a href="comp_info.asp?p_id=20200210101508_27935073" target=_blank>富邦人壽保險股份有限公司：高昌通訊處‧王測試</a></h6>\n                                            <div class="Job_opening_item_title_payment">\n                                                <div class="icon_commonStyle payment_icon"></div>\n                                                <span>時薪\u3000196元</span>\n                                            </div>\n                                        </div>\n                                        <div class="Job_opening_item_info">\n                                            <div>\n                                                <div>\n                                                    <div class="icon_commonStyle location_icon"></div>\n                                                </div>\n                                                <span>高雄市苓雅區&nbsp;</span>\n                                            </div>\n                                            <div>\n                                                <div>\n                                                    <div class="icon_commonStyle user_icon"></div>\n                                                </div>\n                                                <span>全職</span>\n                                            </div>\n                                            <div class="hashTag d-flex flex-wrap">\n\t\t\t\t\t\t\t\t\t\t\t    \n                                            </div>\n                                        </div>\n                                    </div>\n                                </div>\n                            <div class="more_btn">\n                                <div class="icon_commonStyle_M more_icon"></div>\n                            </div>\n                            <div class="icon_poppu" onclick="hidden_p(\'20200210101508_27935073\');">不想看到這個企業</div>\n                        </div>'
    SCRIPT = '\t//根據輸入的頁碼跳頁\n\tfunction jumpto_page(pagenum){\n\t   var jump_page_num = parseInt(pagenum);\n\t   //alert($("#jump_page_num").val());\n\t   if (isNaN(jump_page_num) ){\n\t      //document.getElementById("jump_page_num").value = "";\n\t   }else{\n\t      var jump_num = parseInt(jump_page_num) || 0;\n\t      if (jump_num > 100){\n\t\t      jump_num = 100;\n\t\t  }\n\t      var jump_strrec = (jump_num-1)*30;\n\t\t  if (jump_strrec >= 0){\n\t\t     goto_strrec(jump_strrec);\n\t\t  }\n\t   }\n\t}\n\n\t//原本下拉選單，改成顯示頁碼\n\tfunction goto_strrec(jump_strrec){\n\t   document.getElementById("sel_goto_strrec").value = jump_strrec;\n\t   joblist_search(\'sel\');\n\t}\n\n\t//跳頁或重新查詢使用\n\tfunction joblist_search(type){\n       var now_strrec  = document.getElementById("strrec").value;\n       var select_item = document.getElementById("search_item").value;\n\t   var _tip = \'關鍵字\';\n\t\tif ( type == "job" || type == "new" ) {\n\t\t\ttype = "job";\n\t\t}\n\n\t\tdocument.getElementById("strrec").value = "0" ;\n\n\t\t//keyword 寫入 hidden input 依據捲軸高度，看是不是要抓隱藏選單的關鍵字\n\t\tvar sc = $(window).scrollTop()\n\n\t\tvar find_key =  $("input[id=\'find_key1\']:text").val();\n\t\tif (( find_key != "" )){\n\t\t\t$("input[id=\'search_key_word\']:hidden").val(find_key) ;\n\t\t}\n\t\tif ($("#salary_type").val() != ""){\n            $("#salary_from").val($("#salary_from1").val());\n            $("#salary_to").val($("#salary_to1").val());\n        }\n\n\t\tif ($("input[id=\'search_key_word\']:hidden").val() == _tip){\n\t\t\t$("input[id=\'search_key_word\']:hidden").val(\'\');\n\t\t}\n\n\t\tif ( type == "job" || type == "com" ) {\n\t\t    document.getElementById("search_type").value = type ;\n\t\t    //save condition to cookie 只是換頁不需要 setcookie 重新查詢才需要\n\t\t    //_set_ret_cookie(type,_retpara);\n\t\t}\n\n\t   if ( type == "sel" ) {\n\t      document.getElementById("strrec").value = $("#sel_goto_strrec").val() ;\n\t   }\n\n\t   if ( type == "prev" ) {\n          \n\t\t  document.getElementById("strrec").value = 0\n\t   }\n\n\t   if ( type == "next" ) {\n\t      \n\t\t  document.getElementById("strrec").value = 30\n\t   }\n\n\t   //document.f1.submit();\n\t   //將 hidden 值非空的重新組合成網址帶參數\n\t   var hiddens = $("form input:hidden");\n\t   var searchitems = \'\';\n\t   var elementname = \'\';\n\n       $.each(hiddens, function (index, element) {\n           if (( $(element).val() != \'\') && ( $(element).val().length < 30 )) {\n\t\t      elementname = $(element).attr(\'name\');\n\t\t\t  //避免把 fbevent.js 產生的 hidden 參數也帶進去\n\t\t\t  if ((elementname.indexOf("find")>=0) || (elementname.indexOf("search")>=0) || (elementname.indexOf("mu")>=0) || (elementname.indexOf("order")>=0) || (elementname.indexOf("strrec")>=0) || (elementname.indexOf("salary")>=0) || (elementname.indexOf("hidden")>=0) || (elementname.indexOf("afyear")>=0) || (elementname.indexOf("except")>=0)) {\n\t\t          if (searchitems==\'\'){\n                      searchitems = elementname + \'=\' + $(element).val();\n\t\t\t      } else {\n                      searchitems = searchitems + \'&\' + elementname + \'=\' + $(element).val();\n\t\t\t      }\n              }\n           }\n\t   })\n       if (searchitems !=\'\'){\n           location.href = \'joblist.asp?\' + searchitems;\n       }\n\t}\n\n\tfunction corp_info(p_id)'
    FORM = '<form name="f1" action="joblist.asp" method="post" >\n<!-- 排序方式 -->\n\t\t\t<input name="order_by"     id="order_by"     type="hidden" value="">\n\t\t\t<input name="order_ascend" id="order_ascend" type="hidden" value="desc">\n\n\t\t\t<input name="strrec" id="strrec" type="hidden" value="0">\n\t\t\t<input name="search_key_word" id="search_key_word" type="hidden" value="">\n\t\t\t<!-- 找工作:job 找企業:com -->\n\n\t\t\t<input name="search_type" id="search_type" type="hidden" value="">\n\t        <!-- 使用首頁下方的 新鮮人:freshmen 和 有經驗:experinece  選單 -->\n\t        <input name="us_menu"     id="us_menu" type="hidden" value="">\n\t\t\t<!-- 全部:1 24H:2 工讀:3 新鮮人:4 有經驗:5-->\n\t\t\t<input name="search_item" id="search_item" type="hidden" value="">\n\t\t\t<input name="search_from" id="search_from" type="hidden" value="joblist">\n\t\t\t\t\t<input type="hidden" name="search_feature"   id="search_feature"   value="">\n\t\t\t\t\t<input type="hidden" name="search_nows"      id="search_nows"      value="">\n\t\t            <input type="hidden" name="salary_type"      id="salary_type"      value="">\n\t\t            <input type="hidden" name="salary_from"      id="salary_from"      value="">\n\t\t            <input type="hidden" name="salary_to"        id="salary_to"        value="">\n\t\t            <input type="hidden" name="hidden_temp_comp" id="hidden_temp_comp" value="">\n\t\t\t\t\t<input type="hidden" name="hidden_nosalary"  id="hidden_nosalary"  value="">\n                    <input type="hidden" name="afyear"           id="afyear"           value="">\n                </div>\n                </form>'
    TOTAL = '<div>共36429筆</div>'

    def _load(self, name="_t1956_yes123"):
        spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, "yes123.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def _mod(self):
        mod = self._load()
        mod.gate = lambda url: None
        return mod

    def _run(self, mod, site, **kw):
        sent = []

        def get(url):
            sent.append(url)
            return (200, site[url]) if url in site else (404, "")
        out, err = io.StringIO(), io.StringIO()
        code = 0
        args = dict(pages=None, max_age=60, limit=None)
        args.update(kw)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(**args), get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent

    def _card(self, i, date="12.10"):
        c = self.CARD.replace("20261204111629_48015837", i).replace("<div>12.10</div>", f"<div>{date}</div>")
        self.assertIn(f"<div>{date}</div>", c)
        return c

    def _page(self, *blocks, script=None, last=100):
        script = (self.SCRIPT if script is None else script).replace("jump_num > 100", f"jump_num > {last}").replace("jump_num = 100", f"jump_num = {last}")
        return self.FORM + self.TOTAL + "\n".join(blocks) + "<script>\n" + script + "</script>"

    def _p(self, strrec):
        return f"https://www.yes123.com.tw/wk_index/joblist.asp?order_ascend=desc&strrec={strrec}&search_from=joblist"

    def test_a_card_is_a_row_and_no_ad_page_is_ever_opened(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {mod.LIST: self._page(self.CARD)}, pages=1)
        self.assertEqual(sent, [mod.LIST])
        self.assertEqual(recs, [{
            "source": "yes123", "country": "TW", "ledger_id": "yes123:20261204111629_48015837", "id": "20261204111629_48015837",
            "url": "https://www.yes123.com.tw/wk_index/job.asp?p_id=c20261202163456_8325921&job_id=20261204111629_48015837",
            "title": "西工 學徒/半技/師傅", "employer": "奕珅工程有限公司", "place": "高雄市楠梓區", "salary_as_shown": "日薪 1,800元以上",
            "job_type": "全職", "updated": "2026-12-10"}])
        self.assertLessEqual(set(recs[0]), set(mod.KEEP))
        self.assertIn("**emitted 1, the site states 36429**: 1 page(s) read of the 100 its page selector offers — A DECLARED SAMPLE", err)
        self.assertEqual(code, 0)

    def test_telephones_and_names_never_leave(self):
        mod = self._mod()
        self.assertIn("04-5550123", self.PHONE)
        self.assertIn("王測試", self.AGENT)
        code, recs, err, sent = self._run(mod, {mod.LIST: self._page(self.PHONE, self.AGENT)}, pages=1)
        out = json.dumps(recs, ensure_ascii=False)
        self.assertNotIn("5550123", out)
        self.assertNotIn("王測試", out)
        self.assertEqual(recs[0]["title"], "送貨員(具駕照3.5-5噸貨車.堆高機)＊＊意者請電洽[telephone withheld]＊＊")
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["telephone"], True))
        self.assertEqual((recs[1]["employer"], recs[1]["withheld_fields"], "contacts_withheld" in recs[1]),
                         ("富邦人壽保險股份有限公司：高昌通訊處", ["name"], False))
        self.assertIn("2 row(s) had a contact or a name removed", err)
        for title, clean in (("貨車司機，意者請直接來電：王小姐 06-5550148 / 0900-809150", "貨車司機，意者請直接來電：[name withheld] [telephone withheld] / [telephone withheld]"),
                             ("鋼構工務(意者請直接電洽0900665350丁先生)", "鋼構工務(意者請直接電洽[telephone withheld][name withheld])"),
                             ("助理 LINE ID：bear_518 hr@example.com.tw", "助理 [LINE id withheld] [e-mail withheld]"),
                             ("洽０９００１２３４５６", "洽[telephone withheld]"),
                             ("冷氣【師傅】(意者請直接電洽09005501楊先生)", "冷氣【師傅】(意者請直接電洽[telephone withheld][name withheld])"),
                             ("內場人員_電話應徵:0900-5550123", "內場人員_電話應徵:[telephone withheld]"),
                             ("店員 ０９００１２３４５６", "店員 [telephone withheld]"),
                             ("店員 0900-5550123", "店員 [telephone withheld]"),
                             ("店員(電洽0900123456鈄小姐)", "店員(電洽[telephone withheld][name withheld])"),
                             ("店員 09005501", "店員 [telephone withheld]"),
                             ("清潔副理 意者請電洽:55501234", "清潔副理 意者請電洽:[telephone withheld]"),
                             ("房務(意者加【LINE ID】＠000abc)", "房務(意者加【[LINE id withheld])"),
                             ("學徒/電洽劉測試0900123456", "學徒/電洽[name withheld][telephone withheld]"),
                             ("洽0900123456陳小姐或范先生037-550123", "洽[telephone withheld][name withheld]或[name withheld][telephone withheld]"),
                             ("大夜班人員 意電:03-5558447", "大夜班人員 意電:[telephone withheld]")):
            self.assertEqual(mod.scrub(title)[0], clean)
        for kept in ("月薪39252元(240小時)", "薪40000~45000元", "日薪3,000", "08:30-17:30", "會計小姐", "總經理特助", "荷包蛋先生早餐店", "店經理", "來電洽35000-40000元"):
            self.assertEqual(mod.scrub(kept), (kept, []))

    def test_the_next_addresses_are_the_ones_the_pages_function_builds(self):
        mod = self._mod()
        links = mod.pager(self._page())
        self.assertEqual((min(links), max(links), links[2], links[100]), (2, 100, self._p(30), self._p(2970)))
        more = self.FORM.replace('id="us_menu" type="hidden" value=""', 'id="us_menu" type="hidden" value="x"').replace(
            'name="salary_type"      id="salary_type"      value=""', 'name="salary_type"      id="salary_type"      value="1"').replace(
            'id="order_by"     type="hidden" value=""', 'id="order_by"     type="hidden" value="' + "y" * 30 + '"')
        self.assertEqual(more.count('value="x"') + more.count('value="1"') + more.count('value="yyy'), 3)
        self.assertEqual(mod.pager(more + self.SCRIPT)[2], self._p(30) + "&salary_type=1")       # us_menu holds no word; 30 letters are too long

    def test_a_page_that_stops_navigating_by_get_is_not_followed(self):
        mod = self._mod()
        post = self.SCRIPT.replace("//document.f1.submit();", "document.f1.submit();")
        self.assertNotEqual(post, self.SCRIPT)
        ajax = self.SCRIPT.replace("location.href = 'joblist.asp?' + searchitems;", "$.post('joblist.asp', searchitems);")
        self.assertNotEqual(ajax, self.SCRIPT)
        off = self.SCRIPT.replace("location.href = 'joblist.asp?'", "//location.href = 'joblist.asp?'")
        for script in (post, ajax, off, ""):
            self.assertEqual(mod.pager(self._page(script=script)), {})
        code, recs, err, sent = self._run(mod, {mod.LIST: self._page(self.CARD, script=post)})
        self.assertEqual((sent, len(recs), code), ([mod.LIST], 1, mod.EXIT_PARTIAL))
        self.assertIn("no longer writes the GET navigation", err)

    def test_the_whole_window_is_walked_and_an_unread_page_is_named(self):
        mod = self._mod()
        site = {mod.LIST: self._page(self._card("1_1"), last=4), self._p(30): self._page(self._card("1_1"), self._card("2_2")), self._p(90): self._page(self._card("4_4"))}
        code, recs, err, sent = self._run(mod, site)
        self.assertEqual(sent, [mod.LIST, self._p(30), self._p(60), self._p(90)])
        self.assertEqual(([r["id"] for r in recs], code), (["1_1", "2_2", "4_4"], mod.EXIT_PARTIAL))
        self.assertIn(f"{self._p(60)}: HTTP 404, no ad — not read, named here", err)
        self.assertIn("3 page(s) read of the 4", err)
        self.assertIn("1 repeat(s)", err)
        site[self._p(60)] = self._page(self._card("3_3"))
        self.assertEqual(self._run(mod, site)[0], 0)
        self.assertEqual(len(self._run(mod, site, pages=2)[3]), 2)
        self.assertEqual(len(self._run(mod, site, pages=9)[3]), 4)

    def test_the_age_is_strict_and_the_year_is_never_in_the_future(self):
        mod = self._mod()
        self.assertEqual(mod.card_date("12.11", self.TODAY), datetime.date(2025, 12, 11))
        self.assertIsNone(mod.card_date("13.40", self.TODAY))
        site = {mod.LIST: self._page(self._card("1_1", "10.11"), self._card("2_2", "10.10"), self._card("3_3", "12.11"))}
        code, recs, err, sent = self._run(mod, site, pages=1)
        self.assertEqual([(r["id"], r["updated"]) for r in recs], [("1_1", "2026-10-11")])          # 60 days stay, 61 do not
        self.assertIn("3 distinct ad(s) read: 2 not refreshed since 2026-10-11 (--max-age 60)", err)
        self.assertEqual(code, 0)
        self.assertEqual(self._run(mod, {mod.LIST: self._page(self._card("2_2", "10.10"))}, pages=1)[0], mod.EXIT_BROKEN)

    def test_what_does_not_read_is_counted_and_an_empty_page_is_not_an_empty_board(self):
        mod = self._mod()
        torn = self.CARD.replace('<div id="c20261202163456_8325921-', '<div id="other-', 1)
        undated = self._card("2_2").replace("<div>12.10</div>", "<div>今天</div>")
        code, recs, err, sent = self._run(mod, {mod.LIST: self._page(torn, undated, self._card("3_3"))}, pages=1)
        self.assertEqual(([r["id"] for r in recs], code), (["3_3"], mod.EXIT_PARTIAL))
        self.assertIn("1 with no date", err)
        self.assertIn("1 card(s) that do not read", err)
        self.assertEqual(self._run(mod, {mod.LIST: self._page()})[0], mod.EXIT_PARTIAL)
        code, recs, err, sent = self._run(mod, {mod.LIST: self._page(self._card("1_1"), self._card("2_2"))}, limit=1)
        self.assertEqual((len(recs), sent), (1, [mod.LIST]))
        self.assertIn("1 past --limit", err)

    def test_the_rules_are_asked_as_claude_user_before_another_host_is_refused(self):
        mod = self._load("_t1956_gate")
        asked = []
        mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": True}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            mod.gate("https://api.yes123.com.tw/webapi/x")
        self.assertEqual((e.exception.code, asked), (mod.EXIT_REFUSED, [("api.yes123.com.tw", "/webapi/x", ("claude-user",))]))
        mod.gate(self._p(30))
        self.assertEqual(asked[1][1], "/wk_index/joblist.asp?order_ascend=desc&strrec=30&search_from=joblist")


if __name__ == "__main__":
    unittest.main(verbosity=2)
