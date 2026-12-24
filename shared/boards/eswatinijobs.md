# Board adapter — Eswatini Jobs (`eswatinijobs.com`, Eswatini): a WordPress JobMonster board — **its terms forbid scraping in writing, so it is OFF by default**; `eswatinijobs.py`, written from one reading of its list on 2026-12-22 (40 of «40», 40 open) (#2729)

<!-- verified: 2026-12-22 -->

<!-- hosts: eswatinijobs.com -->
<!-- script: eswatinijobs.py -->
<!-- countries: SZ -->
<!-- terms-read: forbids-automation · https://eswatinijobs.com/terms-conditions/ · 2026-12-22 -->
<!-- terms: forbids-automation · use of the site: scrape, crawl, harvest, automated means · 2026-12-22 -->
<!-- content: measured · **one reading, 2026-12-22 (Q56: to write an adapter shipped off): `/jobs/` 11:31:58Z, `/jobs/page/2/` 11:33:01Z, `/jobs/page/3/` 11:33:04Z, each 200 under Claude-User through `bin/fetch-body.py`, parsed by `eswatinijobs.py`'s own functions offline — «of 40» stated, 40 distinct read (15 + 15 + 10), 0 tenders, 0 past their closing date, 40 open; 18 with a closing date (2026-12-24 to 2027-01-15), 22 whose card carries an empty meta block (no date, no place: age unknown); posted 2026-10-15 to 2026-12-22 where shown.** Not a live run of the adapter: it does not run until the user answers · 2026-12-22 -->
<!-- witness: stated — «Showing 1–15 of 40 jobs»; read 40, met · 2026-12-22 -->
<!-- route: http · 40 · 2026-12-22 -->

**What it is:** a WordPress board on the JobMonster theme (Gamjobs' theme), run from Eswatini (contact +268). It
lists schools and the Teaching Service Commission, retail, NGOs and private firms, with the employer written into the
title («CASHIERS – HR Business Partners»). **It is not a node of the `*jobsearch.com` network:** that is
`eswatinijobsearch.com`, a different host. Found on 2026-12-22 by a web search during the coverage pass on Eswatini.
Issue #2729.

## Refused in writing by the publisher

The terms of use list what a user must not do, and scraping by any means is on the list:

> «not scrape, crawl, harvest or bulk-copy listings, company details or candidate data, whether by automated means or by hand, except as a search engine indexing public pages»

https://eswatinijobs.com/terms-conditions/, read 2026-12-22

In English: the clause is in English. It forbids scraping, crawling, harvesting or bulk-copying listings, by any means,
with an exception for search engines only. It sets no sum of money and says nothing about AI.

**So the board is off by default** (the owner's rule of 2026-12-10/11, `shared/setup.md` §5j, #2273, #2350). It is
named in the grouped warning. `eswatinijobs.py` sends nothing, not even for `robots.txt`, until the user writes
`boards.eswatinijobs.terms_acknowledged: true` in their own `config.yml`. With that line, it reads as described below.

## The rules and the name we send

`robots.txt` (11:31:19Z, 200, 544 B, md5 `f83260fc5549`): `*` refuses the WooCommerce internals and `/wp-admin/`; a
second `*` group disallows nothing; two sitemaps are declared (one of them `expired-jobs.xml`). **No `Crawl-delay`**;
our `Pace` keeps 2 s. The request goes out under **Claude-User**. Nothing in the rules allows AI crawlers in words, so
the terms decide (`shared/reading-terms.md`: the more permissive text applies only when it allows AI or our name in
words).

## The route

`/jobs/` and the pages it links (`/jobs/page/N/`, 3 on 2026-12-22) hold 15 `article.noo_job` cards a page and state
«Showing 1–15 of N jobs». Each card gives:

- the post id (`post-<n>`, the ledger key) and the job page, whose slug may be percent-encoded (`%c2%b7`);
- the title;
- the contract, the place (`/jobs-in-<town>/`), the posting time (`<time datetime>`), the closing date
  (`span.job-date__closing`) and the category.

**22 of 40 cards on 2026-12-22 carried an empty meta block** (`<p class="content-meta"></p>`): no date, no place. They
are emitted and counted apart, their age unknown.

What the run does with them:

- A tender («RFQ», «RFP», «EOI», «ITB», «Tender», «Request for …») is counted and never emitted, as on Gamjobs. There
  were none that day.
- A job past its closing date is counted and not emitted.
- One with no closing date, posted more than 60 days ago, is emitted and counted as likely stale.
- The run is whole when the distinct posts read equal the stated «of N». Short of it, with a failed page or an
  unreadable card, it exits 6. A first page with no card is INDETERMINATE (exit 6).
