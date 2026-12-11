# Board adapter — JobMaster (`www.jobmaster.co.il`, Israel): the third national generalist — **a SAMPLE, never the list: every page past the first answers a 302 towards the login (`account.jobmaster.co.il`, `Disallow: /`), so the adapter reads page 1 of each of the 27 regions its front links — 188 distinct on 2026-12-08, against 2 198 announced for the north alone**; an anonymous quota can close page 1 too, and the run stops there; adapter `jobmaster.py`

<!-- verified: 2026-12-08 -->

<!-- hosts: www.jobmaster.co.il, jobmaster.co.il -->
<!-- script: jobmaster.py -->
<!-- countries: IL -->
<!-- terms-read: personal-use · https://www.jobmaster.co.il/code/all/takanon.asp · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1528), A SAMPLE: the bare `/jobs/` serves an empty result box; region, query and category pages are served with their count («נמצאו 2,198 משרות», north) and 10 regular cards (`misra<n>`) plus up to 10 promoted (`Mekudam<n>`). `?currPage=2` and beyond → 302 towards `account.jobmaster.co.il`, whose rules write `Disallow: /` — never followed, no account created. On 2026-12-07 23:32 (`cd`, comment 7499576025) page 1 itself turned into that 302 after about a dozen requests, and was served again at 00:04. `jobmaster.py list`, 00:05:52–00:07:25 UTC: page 1 of 27 of 27 regions, 188 distinct (34 promoted), employer on 151, posting age on 154; regions overlap, so their counts are not summed. No keyword or filter is permuted to rebuild the list (pilot, 2026-12-08). Rules 336 B: `*` allows `/` but `/api/`** · 2026-12-08 -->
<!-- witness: none for the list — a sample; per region, the cards read against the count the page announces · 2026-12-08 -->

**Terms of use**, read on 2026-12-10: a fixed sum of 2 500 ₪ is owed for each breach of one clause, the one that forbids sending advertising through the CV form. It does not concern reading the adverts, and no sentence names an automatic means. The information may not be used commercially or passed on to a third party.

**Found by the Israel search of #1374 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:24–07:26 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1374; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.jobmaster.co.il', '/')   open, certain
GET https://www.jobmaster.co.il/              200 ×2
```
