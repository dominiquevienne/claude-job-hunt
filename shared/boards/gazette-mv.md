# Board adapter — Gazette of the Government of the Maldives (`gazette.gov.mv`, Maldives): the job notices every government office publishes itself — **13 803 pages of «ވަޒީފާގެ ފުރުޞަތު» (job opportunity) on 2026-12-19; `gazette_mv.py` reads its list newest first, ten notices a page, and never opens a notice**

<!-- verified: 2026-12-19 -->

<!-- hosts: gazette.gov.mv -->
<!-- script: gazette_mv.py -->
<!-- countries: MV -->
<!-- terms-read: none-found · https://gazette.gov.mv/about · 2026-12-19 -->
<!-- content: measured · **`gazette_mv.py list`, 2026-12-19 12:20:18–12:21:18 UTC, exit 0, 30 requests (the default `--pages 30`): 300 notices, 300 distinct, published 2026-12-08 to 2026-12-18 by 105 offices; 22 notices to the applicants set aside, 86 past their deadline, 0 that do not read; 192 emitted, every date read** · 2026-12-19 -->
<!-- witness: none — 300 is the number of notices read, not the size of the gazette; its pager names page 13 803 · 2026-12-19 -->

**No terms of use found**, 2026-12-19 at 12:15:53Z: the pages link no terms. `/about` (200) says the gazette is published by the President's Office to make laws, regulations, and the notices and press releases of government offices easy for the public to find, and that since 2017-01-15 each office publishes its own notices; it sets no condition on reading.

## The adapter

**The reading (2026-12-19, `code-europe`, #2487):**
- First, single requests: `robots.txt`, `/`, `/about`, `/iulaan`, `/iulaan?type=vazeefaa`, pages 400, 1 500 and 18 of that list (12:15:41–12:19:30Z).
- Then two runs of `gazette_mv.py list`. The first showed that a notice written in English labels its dates «Date:» and «Deadline:», so 12 of its 300 notices had no date; the second ran after the fix.

**The route.**
- **Rules:** `robots.txt` is 24 B, `User-agent: *` followed by an empty `Disallow:` (open, certain).
- **List:** the type «ވަޒީފާގެ ފުރުޞަތު» is `GET /iulaan?type=vazeefaa&page=N`, ten notices a page, newest first.
- **What each notice carries:**
  - the issuing office, with its slug in `office=`;
  - the title;
  - the id `/iulaan/<n>`;
  - «ތާރީޚު» (published);
  - most of the time, «ސުންގަޑި» (deadline).
- **Dates:** written in Dhivehi (`18 ޑިސެންބަރު 2026`), or in English on a notice written in English.
- **Depth:** page 400 was about three months old and page 1 500 about eleven.

**What the adapter does with it.**
- The key is the notice's id. The notice's page is not opened.
- **A notice to the applicants is not a post.** Titles carrying «ކުރިމަތިލި» (who applied) or «މަރުޙަލާ» (a stage of the selection) are counted and set aside: 22 of 300 on 2026-12-19.
- A notice past its deadline is not emitted. A notice without one is kept until it is more than `--max-age` days old.
- **Months:** January, September, October and December were seen in Dhivehi. The other months are taken from their usual spellings and compared folded (vowel signs dropped). A month the script does not know leaves the date empty and the row whole.
- The office's name goes in `employer`. `--query` matches Thaana since #2481.
- **The walk stops** at the first page whose every notice is older than `--max-age`, or after `--pages` (30). **On 2026-12-19, 30 pages held eleven days of notices**: a deeper first sweep needs a larger `--pages`.
- A first page without a notice is a misreading (exit 2). A later page that does not read ends the walk as partial (exit 6).

**Found by the coverage order of 27.09** (the Maldives had two adapters: `job-maldives.md`, `mycareer-mv.md`). It came from a search for the civil service's vacancies: the Civil Service Commission (`csc.gov.mv`) and the ministries (`health.gov.mv/en/jobs`) publish their notices on their own pages too, and the gazette carries them all in one list.
