# Board adapter — Dealls (`dealls.com`, Indonesia): a board that also sells mentoring — **2 464 adverts in its sitemap; a run opens the 100 newest**

<!-- verified: 2026-12-10 -->

<!-- hosts: dealls.com -->
<!-- script: dealls.py -->
<!-- countries: ID -->
<!-- terms-read: personal-use · https://dealls.com/terms-and-condition · 2026-12-10 -->
<!-- content: measured · **`dealls.py list`, 2026-12-10 13:33 UTC, exit 0: the 100 newest opened of 2 464 adverts, 99 emitted, 1 closed** · 2026-12-10 -->
<!-- witness: the sitemap's 2 464; none of the 18 adverts of the home page was in it, so it is not complete · 2026-12-10 -->

**What it is:** An Indonesian board, in no card and no issue before. Issue #2171.

**The route.** `sitemap-dynamic.xml`, then the `JobPosting` of each advert. The `/en/loker/` addresses are the same adverts and are not read.

**The sitemap is written oldest first and carries no date.** Its first advert was posted on 2022-04-01, its last on 2026-12-09. So it is read from its end: the 99 adverts emitted were posted from 2026-12-03 to 2026-12-09.

**Closed adverts.** There is no closing date. An advert closed by its employer stays in the sitemap, says «Lowongan ini sudah ditutup» and loses its `JobPosting`: it is counted as closed. An advert posted more than 60 days ago is set aside, because some stay open for years.

**Internships** are emitted with `training: true` and counted. Mentors and courses share the site and are never read. **Never emitted:** the text.

**What the terms say.** Read on 2026-12-10 at `dealls.com/terms-and-condition`, dated 6 October 2026: nothing about robots. They forbid disclosing, selling or sharing the product's content without agreement. Read as a clause on redistribution: the row carries facts about the job and its address, never a text.
