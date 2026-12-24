# Board adapter — Airswift (`www.airswift.com/jobs`, a recruiter for energy, mining and infrastructure, worldwide; exercised in Papua New Guinea): **`airswift.py` reads the server-rendered list, whole or through the site's own GET `location` filter, against the «Found N jobs on P pages» it states**

<!-- verified: 2026-12-23 -->

<!-- hosts: www.airswift.com -->
<!-- script: airswift.py -->
<!-- countries: PG -->
<!-- terms-read: none-found · https://www.airswift.com/ · 2026-12-23 -->
<!-- content: measured · **`airswift.py list --location "Papua New Guinea"`, 2026-12-23 11:48:11–11:48:12 UTC, exit 0: 6 jobs read on 1 page, the site states 6 — equal**, all in Port Moresby, published 18–19.11.2026; the whole list stated «Found 795 jobs on 33 pages» at 11:45:02Z · 2026-12-23 -->
<!-- witness: the count the page states, «Found N jobs on P pages» — 6 for Papua New Guinea, 795 for the whole list · 2026-12-23 -->

**Found by the coverage order of 23.12** for Papua New Guinea, through a search result (`airswift.com/candidates/png-jobs`). Issue #2783. **It counts in each country it exercises (#404), not as a worldwide board**: Q82 («Mondial») covers only the UN aggregators the owner named (the pilot's ruling, 2026-12-23). `countries:` names only what a live run read: PG.

## Rules and terms (2026-12-23)

- **Rules** (11:44:37Z, 666 B, Cloudflare): `User-agent: *`; only HubSpot preview, form-upload and thank-you paths are refused. `allowed()` is True and certain on `/jobs`. No `Crawl-delay`. A sitemap is declared.
- **Terms**, read before any list page, in their own calls: the root (11:44:42Z) links no terms of use. It links only `/privacy-cookie-policy` (11:44:47Z), which is about personal data; its one use of «automated» is about automated decision-making on candidates. No clause on automated access, copying or reuse: **`none-found`**, and that is not a permission.

## The list

`/jobs` is server-rendered: **24 cards a page**, the pager `?page_num=N`, and the page states its own count, «Found 795 jobs on 33 pages» (11:45:02Z). Each card (`article.c-card-job-item`) carries:
- the contract type («Permanent», «Contract»);
- the day published («23 Dec 2026»);
- the place, «City , Region , Country»;
- the title and `/jobs/<slug>-<numeric id>`;
- a short summary (not kept).

No `JobPosting` on the list.

## The filter, and the zero it cannot witness

The search form is a GET (Q88): `term`, `location` (free text), `verticals_discipline`, `sector`, `employment_type`, `date_published`.
- `?location=Papua+New+Guinea` (11:45:19Z): «Found 6 jobs on 1 page», all in Port Moresby. **The filter reduces** (795 → 6).
- Solomon Islands, Brunei, Fiji and Falkland (11:45:26–28Z): «Found 0» each.
- **`zzqxv notaplace` (11:46:46Z): «Found 0» too.** So a zero under `--location` does not show that a country has no job, and the run says so on every zero.

## The adapter

```
python3 skills/job-scan/scripts/airswift.py list [--location "Papua New Guinea"] [--pages 40] [--limit N]
```

- **The walk:** `/jobs` (or `?location=<place>`), then `page_num=2…` up to the last page the site states, or `--pages` (40 by default; a bound reached is said, exit 0). Read to the end, the distinct ads are held against the stated count.
- **The filter checked:** a card whose place does not contain the text asked is kept, counted and named. A filtered page where no card matches stops the run (exit 2): the filter did not filter.
- **The record:** `ledger_id` `airswift:<id>`, `url` (never opened), `title`, `place`, `country` (the last part of the place), `employment_type`, `posted`. `employer` is null and `agency` is Airswift: the cards name no client.
- **Exits:**
  - 2: no stated count, a stated count with no card, a filter that did not filter, or an HTTP error.
  - 6: a card that does not read, or fewer distinct ads than the site states.
  - 7: a refused rule, or an address other than a page of this list.
  - 8: unreadable rules.
- **Not exercised live:** `page_num` under a filter (Papua New Guinea fits on one page). The unfiltered list links `?page_num=2…5` (11:45:02Z).
