# Board adapter — ANPE Mali (`anpe-mali.org`, Mali): the public employment service — shipped as `anpemali.py` (#1928), **33 of 33 listed (2026-12-09)**, each closing at the earliest date it states

<!-- verified: 2026-12-09 -->

<!-- hosts: anpe-mali.org -->
<!-- script: anpemali.py -->
<!-- countries: ML -->
<!-- terms-read: none-found · https://anpe-mali.org/ · 2026-12-10 -->
<!-- content: measured · **33 adverts listed over 4 of 4 pages, equal to the 33 of its job sitemap; 33 emitted, 0 expired, 0 undated, 0 unreadable** — `anpemali.py jobs`, 2026-12-09 10:58:13–10:59:27Z; on **26 of 33 the deadline written in the advert is EARLIER than its `validThrough`** (e.g. 31.12.2026 against 08.01.2027), so the text is always read · 2026-12-09 -->
<!-- witness: the job sitemap `wp-sitemap-posts-job_listing-1.xml` (33 entries on 2026-12-09) · 2026-12-09 -->

**Mali's public employment service** («République du Mali · Service public de l'emploi»). The
address is cited by a SESRIC document. It wasn't on the Mali page, and no issue named it.

**Access, 2026-12-09, declared client:** `/robots.txt` 200 (10:55:57Z, 114 B): `Disallow:
/wp-admin/` only, no delay, `Sitemap: /wp-sitemap.xml`. `/` 200, and it links `/offres-demploi/`.

## Shipped 2026-12-09 — `anpemali.py` (#1928)

**The list is the page's own endpoint, read, not composed.** `/offres-demploi/` is WP Job
Manager rendered by script.
- Its config writes `ajax_url: /jm-ajax/%%endpoint%%/`.
- Its own `ajax-filters.js` fills the endpoint with `get_listings`, POSTs it, and reads
  `max_num_pages`. The page writes `data-per_page="10"`.
- The walk goes to `max_num_pages`. A short page before the last is a gap (exit 6).

**The deadline written in the text comes first.** The JobPosting's `validThrough` is the
platform's expiry; the employer's deadline is in the description («Date limite de candidature :
31 décembre 2026»).
- The description (`div.job_description` only, never a neighbour's date) is always read:
  `date limite`, `au plus tard` or `clôture`, in «31 décembre 2026» or «31/12/2026» form.
- The closing date is the EARLIEST of the field and the text, and both are carried.
- Live: the text was earlier on 26 adverts, later on 1, and absent on 5. **Reading the field
  alone would have kept 26 adverts up to a week or more past their deadline.**

**Live, 10:58:13–10:59:27Z:** 4 of 4 pages, **33 listed = the 33 of the job sitemap**, 33
emitted, 0 expired (the list already hides what the platform has expired), 0 undated, exit 0.
Title and employer filled on every row; place on 31 of 33.

**Not every item is a job.** The board lists, among its 33, a call for tenders (canteen
renovation), a consultancy for water works, a public notice on a supplier database, and two
requests for staff secondment. They are emitted as the board lists them.

**Linked, not measured:** the home page also links a separate platform, `domeanpe.ml` («DOME
ANPE»).

No advert body is carried, so no contact is carried.
