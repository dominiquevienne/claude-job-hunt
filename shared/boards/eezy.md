# Board adapter — Eezy (`tyopaikat.eezy.fi`, FI): the Finnish staffing group's board, a WordPress site since December 2026 whose listing is served in the HTML 12 a page — 262 emitted of the 263 stated on 2026-12-10, the last one set aside for its age; the client withheld where the site hides it, the recruiter never emitted

<!-- verified: 2026-12-10 -->

<!-- hosts: tyopaikat.eezy.fi -->
<!-- script: eezy.py -->
<!-- host-forms: tyopaikat.eezy.fi -->
<!-- host-forms-basis: read — every card links `https://tyopaikat.eezy.fi/tyopaikat/<id>/`; `eezy.py` names the host as a literal and refuses an ad address on any other · 2026-12-10 -->
<!-- countries: FI -->
<!-- terms-read: none-found · https://tyopaikat.eezy.fi/ · 2026-12-10 -->
<!-- content: measured · **`/tyopaikat/` and `/tyopaikat/?page=N` carry 12 cards each in the HTML and state the number of results, «Suodata työpaikkoja (263)». `eezy.py list`, 2026-12-10 08:25:28–08:26:14 UTC: 262 emitted over 22 pages, 263 stated, 1 set aside — no closing date and posted on 2026-06-22.** The card: address, title, employer, field, places, working time, contract, closing date; no posting date. The ad carries a JSON-LD JobPosting and a «Yhteyshenkilö» block (name, e-mail, telephone) that is never emitted; the client withheld where the site writes «Eezy» or `confidential` in its place, 172 of 262 · 2026-12-10 -->
<!-- witness: the listing's own number of results, printed beside every walk («262 emitted over 22 page(s); the listing states 263 — every one accounted for»); a page without that number, or with one and no card, exits 6 · 2026-12-10 -->

**Eezy is a large Finnish staffing group — 263 advertisements stated on
2026-12-10; the client named on 90 of the 262 emitted and hidden by the site on
172.** Issue #379.

## 2026-12-10 — the site was replaced

Until the autumn of 2026 the board was a Next.js page whose list came from the
group's GraphQL API, and this adapter replayed the page's own query (236 of 236
on 2026-09-14). On 2026-12-10 `/fi` redirects to `/`, a WordPress page without
that script, and `list` exited 6 with «no app script named in the page». The
reader was rewritten on the pages the new site serves; `api.eezy.fi` is no
longer asked anything.

```
tyopaikat.eezy.fi/robots.txt                   200, 175 B — User-agent: * / Disallow: (empty); Sitemap: …/sitemap_index.xml
GET /tyopaikat/                                200 — 12 cards, «(262)», pager 1 2 3 … «Seuraava»
GET /tyopaikat/?page=2                         200 — 12 other cards, served by the server
GET /tyopaikat/?page=22                        200 — 11 cards, no «Seuraava»
GET /tyopaikat/<id>/                           200 — JSON-LD JobPosting, the facts box, «Yhteyshenkilö»
GET /fi/tyopaikat/<Id>  (the old ad address)   redirected to /tyopaikat/, the listing — not to the ad
GET /job-sitemap.xml                           200 — 309 addresses, against 262 stated by the listing: not read
```

**`?page=N` is the address the page's own script writes in the address bar.**
In the browser the pager also calls `/wp-json/v1/jobs` with a nonce taken from
the page; **the adapter never makes that call** and needs nothing from it.

## The record

The id is the site's own, in its own case (`core:A-BJqx…`, `talentadore_personell:MlbvL`),
so `ledger_id` is the one this adapter has always written. The address writes
the same id in lower case with its hyphens run together and trimmed
(`u--WBo-7X…` → `/u-wbo-7x…/`); `ad` accepts an old `/fi/tyopaikat/<Id>` address
and asks for the new one.

| field | from |
| :-- | :-- |
| `title`, `fields`, `work_time`, `employment_type`, `valid_through` | the card, the site's own words |
| `company`, `company_hidden` | the card's employer; **null and true where it reads «Eezy»** — the same ads say `confidential` in their JobPosting (four read) |
| `place`, `places`, `places_stated` | the card's «Rovaniemi +1»; the names come from an analytics list the site cuts short: one of 262 held 9 of its 10 places |
| `feed` | `Core` (246) or `Personnel` (16) |
| `posted` | not on the card; null in `list` unless the ad's page had to be read |

`ad` adds the salary line, the address when there is one, the posting date, the
description and the host of the application link (never followed). **The
recruiter is never emitted; a line of the text that carried a telephone or an
e-mail is withheld whole, because on this board that line names the
consultant.** The earlier fields `work_title`, `work_mode`, `company_text` and
`deleted` have no source on the new site and are gone.

## Age

An ad past its closing date is set aside. **A card without a closing date has no
date at all, so its page is read for `datePosted`**, and it is set aside beyond
`--max-age` days (60). One card of 263 was in that case.

## Running it

```
python3 skills/job-scan/scripts/eezy.py list                 # 22 pages, one ad read: 46 s
python3 skills/job-scan/scripts/eezy.py list --limit 20
python3 skills/job-scan/scripts/eezy.py ad --url https://tyopaikat.eezy.fi/tyopaikat/<id>/

[eezy] 262 emitted over 22 page(s); the listing states 263 — every one accounted for. Set aside: 0 past their closing date, 1 without one and posted more than 60 days ago, 0 card(s) this reader could not name. 0 met again on a later page; 1 card(s) without a closing date had their page read for the posting date; 0 emitted undated.
```

Exit codes: 0 all read · 3 the ad is gone or closed · 6 a page that no longer
states its number, states one and shows no card, or could not be read · 7 a
refused path. No key, no browser, no login; 2 s between requests is ours.

## What is not established

- **What the 46 or so further addresses of the sitemap are** — none was opened.
- **Whether «Eezy» always hides a client.** The four such ads read said
  `confidential`; an ad for Eezy itself under that bare name would read the same.
- **The English pages** — the site has an English front page; its listing was not read.
