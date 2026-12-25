# Board adapter — GoodWork (`www.goodwork.ca`, Canada), environment, social and non-profit jobs: **`goodwork.py` emits the postings of every page of its list, volunteer posts and standing pages counted apart** — off by default, a comment of its `robots.txt` refuses automated aggregation

<!-- verified: 2026-12-23 -->

<!-- hosts: www.goodwork.ca -->
<!-- script: goodwork.py -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://www.goodwork.ca/robots.txt · 2026-12-23 -->
<!-- terms: forbids-automation · comment in robots.txt · 2026-12-23 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script** (the board is off and the script was never run live): `/jobs` (2026-12-23 17:49Z) states «Page 1 of 4 (50 of 188 postings)», `/jobs/2` «Page 2 of 4»; the parser reads the two pages saved: 100 rows, 93 postings, 3 volunteer posts, 4 standing pages, 0 repeated · 2026-12-23 -->
<!-- witness: the site's own 188 · 2026-12-23 -->

**Opened as an adapter on 2026-12-23 (issue #2221)** under the owner's Q48/Q51 of 2026-12-11 («no board closed without recourse»).

## Refused in writing by the publisher

The publisher refuses automated access in a comment of its `robots.txt`:

> «GoodWork does not authorize automated job aggregation.»

<https://www.goodwork.ca/robots.txt>, read 2026-12-10 and again 2026-12-23. No directive of `robots.txt` repeats it for us, so `allowed()` cannot see it.

Scope: the sentence is aimed at aggregation; the terms of use name no robot (<https://www.goodwork.ca/terms>, read 2026-12-10).

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.goodwork-ca.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `goodwork.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the clause.

## The route (2026-12-23, three requests by `bin/fetch-body.py`, last at 17:50:13Z, under a pause lift from the pilot)

- **Rules:** six named agents are refused everything (IndeedBot, IndeedShopBot, JoobleBot and three Jobrapido agents). The `User-agent: *` lines are commented out, so no group applies to us and `/jobs` is open. No `Crawl-delay`: 5 s of our own.
- **`/jobs`:** «Page 1 of 4 (50 of 188 postings)», 50 rows a page, its pager written `/jobs/2` … `/jobs/4`. It was 131 postings in 3 pages on 2026-12-10. No `JobPosting`.
- **The page says** that every posting shown is open and removed on its deadline. Each row's image carries «Status: Open/apply now. Date posted: Dec 21, 2026.»
- **A row:** `<a href="/<kind>/<slug>-<id>">title</a>, <free text: terms, employer, place>`. Three kinds:
  - `/jobs/…` postings;
  - `/volunteer/…` volunteer posts;
  - `/a/…` standing pages (an appeal, a group of summer camps, a farm partnership).
- **The free text has no fixed order** («full-time, Org, Toronto ON», «Org, Oshawa ON», «vol./board, Org, Guelph»).
- On the two pages read, the senior positions shown first are not repeated further down, and no row is on both pages.

## The adapter

```
python3 skills/job-scan/scripts/goodwork.py list [--limit N]
```

- **Reads `/jobs` and every page its pager links**, to the end (4 pages on 2026-12-23).
- **Emits the `/jobs/…` rows.** Counted apart, never emitted:
  - `/volunteer/…` rows, and `/jobs/…` rows whose own field says «vol.», «volunteer», «free/vol.» or «vol./board»;
  - `/a/…` standing pages;
  - rows not «Open»;
  - repeats.
- **Every run says** the pages and postings read against the site's own totals.
- **The record:** `goodwork:<id>`, the address, title, the free text whole as `details` (never split by a guess), posted.
- **The address guard** refuses anything but the list and its pager before sending; the advert pages are never read.
- **Exits:** 2 no row read; 6 a page fails, a row does not read (named in the note), or fewer postings than the site states; 7 off by default or a refused rule or address; 8 unreadable rules.

## The measurement of 2026-12-10 (ab)

`/jobs` (200, 08:15:34 UTC) stated «Page 1 of 3 (50 of 131 postings)»; `/jobs/2` gave other postings, none in common.

**Ticket:** #2221 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
