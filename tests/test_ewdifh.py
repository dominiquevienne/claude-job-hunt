"""Ewdifh (`ewdifh.py`, #2092): its guard, in its own file (#2096)."""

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


class EwdifhEmitsTheJobNoticesAndCountsTheAdmissionsAndCoursesApart(unittest.TestCase):
    """#2092. Specimens LIVE 2026-12-10 07:27–07:37Z, VERBATIM: the first card of `/category/all-jobs` (86401), its
    two pager links, and the notice 86384 from its date to its safety note. Titles quoted in the tests are real too."""

    TODAY = datetime.date(2026, 12, 10)
    CARD = '            <div class="flex flex-row items-center w-full">\n                <div class="order-first">\n                    <div class="image-container inline-block border border-dashed border-gray-200" style="width: 80px; height: 80px; margin-left: 4px;">\n                                                                        <img class="logo-org w-full h-full object-contain p-1" src="https://www.ewdifh.com/uploads/1/logo/5df7dca118da8.png" loading="lazy" alt="جامعة الإمام محمد بن سعود" width="80" height="80">\n                                            </div>\n                </div>\n                <div class="flex flex-col justify-start mr-1 w-full overflow-hidden">\n                    <div class="text-base font-semibold" style="margin: 6px 0; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; line-height: 1.2;">\n                                                <a class="text-stone-800 hover:text-stone-900 text-xs sm:text-sm md:text-base" style="font-size: clamp(0.90rem, 2vw, 1rem);" href="https://www.ewdifh.com/jobs/86401">جامعة الإمام تعلن فرص تدريسية بنظام التعاون لحملة الماجستير فأعلى</a>\n                                            </div>\n                    <div class="flex justify-between items-center mt-1" style="margin: 0px 0; width: 100%; min-width: 0; overflow: hidden;">\n                        <div class="flex items-center overflow-hidden" style="min-width: 0; max-width: 65%;">\n                            <i class="far fa-building ml-1 text-xs md:text-sm flex-shrink-0"></i>\n                            <span class="overflow-hidden">\n                                                                <a class="text-xs md:text-sm font-medium text-stone-800 hover:text-stone-900 truncate block" style="font-size: clamp(0.65rem, 2vw, 0.8rem);" href="https://www.ewdifh.com/job/org/55">جامعة الإمام محمد بن سعود</a>\n                                                            </span>\n                        </div>\n                        <div class="flex items-center flex-shrink-0 overflow-hidden" style="min-width: 0; max-width: 35%;">\n                            <i class="far fa-clock ml-1 text-xs md:text-sm flex-shrink-0"></i>\n                            <span class="text-xs md:text-sm text-stone-800 truncate" style="font-size: clamp(0.65rem, 2vw, 0.8rem);">منذ 17 ساعة</span>\n                        </div>\n                    </div>\n                </div>\n            </div>\n        </div>'
    NEXT = '<a href="https://www.ewdifh.com/category/all-jobs?page=2"\n               rel="next"\n               class="inline-flex items-center bg-blue-600 text-white font-bold py-2 px-6 rounded-lg shadow-md hover:bg-blue-700 transition-transform transform hover:-translate-y-1 duration-300 ease-in-out focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-75 ">\n                <span>التالي</span>\n                <i class="fas fa-arrow-left mr-2"></i>\n            </a>'
    PREV = '<a href=""\n               rel="prev"\n               class="inline-flex items-center bg-blue-600 text-white font-bold py-2 px-6 rounded-lg shadow-md hover:bg-blue-700 transition-transform transform hover:-translate-y-1 duration-300 ease-in-out focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-75  invisible ">\n                <i class="fas fa-arrow-right ml-2"></i>\n                <span>السابق</span>\n            </a>'
    AD = '<div><i class="far fa-clock"></i> 07-12-2026</div>\n        </div>\n        <div class="text-xs text-color-header-down my-3">بواسطة: أي وظيفة</div>\n                <ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-7092065330013072" data-ad-slot="5545447438" data-ad-format="auto" data-full-width-responsive="true"></ins>\n        <script>\n            (adsbygoogle = window.adsbygoogle || []).push({});\n        </script>\n                <div class="card-body mb-3" style="direction: rtl; text-align: right;">\n                <div>\n        <p>أعلنت <strong>شركة سابك (SABIC)</strong> عبر موقعها الإلكتروني للتوظيف توفر وظائف شاغرة لحملة الثانوية العامة فأعلى للعمل لدى شركة سابك للمغذيات الزراعية بمدينة الجبيل الصناعية، وذلك وفقاً للتفاصيل الموضحة أدناه.</p> <p><strong>الوظائف:</strong><br> <strong>1- مهندس تحكم:</strong><br> - درجة البكالوريوس في تخصص (هندسة نظم التحكم، هندسة الأجهزة الدقيقة، هندسة الأتمتة) أو ما يعادلها.<br> - خبرة لا تقل عن 5 سنوات في مجال العمل.</p> <p><strong>2- حارس أمن:</strong><br> - شهادة الدبلوم مع خبرة لا تقل عن 5 سنوات، أو شهادة الثانوية العامة مع خبرة لا تقل عن 7 سنوات.<br> - المعرفة بالسياسات والإجراءات الأمنية.<br> - مهارات تواصل جيدة.</p> <p><strong>مكان العمل:</strong><br> - الجبيل.</p><div><ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-7092065330013072" data-ad-slot="8853572408" data-ad-layout="in-article" data-ad-format="fluid" data-full-width-responsive="true"></ins><script>(adsbygoogle = window.adsbygoogle || []).push({});</script></div><p> <p><strong>موعد التقديم:</strong><br> - التقديم مُتاح حاليًا وينتهي يوم الأحد بتاريخ 2026/12/13م.</p> <p><strong>طريقة التقديم:</strong><br> - من خلال الرابط الرسمي للجهة المعلنة:<br> <a href="https://www.linkedin.com/jobs/search/?f_C=165806&amp;geoId=100459316">اضغط هنا</a></p>\n        </div>\n        </div>\n        \n                \n        <div class="my-6">\n                        <a href="https://www.linkedin.com/company/sabic/jobs" rel="nofollow" target="_blank" class="mb-3 block px-6 py-2 text-xs font-medium text-center text-white uppercase transition bg-red-700 rounded shadow ripple hover:shadow-lg hover:bg-red-800 focus:outline-none">\n                <i class="fas fa-link"></i> رابط المصدر\n            </a>\n                                                <a href="https://www.linkedin.com/jobs/search/?f_C=165806&amp;geoId=100459316" rel="nofollow" target="_blank" class="mb-3 block px-6 py-2 sm:w-100 text-xs font-medium text-center text-white uppercase transition bg-blue-700 rounded shadow ripple hover:shadow-lg hover:bg-blue-800 focus:outline-none">\n                 <i class="fas fa-link"></i>  رابط التقديم لدى الجهة المعلنة\n            </a>\n            \n            \n            <div class="ewdifh-safety-note" r'
    TITLE = "جامعة الإمام تعلن فرص تدريسية بنظام التعاون لحملة الماجستير فأعلى"
    LINE = "التقديم مُتاح حاليًا وينتهي يوم الأحد بتاريخ 2026/12/13م."

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2092", os.path.join(SCRIPTS, "ewdifh.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _card(self, i, title, age="منذ 17 ساعة"):
        return self.CARD.replace("86401", i).replace(self.TITLE, title).replace("منذ 17 ساعة", age)

    def _ad(self, line=None, posted="07-12-2026"):
        self.assertIn(self.LINE, self.AD)
        return self.AD.replace(self.LINE, line or self.LINE).replace("07-12-2026", posted)

    def _run(self, mod, lists, ads, **opts):
        """`lists`: {category: [cards]}; `all-jobs` is their union unless given."""
        pages = {mod.CATEGORY + c: "".join(lists.get(c, [])) for c in mod.JOBS + mod.APART}
        pages[mod.ALL] = "".join(lists.get("all-jobs", [c for v in lists.values() for c in v]))
        empty = self._card("1", "قديم", "منذ 3 سنوات")
        pages = {u: (p or empty) + self.PREV for u, p in pages.items()}
        pages.update(opts.pop("pages", {}))
        pages.update({f"https://www.ewdifh.com/jobs/{i}": p for i, p in ads.items()})
        sent = []

        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        a = argparse.Namespace(max_age=60, limit=None, with_uncertain=False)
        vars(a).update(opts)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(a, get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    JOB = "هيئة الزكاة والضريبة والجمارك تعلن 10 وظائف شاغرة لحملة البكالوريوس"

    def test_a_job_notice_is_one_row_and_the_others_are_counted_and_not_opened(self):
        mod = self._mod()
        lists = {"civil-jobs": [self._card("90", self.JOB), self._card("89", "مركز كابسارك يعلن عن برنامج التدريب التعاوني لحملة البكالوريوس")],
                 "corporate-jobs": [self._card("88", "شركة القدية تعلن برنامج تدريب منتهي بالتوظيف لحملة البكالوريوس فأعلى")],
                 "general-news": [self._card("87", "جامعة الجوف تعلن فتح القبول لبرامج الماجستير للعام الجامعي 1448هـ")],
                 "free-online-courses": [self._card("86", "معهد ريادة يعلن دورة تدريبية عن بُعد بعنوان أساسيات دراسة الجدوى")]}
        code, recs, err, sent = self._run(mod, lists, {"90": self._ad()})
        self.assertEqual([r["id"] for r in recs], ["90"])
        r = recs[0]
        self.assertEqual(set(r), set(mod.KEEP))
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["category"], r["kind"], r["positions"], r["places"], r["posted"], r["closes"]),
                         ("ewdifh:90", "https://www.ewdifh.com/jobs/90", self.JOB, "جامعة الإمام محمد بن سعود", "civil-jobs", "job", 10, ["الجبيل"],
                          "2026-12-07", "2026-12-13"))
        self.assertEqual(r["closes_as_written"], self.LINE)
        self.assertEqual([u for u in sent if "/jobs/" in u], ["https://www.ewdifh.com/jobs/90"])
        self.assertEqual(sent[0], mod.ALL)
        for said in ("5 notice(s) of the last 60 day(s)", "1 training", "1 uncertain", "1 general-news", "1 free-online-courses", "1 opened. **1 emitted**"):
            self.assertIn(said, err)
        self.assertIn("1 uncertain (job or training not established, not emitted): 88", err)
        self.assertEqual(code, 0)

    def test_how_a_title_is_sorted(self):
        k = self._mod().kind
        for category, title, want in (
                ("corporate-jobs", "الشركة المتحدة للإلكترونيات (اكسترا) تعلن وظائف لحملة الدبلوم فأعلى", "job"),
                ("corporate-jobs", "مستشفيات دله تعلن فرص وظيفية في تخصصات طبية وجراحية بمستشفى دله العارض", "job"),
                ("military-jobs", "رئاسة الحرس الملكي تعلن فتح باب القبول والتسجيل لرتبتي جندي وجندي أول", "job"),
                ("military-jobs", "علوم الطيران بالرياض تعلن القبول لحملة الثانوية بالمسارين العسكري والمدني", "training"),
                ("military-jobs", "وزارة الدفاع تُتيح نتائج القبول للوظائف العسكرية (رجال / نساء) من رقيب حتى جندي", "results"),
                ("civil-jobs", "الهيئة السعودية للمقيّمين المعتمدين تعلن وظيفة (تمهير) لحملة البكالوريوس", "training"),
                ("corporate-jobs", "المعهد الوطني للتدريب الصناعي يعلن برنامج الدبلوم لحملة الثانوية", "training"),
                ("corporate-jobs", "معهد الرياض للتقنية يعلن دبلوم مبتدئ بالتوظيف لحملة الثانوية العامة", "uncertain"),
                ("corporate-jobs", "غرفة الأحساء تعلن إقامة لقاء وظيفي لطرح وظائف متنوعة في عدة مناطق بالمملكة", "uncertain"),
                ("corporate-jobs", "مصرف الإنماء يعلن برنامج (مصرفيي المستقبل) لحملة الدبلوم فأعلى", "uncertain"),
                ("civil-jobs", self.TITLE, "uncertain"),
                ("general-news", "جمعية الأطفال ذوي الإعاقة تعلن وظيفة إدارية لحملة الدبلوم فأعلى بالرياض", "uncertain"),
                ("general-news", "شركة المياه الوطنية تعلن برنامج التدريب التعاوني 2027م لمرحلة البكالوريوس", "general-news"),
                ("admission-results", "وزارة التعليم تعلن الترشيح النهائي لـ 10494 وظيفة تعليمية بجميع مناطق المملكة", "admission-results")):
            self.assertEqual(k(category, title), want, title)

    def test_a_notice_whose_first_paragraph_is_a_training_is_uncertain(self):
        mod = self._mod()
        start = "توفر وظائف شاغرة لحملة"
        self.assertIn(start, self.AD)
        ad = self._ad().replace(start, "عن برنامج التوظيف المباشر المبتدئ بالتدريب لحملة")
        lists = {"civil-jobs": [self._card("90", self.JOB), self._card("89", self.JOB)]}
        code, recs, err, _ = self._run(mod, lists, {"90": self._ad(), "89": ad})
        self.assertEqual(([r["id"] for r in recs], code), (["90"], 0))
        self.assertIn("not emitted): 89", err)
        code, recs, err, _ = self._run(mod, lists, {"90": self._ad(), "89": ad}, with_uncertain=True)
        self.assertEqual([(r["id"], r["kind"]) for r in recs], [("90", "job"), ("89", "uncertain")])

    def test_the_date_decides_and_a_notice_without_one_has_sixty_days(self):
        mod = self._mod()
        ads = {"90": self._ad("التقديم مُتاح حالياً وينتهي يوم الخميس في تاريخ 2026/12/10م."),
               "89": self._ad("التقديم مُتاح حالياً وينتهي يوم الأربعاء في تاريخ 2026/12/09م."),
               "88": self._ad("التقديم مُتاح الآن بدأ اليوم الإثنين بتاريخ 1448/05/01هـ الموافق 2026/10/12م.", "11-10-2026"),
               "87": self._ad("التقديم مُتاح الآن بدأ اليوم الإثنين بتاريخ 1448/05/01هـ الموافق 2026/10/12م.", "10-10-2026"),
               "86": self._ad("التقديم مُتاح حاليًا وينتهي يوم الأحد في تاريخ 1448/05/21هـ."),
               "85": self._ad("التقديم مُتاح حاليًا وينتهي في تاريخ 1448/06/30هـ."),
               "84": self._ad("يبدأ التقديم يوم الأحد بتاريخ 1448/05/28هـ الموافق 2026/11/08م وينتهي يوم السبت بتاريخ 1448/06/11هـ الموافق 2026/12/15م.")}
        code, recs, err, _ = self._run(mod, {"civil-jobs": [self._card(i, self.JOB) for i in ads]}, ads)
        self.assertEqual([(r["id"], r["closes"]) for r in recs], [("90", "2026-12-10"), ("88", None), ("85", None), ("84", "2026-12-15")])
        self.assertEqual((recs[1]["closes_as_written"], recs[2]["closes_as_written"]), (None, "التقديم مُتاح حاليًا وينتهي في تاريخ 1448/06/30هـ."))
        self.assertIn("**4 emitted** · 2 past their closing date · 1 with no closing date and older than 60 day(s)", err)
        self.assertIn("1 write no closing date and 1 write one that `closes` does not carry", err)
        self.assertEqual(mod.closing(["التقديم مُتاح حالياً وينتهي بتاريخ 15 ديسمبر 2026م."])[0], datetime.date(2026, 12, 15))

    def test_a_calculated_hijri_day_stays_within_two_days_of_the_pairs_the_site_writes(self):
        h = self._mod().hijri
        for pair in (((1448, 5, 1), (2026, 10, 12)), ((1448, 5, 28), (2026, 11, 8)), ((1448, 6, 11), (2026, 11, 21)), ((1440, 12, 29), (2019, 8, 30))):
            self.assertLessEqual(abs((h(*pair[0]) - datetime.date(*pair[1])).days), 1, pair)

    def test_an_age_in_words_gives_the_latest_day_possible(self):
        n, d = self._mod().newest_day, datetime.date
        for age, want in (("منذ 17 ساعة", d(2026, 12, 10)), ("منذ يومين", d(2026, 12, 8)), ("منذ 3 أيام", d(2026, 12, 7)), ("منذ أسبوعين", d(2026, 11, 26)),
                          ("منذ 3 أسابيع", d(2026, 11, 19)), ("منذ شهر", d(2026, 11, 10)), ("منذ شهرين", d(2026, 10, 10)), ("منذ 11 شهر", d(2026, 1, 10)),
                          ("منذ 5 أشهر", d(2026, 7, 10)), ("منذ سنة", d(2025, 12, 10)), ("منذ 3 سنوات", d(2023, 12, 10)), ("قريبا", None)):
            self.assertEqual(n(age, self.TODAY), want, age)
        self.assertEqual(n("منذ شهر", d(2026, 3, 31)), d(2026, 2, 28))

    def test_a_list_is_walked_by_its_written_next_page_until_a_page_is_wholly_old(self):
        mod = self._mod()
        two, three = mod.ALL + "?page=2", mod.ALL + "?page=3"
        old = self._card("70", self.JOB, "منذ شهرين")
        pages = {mod.ALL: self._card("90", self.JOB) + self.NEXT, two: self._card("80", self.JOB, "منذ شهر") + old + self.NEXT.replace("page=2", "page=3"),
                 three: self._card("69", self.JOB, "منذ 11 شهر") + self.NEXT.replace("page=2", "page=4")}
        civil = [self._card("90", self.JOB), self._card("80", self.JOB), old]
        code, recs, err, sent = self._run(mod, {"civil-jobs": civil}, {"90": self._ad(), "80": self._ad(posted="09-11-2026")}, pages=pages)
        self.assertEqual(sent[:3], [mod.ALL, two, three])
        self.assertNotIn(mod.ALL + "?page=4", sent)
        self.assertEqual(([r["id"] for r in recs], code), (["90", "80"], 0))

    def test_what_is_not_read_is_named_and_never_passes_for_a_whole_run(self):
        mod = self._mod()
        lists = {"civil-jobs": [self._card("90", self.JOB), self._card("89", self.JOB)]}
        code, recs, err, _ = self._run(mod, lists, {"90": self._ad()})
        self.assertEqual((len(recs), code), (1, mod.EXIT_PARTIAL))
        self.assertIn("https://www.ewdifh.com/jobs/89: HTTP 404", err)
        self.assertIn("1 unread", err)
        both = dict(lists, **{"all-jobs": lists["civil-jobs"] + [self._card("88", self.JOB)]})
        code, recs, err, _ = self._run(mod, both, {"90": self._ad(), "89": self._ad()})
        self.assertEqual((len(recs), code), (2, mod.EXIT_PARTIAL))
        self.assertIn("in all-jobs and in no category list, not sorted: 88", err)
        code, recs, err, _ = self._run(mod, lists, {"90": self._ad(), "89": self._ad()}, pages={mod.CATEGORY + "general-news": "<p>x</p>"})
        self.assertEqual((len(recs), code), (2, mod.EXIT_PARTIAL))
        self.assertIn("general-news: HTTP 200, no card", err)
        code, recs, err, _ = self._run(mod, lists, {"90": self._ad(), "89": self._ad()}, limit=1)
        self.assertEqual((len(recs), code), (1, 0))
        self.assertIn("1 not opened (--limit)", err)
        self.assertEqual(self._run(mod, lists, {}, pages={mod.ALL: "<p>x</p>"})[0], mod.EXIT_PARTIAL)
        closed = self._ad("التقديم مُتاح حالياً وينتهي يوم الأربعاء في تاريخ 2026/12/09م.")
        self.assertEqual(self._run(mod, lists, {"90": closed, "89": closed})[0], mod.EXIT_BROKEN)


if __name__ == "__main__":
    unittest.main(verbosity=2)
