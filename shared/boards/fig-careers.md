# Board adapter — Falkland Islands Government Careers (`jobs.gov.fk`, Falkland Islands): the islands' largest employer, read through the RSS feed of its JGP applicant-tracking site — **one vacancy in the feed, one emitted** («Systems Accountant»); no count stated; adapter `fig_careers.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: jobs.gov.fk, ats-fig.jgp.co.uk -->
<!-- script: fig_careers.py -->
<!-- countries: FK -->
<!-- terms-read: personal-use · https://www.gov.fk/terms-and-conditions · 2026-12-15 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1547): `https://ats-fig.jgp.co.uk/vacancies.rss` carries one `<item>` per vacancy with the whole advertisement as HTML. `fig_careers.py list` (13:45 UTC): one item, one vacancy emitted — «Systems Accountant», Treasury Department, £59,867, closing 11 December 2026. The HTML list `/vacancies` redirects (303) to a single-sign-on page on another host, `fig.sso.applyforthis.com`: not a route. The government's HR page `www.gov.fk/humanresources/fig-job-opportunities/` lists no vacancy. The text names a contact with an e-mail: the e-mail is withheld. The JGP host's rules path answers 207 bytes that are not rules (`certain: False`): no rules read** · 2026-12-07 -->
<!-- witness: none stated — the adapter prints the feed's items against the distinct vacancy ids it emitted, «1 item(s) in the feed, 1 distinct vacancy id(s) emitted» on 2026-12-07 13:45 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1547.** Measured 13:41–13:46 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://ats-fig.jgp.co.uk/vacancies.rss      200, 6 782 B — 1 item, «Systems Accountant», pubDate 23 Nov 2026
GET https://ats-fig.jgp.co.uk/vacancies          303 → fig.sso.applyforthis.com/login… (single sign-on, another host)
GET https://www.gov.fk/humanresources/fig-job-opportunities/   200 — no vacancy listed
fig_careers.py list   1 item(s) in the feed, 1 distinct vacancy id(s) emitted
```

*What it never gives:* the contact's e-mail (withheld) and any vacancy the
feed does not carry. *Only the Falkland Islands tenant of JGP is exercised.*

## Before the adapter — the country search that found it

**Found by the Falkland Islands search of #1370 (a country never searched) — the
country page named no national host; one search — measured 2026-12-07 07:51 UTC
by the declared client, the guard on the exact path first, `bin/fetch-body.py`,
two reads.** The method is written on #1370; no composed host names. *A
measurement, not an adapter.*

```
_robots.allowed('jobs.gov.fk', '/')                   open, certain
GET https://jobs.gov.fk/                              200 ×2
GET https://ats-fig.jgp.co.uk/vacancies.rss           200 ×2 — 1 item
GET https://www.falklands.gov.fk/humanresources/fig-job-opportunities   200 ×2 via www.gov.fk
```

The State as employer: a feed with one item is the whole list today, and an
adapter reads the feed rather than the pages.

## What the terms of use say

Read on 2026-12-15 by `bin/fetch-body.py` as Claude-User, at the address in this card's header: the government's
«Terms & Conditions», linked from the footer of `www.gov.fk`. The attempt of 2026-12-12 had ended on the JGP sign-in
page. Nothing in the eight sections names robots, crawlers or automated access.

> «You may view, download, and print content for personal, non-commercial use only. Any other use requires written permission.»

**The reading applied:** a person reads the vacancies for their own search, which is personal use. **What this does
not cover:** the feed itself is served by `ats-fig.jgp.co.uk`, the applicant-tracking vendor's host, whose own terms
were not read.
