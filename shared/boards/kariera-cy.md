# Board adapter — Kariera (`kariera.com.cy`, Cyprus): a national job board on WordPress / JobMonster — `kariera_cy.py list`, **the ads of its own job list, page by page; never a description, never a CV**

<!-- verified: 2026-12-09 -->

<!-- hosts: kariera.com.cy, www.kariera.com.cy -->
<!-- script: kariera_cy.py -->
<!-- countries: CY -->
<!-- terms-read: no-clause · https://kariera.com.cy/terms-conditions/ · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **`kariera_cy.py list --pages 30` on 2026-12-09 08:46:05–08:46:30 UTC: 12 pages (page 13 answers 404), 118 distinct ads — the whole list — against the page's «Showing 1–10 of 234 jobs»; title, employer, type, places, posted and closing dates and category on 118 of 118; places Limassol 43, Nicosia 34, Paphos 32, «Cyprus» 20, Larnaca 13** — the list walked to its end; the stated 234 is not what the list holds · 2026-12-09 -->
<!-- witness: the page's «of N jobs» printed beside the pages read — never this run's denominator · 2026-12-09 -->

**Cyprus's fourth adapter, for the country's level 3. Measured 2026-12-09 08:44–08:46 UTC;
issue #1905.** The public service (`pes-cy.md`, #1903) is behind CY Login; Carierista
(`carierista.md`) answers an anti-bot. The address is the board's own; nothing was composed.

**The rules** (309 B): `*` refuses `/wp-admin/`, feeds, trackbacks, `*?s=*`, `/dev/` and the
theme's uploads; `/jobs/` and `/jobs/page/N/` are allowed. Declared sitemap `/sitemap.xml`.

**The count does not agree with itself.** The list says «of 234 jobs»; walking it to its end
gives 118 distinct ads, and the jobs sitemap (`wp-sitemap-posts-noo_job-1.xml`) also lists
118. The adapter prints the stated figure and never divides by it; what the other 116 are
(expired posts still counted, another status) was not measured.

**Not read:** the job sitemap is not the inventory; `wp-sitemap-posts-noo_resume-*` (CVs) and
`/member/` are never asked; the WordPress REST API does not expose `noo_job`.

**The record — an allow-list:** id (`post-<id>`), url (`data-url`), title and employer
(scrubbed of telephones and e-mail addresses), job type, locations (one to four), posted
(`time.entry-date[datetime]`, date only), closes (the English closing date as an ISO date;
null when it does not parse), category.

**Exit codes:** 2 — page 1 failed or carried no job card, after one re-read; 6 — a later page
failed (a 404 past the last page is the end, not a failure), or a card could not be read.
