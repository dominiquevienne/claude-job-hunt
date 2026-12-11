# Board adapter — Government of Belize Job Opportunities (`gobjobs.neopeople.bz`, Belize): the State's own vacancies on the NeoPeople platform, read on its own table — **five postings, seven openings, five records emitted**; no count of postings stated; adapter `gob_belize.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: gobjobs.neopeople.bz, jobs.publicservice.gov.bz -->
<!-- script: gob_belize.py -->
<!-- countries: BZ -->
<!-- terms-read: forbids-automation · https://gobjobs.neopeople.bz/termsofuse.php · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1533): `https://gobjobs.neopeople.bz/` (where `jobs.publicservice.gov.bz` redirects) serves one table — title, ministry, department, places with their openings, total openings, work type, closing date, `apply.php?id=<n>&ftoken=<hash>`. `gob_belize.py list` (13:52 UTC): five rows, five postings (ids 40–44), seven openings between them, no pagination; one posting spans two places (Orange Walk, Toledo). The detail page is never fetched. `gobjobs.neopeople.bz/robots.txt` 404 (absent, certain). The newer address `https://gob.neopeople.bz/jobs/` refuses everyone in writing — `User-agent: *` / `Disallow: /` — and was not fetched** · 2026-12-07 -->
<!-- witness: none stated for postings — each row prints its own openings; the adapter prints rows read, distinct posting ids emitted and the openings summed, «5 row(s) read, 5 distinct posting id(s) emitted, 7 opening(s)» on 2026-12-07 13:52 UTC · 2026-12-07 -->
<!-- terms: forbids-automation · § 3 (4) · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 3 (4):

> «you will not access the Site through automated or non-human means, whether through a bot, script or otherwise»

<https://gobjobs.neopeople.bz/termsofuse.php>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.gob-belize-neopeople.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `gob_belize.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Shipped 2026-12-07 for #1533.** Measured 13:48–13:55 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://gobjobs.neopeople.bz/        200 — one table, 5 rows (apply.php?id=40…44), no pagination
gob_belize.py list   5 row(s) read, 5 distinct posting id(s) emitted, 7 opening(s) between them
```

A posting with two openings is one record carrying `openings: 2`. *What it
never gives:* the detail page (never fetched), contacts, and anything on
`gob.neopeople.bz`, which refuses everyone.

## Before the adapter — the country search that found it

**Found by the Belize search of #1366 (a country never searched) — the country
page named no national host; two searches — measured 2026-12-07 07:34–07:35 UTC
by the declared client, the guard on the exact path first, `bin/fetch-body.py`,
two reads.** The method is written on #1366; no composed host names. *A
measurement, not an adapter.*

```
_robots.allowed('gobjobs.neopeople.bz', '/')   open, certain (404: no rules file)
GET https://jobs.publicservice.gov.bz/         200 ×2 via gobjobs.neopeople.bz — five postings
_robots.allowed('gob.neopeople.bz', '/jobs/')  REFUSED — User-agent: * / Disallow: / (not fetched)
```

The State as employer, not the employment service: the civil-service list.
