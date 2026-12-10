# Board adapter — zentraljob.ch (`www.zentraljob.ch`, Switzerland): Central Switzerland's general board — **1 880 adverts in its sitemap; a run opens the 150 newest**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.zentraljob.ch -->
<!-- script: zentraljob.py -->
<!-- countries: CH -->
<!-- terms-read: personal-use · https://www.ostjob.ch/nutzungsbedingungen · 2026-12-10 -->
<!-- content: measured · **`zentraljob.py list`, 2026-12-10 13:02 UTC, exit 0: 150 opened of 1 880, 131 emitted, 19 gone (410)** · 2026-12-10 -->
<!-- witness: the site stated 1 878 jobs at 08:14 UTC, its sitemap held 1 880 at 12:48 UTC · 2026-12-10 -->

**What it is:** A regional Swiss board of CH Media, in no card and no issue before. Issue #2199.

**The route.** `sitemap-vacancies.xml`, then the `JobPosting` of each advert.

**An advert can be listed and gone.** The ten adverts of the list page were absent from the sitemap, and the two opened answered 410. Among the 150 newest addresses of the sitemap, 19 answered 410 too. The cause is not established. So every advert is opened before it is emitted; a 404 or a 410 is counted as gone and never emitted.

**Dates.** The posting date is always there, the closing date on 2 of 9 adverts sampled over the whole sitemap. Without one, an advert is kept 60 days. The sitemap's `lastmod` is not a date: 1 536 addresses of 1 880 carried the day it was read.

**What a run costs.** A page weighs about 170 kB: a run opens the 150 newest and says how many it left. `--query`, repeatable, opens only the adverts whose address carries the words; `--max-ads N` and `--full` open more.

**Apprenticeships and internships** are emitted with `training: true` and counted. **Never emitted:** the text.

**What the terms say.** The conditions for job seekers are the operator's common text, read on 2026-12-10 at `www.ostjob.ch/nutzungsbedingungen`, which the site shows in a frame. Nothing about robots. Section 6 reserves intellectual property and forbids republishing it: that is about publication, and the row carries no advert text.
