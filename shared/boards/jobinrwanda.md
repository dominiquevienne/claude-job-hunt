# Board adapter — Job in Rwanda (`www.jobinrwanda.com`, Rwanda): jobs, tenders and consultancies under one `/job/` path — shipped as `jobinrwanda.py`: **the site's own Jobs tab, 98 emitted against «Jobs 98», equal; the other tabs named by their own counts, none emitted**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.jobinrwanda.com -->
<!-- script: jobinrwanda.py -->
<!-- countries: RW -->
<!-- terms-read: forbids-automation · https://www.jobinrwanda.com/page/terms-use · 2026-12-10 -->
<!-- content: measured · **`jobinrwanda.py list`, 2026-12-09 17:18:23–17:18:25Z, exit 0: the Jobs tab `/jobs/all`, 98 cards read, the tab states 98 — equal; set aside by their own badge: none; 0 past their deadline; 98 emitted. Not read, by their own counts: Tenders 76, Consultancy 10, Public 3, Others 9.** ab's measurement of 15:45:45Z is kept below. · 2026-12-09 -->
<!-- witness: the tab counts the root states · 2026-12-09 -->
<!-- terms: forbids-automation · «Job in Rwanda Content» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Job in Rwanda Content»:

> «The use of any data mining, robots or similar data gathering or extraction methods is prohibited unless expressly approved by Job in Rwanda in writing.»

<https://www.jobinrwanda.com/page/terms-use>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.jobinrwanda.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `jobinrwanda.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**Mixed natures:** jobs, tenders (some in Kinyarwanda) and consultancies share the `/job/` path.
The adapter keeps jobs by the site's own tab and counts what it sets aside. It never drops
anything silently.

**Also searched for RW the same day:** `jobportal.kora.rw` (RDB's Kora portal) fails TLS: the
certificate's hostname does not match. It was not bypassed, so it is indeterminate.

## Shipped 2026-12-09 (#1981): `jobinrwanda.py`

**The tabs and the card's badge sort the natures; the path does not.** Measured the same day:
- `/jobs/all`: 98 cards, all badged «Job».
- `/jobs/tender`: 76 «Tender».
- `/jobs/consultancy`: 10 «Consultancy» (terms of reference).
- `/jobs/public-adverts`: 2 «Tender» and 1 «Other».
- `/jobs/others`: 9 «Other» (training intakes).

No node id of the other tabs is on `/jobs/all`.

**The adapter reads only `/jobs/all`** (one page, no pager). It emits the cards badged «Job» and
counts any other badge found there as set aside. It prints the other tabs' counts from the tab
bar, which are read and never walked. The record has the node id, title, employer, place,
published date, the deadline's own `<time datetime>`, the level line when the card writes one,
and the URL. **Only `KEEP` leaves** (#75). An advert past its deadline is not emitted.

The sister sites (JobinKenya, JobinUganda, JobinTanzania) are not counted until measured.

