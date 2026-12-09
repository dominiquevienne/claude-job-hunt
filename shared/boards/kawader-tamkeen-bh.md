# Board measurement — Kawader (`kawader.tamkeen.bh`, Bahrain): Tamkeen's ICT jobs portal, **a Bayt white-label** — 9 adverts on the root served to the declared client with no challenge; `job-search` refused by its own rules; adapter to build (#1971)

<!-- verified: 2026-12-09 -->

<!-- hosts: kawader.tamkeen.bh -->
<!-- script: none -->
<!-- countries: BH -->
<!-- content: measured · **the root (200, 65 189 B, md5 748e29e446f1, 2026-12-09 15:14:31 UTC, Claude-User, no challenge marker) shows 9 adverts `/en/bahrain/jobs/<slug>-<id>/`; `allowed()` under `*` permits `/en/bahrain/jobs/` and the advert paths, refuses `/*/job-search/` and `/*/job-search-results/?`** · 2026-12-09 -->
<!-- witness: none — the 9 adverts on the root are what the operator shows, not a market; no stated total · 2026-12-09 -->

**What it is:** Tamkeen's portal for ICT jobs in Bahrain, «Jobs on Kawader portal». Tamkeen's
own pages name the host. The page carries `Copyright 2000-2026 Bayt.com, Inc.` and
`baytGlobalObj`, and its `robots.txt` follows Bayt's template: **it is a Bayt white-label**. It is
another host and another operator, under its own rules. The client is served with no challenge,
so **it does not depend on Q40** (pilot, 2026-12-09).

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
