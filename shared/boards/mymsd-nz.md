# Board measurement — MyMSD Jobs (`new.my.msd.govt.nz`, New Zealand): the public employment service's job search — **read in a real tab on 2026-12-10, where the page sends its own requests: 72 adverts of one category, 12 at a time**; our client's own search request is refused (403) and is not retried

<!-- verified: 2026-12-10 -->

<!-- hosts: new.my.msd.govt.nz -->
<!-- script: none -->
<!-- countries: NZ -->
<!-- terms-read: no-clause · https://new.my.msd.govt.nz/en/jobs/legals.html · 2026-12-11 -->
<!-- content: measured · **72 distinct adverts of the category «Building & Trades», a declared sample, in a real tab on 2026-12-10 at 07:30:48 UTC: the category link of `/en/jobs.html` opens the results, «Showing 12 jobs», and «Load more jobs» clicked 5 times gives 24, 36, 48, 60 and 72 distinct `/en/jobs/vacancy/<id>` links; more were still offered.** No sign-in, no challenge shown; no total is stated · 2026-12-10 -->
<!-- witness: none — «Showing N jobs» counts what is displayed, not what exists · 2026-12-10 -->
<!-- route: browser · 72 · 2026-12-10 -->

**What it is:** the job search of the Ministry of Social Development, New Zealand's public employment
service, linked from Work and Income's «Find jobs» page as «MyMSD Jobs» (#1838).

**The rules:** `robots.txt` answers 404: there are none (2026-12-08, and the guard of 2026-12-10).

## The recipe

Open `/en/jobs.html`; click one of its ten categories; click «Load more jobs» until enough are shown or
the button goes away. Each card shows the title, category, permanent or casual, full or part time, the
hourly pay and the district. **At most 10 actions a session**, and stop at the first sign-in or challenge.
«Log In» and «track your applications» are never clicked. The sample of 2026-12-10 opened no advert.

## Why not our client

The results come from a request the page sends by script (`POST /bin/sep/vacancies/search`). Sent once by
our client on 2026-12-08, it answered 403. **The owner decided on 2026-12-10 (Q34): read it in a tab, where
the page sends its own requests.** Our client does not imitate the page's headers and sends no POST.

**Never:** a sign-in, an application, a contact.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the page was searched, then the copyright statement read.

Crown copyright, licensed for re-use under Creative Commons Attribution 3.0 New Zealand unless an item says otherwise:
copying and adapting are allowed with attribution. No robot is named. The board is still read in a tab only.
