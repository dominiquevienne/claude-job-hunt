# Board adapter — hospital-jobs.ch (`www.hospital-jobs.ch`, Switzerland): hospital and psychiatry jobs — **477 emitted from the 490 newest adverts, the site states 738**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.hospital-jobs.ch -->
<!-- script: hospital_jobs_ch.py -->
<!-- countries: CH -->
<!-- terms-read: no-clause · https://www.hospital-jobs.ch/app/terms · 2026-12-10 -->
<!-- content: measured · **`hospital_jobs_ch.py list`, 2026-12-10 13:00 UTC, exit 0: 49 pages read, 490 distinct adverts, 477 emitted, 13 posted more than 60 days before; page 49 held only such adverts, so the 25 pages after it were not read** · 2026-12-10 -->
<!-- witness: the list states 738 adverts on 74 pages · 2026-12-10 -->

**What it is:** A Swiss board for hospitals, in no card and no issue before. Issue #2201.

**The route.** `/search?All`, then the pager it writes (`/search?PageID=N`). Each card gives the title, employer, place, canton, kind, department, start and posting date, so no advert is opened.

**`robots.txt` refuses `ClaudeBot` by name and leaves `Claude-User` to `*`.** The adapter asks as `Claude-User`. It also refuses `/search??`, with two question marks, which the site's own pager does not use.

**No closing date.** The board keeps adverts for months: its last page went back to June. An advert posted more than 60 days ago is counted and not emitted (`--max-age`). The list runs newest first, so the walk stops after a page on which everything is older; `--full` goes on to the end.

**Study places, apprenticeships and internships** (46 of the 477) are emitted with `training: true` and counted. The list shortens long titles with «...» (4 of 477).

**What the terms say.** Read on 2026-12-10 at `www.hospital-jobs.ch/app/terms`, in a tab: nothing about robots. The imprint forbids any use of its texts and material without written agreement («Jegliche Verwendung ohne vorherige schriftliche Zustimmung»). Read as a clause on copying, not on access: the row carries facts about the job and its address, never a text.
