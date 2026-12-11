# Board measurement — WorkInNonProfits.ca (`workinnonprofits.ca`, Canada): non-profit jobs — **216 stated and read in a real tab, 20 a page**

<!-- verified: 2026-12-10 -->

<!-- hosts: workinnonprofits.ca -->
<!-- script: none -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://workinnonprofits.ca/terms · 2026-12-10 -->
<!-- content: measured · **a real tab, 08:30:05 UTC: the search page's own button «find matching jobs» leads to `/jobs/list?page=1`, «216 matching jobs», 20 adverts and a numbered pager** · 2026-12-10 -->
<!-- witness: the site's own 216, the same on the search page and on the list · 2026-12-10 -->
<!-- route: browser · 216 · 2026-12-10 -->
<!-- terms: forbids-automation · the list of what the user agrees not to do, o) · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the list of what the user agrees not to do, o):

> «use automated means, including spiders, robots, crawlers, data mining tools, or the like to download data from the Service - unless expressly permitted by WorkInNonProfits.ca»

<https://workinnonprofits.ca/terms>, read 2026-12-10.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.workinnonprofits.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab workinnonprofits`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
as before, in the user's name. The refusal stands either way. What follows was measured before the sentence was found (#2273).

## What was measured

**What it is:** A Canadian non-profit board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**The recipe.** Open `/jobs/search`, choose the filters, click «find matching jobs», read the cards, follow the pager.

**Traps:**
- Over plain HTTP the list was not in the HTML read. The host declares a feed and a sitemap, not read: that may be a plainer route.
- **Volunteer jobs have their own search**: only the paid ones are read.
- Calls for proposals (RFP) and summer student posts are types of their own: count them apart.

**Ticket:** #2223 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
