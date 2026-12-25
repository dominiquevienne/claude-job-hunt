# Board adapter — Cake (`www.cake.me`, Taiwan and neighbours): a hiring platform — **`cake_me.py`: the public job list from its own payload, 22 a page, each advert with its own country**

<!-- verified: 2026-12-24 -->

<!-- hosts: www.cake.me -->
<!-- script: cake_me.py -->
<!-- countries: TW ID VN HK JP -->
<!-- terms-read: permitted-in-writing · https://www.cake.me/terms-of-service · 2026-12-24 -->
<!-- content: measured · **Q56 reading, 2026-12-24: `/jobs` (200, 08:05:49Z) and `?page=2` (200, 08:06:25Z), server-rendered, 22 adverts each in `__NEXT_DATA__`, 0 in common, 44 of 44 read: TW 28, ID 9, VN 5, HK 1, JP 1; `pagination` names 50 pages and 1100 entries, a ceiling (50 × 22), not a count** · 2026-12-24 -->
<!-- witness: none: the list states no count, only its search ceiling (1100 = 50 × 22) · 2026-12-24 -->

**What it is:** A hiring platform (formerly CakeResume), based in Taiwan. Its public job list is **regional**: on 2026-12-24 the first two pages held adverts from Taiwan, Indonesia, Vietnam, Hong Kong and Japan. Each record carries the country of the employer's page.

**`cake_me.py list [--pages N] [--limit N]`** reads `/jobs` (linked by `/`), then the list's own pager `/jobs?page=N`.
- The page is server-rendered (Next.js). Its `__NEXT_DATA__` holds the page's adverts in order, and a `pagination` object.
- **`total_entries` is a ceiling, not a count:** 1100 = 50 pages × 22 exactly. A run states it as the search's ceiling and never compares a total against it.
- A run stops at the first of: the last page `pagination` names, a page with no advert it had not read, or `--pages` (10 by default). It says which.

**The record** (from the list's payload; no advert page is opened):
- id (`<company>/<job>`), address, title, employer, the places in English, country (the employer page's);
- the salary (min, max, currency, period) as given, or null when only a currency is given (3 of 44 on 2026-12-24);
- job type, seniority, openings, and the day the advert last changed.

## Two texts of this publisher disagree

The terms (<https://www.cake.me/terms-of-service>, read 2026-12-10, read again 2026-12-24 at 08:05:15Z) forbid it:

> «Anti-crawler and No Automated Access: Without the Platform's written consent, you may not use any automated tools or processes (including but not limited to crawlers, bots, scrapers, batch downloaders, plugins, or high-volume API requests) to extract or monitor data from the Platform.»

They also forbid AI training on the data:

> «No AI Training: Without the Platform's written consent, you may not use any data from the Platform […] to train, fine-tune, validate, test, or enhance any machine learning, statistical, or language models […]»

A «Quota & Rate Limits» clause follows. No sum of money is named.

Allowed in writing: «# AI crawlers allowed on public content, but not on member profiles or resumes.»

That is the first line of `robots.txt` (read 2026-12-24 at 08:05:11Z, 694 bytes), followed by a `ClaudeBot` / `GPTBot` group.

**The reading:** the more permissive text applies, because it allows AI crawlers in words (owner, Q52, `shared/reading-terms.md`; the pilot's ruling of 2026-12-24 for this board). The board is not off by default. If that sentence goes from `robots.txt`, the terms apply again and the board is to be turned off. The adapter reads only the public list; nothing it emits is used to train a model.

**The rules and the name** (Q41):
- `ClaudeBot` and `GPTBot` share a group that refuses `/me/`, `/resumes/`, `/s--` and `/*.json`, with `Crawl-delay: 1`. The AI search bots have the same four refusals.
- Seven other AI crawlers are refused everywhere (CCBot, Bytespider, Amazonbot, meta-externalagent, …).
- `*` is empty. **`Claude-User` falls under it, the more permissive of our two names**: the guard is asked for it, and the request goes under it.
- **The AI group's intent is honoured anyway:** `/me/`, `/resumes/`, `/s--` and any `.json` are refused by the script before any request, and a test pins it. The pace is ours, 2 s, stricter than the group's 1 s.

**Traps:**
- **Cake hosts résumés and member profiles.** They are never read, and its sitemaps are not used.
- The cards in the markup and the payload carry the same adverts. The payload is the source; the markup's class names are generated and change.
- A filtered list (`?job_types=…`, `/jobs/for-…`) is never asked.

**Read** by `bin/fetch-body.py` as Claude-User: on 2026-12-10 (the home page), and on 2026-12-24 in the single Q56 reading. The pilot's lift was at 08:04:44Z, for 5 requests: rules, terms, `/`, `/jobs`, `?page=2` (08:06:25Z, the last). The script has never been run against the site.

**Ticket:** #2299 (adapter).

**Never:** an account, a CV, a résumé or member page (`/me/`, `/resumes/`, `/s--`), a `.json`, a job-seeker section, a contact.
