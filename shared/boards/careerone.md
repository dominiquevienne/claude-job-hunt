# Board adapter — CareerOne (`www.careerone.com.au`, Australia): a national board — shipped as `careerone.py`, **a declared sample of «Jobs in All Australia», read from the Next.js data its server renders: 79 distinct jobs on 5 pages, the site stating 95 602**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.careerone.com.au -->
<!-- script: careerone.py -->
<!-- countries: AU -->
<!-- terms-read: forbids-automation · https://www.careerone.com.au/terms · 2026-12-10 -->
<!-- content: measured · **`careerone.py list` (the default sample, 5 pages) read `/jobs/in-australia` and `?page=2…5` on 2026-12-08 22:30:18–22:30:28 UTC: 100 rows, 79 distinct jobs** — 21 rows were sponsored jobs repeated from an earlier page; title, employer, place, state and category on all 79, pay on 75, posted 2026-11-15 to 2026-12-08; VIC 24, QLD 19, NSW 16, WA 12 · 2026-12-08 -->
<!-- witness: the page's own «95602 jobs» (and `jobCount: 95602` in its data), pager to `?page=4781` — printed beside the sample, never the denominator of the rows not read; every job of the data is matched to a `/jobview/detail/<uuid>` link of its own page (0 unmatched) · 2026-12-08 -->
<!-- terms: forbids-automation · (j) · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, (j):

> «The use of any data mining, robots or similar data gathering or extraction methods is prohibited.»

<https://www.careerone.com.au/terms>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.careerone.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `careerone.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Third in the order for Australia, after two doors closed in writing and one challenge,
measured the same minutes (issue #1846):** Workforce Australia, the public service, writes
`Disallow: /` to `*` (`workforce-australia.md`); SEEK answers our client with Cloudflare's
challenge (`seek-au.md`); Jora writes `Disallow: /` to `*` (`jora-au.md`). The data's address
was read in the page; no tab was opened.

```
rules        /robots.txt            1 305 B, 22:28:04Z — `*` closes `*/jobview/` (the ad pages) and assets only
the list     /jobs/in-australia     200 to our client: «Jobs in All Australia», «95602 jobs»; 20 jobs a page
                                    in the `self.__next_f.push` stream (`"jobs":[…]`, `"jobCount":95602`)
the pager    ?page=2 … ?page=4781   written by the page; open to `*`
the order    «Relevant» by default  the «Date Posted» sort exists (`activates_at`) but no address written by
                                    the page carries it, so none is composed
```

## What it reads, and what it says it did not

`list` reads N pages (5 by default, `--pages N`), at least two seconds apart, and stops at
the last page the pager writes. It is a **sample**: the run prints the rows read, the
distinct jobs, the repeats (sponsored jobs pinned on every page — 21 of 100 on 2026-12-08,
all sponsored) and the stated count beside them, never as their denominator.

## What never leaves

The job records in the page carry an **application e-mail (`apply_email`)** and a
**`user` object**; neither is ever emitted, nor the description and its bullets. The adapter
emits an allow-list: id, link (`/jobview/detail/<uuid>`, closed by the rules and never
opened), title, employer, place, state, category, job type, contract, pay (only when shown
and not estimated), posted and expiry dates. Title and employer are scrubbed of e-mail
addresses and telephone numbers; none was found on the run.

## Only what is open is emitted

*(#2168, #2169)* On 2026-12-10, 16 of the 97 distinct jobs of the five-page sample were emitted; 81 stated no closing
date and had been posted more than 60 days earlier. An advert past its closing date is counted and
never emitted; with no closing date, it stops 60 days after its posting (`--max-age`).
