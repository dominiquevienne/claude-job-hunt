# Board adapter — Kawader (`kawader.tamkeen.bh`, Bahrain): Tamkeen's ICT jobs portal, a Bayt white-label — shipped as `kawader.py`: **the 9 adverts the root shows, each read on its own page, 9 emitted**; never `job-search`; no `same_as` to Bayt, as nothing read establishes the id is Bayt's

<!-- verified: 2026-12-09 -->

<!-- hosts: kawader.tamkeen.bh -->
<!-- script: kawader.py -->
<!-- countries: BH -->
<!-- terms-read: personal-use · https://www.tamkeen.bh/terms-of-use/ · 2026-12-10 -->
<!-- content: measured · **`kawader.py list`, 2026-12-09 17:54:40–18:05:01Z, exit 0: the root shows 9 adverts; 9 advert pages read, each with its JSON-LD `JobPosting`; 0 past `validThrough`; 9 emitted.** The host answers slowly, about a minute a page. · 2026-12-09 -->
<!-- content: measured · **the root (200, 65 189 B, md5 748e29e446f1, 2026-12-09 15:14:31 UTC, Claude-User, no challenge marker) shows 9 adverts `/en/bahrain/jobs/<slug>-<id>/`; `allowed()` under `*` permits `/en/bahrain/jobs/` and the advert paths, refuses `/*/job-search/` and `/*/job-search-results/?`** · 2026-12-09 -->
<!-- witness: none — the 9 adverts on the root are what the operator shows, not a market; no stated total · 2026-12-09 -->

**What it is:** Tamkeen's portal for ICT jobs in Bahrain, «Jobs on Kawader portal». Tamkeen's
own pages name the host. The page carries `Copyright 2000-2026 Bayt.com, Inc.` and
`baytGlobalObj`, and its `robots.txt` follows Bayt's template: **it is a Bayt white-label**. It is
another host and another operator, under its own rules. The client is served with no challenge,
so **it never depended on Q40** (decided by the owner on 2026-12-10).

**The rules (`*` group; Claude-User is not named):** the advert paths are allowed. **`/*/job-search/`
and `/*/job-search-results/?` are refused**, so there is no paginated search for us. The scope is
the root and the adverts, never `job-search`.

**Provenance, stated as it happened:** the root was read by `fetch-body.py`. The `robots.txt` was
read at about 15:20 UTC by a direct `curl` under `Claude-User`, not by `fetch-body.py`. That breaks
the method (§3 bis), and it was a read of the rules only. The verdicts above come from `_robots.allowed()`.

**Overlap:** the ids (1100…) look like Bayt's. The adapter emits `same_as: bayt:<id>` when the id
is Bayt's, as Sajjil was handled in Jordan Jobs. No silent deduplication.

**Also measured for BH the same day:** `jobs.mlsd.gov.bh` (the ministry's job site): rules and root
timed out (15:14–15:19 UTC), `blocked` with a dated re-read (#1970).

## Shipped 2026-12-09 (#1971): `kawader.py`

**The route** is the root, then each advert it links (`/en/bahrain/jobs/<slug>-<id>/`), read on
its own page. **`job-search` is never asked**: the adapter refuses it before consulting the rules,
and a test asserts this. The 9 adverts are what the operator chooses to show, so there is **no
count to compare**.

**The record** comes from the advert's JSON-LD `JobPosting`: title, employer
(`hiringOrganization.name`, «Confidential Company» when hidden), locality, and `validThrough` as
`closes`. An advert past its date is not emitted. **`description` is never emitted** (#75).

**A trap in the JSON-LD:** the site writes a backslash before an apostrophe, an escape JSON does
not have. On the first run, 6 of 9 adverts failed to parse. Only that sequence is repaired, and
only when its backslash is not itself escaped. A real specimen covers both directions.

**No `same_as` to Bayt.** The ids (1100…) look like Bayt's, but nothing read establishes it:
- the advert's canonical is Kawader's own;
- `identifier.value` is `<id>_en` with no issuer;
- `bayt.com` appears only in the copyright line and a tracking comment.

So no `same_as` is emitted, and the run line says why. Establishing it would need a Bayt page
naming the same id; Bayt is read in a tab only.

