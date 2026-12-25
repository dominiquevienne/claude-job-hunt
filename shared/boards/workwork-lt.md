# Board adapter — workwork.lt (`workwork.lt`, Lithuania): jobs in English — **`workwork_lt.py`, OFF BY DEFAULT: the list and its pager to the end, 50 adverts a page**

<!-- verified: 2026-12-23 -->

<!-- hosts: workwork.lt -->
<!-- script: workwork_lt.py -->
<!-- countries: LT -->
<!-- terms-read: forbids-automation · https://workwork.lt/terms-of-service · 2026-12-23 -->
<!-- terms: forbids-automation · user representations, (3) · 2026-12-23 -->
<!-- content: measured · **Q56 reading, 2026-12-23: the root `/` (200, 20:15:58Z) is the list, 50 adverts, and `/jobs?page=2` (200, 20:16:17Z) holds 50 others, 0 in common, linking `page=3`** · 2026-12-23 -->
<!-- witness: none: no total is stated; the two pages read hold 50 adverts each · 2026-12-23 -->

**What it is:** «Jobs in Lithuania for English speakers», a board run on the Jobboardly platform (the same as ETcareers, #2297). Mostly Vilnius and Kaunas, with a few remote posts.

**`workwork_lt.py list [--pages N] [--limit N]`** reads the root `/`, which is the list, then its own pager `/jobs?page=2`, `?page=3`… It stops at the first of: no link to the next page, a page with no card it had not read, or `--pages` (20 by default). **The site states no total.** Every run prints which one stopped it and how many it read.

**The record** (from the card; no advert page is opened):
- id (the slug, e.g. `business-systems-analyst-erp-crm-ea3af1d9`), address, title, employer;
- contract type (null when the card has no badge: 8 of the 100 read);
- workplace (On-site / Remote / Hybrid), place, and the salary as printed (78 of the 100 print one);
- the age as printed («2 days»): **the card gives no date**, and none is invented;
- country LT.

A card that lacks its title, employer, place or age is counted and makes the run partial (exit 6).

**The rules** (`robots.txt`, read 2026-12-23 20:15:50Z, 65 bytes): `User-agent: *`, `Allow: /`, a sitemap. Nothing is named. The script asks the guard for `claude-user` and sends under that name.

**Traps:**
- **An employer's initial before the title.** A card without a logo prints the employer's initial in a `<span>` before the title («B», «S»: 3 of the 100 read). It is never a field: spans are read after the title only. This is the trap ETcareers found on the same platform, and its test is carried over.
- The type badge is printed twice (once for wide screens, once for narrow); it is read once.
- The root, not `/jobs`, is page 1: `/jobs` alone was never read and is never asked.

## Refused in writing by the publisher

> «you will not access the Services through automated or non-human means, whether through a bot, script or otherwise»

<https://workwork.lt/terms-of-service>, «Last updated January 01, 2025»; read 2026-12-10, read again 2026-12-23 (20:15:54Z), unchanged. It is item (3) of the representations a user makes by using the Services.

Scope: one of the representations a user makes by using the Services; the list of prohibited activities also names any automated system, spider, robot, scraper or offline reader; no penalty is stated.

No sum of money is named and no clause names AI. The rules file says nothing of it, so `allowed()` cannot see it.

**Off by default** (owner, 2026-12-10, Q46; Q48). Until the user writes `boards.workwork-lt.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `workwork_lt.py` sends nothing to this site, not even for the rules; the warning quotes the clause above.

**Read** by `bin/fetch-body.py` as Claude-User: on 2026-12-10, and on 2026-12-23 in the single Q56 reading. The pilot's lift was at 20:15:36Z, for 5 requests, of which 4 were sent: rules, terms, the root, and `/jobs?page=2` (20:16:17Z, the last). The script has never been run against the site: it is off.

**Ticket:** #2296 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact, a filter (`salary_min`…) or search URL, `/jobs/new`, `tools.workwork.lt`.
