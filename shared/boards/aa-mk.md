# Board — Агенција за администрација (`aa.mk` → `prijava.aa.mk`, North Macedonia): the civil-service competitions — **browser route: a tab on the notices list, the cards read and each one's own link kept; the site's own pager clicked; pages 1–2 of 11 read (12 notices) on 2026-12-31**; the list's request is never composed

<!-- verified: 2026-12-31 -->

<!-- hosts: aa.mk, prijava.aa.mk -->
<!-- script: none -->
<!-- route: browser · 12 · 2026-12-31 -->
<!-- countries: MK -->
<!-- terms-read: none-found · https://aa.mk/ · 2026-12-31 -->
<!-- content: measured · **one tab (the pilot's), 2026-12-31 12:13–12:33Z, no challenge: `https://prijava.aa.mk/#/` «ЛИСТА НА ОГЛАСИ ЗА ДРЖАВНИ И ЈАВНИ СЛУЖБЕНИЦИ», cards after ~5 s, 6 a page, pager «1234...891011»; page 1 read — notices 1014, 1000, 988, 1001, 1015 and 1007 of 2026, number / institution / published / deadline on 6 of 6; one card's link `#/announcementDetails/6464` (notice 1014/2026) opened, the full notice and its net pay read; then page 2 by the site's pager (the address unchanged, 2 cards then 6 after ~3 s), notices 966, 977, 1017, 959, 963 and 993 of 2026, the same fields; «Останати огласи» empty («Не постојат записи.», re-read after 9 s); «Админ. управување» exam slots, not notices; default sort institution, descending** · 2026-12-31 -->
<!-- witness: none — the list prints no count; the pager's last number (11) × 6 is an upper bound (~66), never a total · 2026-12-31 -->

**Issue #2586.** North Macedonia's civil-service competitions, published by the Agency for Administration. Candidates apply «in electronic form through the user profile created on the website of the Agency for Administration». The agency's site is `aa.mk`, and its link «Креирај профил / Активни огласи / Вработете се» goes to `http://prijava.aa.mk`, which redirects to `https://prijava.aa.mk/#/`. This is **not** the employment service (`av-gov-mk.md`).

**Rules.**
- **`aa.mk/robots.txt`:** `User-agent: *`, refusing only `/bin/ /datasource/ /index/ /logs/ /temp/ /Transformations/ /MasterPages/ /UserControls/`. Measured 2026-12-25 by our client and 2026-12-31 in a tab.
- **`prijava.aa.mk/robots.txt`:**
  - our client, 2026-12-25: a redirect to the app's home page (200, HTML), i.e. no rules file, `certain: False`;
  - the tab, 2026-12-31: a 404 (IIS «File or directory not found»), i.e. absence certain.

  The two dates disagree on the form, and agree on «no rules».

**Terms: `none-found`** (Q96), so the board is **on by default**:
- no terms page linked from `aa.mk` (2026-12-25 and 2026-12-31) or from its site map `mapa-na-sajtot.nspx` (37 pages, 2026-12-25);
- no terms link on `prijava.aa.mk`, whose footer reads only «Агенција за Администрација © 2015. Сите права се задржани.» (2026-12-31).

If a terms page appears, it is read first.

**Why a tab** (pilot, 2026-12-31): the app is an AngularJS single page. Its list comes from `POST PublicAnnouncements/GetAnnoucements` (sic), read in `publicAnnouncements.services.js` on 2026-12-25. Its body (a search model plus the list directive's paging) and any token added by `$nsutils.post` were never read. **The request is never composed**: the page makes it. The service's `Apply`, `RemoveApplication`, `GetPostingsAppliedOn` and `GetApplicationGuid` write or belong to a user, and are never called.

## The tab (2026-12-31)

**The recipe.**
1. `python3 "$S/checked_run.py" tab aa-mk` first (SKILL.md); any exit but 0 → open no tab.
2. Open `https://prijava.aa.mk/#/` (or follow `aa.mk`'s «Активни огласи»). Stop at the first challenge or widget shown. The page loads Google reCAPTCHA; on 2026-12-31 it showed none, and nothing is ever clicked on one.
3. Wait for the cards: the first text has none, and they came after about 5 s.
4. Read the cards of the first tab, «Државни и јавни служб.».
   - **«Останати огласи»** (`#/otherAnnouncements`) has the same list and sort controls. On 2026-12-31 it said «Не постојат записи.» (no records), re-read after 9 s. **Read it too, and report zero there as zero, never as an error.**
   - **«Админ. управување»** (`#/administrativeMenagment`) **holds no notices**: exam slots («ТЕРМИНИ СО СЛОБОДНИ МЕСТА», 7 on 2026-12-31, date, time and free places) and links to apply and to candidate lists. Not read into records.
5. **For each card, keep its own link** (`href="#/announcementDetails/<id>"`) as the record's address. **The id is not the notice number** (notice 1014/2026 → `6464`), so it is never composed from the number.
6. **The next page: click the pager's own number** («1234...891011», 6 cards a page). Its links have **no `href`** (script), and **the address stays `#/`**, so a page is never opened by address.
   - **Wait for six cards before reading:** on page 2 the cards filled in steps, 2 at first and 6 after about 3 s. Reading early reads a partial page.
   - A last page may hold fewer than six. It is the one the pager shows last (11 on 2026-12-31), not the first short read.
7. **The sort is the page's:** by default «Сортирај по» Институција, «Редослед» опаѓачки (by institution, descending; 2026-12-31). Leave it as served and say so. With that order, page 1 is not «the newest».

**A card** (2026-12-31):
- the notice number/year («1014/2026»);
- the institution;
- «Датум публикување» (published);
- «Краен рок на пријавување» (deadline to apply);
- «Отворени работни места: Вкупно N работно место со вкупно N извршители» (N posts, N people to hire);
- the newspapers it appeared in.

**The record:**
- `id` and `ledger_id` `aa-mk:<number>/<year>`; `url` the card's own `#/announcementDetails/<id>`;
- `employer` the institution;
- `posted` «Датум публикување», `closes` «Краен рок на пријавување»;
- `kind` the list's tab;
- the posts count as a tag.

**The notice page, when opened** (2026-12-31, notice 1014/2026 at `#/announcementDetails/6464`):
- «ДЕТАЛИ ЗА ОГЛАС 1014/2026», the full notice;
- the position's code and title (`ЦРМ0101В04001` «Стручен работник за безбедносни операции…»), which is the record's `title`;
- the conditions and hours;
- «Паричен нето износ на плата: 59.725,00 денари», the net monthly pay → `salary_min` = `salary_max` 59 725, `MKD`, monthly.

A card has no position title of its own: **a record without its notice page opened has the notice number as its title, and the run says how many.** «АПЛИЦИРАЈ» (apply) is never clicked.

**Page 1, 2026-12-31** (6 of 6 complete):

| notice | institution | published | deadline |
| :-- | :-- | :-- | :-- |
| 1014/2026 | Централен регистар | 30.12.2026 | 13.01.2027 |
| 1000/2026 | ФПИОСМ | 26.12.2026 | 09.01.2027 |
| 988/2026 | ФПИОСМ | 23.12.2026 | 06.01.2027 |
| 1001/2026 | СЕПУ Арсени Јовков | 26.12.2026 | 09.01.2027 |
| 1015/2026 | Собрание | 30.12.2026 | 13.01.2027 |
| 1007/2026 | Собрание | 28.12.2026 | 11.01.2027 |

**Page 2, 2026-12-31** (6 of 6 complete, all primary schools):

| notice | institution | published | deadline |
| :-- | :-- | :-- | :-- |
| 966/2026 | ООУ Тефејјуз Скопје | 18.12.2026 | 01.01.2027 |
| 977/2026 | ООУ Стив Наумов - Скопје, Општина Гази Баба | 21.12.2026 | 04.01.2027 |
| 1017/2026 | ООУ Саид Најдени Дебар | 30.12.2026 | 13.01.2027 |
| 959/2026 | ООУ Гоце Делчев Василево | 17.12.2026 | 31.12.2026 |
| 963/2026 | ООУ „Коле Неделковски“ – Центар, Скопје | 17.12.2026 | 31.12.2026 |
| 993/2026 | ООУ Круме Волнароски с.Тополчани, Прилеп | 24.12.2026 | 07.01.2027 |

**12 distinct notices over two pages.**

**Traps:**
- **No count:** «11» counts pages, not notices, and 11 × 6 is a ceiling.
- **The notice number is not the address's id.**
- **The list's order is by institution, descending, by default**, so the numbers jump (1014, 1000, 988, 1001, 1015, 1007). Read the sort the page shows before saying what «the newest» are.
- **A page fills in steps** (2 cards, then 6 after ~3 s): wait for the sixth.
- **«Админ. управување» is not a list of notices**: its slots are exam sessions.
