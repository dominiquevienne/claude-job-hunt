# Board adapter — NTG Jobs (`jobs.nt.gov.au`, Australia): the jobs of the Northern Territory Public Sector — **235 jobs in one answer on 2026-12-20, 214 emitted, from 21 agencies**

<!-- verified: 2026-12-20 -->

<!-- hosts: jobs.nt.gov.au -->
<!-- script: nt_jobs.py -->
<!-- countries: AU -->
<!-- terms-read: personal-use · https://nt.gov.au/page/copyright-disclaimer-and-privacy · 2026-12-20 -->
<!-- content: measured · **`nt_jobs.py list`, 2026-12-20 11:18:54Z–11:19:13Z, exit 0: one search, 235 jobs in the answer; set aside 6 cancelled and 15 without a closing day posted more than 60 days ago; 214 jobs emitted, from 21 agencies (Department of Health 79); a salary range on 203** · 2026-12-20 -->
<!-- witness: none — the answer states no total; it is the list itself, every job at once · 2026-12-20 -->

**The Northern Territory Government's vacancy site**, run by its Department of Corporate and Digital Development. `nt.gov.au` sends job seekers to it. Added by issue #2564.

**Rules:** `jobs.nt.gov.au/robots.txt` (2026-12-20 10:56:28Z): `User-agent: *` refuses `/services/` and `/Home/DownloadAttachment`. `/Home/Search` is allowed.

**Terms:** the site links no terms of its own. Its footer links `nt.gov.au/law/rights/privacy-your-rights`, whose footer links «Copyright, disclaimer and privacy», `https://nt.gov.au/page/copyright-disclaimer-and-privacy`. `nt.gov.au` answers our client with a Cloudflare challenge (403, 11:17:14Z). Both pages were read in a tab without a challenge (11:17:28Z and 11:17:36Z, Q40). No part may be «reproduced or reused for any purpose whatsoever», apart from fair dealing for private study, research, criticism or review. There is no clause on robots, scraping or automation. Class: `personal-use`.

## The adapter

- **The route is the search page's own request.** `/` redirects to `/Home/Search`, a Knockout page whose script (`/bundles/HomeSearchTS`) runs the search with `POST /Home/Search`. The body is the page's model as JSON, every field `null`, or `Keyword` set to the words. **No token is sent**: the page holds a `__RequestVerificationToken`, but only in its job-alert form. It is a public POST (Q60).
- **One answer holds every job**: `{"success": true, "data": [...]}`, 235 jobs on 2026-12-20 (855 kB). There is no page to turn and no count beside the list. `--query` sends one search per query.
- **The record:** title, agency, section (in `tags`), vacancy type, locations, posted day (`dateAdded`, taken as a Darwin day) and closing day (`closingDate`, «29/06/2028»).
  - **Salary:** the range the site writes in brackets after the package («Remuneration Package $113,663 - $161,130 (including salary $96,180 - $136,997)»). The package includes superannuation and is never emitted.
  - **Set aside:** a **cancelled** job (`isCanceled`, 6). A «Register of Interest» (16) has no closing day and is tagged `register of interest`; `--max-age` (60) sets aside the 15 posted earlier.
- **Never:** the contact officer (`contactPerson`: a name, a phone and an e-mail). It leaves only as `withheld_fields` (`contact:name`, `contact:phone`, `contact:email`) with `contacts_withheld`. The description leaves as its length. No job page is opened; the address is `/Home/JobDetails?rtfId=<id>`, as the page's own «Email to a friend» writes it.

**Tests**: `tests/test_nt_jobs.py`, offline.
