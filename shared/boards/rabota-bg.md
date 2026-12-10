# Board adapter — Rabota.bg (`www.rabota.bg`, Bulgaria): written as `rabota_bg.py` — **the list page reads (20 cards of 20), but the host answers HTTP 429 from the third list read on: no full walk has been run**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.rabota.bg -->
<!-- script: rabota_bg.py -->
<!-- countries: BG -->
<!-- content: measured · `/search.php` 200, 69 610 B, 2026-12-10 07:36:14Z, Claude-User, windows-1251: 20 cards, all 20 read with title, employer and both dates, none expired; its pager names 39 pages. `?page=41` 200, 42 075 B, 07:36:17Z: past the end, no card. **`?page=42` 429 at 07:36:19Z, and 429 on the six list reads that followed, up to 07:51:27Z.** Two adverts 200 at 07:38Z. Earlier (#2040): `?page=41` 200 with 20 adverts, 2026-12-09 18:35:46Z · 2026-12-10 -->
<!-- witness: none — the site states no total; the pager names 39 pages of 20 cards, so at most 780 · 2026-12-10 -->

**What it is:** a Bulgarian job board run by Investor.bg's group (`ibg.bg`). Server-rendered, in
windows-1251.

**The rules:** `*` applies to Claude-User and refuses `/print.php`, `/login.php`, `/register.php`,
`/siteadmin/` and `/search.php?*/search_php`. `/search.php`, `?page=N` and the adverts are allowed. No
`Crawl-delay` is written.

**The rate is the open question.** The host limits `/search.php` without saying so in its rules. It served
two reads 3 s apart and refused the third; ten minutes without a request did not reopen it, and the refusal
carries no `Retry-After`. Adverts were still served in between. **Neither the allowance nor its window is
established.** The adapter spaces list pages 60 s and adverts 2 s, both its own figures, and **a 429 on the
list stops the walk without a retry**: exit 7 on page 1 (nothing read, which says nothing about the board),
exit 6 after it, with the unread pages named. Expect a partial run until a rate the host accepts is known.

**The route:** `/search.php`, then `?page=N` for as long as the pager links a next page. Nothing else is
read: not `/jobseekers.php` (candidates), not `?cv_categories[]=`, not `/courses.php`, no sign-in. Each open
advert is then opened once (`--no-adverts` skips this).

**The dates:** the one in the URL is the advert's first address, not its posting date: a card under
`/2021/11/10/` shows 09.12.2026 and 06.01.2027. The card's first date is the last renewal (`posted`; the
advert repeats it as «Дата»), the second the last day of validity (`closes`). A card past `closes` is
counted and not emitted.

**The record:** id, title, employer, `posted` and `closes` from the card; `country` («Държава»),
`categories` («Категория») and `address_city` («Адрес») from the advert. **`address_city` is the
employer's town, not the place of work**: «СКЛАДОВ СЛУЖИТЕЛ - Пловдив» prints an agency address in Sofia.
The site states no work town as a field; when it is known it is in the title. These three fields were
checked on two adverts only. A country name other than «България» leaves `country` empty and is named in the
run line.

**Not carried:** the description, the street address and any contact. A title is emitted as the employer
wrote it, so a name or a number typed there goes through. Adverts titled «Търся работа» («looking for
work») are set aside and counted.
