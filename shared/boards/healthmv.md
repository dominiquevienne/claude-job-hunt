# Board adapter — Ministry of Health, Family and Welfare (`health.gov.mv/en/jobs`, Maldives): the ministry's own open posts — **`healthmv.py` walks the list of «active» notices newest first, four cards a page, keeps the cards whose deadline runs, and stops at a declared window: partial by design**

<!-- verified: 2026-12-22 -->

<!-- hosts: health.gov.mv -->
<!-- script: healthmv.py -->
<!-- countries: MV -->
<!-- terms-read: none-found · https://health.gov.mv/en · 2026-12-22 -->
<!-- content: measured · **`healthmv.py list`, 2026-12-22 11:17:00–11:17:10 UTC, exit 0, 6 pages of `?expiry_status=active` back to 2026-09-23 (90 days): 1 open post read, 23 cards without a running deadline set aside (interview results, screening and score sheets), 0 that do not read** · 2026-12-22 -->
<!-- witness: none — the list states no total; «active» also holds results and sheets that never expire (73 pages on 2026-12-22), so no count of open posts exists to compare with · 2026-12-22 -->

**No terms of use found**, 2026-12-22. The root (`/`, which redirects to `/dv`, 11:14:39Z) and `/en` (11:14:46Z) link no terms, only «Copyright © 2026 Ministry of Health, Family and Welfare». The rules (11:14:32Z) are `User-agent: *` / `Disallow:` (empty).

**Found by the coverage order of 22.12** (the Maldives had three adapters: the Gazette, Job-Maldives and MyCareer). The search results attest the host (`health.gov.mv/en/jobs?page=22` and others). `gazette-mv.md` already named this page as one the gazette carries. «Tous les boards méritent un adaptateur»: the ministry's own list is read too. Issue #2724.

## The list

`/en/jobs` is server-rendered, **four cards a page**, newest first. Each card is an `<a href=…>` with an unquoted address to `/en/jobs/<slug>`. Inside it:
- the day posted («17 December 2026»);
- the IUL reference («(IUL)23-HRD(LR)/23/2026/432»);
- for an open post, a stopwatch and the time left («21 hours from now»);
- the title.

The same list carries interview results, screening and score sheets and demand letters.

**What does not sort them** (2026-12-22):
- `?expiry_status=active` still holds 73 pages, because a result has no deadline and never expires.
- The form's `category` filter answered «No results found» for Full Time (11:15:47Z) and for Contract (11:16:03Z). Both options were selected, so the filter was read. Meanwhile the open «SENIOR HEALTH CARE QUALITY ASSURANCE OFFICER» was on the list.

**What does sort them:** the countdown. A card whose stopwatch says «… from now» is an open post. Every other card is set aside and counted.

## The adapter

```
python3 skills/job-scan/scripts/healthmv.py list [--limit N] [--days 90]
```

- **The walk:** `?expiry_status=active`, then `&page=N` while the page links the next one. It stops at the first page whose cards are all older than `--days` (90 by default). **Partial by design: a post published earlier and still open is not read.** The window is said on every run.
- **The record:** `title`, `url` (never opened), `ledger_id` `healthmv:<slug>`, `reference`, `posted`, and `closes_in`. `closes_in` is the time left as the card says it, read at the time of the run. No date is computed from it.
- **Exits:**
  - 2: the first page shows no card, or a page lacks the status filter.
  - 6: a card does not read, or the walk reached the 80-page bound before the window ended.
  - 7: a refused rule, or an address other than a page of this list.
  - 8: unreadable rules.
