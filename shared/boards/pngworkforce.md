# Board adapter — PNGworkForce.com (`www.pngworkforce.com`, Papua New Guinea): a national board — shipped as `pngworkforce.py`, **the 150 latest and the 96 category pages its server renders, merged on the id: 212 vacancies, 62 of them older than «latest»**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.pngworkforce.com -->
<!-- script: pngworkforce.py -->
<!-- countries: PG -->
<!-- terms-read: none-found · https://www.pngworkforce.com/ · 2026-12-10 -->
<!-- content: measured · **`pngworkforce.py list` read `/jobs/view-latest-jobs` and the 96 `/jobs/category/<n>/<slug>` pages on 2026-12-08 22:14:04–22:17:20 UTC: 212 distinct vacancies** — 150 from «latest» (with their date, 2026-11-24 to 2026-12-09) and 62 found in a category only; title, employer and region on all 212, categories on 211; 63 employers; National Capital District 95, Eastern Highlands 36, Morobe 31 · 2026-12-08 -->
<!-- witness: no total is stated anywhere, so the run checks itself — 149 of the 150 «latest» are found in the union of the 96 categories; the one that is not (29388, «Porgera | Alternate Superintendent – Metallurgy», Enga) carries no category at all on any page · 2026-12-08 -->

**«Papua New Guinea's Number 1 Website for Finding Jobs & Advertising Jobs», in its own
words; listed on the PNG page as to build. Second in the pilot's order for PG: the public
service's channel, DPM, publishes no vacancy online (`dpm-pg.md`, #1843), and PNG JobSeek
is read by `pngjobseek.py`. Measured 2026-12-08 22:06:52–22:17:20 UTC (the provenance
files' and the runs' times); issue #1844.** The data's address was read in the pages; no
tab was opened.

```
rules        www.pngworkforce.com/robots.txt   answers 200 with an HTML page (52 787 B): no rules can be
                                               read — `_robots` reports `unrecognised`, `certain: False`,
                                               on every request; the bare host redirects to www.
latest       /jobs/view-latest-jobs            150 cards, newest first: title, «Date advertised»,
                                               «<employer> - <region>», a summary — no pager, no total
categories   /jobs/category/<n>/<slug>         96 links on the home page; a Funnelback search: title,
                                               employer, category and region links, a summary; the
                                               card's link is /s/redirect?…&url=<the vacancy>
```

## How it reads

«Latest» stops at the 150 most recent; the categories reach further back (the oldest id
read on 2026-12-08 is 23878). The run reads both and merges on the vacancy id: a row from
«latest» keeps its date and gains its categories; a row found in a category only has no
date (`posted: null`). A category's pager is followed only through the links the page
writes (one page each on 2026-12-08). A vacancy filed under several categories is one row.

## What is never requested, never emitted

The search engine's `/s/redirect` link is **never requested**: the vacancy's address and id
are read from its `url` parameter. No vacancy page is opened. The summary, the advert, the
employer's logo and the CV pages (`/page/jobseekers/submit-your-resume`) are never touched.
Title and employer are scrubbed of e-mail addresses and telephone numbers: a PG fixed or
VoIP number has **seven digits** («304 xxxx», ITU plan T02020000A40011, NICTA, 31.VIII.2026)
and a mobile eight, so the scrub takes a bare seven-digit number. No contact was found on
the final run. Requests are two seconds apart.
