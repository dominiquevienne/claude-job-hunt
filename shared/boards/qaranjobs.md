# Board adapter — QaranJobs (`qaranjobs.com`, Somalia): a Somali board with a long archive — `qaranjobs.py`, through the list's own endpoint, newest first: **2 of 165 pages read, 53 posted within 60 days emitted, 187 older counted as stale, then stopped (2026-12-23)** (#2768)

<!-- verified: 2026-12-23 -->

<!-- hosts: qaranjobs.com -->
<!-- script: qaranjobs.py -->
<!-- countries: SO -->
<!-- terms-read: none-found · https://qaranjobs.com/ · 2026-12-23 -->
<!-- content: measured · **`qaranjobs.py list`, 2026-12-23 09:40:26–09:40:30Z, exit 0, under Claude-User: 2 of 165 list pages read, 240 distinct cards, 53 emitted (posted within 60 days, the newest 2026-12-21), 187 posted earlier (stale, not emitted), 0 unreadable; stopped after page 2, every card on it older than 60 days.** Employers: MSF, UN agencies, NGOs, ministries · 2026-12-23 -->
<!-- witness: none — the list states no count; `max_num_pages` (165) is its only number, and the walk stops by date · 2026-12-23 -->
<!-- route: http · 53 · 2026-12-23 -->

**What it is:** QaranJobs, «one of the leading Somali jobs advertising sites in Somalia, Somaliland & Somali Regional
States». WordPress with WP Job Manager, posts since 2020. Found on 2026-12-23 by a web search during the coverage pass
on Somalia. Issue #2768.

## The rules and the terms

- **`robots.txt`** (09:39:03Z, 200, 171 B): Yoast's block, `*` disallows nothing; one sitemap; no `Crawl-delay`. Our
  `Pace` keeps 2 s.
- **Terms:** the home page (09:39:09Z) links no terms of use and no privacy page: `none-found`. It prints «error:
  Content is protected !!», a copy-protection plugin's message (it blocks right-click and text selection in a browser).
  That is a plugin, not a clause.

## The route: the list's own endpoint (Q60), as for Jobs Eswatini

`/` is WP Job Manager rendered by script. Its config writes `ajax_url: /jm-ajax/%%endpoint%%/`, the plugin's
`ajax-filters.js` POSTs `get_listings`, and the shortcode writes `data-per_page="120"`, `data-orderby="featured"`,
`data-order="DESC"`. Those values and the page number are all we send (Q60: a public POST the page sends itself). The
answer is JSON with `max_num_pages` and the cards' HTML.

**The archive is long:** `max_num_pages` was 165 on 2026-12-23, about 19 800 posts. Walking all of it would read years
of closed posts. So the walk is by date:
- pages are read newest first, until a page whose **every** card was posted more than 60 days ago; then it stops and
  says so;
- a card posted more than 60 days ago is counted as stale and not emitted (cards carry a posting date, never a closing
  date);
- the first exchange (page 1, 09:39:48Z) was sent once from a scratch copy to read the card markup, before the adapter
  was written; it is the same request the run sends.

**The ledger key is `qaranjobs:<slug>`** from `/job/<slug>/`. A card with an empty title has its job page's JobPosting
title read, never a title made from the address. A short page before the last, a card that does not read or a failed
page makes the run partial (exit 6).
