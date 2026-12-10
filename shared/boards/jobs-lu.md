# Board adapter — Jobs.lu (`en.jobs.lu`, Luxembourg): the Saongroup board, server-rendered ASP.NET, read page by page on `Jobs.aspx?Page=N` — **1129 advertisements emitted, and the board states 1129**; adapter `jobs_lu.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: en.jobs.lu, www.jobs.lu -->
<!-- script: jobs_lu.py -->
<!-- countries: LU -->
<!-- terms-read: competing-use · https://en.jobs.lu/TermsOfUse.html · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1425): `jobs_lu.py list` walks `Jobs.aspx` then `Jobs.aspx?Page=2` … `?Page=29` (40 a page, 9 on the last; page 30 is a 404) until no `NextPageUrl` — 1129 items, 1129 distinct ids, against the «Displaying 40 of 1129 Jobs» every page states, equal (full walk 10:39:28–10:39:57 UTC). The page form is honoured: page 2's 40 ids are not page 1's. Each item: id, title (cut at ~45 characters with «...» by the list itself, `title_truncated`), employer and its board page (2 «Not Disclosed» by their advertiser, emitted null), place, a date label («Today», «1 Day Ago», «02 Dec») and the date it resolves to. `ad` reads `ApplyForJob.aspx?Id=<n>` — no JSON-LD; its `dl` (location, payment, «Last updated», contract type, hours), the description and the related sectors; an expired id is a 404 «Job Expired». `/robots.txt` 404 (no rules, certain), `/sitemap.xml` 404** · 2026-12-07 -->
<!-- witness: the board's own «Displaying n of N Jobs», read by `jobs_lu.py` on page one and printed beside the distinct ids — «1 129 emitted, the board states 1 129 — equal» on 2026-12-07 10:39 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1425 — Luxembourg's first adapter on a private board.**
Measured 10:37–10:40 UTC by the declared client, `bin/fetch-body.py` then the
adapter itself:

```
GET https://en.jobs.lu/Jobs.aspx            200, 40 items, «Displaying 40 of 1129 Jobs», NextPageUrl ?Page=2
GET https://en.jobs.lu/Jobs.aspx?Page=2     200, 40 items, none of page 1's ids
GET https://en.jobs.lu/Jobs.aspx?Page=29    200, 9 items, no NextPageUrl
GET https://en.jobs.lu/Jobs.aspx?Page=30    404
GET https://en.jobs.lu/ApplyForJob.aspx?Id=292705   200, 0 JobPosting, the dl and the description
GET https://en.jobs.lu/ApplyForJob.aspx?Id=100      404, title «Job Expired»
jobs_lu.py list   1129 item(s) over 29 page(s); 1129 distinct id(s) — 1 129 emitted, the board states 1 129 — equal
```

*What it never gives:* recruiter contacts. The description is the employer's
text as published; an application address inside it is not extracted.

## Before the adapter — the country search that found it

**Found by the Luxembourg search of #1379 (a country never searched), measured
2026-12-07 05:39–05:42 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1379:
three searches naming the public service and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('en.jobs.lu', '/')   open, certain (404: no rules file)
GET https://www.jobs.lu/              200 ×2 via en.jobs.lu — see the content line
GET https://en.jobs.lu/sitemap.xml    404
```

*Observed without concluding:* `stepstone.md` lists `www.jobs.ie` — once a Saongroup
sister site — as a StepStone host. Jobs.lu still serves the `.aspx` stack and a
`jobsie` stylesheet; whether it shares the StepStone inventory is unmeasured, so
it keeps its own card.

## What the terms of use say

Read on 2026-12-10, at the address in this card's header: the paragraphs that forbid or limit something, not every line.

§ 5 forbids to:

> «use scraping or similar techniques, to collect content to use it for another purpose, to publish it again or use it in a different way than what the Services are intended for»

The same terms give that purpose: «The Services under these Terms of Use are intended only for the individual job
search by natural persons». **The reading applied:** the clause is about the use, and the use here is one person's own
job search. Nothing is published again. **It can be disputed**: scraping is named.

**The owner's confirmation is pending (Q50, 2026-12-10)**, because the sentence ties the prohibition to any use other
than a person's own job search, which `shared/reading-terms.md` does not describe. The board stays in use meanwhile.
