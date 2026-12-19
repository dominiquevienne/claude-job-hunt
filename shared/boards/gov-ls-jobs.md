# Board adapter — Government of Lesotho, «Jobs» (`www.gov.ls`, Lesotho): the portal's list of the civil service's vacancy circulars, every ministry and the judiciary — **on 2026-12-19, 13 vacancy circulars on two pages, 4 published in the last 60 days; `gov_ls_jobs.py` emits one row a circular and downloads no PDF**

<!-- verified: 2026-12-19 -->

<!-- hosts: www.gov.ls -->
<!-- script: gov_ls_jobs.py -->
<!-- countries: LS -->
<!-- terms-read: none-found · https://www.gov.ls/ · 2026-12-19 -->
<!-- content: measured · **`gov_ls_jobs.py list`, 2026-12-19 13:15:56–13:16:43 UTC, exit 0: 2 pages, 20 entries, 7 not a post (consultancy calls, a form, a consultation, a bare corrigendum), 13 vacancy circulars, 9 of them older than 60 days, 8 circular pages opened for a date; 4 emitted (Health 12-18, MICSTI 12-07, Finance and the Prime Minister's Office 11-06)** · 2026-12-19 -->
<!-- witness: none — the list states no total; the pager names three pages · 2026-12-19 -->

**No terms of use found**, 2026-12-19 at 13:08:21Z: the portal's home page links no terms, privacy or disclaimer page (its one «policies» link is to national policy documents).

## The adapter

**The reading (2026-12-19, `code-europe`, #2496).** These were fetched once each, 13:08:12–13:15:41Z, then the adapter ran twice:
- `robots.txt`: 200, an empty body, so nothing is refused (certain).
- `/`, `/jobs/`, `/jobs/?cp=2`, and one circular's page.

**The route.** «Jobs» is a WP Download Manager package list: `/jobs/` then `/jobs/?cp=N`, ten entries a page, newest first. An entry is a link to the circular's page `/download/<slug>/` with its title; the PDF is behind a «Download» button. The circular's page carries «Create Date» and a `datePublished`.

**One row is one circular**, not one post. The posts and their deadlines are in the PDF, which is never downloaded. The key is the slug.

**The date** is read in the title when it carries one («… - 18/12/2026»). When it does not, the circular's own page is opened once for its `datePublished`, and only for a vacancy (8 openings on 2026-12-19).

**What is a post.** A title that names a vacancy, a post, a position, an advert, a recruitment or an internship, and is not an expression of interest (`EOI`, `REoI`).
- **The first filter missed three** («DPS ADVERT», «CIRCULAR NO.2 OF 2026 PS's ADVERT», «Corrigendum of DPS Position»). Page 2's ten titles were read one by one, and the filter was widened before shipping.
- **One title is written in mathematical bold letters** («𝐏𝐮𝐛𝐥𝐢𝐜 𝐈𝐧𝐯𝐢𝐭𝐞𝐝 …»). It is read through NFKC.

**The walk stops** at the last page the pager names, at the first page where every vacancy is older than `--max-age`, or after `--pages` (10). A first page without an entry is a misreading (exit 2). A later page that does not read ends the walk as partial (exit 6).

**Found by the coverage order of 27.09** (Lesotho: `finance-gov-ls.md`, one ministry's own page, and `lesothojobsearch.md`). This list is the whole civil service's. The search also named the Revenue Services' opportunities page (`rsl.org.ls`), a single employer, not fiched.
