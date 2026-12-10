# Board adapter — Hiredly (`my.hiredly.com`, Malaysia): a private board — **6 813 adverts in its sitemap; a run opens 100**

<!-- verified: 2026-12-10 -->

<!-- hosts: my.hiredly.com -->
<!-- script: hiredly.py -->
<!-- countries: MY SG -->
<!-- terms-read: personal-use · https://my.hiredly.com/terms-and-conditions · 2026-12-10 -->
<!-- content: measured · **`hiredly.py list`, 2026-12-10 13:44 UTC, exit 0: 100 opened of 6 813 adverts, 100 emitted, 26 of them internships** · 2026-12-10 -->
<!-- witness: the sitemap's 6 813; no total was read on the site · 2026-12-10 -->

**What it is:** A Malaysian board. Issue #67 cites it in passing; it had no card. Issue #2173.

**The route.** `sitemap-jobs.xml`, then the `JobPosting` of each advert: posting and closing dates, pay, town. The list page is empty in the HTML.

**Closed adverts stay in the sitemap**, and its `lastmod` is only the time it was made. Two of seven adverts read across it had closed. The closing date on the page decides.

**Order.** The sitemap looks newest first, without saying so: its first 100 adverts were all posted on 2026-12-10, the last one read in June. It is read in its own order. `--query` opens only the adverts whose address carries the words (employer and title).

**`jobLocationType` holds a town**, not «TELECOMMUTE»: it is not read. The country is the advert's: 6 of the 100 were in Singapore, and one named a region (Sabah) as its country, which is left empty.

**Internships** are emitted with `training: true` and counted. **Never emitted:** the street, the text.

**What the terms say.** Read on 2026-12-10 at `my.hiredly.com/terms-and-conditions`, in a tab. Section 3 allows viewing a copy for personal, non-commercial use and forbids reproducing or distributing the content. The only clause on automated devices is about the videos. Read as a clause on copying: the row carries facts about the job and its address, never a text.
