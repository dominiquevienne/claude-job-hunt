# Board adapter — Randstad Canada (`www.randstad.ca`, Canada, #2906): the staffing agency's public job list, whose page carries its own search result as data; `randstad_bluex.py --site ca` reads every list page

<!-- verified: 2026-12-26 -->

<!-- hosts: www.randstad.ca -->
<!-- script: randstad_bluex.py -->
<!-- countries: CA -->
<!-- terms-read: personal-use · https://www.randstad.ca/terms-and-conditions/ · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:01:24Z, 1 157 B, md5 e736ecb8a455): `*` only, `/` open, refusing search parameters (`/*search=`), filter segments (`/*/km-`, `/*/sa-`, `/*/qt-`, …), `/*/apply/` and `/myrandstad/auth/`; `/jobs/` permitted with `certain: True`, no `Crawl-delay`, so the 2 s are ours. `/jobs/` (2026-12-26 01:30:18Z, 682 515 B, md5 941d335607e9): `window.__ROUTE_DATA__` with `hits.total` 3328 and 30 hits, each `_id` ending one of the 30 ad links on the page; a `seoPager` linking `/jobs/page-2/` onwards. The only list page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — the page's text «3328 jobs found for you» and `hits.total` 3328 on the same page; no run yet, so no emitted count · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Canada named it «à
construire», with no card and no issue. A staffing **agency** board, like `randstad.md`
(Switzerland, another platform generation): the client employer is never named.

## What the script reads

`/jobs/`, then `/jobs/page-N/` for as long as the page links the next one (at most 120 pages; 111
at 30 a page for the 3 328 stated on 2026-12-26), 2 s apart.

- **Each hit of `window.__ROUTE_DATA__` becomes one record:** the title (`JobInformation.Title`),
  the contract (`JobInformation.JobType`: «Contract», «Permanent»), the place
  (`JobLocation.City`, `Region`) and `posted` from `JobDates.DateCreated`.
- **`url`** is the ad link the list page carries for that `_id`, never one built from the slug.
- **`employer` is null and `agency` names the Randstad entity**: `JobIdentity.CompanyName` and
  `ClientInformation` named Randstad on all 30 hits measured. The description is never carried;
  an e-mail address or a telephone number in a title is withheld and declared.
- **Partial runs (exit 6):** the page cap reached with a next page still linked, a later list
  page that does not answer 200, a hit with no title or no link on the page, or a walk ending
  more than one page (30 ads) short of the total the site stated. A first page with no hit is a
  misreading, never an empty board.

## Terms of use

*Read 2026-12-25 17:11:48Z* on `/terms-and-conditions/`: «You may print off one copy, and may
download extracts, of any page(s) from our Site for your personal use», and «You must not use any
part of the content on our site for commercial purposes without obtaining a licence». The only
«automated means» named are the site's own cookies. No clause names automated access to the
site. The result is `personal-use`: a user reads for their own search, and every record names
its source.
