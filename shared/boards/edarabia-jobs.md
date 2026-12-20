# Board adapter — Edarabia, jobs (`www.edarabia.com`, Kuwait, Oman, Lebanon, Bahrain, Qatar): teaching and other jobs by country — **446 stated in Kuwait, 75 in Oman, 15 in Lebanon, 211 in Bahrain and 410 in Qatar; the adverts read were posted between June 2019 and January 2025**

<!-- verified: 2026-12-20 -->

<!-- hosts: www.edarabia.com -->
<!-- script: edarabia.py -->
<!-- countries: KW OM LB BH QA -->
<!-- terms-read: permitted-in-writing · https://www.edarabia.com/terms-condition/ · 2026-12-10 -->
<!-- content: measured · **Qatar added 2026-12-20: `edarabia.py list --country qatar --max-age 0`, exit 0, 14:47:35Z — «410» stated, the 25 of the first page read, all posted in 2020 (2020-01-29 to 2020-02-02).** Bahrain 211 (13:48:04Z, 2019), Lebanon 15, Kuwait 446, Oman 75 as below; the adverts read across the five run from June 2019 to January 2025 · 2026-12-20 -->
<!-- content: measured · **Bahrain added 2026-12-20: `edarabia.py list --country bahrain --max-age 0`, exit 0, 13:48:04Z — «211 Jobs in Bahrain» stated, the 25 of the first page read, all posted in 2019 (2019-06-20 to 2019-11-12).** Lebanon 15, Kuwait 446, Oman 75 as below; the adverts read across the four run from June 2019 to January 2025 · 2026-12-20 -->
<!-- content: measured · **Lebanon added 2026-12-20: `edarabia.py list --country lebanon --max-age 0`, exit 0, 13:40:54Z — «15 Jobs in Lebanon» stated, 15 of 15 read on one page, posted between 2019-06-19 and 2023-12-15 (2 after 2020).** Kuwait (446) and Oman (75) as measured on 2026-12-12, adverts of June 2019 to January 2025 · 2026-12-20 -->
<!-- content: measured · **`edarabia.py list --max-age 0`, exit 0, 07:26 to 07:28 UTC: 25 adverts in Kuwait and 25 in Oman, the first page of each, all read; 42 posted in June 2019, the newest on 2025-01-06** · 2026-12-12 -->
<!-- witness: «446 Jobs in Kuwait» and «75 Jobs in Oman», the site's own totals · 2026-12-12 -->

**Two texts of this publisher disagree.** Its terms, read on 2026-12-10 at 18:22Z, forbid automated access: «You have no right to, and agree not to scrape, crawl, or employ any automated means to extract data from the Site(s).» The page carries no date. The same host says the opposite in its `robots.txt`.

Allowed in writing: «AI crawlers - ALLOWED (owner decision 27 Nov 2026)»

**The reading:** the more permissive text applies, because it allows AI crawlers in words (`shared/reading-terms.md`, #2350). The
board is not off by default. **`robots.txt` read again on 2026-12-12 at 07:23:16Z**: the sentence is still there, the file is dated
2026-11-27 and says `Content-Signal: search=yes, ai-input=yes, ai-train=yes` for every crawler. If that sentence goes, the terms apply
again and the board is to be turned off.

**What it is:** An education portal with a jobs section. Other Gulf countries have their own lists and were not read.
**Lebanon** (2026-12-20, #2584 coverage pass): `/jobs/lebanon/`, found in a search result, states 15 jobs on one page; all 15 read, the newest posted 2023-12-15, so a run at the default age emits nothing there either.
**Bahrain** (2026-12-20, same pass): `/jobs/bahrain/`, also from a search result, states 211; the 25 of its first page were posted in 2019.

**Qatar** (2026-12-20, same pass): `/jobs/qatar/`, from a search result, states 410; the 25 of its first page were posted between 29 January and 2 February 2020.

```
edarabia.py list [--country kuwait|oman|lebanon|bahrain] [--pages N] [--max-age DAYS]
```

- **The day that counts is `datePosted`.** `validThrough` is not credible: every advert opened on 2026-12-12 was said valid until January
  2027, including those posted in 2019. It is never emitted as a closing day.
- **On 2026-12-12, a run with the default age limit (60 days) emits nothing**, and says so with the newest day it met. The 50 adverts of the
  first pages were posted between June 2019 (42 of them) and 2025-01-06. The rest of the lists was not read, so this is not a measure of the
  whole board.
- **The board's order is not the order of posting.** By default the run reads the first page of each country, 25 adverts each, about 3
  minutes. `--pages 0` reads every page: 18 in Kuwait and 3 in Oman that day, about half an hour at 3 seconds a request.
- The next page is the one the page names (`rel="next"`, `?pg=2`), followed only on the same list. The page's buttons call a script, which
  is never used.
- Applying goes through an account: never. The text of the advert is not emitted; a contact written in it is declared as withheld (2 of 50).
- Nothing on the advert says it is closed, and every notice read was a job.

**Ticket:** #2237 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
