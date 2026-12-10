# Board adapter — publicjobs.ch (`publicjobs.ch`, Switzerland): public-sector, hospital, school and social jobs — **1 750 adverts in its sitemap; a run opens the 100 newest**

<!-- verified: 2026-12-10 -->

<!-- hosts: publicjobs.ch, www.publicjobs.ch -->
<!-- script: publicjobs_ch.py -->
<!-- countries: CH -->
<!-- terms-read: no-clause · https://publicjobs.ch/ueber-uns/agbs · 2026-12-10 -->
<!-- content: measured · **`publicjobs_ch.py list`, 2026-12-10 13:02 UTC, exit 0: 100 emitted from the 100 newest of 1 750 adverts; 0 closed, 0 gone, 0 unread** · 2026-12-10 -->
<!-- witness: the site states 1 741 open jobs at 12:48 UTC, its sitemap held 1 750 at 12:51 UTC · 2026-12-10 -->

**What it is:** A Swiss board for public and non-profit employers, in no card and no issue before. The canton of Solothurn's employment office lists it. Issue #2198.

**The route.** `sitemap.xml`, declared by `robots.txt`, then the `JobPosting` of each advert. The list page carries 24 adverts and writes no pager.

**What a run costs.** An advert page weighs about 600 kB uncompressed. So a run opens the 100 newest and says how many it left. `--query "pflege"` opens only the adverts whose address carries the words (title, canton, field); it may be repeated. `--max-ads N` and `--full` open more.

**Dates.** The advert states both its posting and its closing date, and the closing date decides. The sitemap's `lastmod` is not a date: 1 750 addresses shared three days.

**Never emitted:** the person to apply to, with e-mail and telephone, which the page states in a structured field; the employer's e-mail; the street; the text. The row declares them in `withheld_fields`.

**What the terms say.** Read on 2026-12-10 at `publicjobs.ch/ueber-uns/agbs`: nothing about robots or automated reading. The operator says it tries to prevent «unautorisierte Verwertung» of its data by third parties: that is about reuse, and the row carries no advert text.
