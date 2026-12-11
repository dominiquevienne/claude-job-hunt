# Board measurement — NextJobz (`nextjobz.com.bd`, Bangladesh): a national board — **1 521 live jobs stated, 1 440 in its sitemap, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: nextjobz.com.bd -->
<!-- script: none -->
<!-- countries: BD -->
<!-- terms-read: forbids-automation · https://nextjobz.com.bd/terms-of-use · 2026-12-11 -->
<!-- content: measured · **the home page states «1,521 Live Jobs»; `sitemap-job-details.xml` holds 1 440 adverts, `lastmod` from 2026-08-24 to 2026-12-10; `/jobs` (200, 08:13:08 UTC) carries none in its HTML** · 2026-12-10 -->
<!-- witness: the site's 1 521 against the sitemap's 1 440; the difference is not explained · 2026-12-10 -->

**What it is:** A Bangladeshi board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The list page says «No jobs found» in its HTML**: that is the empty shell, not a zero.
- **5 308 vacancies are posts, not adverts.**
- `JobPosting` gives `datePosted` and `validThrough`: judge what is open by it.
- Internships are mixed in: count them apart.

**Stopped on 2026-12-10: the terms of use.** Read that day at `https://nextjobz.com.bd/terms-of-use`, section 9. The user must not «Use automated scraping tools without written permission». Our reading (`shared/reading-terms.md`): the clause names automated means, so it binds the sweep itself. No adapter is delivered and nothing more is asked of this host until the project's owner decides.

**Ticket:** #2175 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
