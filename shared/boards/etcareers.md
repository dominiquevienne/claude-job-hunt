# Board adapter — ETcareers (`etcareers.com`, Ethiopia), a general board: **`etcareers.py` reads the newest adverts from its list and pager, 10 a page** — off by default, its terms refuse scraping

<!-- verified: 2026-12-23 -->

<!-- hosts: etcareers.com -->
<!-- script: etcareers.py -->
<!-- countries: ET -->
<!-- terms-read: forbids-automation · https://etcareers.com/terms-of-service · 2026-12-10 -->
<!-- terms: forbids-automation · § 7 · 2026-12-10 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script** (the board is off and the script was never run live): `/jobs` (2026-12-23 18:34Z) and `/jobs?page=2` (18:34:24Z) carry 10 cards each, none in common; the parser reads all 20 with title, employer, type, workplace, place and date · 2026-12-23 -->
<!-- witness: none on the page; the declared sitemap held 486 adverts on 2026-12-10 · 2026-12-23 -->

**Opened as an adapter on 2026-12-23 (issue #2297)** under the owner's Q48/Q51 of 2026-12-11 («no board closed without recourse»).

## Refused in writing by the publisher

The publisher refuses scraping in its terms of service, § 7:

> «Users agree not to: […] Scrape data or attempt to hack the platform»

<https://etcareers.com/terms-of-service>, read 2026-12-10. No penalty is stated and no clause names AI. No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.etcareers.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `etcareers.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the clause.

## The route (2026-12-23, three requests by `bin/fetch-body.py`, last at 18:34:24Z, under a pause lift from the pilot)

- **Rules:** `*` refuses account, apply and checkout paths, and **every filter or search query** (`?q=`, `?place=`, `?sort=`, `?type[]=`, `?city=`, `?company=` …). `/jobs` and `/jobs?page=N` are open. No `Crawl-delay`: 3 s of our own.
- **`/jobs`:** a Jobboardly site. 10 cards a page, newest first; the pager is written `/jobs?page=N`. No total on the page, no `JobPosting`.
- **A card:** the title (`<h3>`), the employer, a type badge (Full-time, Internship, Contract…), On-site / Remote / Hybrid, the place, and the day it was posted («December 23, 2026»).
- **Trap:** a card without a logo shows the employer's initial in a `<span>` before the title. It is never read as a field.

## The adapter

```
python3 skills/job-scan/scripts/etcareers.py list [--pages N] [--limit N]
```

- **Reads `/jobs` and the pages its pager links**, to `--pages` (default 10, 100 adverts; `0` = to the end, about 50 pages on the 2026-12-10 sitemap). Every run says the bound.
- **Never sends a filtered or search query**: the rules refuse them, and the address guard refuses anything but the list and `?page=N` before sending. The advert pages are never read.
- **The record:** `etcareers:<slug>`, the address, title, employer, place, type, workplace, posted.
- **Exits:** 2 no card read; 6 a page fails or a card does not read (named); 7 off by default, a refused rule or address; 8 unreadable rules.

## The measurement of 2026-12-10 (ab)

10 adverts on `/jobs` (200, 08:37:44 UTC), 10 others on page 2, and 486 in the declared sitemap; measured before the terms were read.

**Ticket:** #2297 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
