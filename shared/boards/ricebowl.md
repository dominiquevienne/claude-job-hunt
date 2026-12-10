# Board measurement — Ricebowl (`www.ricebowl.my`, Malaysia): a national board of the AJobThing group — **67 818 adverts in its sitemap against 374 032 stated by its list, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.ricebowl.my -->
<!-- script: none -->
<!-- countries: MY -->
<!-- terms-read: forbids-automation · https://www.ricebowl.my/terms-condition · 2026-12-10 -->
<!-- content: measured · **`rb_job1.xml` and `rb_job2.xml` hold 67 818 adverts; `/jobsearch/all-jobs` (200, 08:13:07 UTC) states «374,032 jobs results» and gives 30, `?page=2` gives 30 others, none in common** · 2026-12-10 -->
<!-- witness: the sitemap's 67 818, which holds the 60 listed; the stated 374 032 is five times more and is not explained · 2026-12-10 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 18:10Z: You must not: «Scrape, crawl, or systematically extract data from the Platform without our prior written consent». No script is shipped, and no request goes to this host (#2273).

**What it is:** A Malaysian board, in no card and no issue before. Sister of Maukerja, whose list met a challenge page on 2026-12-10.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The stated total is not the number of adverts**: never print it as a count.
- It shares adverts with Maukerja: 10 of 10 home-page ids were the same. Never sum the two.
- `JobPosting` gives `datePosted` and `validThrough`; 2 282 sitemap entries are older than 2026.
- It has a Singapore section: read the place on each advert.

**Ticket:** #2172 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
