# Board measurement — academics.de (`www.academics.de`, Germany): an academic board linked with Forschung & Lehre — **473 adverts stated, 50 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.academics.de -->
<!-- script: none -->
<!-- countries: DE -->
<!-- terms-read: forbids-automation · https://www.academics.de/robots.txt · 2026-12-10 -->
<!-- content: measured · **`/stellenanzeigen` (200, 07:23:40 UTC) states «473 Suchergebnisse»; pages 1 and 2 hold 50 adverts each, none repeated; the pager goes to 10. Its sitemap holds 2 838 job addresses, old adverts probably included** · 2026-12-10 -->
<!-- witness: the page's own 473, which fits 10 pages of 50 · 2026-12-10 -->

**What it is:** A German board for university and research posts.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The list is the denominator, not the sitemap** (2 838).
- Posts in Austria are in the list: read the country on the advert.
- The page's deadline and `validThrough` can differ by a week (15.01.2027 against 2027-01-08): keep the page's.
- Doctoral positions are mixed in: keep the flag.

**No script: the host forbids automated access in writing.** Its `robots.txt` (200, 702 bytes, read 2026-12-10
08:16:23Z) allows the list by its directives, then says in its own comments, outside any directive, so
`_robots` does not see it:

> «Legal notice: academics.de expressly reserves the right to use its content for commercial text and data
> mining (§ 44 b UrhG). The use of robots or other automated means to access academics.de or collect or mine
> data without the express permission of academics.de is strictly prohibited. […] If you would like to apply
> for permission to crawl academics.de, collect or use data, please email info@academics.de»

*The reading* (`shared/reading-terms.md`): the first sentence is a data-mining clause; the second forbids
automated access as such, and that one binds. One list page had been fetched in the same minute; nothing was
asked of the host after the notice was read. What would open it: the publisher's permission, or the owner's
decision for a browser route with a disclaimer, as on `trabajopolis.md` (#428).

**Ticket:** #2144 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
