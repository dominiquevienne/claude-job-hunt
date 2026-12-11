# Board adapter — Diesel forum, «Вакансии» (`diesel.elcat.kg`, Kyrgyzstan): the country's large forum, its vacancy sub-forum read on its own topic list — **886 distinct topics over 23 of 23 stated pages on 2026-12-08, under the rules' `Crawl-delay: 22`**; no topic opened, no author emitted, phones and handles cut from titles; adapter `diesel_elcat.py`

<!-- verified: 2026-12-08 -->

<!-- hosts: diesel.elcat.kg -->
<!-- script: diesel_elcat.py -->
<!-- countries: KG -->
<!-- terms-read: no-clause · https://diesel.elcat.kg/index.php?app=forums&module=extras&section=boardrules · 2026-12-11 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1557): `/index.php?showforum=243` («Вакансии - Diesel Forum», 200, 348 091 B) lists 40 topics a page sorted by last post and states «Страница 1 из 23»; its pager links `…&prune_day=100&sort_by=Z-A&sort_key=last_post&topicfilter=all&page=N` (topics with a post in the last 100 days). `diesel_elcat.py list`, 00:21–00:29 UTC: 23 of 23 pages, 886 distinct topics, created 2013-06-03 → 2026-12-06; title, creation date, replies (`UserComments` meta) and views on all 886. Posters write their phone into the title: on 46 a run of ≥ 9 digits was cut, a salary range («30000-50000 сом.») kept; 6 messenger handles cut. The author (a member's name) is never emitted, no topic is opened, the forum's session id is dropped from every address. Rules 2 060 B: `showforum` open, `Crawl-delay: 22` honoured** · 2026-12-08 -->
<!-- witness: the pages walked against the last page stated («Страница 1 из N»), and the distinct topic ids; repeats met during the walk are counted · 2026-12-08 -->
**Found by the Kyrgyzstan search of #1375 (a country never searched) — the
hosts the country page already named, measured 2026-12-07 08:03–08:13 UTC by
the declared client, the guard on the exact path first, `bin/fetch-body.py`,
two reads.** The method is written on #1375; no composed host names. *A
measurement, not an adapter.*

```
_robots.allowed('diesel.elcat.kg', '/index.php')   open, certain — Crawl-delay: 22
GET https://diesel.elcat.kg/index.php?showforum=243   200 ×2 — 42 topics
```

A forum, not a board: each topic is a post, and an adapter reads topics.

## Only what is open is emitted

*(#2168, #2169)* A topic has no closing date; its age is counted from its **last post** (`last_post`), since authors
bring a live offer back up. On 2026-12-10, 730 topics were set aside at 60 days; the 2 pinned topics
are the section's rules, counted and never emitted. An advert past its closing date is counted and
never emitted; with no closing date, it stops 60 days after its posting (`--max-age`).

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the rules of the forum were searched, then the matching points read.

They govern what members write. Point 34 forbids excessive use of answers written by artificial intelligence in the
discussions; nothing is said of reading or copying by a program.
