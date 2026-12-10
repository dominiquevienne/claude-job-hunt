# Board adapter — Zambia Job Alerts (`zambiajobalerts.com`, Zambia): shipped as `zambiajobalerts.py` — **the board keeps its old adverts online; archived and closed ones are counted apart and never emitted, and each advert is opened because its list often hides the closing date**

<!-- verified: 2026-12-10 -->

<!-- hosts: zambiajobalerts.com -->
<!-- script: zambiajobalerts.py -->
<!-- countries: ZM -->
<!-- terms-read: personal-use · https://zambiajobalerts.com/terms/ · 2026-12-10 -->
<!-- content: measured · **`zambiajobalerts.py list` (default sample), 2026-12-10 07:36:27–07:39:54Z, exit 0: 5 list pages of 1 436; 100 adverts listed, 99 opened, 0 unread; 96 emitted, 0 archived, 3 closed by the date in their own text, 1 tender set aside.** Of the 96, 52 state no closing date that reads, 33 of them have no text, and 16 have a board date exactly 30 days after the posting · 2026-12-10 -->
<!-- witness: none — the board states no number of open adverts; its pager names 1 436 pages of 20 cards, archive included · 2026-12-10 -->

**What it is:** a WordPress board (WP Job Manager) that relays Zambian vacancies. It is not the employer.

**The rules:** `robots.txt` has one `*` group. It allows `/jobs/` and `/job/`, and names no Claude token.
2 s between requests. `/my-account/` and `/post-a-job/` are never requested.

**The enumerator:** the list `/jobs/` and the pages `/jobs/page/N/` it writes. The declared `/feed/` holds
career guides, not vacancies. The declared sitemap holds addresses and a `lastmod` but no closing date, and
it is incomplete: its index names 29 job files, file 5 holds 244 addresses and ends at 90 days, file 8
answers 404.

**Why each advert is opened:** two dates can close an advert, and they can disagree.
- The board's field, shown on the card as «Closes ‹date›». It is often the posting date plus 30 days. The
  advert 43629 says January 6, 2027 in the field and «7th December 2026» in its text.
- The date the text labels as its deadline. Most cards state none while the text does.

Either one past means closed. `closes` is the earlier of the two; `closes_board` and `closes_text` carry both.
A text date is kept as written: advert 43709 says 25 December 2027, posted in December 2026.

**Archived:** the board writes «(Archived Vacancy)» in the page's `<title>`. Such an advert is counted, never
emitted. None was met among the adverts opened in the first 60 days; the mark was read on an advert of April
2026 and on one of February 2025.

**The stop rule:** `--full` walks the list until a page where every card was posted before the `--max-age`
cut (60 days by default) and none states a closing date still to come. It rests on the order, measured on
2026-12-10 over 225 pages: 4 499 cards back to 2026-09-06, newest first, not one card newer than the one
before it, no featured row. Page 1436 holds adverts of February 2025. At 60 days the stop is page 140.
Exercised live with `--full --max-age 3`, 2026-12-10 07:39:54–07:44:45Z, exit 0: stopped at page 9; 180 listed,
136 opened, 124 emitted, 0 archived, 12 closed by their own text, 41 undated and older than 3 days, 3 tenders.
**What it can miss:** an advert older than the cut whose closing date is still to come and written only in its
text. No card older than 30 days carried a board date, over those 225 pages. The run line repeats this and
counts the cards out of order.

**The cost:** one request per advert. 2 767 adverts were listed in 60 days, so a 60-day `--full` takes about
an hour and a half; it was not run. The default reads a declared SAMPLE of 5 pages (100 adverts, 2 to 3 days of
posting, about 4 minutes). `--full --max-age 7` is the weekly use: 427 adverts that day.

**Reposts:** the 2 767 adverts of 60 days carry 1 350 distinct titles. The board reposts in bulk, 155 to 197
adverts on a Sunday, with a new id and a new date. Each is one row; the run counts the rows that share title
and employer. A recent `posted` is not proof of a recent vacancy.

**Set aside by title, never opened, counted by class:** tenders and calls for interest, sales of CVs and
job-seekers, scholarships and awards, adult adverts. Seen in 60 days: 32 tenders and calls, 7 CV sales, 2 calls
for awards.

**The record:** id, title, URL, employer, place, type, sector, `openings` (a number in the title, never a
multiplier), `posted`, the three closing dates, `description_chars`. `board_says_unavailable` is the page's own
«This job has closed or its deadline cannot be verified»: the board shows it on adverts without a date in
its field, open ones included. A third of the adverts of the sample have no text at all (the board writes «unknown»):
`description_chars` is 0 and no closing date can be read. The text is never emitted.

**What may leak:** e-mails and phones in title, employer and place are replaced and declared in
`withheld_fields`. A person's name in a title or an employer field would leave.

**Not established:** how many adverts are open in all; whether an advert with no date anywhere is still open;
the country of a job abroad (the board writes `ZM` in each posting read, and the place is emitted as written).
