# Board adapter — CharityVillage (`www.charityvillage.com`, Canada), non-profit jobs: **`charityvillage.py` emits the newest paid jobs of the 1 151 it states, the 615 unpaid volunteer posts taken out** — off by default, its terms refuse automated collection

<!-- verified: 2026-12-23 -->

<!-- hosts: www.charityvillage.com, charityvillage.com -->
<!-- script: charityvillage.py -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://www.charityvillage.com/terms-and-conditions · 2026-12-10 -->
<!-- terms: forbids-automation · the terms and conditions · 2026-12-10 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script** (the board is off and the script was never run live): `/jobs` (2026-12-23 17:48Z, 425 129 B) states «1,151 Jobs», 10 records a page in `__NEXT_DATA__`, `result_count` 1151; its employment-type facet counts 615 «Unpaid Volunteer Position», 11 «Request for Proposal», 1 «Internship» · 2026-12-23 -->
<!-- witness: the list's own `result_count` (1 151) and its facet's volunteer count (615) · 2026-12-23 -->

**Opened as an adapter on 2026-12-23 (issue #2218)** under the owner's Q48/Q51 of 2026-12-11 («no board closed without recourse»).

## Refused in writing by the publisher

The terms and conditions forbid users to:

> «use any data mining, robots, spiders or other similar data gathering or extraction methods»

<https://www.charityvillage.com/terms-and-conditions>, read 2026-12-10. No penalty is stated and no clause names AI. No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.charityvillage.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `charityvillage.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the clause.

## The route (2026-12-23, three requests by `bin/fetch-body.py`, 17:48Z, under a pause lift from the pilot)

- **Rules:** `*` allows `/`, refuses `/api/gmapi`, and asks `Crawl-delay: 10`. `/jobs` and `/job/` are open.
- **`/jobs`:** a Next.js page. `__NEXT_DATA__` → `props.pageProps.data.jobs` carries 10 records (id, title, organisation, `published`, `expiration`, `address`, remote options), `result_count`, and facets counting each employment type. The pager is written `/jobs?page=N`.
- **Order:** the «Top job» records come first, then the rest newest first.
- **The trap:** **615 of the 1 151 are unpaid volunteer posts**, and a list record does not carry its employment type. Only the advert's JobPosting does (`employmentType`, `datePosted`, `validThrough`; one advert read). `/jobs` links one filtered list, `/jobs/unpaid-volunteer-position`; its ids are what is taken out.
- The employment-type counts add up to 1 166 against 1 151: a post can carry two types.

## The adapter

```
python3 skills/job-scan/scripts/charityvillage.py list [--pages N] [--limit N]
```

- **Reads `/jobs` newest first to `--pages`** (default 15; `0` = to the end, about 180 pages with the volunteer list, some 30 minutes at the 10 s the rules ask). The oldest `published` read is the floor.
- **Reads the volunteer list the page links** until a page's newest non-pinned record is older than the floor, so every volunteer post at or after the floor is known.
- **Emits** `/jobs` minus the volunteer ids, minus the requests for proposal (a title that opens with «RFP» or «Request for Proposal»), minus the expired posts. **Each is counted apart, and every run says the bound against the stated total.**
- **The record:** `charityvillage:<id>`, the advert's address, title, organisation, place, posted, closes, remote options.
- **The address guard** refuses anything but the two lists on this host before sending; the advert pages are never read.
- **Exits:** 2 no record read; 6 a list page without its data, no volunteer list linked, or a volunteer list ended short of its own total (then nothing is emitted, since volunteers would pass); 7 off by default or a refused rule or address; 8 unreadable rules.

## The measurement of 2026-12-10 (ab)

`/jobs` (200, 08:18:42 UTC) stated «1,159 Jobs», 116 pages of 10; page 2 gave 10 others, none in common; the first file of its sitemap held 1 159 `/job/` addresses.

**Ticket:** #2218 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
