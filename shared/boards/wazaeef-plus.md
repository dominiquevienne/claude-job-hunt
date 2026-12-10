# Board measurement — Wazaeef Plus (`wazaeef.com`, Kuwait, Qatar, Oman): an Arabic board with country editions — **287 adverts stated for Kuwait, 239 for Oman, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: wazaeef.com -->
<!-- script: none -->
<!-- countries: KW QA OM -->
<!-- content: measured · **`/kw/jobs/` (200, 08:38:32 UTC) states 287 and gives 20, page 2 gives 20 others, none in common; `/om/` states 239; the sitemap holds 286 adverts for Kuwait, 238 for Oman and 742 for Qatar** · 2026-12-10 -->
<!-- witness: the site's 287 and 239 against 286 and 238 in its sitemap; for Qatar the sitemap alone · 2026-12-10 -->

**What it is:** An Arabic jobs site with six editions, in no card and no issue before. The Saudi, Emirati and Bahraini editions were not read.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Both adverts read carry «ربما تم شغل هذه الوظيفة» (this post may have been filled)** while still listed: count those apart, never print them as open.
- No date and no `JobPosting` on the adverts; the list says «2 months ago»; the sitemap gives one `lastmod` to all.
- It seems to republish employers' adverts: keep the original link as provenance. Salaries are estimates: say so or leave them out.

**Ticket:** #2236 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
