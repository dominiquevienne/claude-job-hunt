# Board adapter — Azdarar (`azdarar.am`, Armenia): the State's official public notices, read for its state and civil service vacancies — **6 notices of type 87 and 1 of type 95 on 2026-12-26**

<!-- verified: 2026-12-26 -->

<!-- hosts: azdarar.am -->
<!-- script: azdarar_am.py -->
<!-- countries: AM -->
<!-- terms-read: none-found · https://azdarar.am/hy/ · 2026-12-26 -->
<!-- content: measured · **the bodies of 2026-12-26 (08:11:19Z search page, 08:25:09Z type 95, 08:26:07Z type 87 page 1, 08:36:29Z type 87 page 2), read through `azdarar_am.py list` offline: 7 notices emitted, 0 unreadable, 4 requests** · 2026-12-26 -->
<!-- witness: none — the results pages state no total; type 87 ends on page 2 (5 + 1), type 95 holds one notice · 2026-12-26 -->

**What it is:** Azdarar is the Republic of Armenia's official website of public notices («Հայաստանի Հանրապետության հրապարակային ծանուցումների պաշտոնական կայք»), run by the Ministry of Justice. It carries every kind of public notice: traffic and parking penalties, taxi decisions, and announcements. Its employment branch, «Աշխատանքի վերաբերյալ հայտարարություններ», holds 21 notice types, most of them vacancies.

**Why it is here:** issue #2660 asked for the Civil Service Office (`cso.gov.am`), where State bodies announce their competitions. That host timed out to our client on 2026-12-21 and 2026-12-26, so the issue's second route was measured: Azdarar, which carries the same State's vacancy notices.

**Rules** (2026-12-26 08:09:55Z): `azdarar.am/robots.txt` is `User-agent: *` / `Allow: /`, open and certain. No `Crawl-delay`.

**Terms: none found** (2026-12-26).
- The root (`/hy/`, 08:10:05Z) links no terms page. Its one legal entry, «Անձնական տվյալների մշակում» (personal data processing), points to a telephone number, not a page.
- One web search, in Armenian and English, found no terms page on the domain.
- Under the owner's Q96, terms not found after a search let the adapter ship. That is not a permission: if a terms page appears, it is read first.

## The adapter

- **Only two types are read** (pilot, 2026-12-26):
  - **87** «Պետական ծառայության թափուր պաշտոններ» (state service vacancies): 6 notices, 01.12 to 17.12.2026, from the National Assembly staff, the Probation Service and the Ministry of Defence.
  - **95** «Քաղաքացիական ծառայության թափուր պաշտոններ» (civil service vacancies): 1 notice, the Ministry of Justice, 18.04.2025.
- **Not read:** the 19 other types of the employment branch. Among them are community service (71), the prosecutor's office (31), the enforcement, tax, customs, rescue and corrections services (77, 79, 83, 93, 103), pre-school institutions (85), the executives of State-owned companies and non-profits (81, 203, 205, 209), and seats on commissions and councils (33, 35, 73). Every run says how many types were left out.
- **The route:** `/hy/public-announcement/search/` is a GET form. Its tree of notice types links each type's own results page (`search-result/?query=&announcement_type%5B%5D=<N>`), and that link is read from the page, never composed. Only the employment branch's links are taken.
  - A results page is a table of up to 5 rows: publisher, title, excerpt, attachments, date. Each row carries the address of its notice (`/hy/public-announcement/view/<uuid>`).
  - The pager's «Հաջորդ» (next) link is followed only when it names the same type and the page after the current one. `--pages` caps each type (10).
- **The record:** the notice's uuid and address, the title as printed, the publisher as employer, the day posted, the type as a tag, country AM.
  - The table cuts long titles and ends them with «...». The dots are dropped, and the tag «title cut by the list» says so.
  - The table prints Yerevan time (UTC+4, no summer time since 2012). `posted` is that day.
  - The excerpt is cut too, and is not emitted.
- **What does not read:** a row without a valid date, a type the search page does not link, a page that fails. Each is counted, and the run exits 6. A search page that yields neither type is a misreading, not an empty board (exit 2).
- **Never read:** a notice's own page, the sign-in (`/hy/login/`), the personal notices, the archive host `personal-legal-old.azdarar.am`.
- **No total is stated**, so a run says what it read, never a ratio.

**Tests:** `tests/test_azdarar_am.py`, offline, on verbatim slices of the four bodies (`tests/fixtures/azdarar-am-*.html`). No script, CSRF meta or `_token` was kept. The rows name institutions only, no person.
