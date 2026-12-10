# Board adapter — Jobs.com.gh (`jobs.com.gh`, Ghana): shipped as `jobs_com_gh.py` — **the site's own public job route: 311 adverts emitted of the 311 it states, in 16 requests; the route drops most adverts on their closing day**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobs.com.gh, www.jobs.com.gh -->
<!-- script: jobs_com_gh.py -->
<!-- countries: GH -->
<!-- terms-read: personal-use · https://jobs.com.gh/terms-and-conditions/ · 2026-12-10 -->
<!-- content: measured · **`jobs_com_gh.py list` (default), 2026-12-10 08:17:33–08:18:07Z, exit 0: 16 pages, 311 distinct adverts, 311 emitted, 0 past their deadline, 0 unread** · 2026-12-10 -->
<!-- witness: the route's own `total_found`, 311 at 08:17Z (312 at 08:12Z) · 2026-12-10 -->

**What it is:** a Ghanaian job board, formerly GhanaCareers, on WordPress with the WP JobSearch plugin.

**The rules:** `robots.txt` names ClaudeBot and refuses it. Claude-User is not named and falls under `*`, which allows the route, its
`?page=N` included. It refuses `?job_page=`, `?ajax_filter=`, `?sort-by=` and `/search/`. We present ourselves as Claude-User.
2 s between requests.

**The route:** `https://jobs.com.gh/wp-json/ghanacareers/v1/jobs`, plain GET, no key. The site's pages link `/wp-json/`, and that index names
the route. **The index declares no argument for it.** The paging comes from the answer, which writes `page`, `per_page` (20),
`total_found` and `total_pages`: page 1 is read, then `?page=2` up to the stated `total_pages`. The owner's pilot authorised this
route on 2026-12-10. A 401, a 403 or an answer that asks for a value stops the run.

**The list can move under the walk.** At 08:16:34Z page 1 stated 312 and the walk read 311 distinct adverts: one had been withdrawn on
the way. A withdrawal shifts the rows and can hide another advert. So when the count differs, or the total moves, the route is
read once more, and the run exits 6 if it still differs.

**The date:** `deadline` decides; a past one is counted, never emitted. **The route drops most adverts on their closing day:** of the 21 adverts
closing on 2026-12-10 that the site's own lists showed at 08:00Z, it served 1 at 08:12Z. Apply before the last day. An advert
without a deadline is kept 60 days from `posted_date`; on 2026-12-10 there was none. 10 of the 311 have a deadline in 2028 or
later, up to 2050-12-10, emitted as written.

**Checked against the site's lists:** 168 adverts were both on the 64 list pages (08:00:41–08:03:02Z) and in the route (08:12:31–08:14Z), with
the same deadline on all 168. The 20 that only the lists showed all closed that day.

**The employer:** about half the adverts (152 of 311) are posted by the site's own accounts («Ghana Recruiter», «Ghana Employer», «Jobs.com GH
Recruiter», «Confidential»). `employer` is then null and `posted_by` names the account. The title often gives the real one
(«… at Techbridge University College»); it is not parsed out.

**The record:** id, title, URL, employer, `posted_by`, place, category, job type, posting date, closing date. **The two descriptions are never
emitted**: they hold names and e-mails. `url` is the route's `application_url`, the advert's page on this host; a row that
writes anything else there is not read and the run exits 6. An e-mail or a phone number typed into a title or a company would
be removed and declared in `withheld_fields`; none was on 2026-12-10.

**The lists' pager is not a route:** an `admin-ajax.php` POST with a nonce printed in the page, which then shows the refused `?job_page=`.

**Not established:** what «6157 Job Vacancies Today», printed on `/jobs-listing/`, counts. The route gives 311 and the lists show closed
adverts too.

**Never:** `/register/candidate/`, `/user-dashboard/`, `/cv-builder/`, any `admin-ajax.php` call, any `?job_page=` address.
