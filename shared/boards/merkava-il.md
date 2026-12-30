# Board — אתר המשרות של נציבות שירות המדינה (`merkava.mrp.gov.il/giusp/`, Israel): the Civil Service Commission's job site, every ministry's tenders — **browser route: a tab on the search results, the cards read in rendered order against the list's own «מצאנו N משרות עבורך», the site's own pager clicked, each card's «פרטים נוספים» opened for its address; pages 1–2 of 11 read (20 of 427–432) on 2026-12-30**

<!-- verified: 2026-12-30 -->

<!-- hosts: merkava.mrp.gov.il -->
<!-- script: none -->
<!-- route: browser · 20 · 2026-12-30 -->
<!-- countries: IL -->
<!-- terms-read: no-clause · https://merkava.mrp.gov.il/giusp/#/use-condition · 2026-12-23 -->
<!-- content: measured · **one tab (the pilot's), 2026-12-30 ~12:30Z, text rendered by the browser: the home page counts 437, no challenge; «חיפוש משרות» with no keyword → `#/search-results`, «מצאנו 427 משרות עבורך», sorted by publication date, 10 cards a page, pages 1..11 shown; page 1 read — 10 tenders, number / title / unit / place / office / deadline on 10 of 10. First load: a spinner for over 45 s and no list; reloading the same address rendered the list in ~20 s. **12:35–12:40Z, the same tab: page 2 by the site's pager («לעמוד מספר 2»), the address unchanged, «מצאנו 432», 10 tenders complete; one tender (147344) opened by «פרטים נוספים» → `#/position/08049689`, its fields read** · 2026-12-30 -->
<!-- witness: the list's own «מצאנו N משרות עבורך» (427 at ~12:30Z, 432 at ~12:35Z on 2026-12-30: it moves while the tab reads) — report «n read of N stated» with N as read on the LAST page; the home page's counter (437 the same minute) is not the witness · 2026-12-30 -->

**Issue #2807.** The Israeli Civil Service Commission's job site, an SAP UI app. It carries the tenders of every ministry and state body: hospitals, the population authority, the fire service, the labour ministry and others.

**Why a tab and not a script** (pilot, Q11, 2026-12-28):
- **TLS:** the server offers only `AES128-SHA` (TLS 1.2, RSA key exchange). The owner accepted that cipher for this host only (Q92, 2026-12-24, «ok pour a»).
- **But our client is still not served:** with the cipher allowed, the connection is **reset after the handshake**, on the HTTP request, on 2026-12-24 and 2026-12-28. No body was received either time.
- **A tab is served,** with no challenge (2026-12-23, 2026-12-28, 2026-12-30). A refusal at the transport doesn't close the browser route (doctrine of 07.09).
- The Q92 code (branch `2807-merkava`) was **closed unmerged**: the route doesn't use it. The decision itself stands, should a script route ever be measured again.

**Rules:** in a tab, `robots.txt` renders the site's «page not found» (2026-12-23), so there are no rules. Our client never read it.

**Terms** (`#/use-condition`, footer link «תנאי שימוש», read in a tab before any list, 2026-12-23): technical requirements only (supported browsers, file sizes, national login). Nothing on automated access → `no-clause`, **on by default**.

## The tab (2026-12-30)

**The recipe.**
1. `python3 "$S/checked_run.py" tab merkava-il` first (SKILL.md); any exit but 0 → open no tab.
2. Open `https://merkava.mrp.gov.il/giusp/`. Stop at the first challenge or widget shown.
3. Click «חיפוש משרות» **with no keyword**. The address becomes `#/search-results`.
4. **If a spinner stays without a list** (over 45 s on 2026-12-30), reload that same address once; the list came in ~20 s. A second empty load: report the board as not read, and why.
5. Read the head «מצאנו N משרות עבורך» (the witness), then the cards in rendered order.
6. **The next page: click the site's own pager button** («לעמוד מספר N», 10 cards a page, 1..11 shown on 2026-12-30). **The address stays `#/search-results`**, so a page is never in the URL and can't be opened by address. Wait for the cards to change before reading. Read the head again on each page: it moved from 427 to 432 in about five minutes.
7. **Each card's address:** click its «פרטים נוספים». The tab opens `#/position/<id>`; that address, **as opened**, is the record's `url`. **The `<id>` is not the tender number** (tender 147344 → `#/position/08049689`), so it is never composed from the number. Go back to the list by the page's own «דף קודם». The link's `href` itself was not read on 2026-12-30, only the address opened.
8. A first render without a list happened on both loads of 2026-12-30 (45 s+, then 18 s); one reload sufficed each time.

**A card, in rendered order:**
- the type and number: «מכרז פומבי מספר N» (public tender), «מכרז בינמשרדי» (inter-ministry tender) or «ועדת איתור מספר N» (search committee);
- the title;
- optional badges, «משרה חמה» (hot job) and «מכרז מאגר» (pool tender);
- the unit, then «|» and the level when one is shown («משרה תחילית» entry, «משרה תחילית מתקדמת» advanced entry, «משרת ביניים» intermediate, «משרת ניהול תחום» field manager, «משרת ניהול בכיר» senior manager);
- «מיקום המשרה» and the place (a city, a border crossing, or «כל הארץ», nationwide);
- the office (ministry, authority, hospital);
- a truncated description ending «...»;
- «להורדת קובץ פרטי המשרה» (the tender's file), the deadline, then «פרטים נוספים» (more details).

**The deadline has two forms:**
- «מועד אחרון להגשה: DD.MM.YYYY», sometimes followed by «(עד היום בשעה 00:00)»;
- «נותרו N ימים להגשת מועמדות - המועד האחרון DD.MM.YYYY».

In both, the date is `closes`. «נותרו N ימים» is relative to the day of reading and is not kept.

**The record:**
- `id` and `ledger_id` `merkava-il:<number>` (the tender number);
- `title`, `employer` (the office), `place`, `closes`;
- `kind` («מכרז פומבי» / «מכרז בינמשרדי» / «ועדת איתור»), and the unit, level and badges as tags;
- **`url`:** the `#/position/<id>` address the tab opened from the card's «פרטים נוספים». **Never composed**: the id is not the tender number. A card not opened keeps the search page as its address, and the run says how many.
- **From the tender's page, when opened** (2026-12-30, tender 147344): «היקף העסקה» (100%) → `hours`; «מספר משרות» (1); «טווח שכר» («-», none stated, so no salary); «דירוג» (031 רופאים) and «דרגה» (8 - 6) as tags; «רמת תפקיד» (empty there); the deadline again; and the full description of the «המשרה» tab, its length as `description_chars`.
- **Not read:** the tender files, the «דרישות התפקיד» and «חשוב לדעת» tabs (not opened on 2026-12-30), and «הגשת מועמדות» (applying), which is never clicked.

**Page 1, 2026-12-30 ~12:30Z** (10 of 10 complete; sorted by publication date):

| number | title | office | place | closes |
| :-- | :-- | :-- | :-- | :-- |
| 138562 | סמל/ת מבצעים | הרשות הארצית לכבאות והצלה | כל הארץ | 31.12.2026 |
| 141264 (ועדת איתור) | המדען/ית הראשי/ת | משרד להגנת הסביבה | ירושלים | 30.12.2026 |
| 145560 | רכזת לשכה בכירה א' | נציבות שרות המדינה | כל הארץ | 30.12.2027 |
| 146614 | בקר/ית גבול | רשות האוכלוסין וההגירה | נתב"ג | 23.02.2027 |
| 146620 | בקר/ית גבול | רשות האוכלוסין וההגירה | גשר אלנבי | 23.02.2027 |
| 146594 | חוקר/ת זכויות עובדים | משרד העבודה | כל הארץ | 23.02.2027 |
| 147043 | מנהל/ת יחידה מקצועית טראומה | בית חולים הלל יפה חדרה | חדרה | 30.12.2026 |
| 147035 | רופא/ה נפתי/ת (נפת צפת) | לשכת הבריאות מחוז הצפון | צפת | 30.12.2026 |
| 147114 | סגן/ית מנהל המרכז הרפואי א' | בית חולים זיו צפת | צפת | 31.12.2026 |
| 147275 | מנהל/ת יחידה מקצועית אולטרסאונד גניקולוג | בית חולים ע"ש א. וולפסון | חולון | 05.01.2027 |

**Page 2, 2026-12-30 ~12:35Z** (10 of 10 complete): tenders 147344, 147345, 147408, 147425, 147426, 147481 (מכרז בינמשרדי, המשרד לשירותי דת), 147488, 147489, 147491 and 147492. They are mostly hospitals and the health ministry, and four close «30.12.2026 (עד היום בשעה 00:00)». **20 distinct numbers on two pages.**

**Traps:**
- **Counts that disagree and move:** the home page said 437 and the list 427 the same minute; five minutes later the list said 432. The list's own head, read on the last page, is the witness.
- **The page is not in the address**, and the tender's address is not its number. Both are reached only by the page's own controls.
- **The browser tab's title stays «תוצאות חיפוש - …» on a tender's page.** Don't take the title as a sign that the click failed; read the address.
- **The list is not sorted by deadline:** «sorted by publication date» puts a tender closing in 2027 between two closing that day.
- **«(עד היום בשעה 00:00)»** marks a tender closing at midnight on the day shown. On the day of reading it may already be closed.

**Also measured, not used by this route** (2026-12-23, in a tab): the page fills its list from a public SAP OData GET, `TenderDataSet` (364 tenders that day, with `TenderNumber`, `LastSubmittingDate`, `OfficeName` …). Our client can't reach the host, so the route reads what the page renders.
