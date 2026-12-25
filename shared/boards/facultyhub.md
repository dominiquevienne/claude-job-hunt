# Board adapter — Faculty Hub (`facultyhub.in`, India), school and college posts published by the institutions: **`facultyhub.py` emits the OPEN posts among the 30 newest its job list carries** — off by default, its terms refuse automated collection

<!-- verified: 2026-12-23 -->

<!-- hosts: facultyhub.in -->
<!-- script: facultyhub.py -->
<!-- countries: IN -->
<!-- terms-read: forbids-automation · https://facultyhub.in/terms · 2026-12-10 -->
<!-- terms: forbids-automation · terms of use · 2026-12-10 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script** (the board is off and the script was never run live): `/jobs` (16:29:21Z, 581 919 B) states «Showing 30 of 4152 jobs»; its payload carries 30 rows, `openTotal` 10, of which 6 rows `OPEN` — `facultyhub.py`'s parser reads those 6 offline · 2026-12-23 -->
<!-- witness: the payload's own `total` (4152) and `openTotal` (10) · 2026-12-23 -->

**Opened as an adapter on 2026-12-23 (issue #2298)** under the owner's Q48/Q51 of 2026-12-11 («no board closed without recourse»), which answers the issue's «the owner decides what the clause means».

## Refused in writing by the publisher

The terms of use, in the list of what users must not do:

> «copy, scrape or harvest data from the platform by automated means without our written permission»

In English: users may not copy, scrape or harvest the platform's data by automated means without the publisher's written permission.

<https://facultyhub.in/terms>, read 2026-12-10. No penalty is stated and no clause names AI. No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

Scope: the clause is in the list of what users must not do; no penalty is stated

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.facultyhub.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `facultyhub.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the board as not read, with the clause.

## The route (2026-12-23, six requests by `bin/fetch-body.py`, 16:29:08–16:29:50Z, under a pause lift from the pilot)

- **Rules** (269 B): `*` refuses `/api/`, `/login`, `/register`, `/student/`, `/teacher/`, `/employers/`, `/admin/`; `/jobs` and `/job/<slug>/` are open. A sitemap index names 40 files (not read).
- **`/jobs`**: a Next.js page. Its flight payload carries `initial = {jobs: [30 rows], total: 4152, openTotal: 10, pages: 139}`. On that day 24 of the 30 rows were `CLOSED` and 6 `OPEN`.
- **`/jobs?page=2` answers the same 30 rows**: the pager asks `/api/`, which the rules refuse. The 4 other open posts are not reachable by this route.
- **Each row** carries the title, the employer (`employer.orgName`), city, state, salary as printed and its basis, job type, category, `createdAt`, `applicationDeadline`, `expiresAt`, and an HR contact (`hrContactName`, `hrEmail`, `hrPhone`) — the contact is never emitted.

## The adapter

```
python3 skills/job-scan/scripts/facultyhub.py list [--limit N]
```

- **One GET of `/jobs`.** The address guard refuses any other address before sending.
- **Emits the `OPEN` rows only**; closed rows are counted. Every run says the bound: the rows shown against the stated total, and the open rows emitted against the stated open total. That bound is the board's structure, so it exits 0.
- **The record:** id, address, title, employer, city, state, country IN, salary and basis, job type, category, posted and closing day (the deadline, else the expiry). The HR contact and the free text are never emitted; a withheld contact is declared (`contacts_withheld`).
- **Exits:** 2 the page fails or carries no list; 6 an open row without slug or title; 7 off by default, a refused rule or a refused address; 8 unreadable rules.

## The measurement of 2026-12-10

20 openings stated on the home page (200, 08:41:01 UTC), measured once before the terms were read; no list was read that day.
