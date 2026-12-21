# Board adapter — Ajiriwa (`www.ajiriwa.net`, Tanzania): a national job board — **146 adverts emitted of the 146 stated, from 15 list pages**; adapter `ajiriwa.py` (#2607)

<!-- verified: 2026-12-20 -->

<!-- hosts: www.ajiriwa.net -->
<!-- script: ajiriwa.py -->
<!-- countries: TZ -->
<!-- terms-read: none-found · https://www.ajiriwa.net/privacy-policy · 2026-12-20 -->
<!-- content: measured · **`ajiriwa.py list`, 2026-12-20 15:50:42–15:54:46Z, exit 0, under Claude-User — 146 emitted of the 146 stated, from 146 adverts on 15 list pages; 0 past their closing date, 0 unreadable.** Posted 2025-02-17 to 2026-12-20, closing 2026-12-20 to 2030-12-31; 131 full-time, 11 temporary, 3 internships, 1 part-time · 2026-12-20 -->
<!-- witness: «of 146 results» on `/browse-jobs`, against the adverts read on the pages it writes · 2026-12-20 -->
<!-- route: http · 146 · 2026-12-20 -->

**What it is:** Ajiriwa is a Tanzanian job board («Jobs in Tanzania 2026»). A search named it on 2026-12-20, while
Tanzania had six adapters. Issue #2607.

## The rules and the name we send

`robots.txt` (200, 289 B, 2026-12-20 15:48:30Z) has a single group, `*`. It allows `/` and refuses `/login`, `/register`,
`/dashboard`, `/admin`, the password pages, `/api/` and `/search?*`. No agent is named, so the request goes out under
**Claude-User**. The adapter never sends `/search?…`.

## What the terms of use say

`/` links no terms of use. Its only legal text is a privacy policy (`/privacy-policy`, 200, read 2026-12-20 15:48:38Z),
with no clause on automated access, robots or reuse. It describes the site's own AI assistant, which says nothing about
visitors. So: `none-found`.

## The route

`/` writes `/browse-jobs`. A list page says «Showing 1 to 10 of 146 results», shows 10 cards and **writes its own
`rel="next"`** (`/browse-jobs?page=2` …). The adapter follows that link until a page writes none, and composes nothing.

A card gives only a relative age («18 hours ago»). So each advert page (`/view-job/<slug>`, written by the card) is read
for its JSON-LD `JobPosting`: `identifier.value` (the id), `title`, `hiringOrganization.name`, `jobLocation`
(`addressLocality`, `addressCountry`), `employmentType`, `datePosted` and `validThrough`.

**The record:** id, title, employer, place, contract, posting date, closing date, and the advert's address. The
description is never read into it: it carries the employer's contacts. An advert past its `validThrough` is set aside and
counted. An advert with no readable JobPosting makes the run partial. `--limit N` stops reading once N records are
emitted. The pace is 1.5 s (no `Crawl-delay` is written), so a full run is about 160 requests in 4 minutes.
