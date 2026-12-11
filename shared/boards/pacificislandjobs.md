# Board adapter — Pacific Island Jobs (`www.pacificislandjobs.com`, the Pacific islands; filed under Vanuatu): a Next.js shell whose front fetches **one list, whole, at `/api/jobs` — 6 offers on 2026-12-08, none in Vanuatu**; no paging, no country filter, each offer's location as written; adapter `pacificislandjobs.py`

<!-- verified: 2026-12-08 -->

<!-- hosts: www.pacificislandjobs.com, pacificislandjobs.com -->
<!-- script: pacificislandjobs.py -->
<!-- countries: VU -->
<!-- terms-read: none-found · https://www.pacificislandjobs.com/ · 2026-12-11 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1588): the HTML is a Next.js shell; the home chunk (`pages/index-9caf17fe61facbc6.js`) fetches `GET /api/jobs` with no parameter, which answers the whole list as JSON (200, 4 642 B): 6 offers at 00:40 UTC — Tuvalu 2, Fiji 1, Cook Islands 1, New York 1, Central London 1; **none in Vanuatu**, the board's state, said in every run. Fields: `_id`, title, slug (→ `/jobs/<slug>`), employer, location as written, closing date, the job-type sentence. No contact in the list. The rules path answers 200 with something that is not rules (`certain: False`). `countries:` stays VU: the board has no country filter, and the other islands it lists are the pilot's call** · 2026-12-08 -->
<!-- witness: the length of the list against the distinct ids; the offers naming Vanuatu counted · 2026-12-08 -->
**Found by the Vanuatu search of #1387 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
09:09–09:13 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1387; no composed
host names. *A measurement, not an adapter.*

```
GET https://pacificislandjobs.com/   200 ×2 via www — an application shell
```
