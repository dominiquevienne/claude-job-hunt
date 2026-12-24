# Board adapter — Manatal career pages (`www.careers-page.com/<client>`, an ATS; exercised in Honduras): **`manatal.py` reads one client's jobs from the public GET route its career page calls, against the `count` the route states**

<!-- verified: 2026-12-23 -->

<!-- hosts: www.careers-page.com -->
<!-- script: manatal.py -->
<!-- countries: HN -->
<!-- terms-read: forbids-automation · https://www.manatal.com/terms-and-conditions · 2026-12-23 -->
<!-- terms-scope: vendor · Q63 · 2026-12-16 -->
<!-- content: measured · **`manatal.py list --client cohep`, 2026-12-23 12:22:40–12:25:39 UTC, exit 0: 1 785 jobs read on 90 pages, the client states 1 785 — equal**; `--client bedb` (Brunei) 12:25:39Z, exit 0, 0 stated, 0 read · 2026-12-23 -->
<!-- witness: the `count` of the client's route — 1 785 for `cohep`, 0 for `bedb` · 2026-12-23 -->

**Found during the coverage pass of 23.12** for Brunei, through a search result naming `careers-page.com/bedb/job/…` (Brunei Economic Development Board). `empleoconecta.md` already noted that COHEP's adverts live on `careers-page.com/cohep`. Issue #2785. **Counted in the countries it exercises (#404): HN.** BN joins `countries:` once a run reads a BEDB job; on 2026-12-23 BEDB stated 0.

**COHEP's list here is not EmpleoConecta's.** `empleoconecta.py` reads 646 WordPress posts on `empleoconecta.hn` (2026-12-10). This route states 1 785 jobs for the same council. The two overlap, and neither is a copy of the other: the ledger matches them by title only if the user enables both.

## Rules and terms (2026-12-23)

- **Rules:** `www.careers-page.com/robots.txt` answers **404** (12:17:06Z, CloudFront then gunicorn), so there are no rules, certain. No `Crawl-delay`.
- **Terms**, read before any list, in their own calls:
  - The root of `www.careers-page.com` (12:17:12Z) is Manatal's placeholder page. It links only `www.manatal.com`.
  - Manatal's root (12:17:21Z) links `/terms-and-conditions` and `/terms-of-service` (both 12:17:27Z).
  - The T&C, «Certain Uses Require Manatal Consent»: the customer or any user may not, without Manatal's prior express written consent, «Use the Manatal Services or any part or element thereof by means of programs that send them automatic enquiries or requests, unless such program has been made available by Manatal».
- **That is the vendor's clause (Q63, 2026-12-16):** the terms of an ATS vendor aim at its own sites, not at the public career pages it hosts for a client. So it is cited here and **does not switch the adapter off**. Each employer's own terms are read on its own domain before its first list.

## The route

The career page `/<client>` (12:17:46Z, 22 195 B) is client-side, built with Vue and axios. Its inline script sets `apiBaseURL` to `https://www.careers-page.com/api/v1.0/c/<clientSlug>/` and calls:

```
GET /api/v1.0/c/<client>/jobs/?page_size=50&page=N&ordering=-is_pinned_in_career_page,-last_published_at
```

- **The answer** is Django REST pagination, `{"count", "next", "previous", "results"}`.
- **Page size:** `cohep` returned **20 a page although 50 were asked**, hence 90 pages for 1 785.
- **Each result** carries `id`, `hash`, `position_name`, `description` (HTML), `location_display`, `city`, `state`, `country`, `address`, `zipcode`, `is_pinned_in_career_page` and `is_salary_visible`.
- **COHEP fills no place:** 0 of 1 785 rows have one.

## The adapter

```
python3 skills/job-scan/scripts/manatal.py list --client <slug> [--pages 120] [--limit N]
```

- **The walk:** page 1, 2, … while `next` is set. Read to the end, the distinct ads are held against `count`. A `--pages` bound reached with `next` still set is said, exit 0. An empty page with `next` set is a changed pager (exit 2).
- **The record:**
  - `ledger_id` `manatal:<client>:<id>`;
  - `url` `/<client>/job/<hash>` (never opened);
  - `title`;
  - `place` (`location_display`, else city, state, country) and `country`, when the client fills them;
  - `description_chars`: **the description's length only, its text is never written.**
- **Exits:**
  - 2: not JSON, not the paginated shape, an HTTP error, or a 404 on page 1 (no such client).
  - 6: a result without its id, hash or title, or fewer distinct ads than `count`.
  - 7: a refused rule, a client slug that is not one, or an address other than a page of this route.
  - 8: unreadable rules.
- **Not used:** the route's `country_new__in` / `city_new__in` / `organization__in` filters.
