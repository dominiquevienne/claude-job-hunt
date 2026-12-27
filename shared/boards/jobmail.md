# Board adapter — Job Mail (`www.jobmail.co.za`, South Africa, #2913): a national job board whose list is server-rendered, newest first; `jobmail.py` reads the newest pages as a declared sample

<!-- verified: 2026-12-26 -->

<!-- hosts: www.jobmail.co.za -->
<!-- script: jobmail.py -->
<!-- countries: ZA -->
<!-- terms-read: no-clause · https://www.jobmail.co.za/terms-of-service · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:02:13Z, 216 B, md5 4f62ee5f0ced): `*` with `Allow: /`, refusing `/setup-alerts/*`; MJ12bot, Baiduspider and AhrefsBot refused by name; `/jobs` permitted with `certain: True`, no `Crawl-delay`, so the 2 s are ours. `/jobs` (2026-12-26 01:43:15Z, 140 776 B, md5 c9cbf7a973b3): «19516 Jobs in South Africa and Abroad on Job Mail», 20 cards (4 sponsored, posted 2026-11-09 to 12-19, then 16 posted 2026-12-26), 17 «Recruiter» and 3 «Employer», 9 with a salary line, `<link rel="next">` naming `/jobs/page2`. The only list page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: none yet — one reading of the page's own counter (19 516); at 20 a page the sample of 10 pages is about 1 % of it, so no run can meet the total, only say its share · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page South Africa named it «à
construire», with no card and no issue.

## What the script reads

`/jobs`, then each page the previous one names in `<link rel="next">` (`/jobs/page2`, …), up to
`--pages` (default 10), 2 s apart. **A declared sample:** the whole list is about 976 pages at
20 a page, and a run reads the newest. A sponsored card that comes back on a later page is read
once.

- **Each card becomes one record:** the title (`<h3>` in the advert link), `posted` from
  «DD Month YYYY», the place, the salary line when there is one, and `sponsored`.
- **«Employer <name>»** fills `employer`; **«Recruiter <name>»** fills `agency`, and the client
  is not named (17 of 20 cards on 2026-12-26).
- **`url`** is the advert link of the card (`/jobs/<sector>/<sub>/<place>/<slug>-id-<n>`), and
  the ledger id is its number.
- A salary in rands is kept whole («R18 000,00 - R20 000,00»): the phone scrubber would otherwise
  read «R 1 250 000» as a number. An e-mail address or a telephone number in a title, or in any
  other salary line, is withheld and declared. The description is never carried.
- **Partial runs (exit 6):** a later list page that does not answer 200 or carries no card, or a
  card with no title or no advert link. A first page with no card is a misreading.

## Terms of use

*Read 2026-12-25 17:12:28Z* on `/terms-of-service`: § 12.5 «You may not change, hire out,
reverse engineer, or copy the services without our permission.» The clause is about the
services, not about reading the public list; no clause names automated access. The result is
`no-clause`: a user reads for their own search, and every record names its source.
