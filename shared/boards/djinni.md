# Board adapter — Djinni (`djinni.co`, Ukraine): the IT board, read on its own Ukrainian filter `/jobs/?country=UKR` through the `JobPosting` each page carries — **1 732 postings over 116 of 116 linked pages on 2026-12-07**; no count stated; adapter `djinni.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: djinni.co -->
<!-- script: djinni.py -->
<!-- countries: UA -->
<!-- terms-read: none-found · https://djinni.co/ · 2026-12-12 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1490): `/jobs/?country=UKR` («Jobs Ukraine – Djinni», 200, 328 672 B) carries 15 postings a page as one JSON-LD array of `JobPosting` and a pager to its last page, 116. `djinni.py list` walks it to that page: 22:57–22:59 UTC, 1 732 JobPosting over 116 of 116 pages, 1 732 distinct, posted 2026-11-07 → 2026-12-07; employer on 1 731, localities on 1 492 (`jobLocation` is one Place or a list of them). The `description` is not kept. Rules (146 B) refuse `/jobs2`, `/q`, `/developers`, `/free-jobs`, `/set_lang`; `/jobs/` open** · 2026-12-07 -->
<!-- witness: the pages walked against the last page the pager links (116 = 116), and the distinct ids; no count is stated · 2026-12-07 -->
**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('djinni.co', '/jobs/')   open, certain
GET https://djinni.co/jobs/              200 ×2 — 15 JobPosting
```

Djinni lists remote jobs for foreign employers beside Ukrainian ones: the
country filter, not the board, makes a record Ukrainian.

## What the terms of use say

Read on 2026-12-12: the links of the page were searched for terms, conditions and legal notices.

The site links no terms of use from its home page or its privacy page. The home page sent without a browser is short. Nothing was found to quote; this is not a permission.
