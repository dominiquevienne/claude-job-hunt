# Board measurement — Lako do posla (`www.lakodoposla.com`, Serbia): a national portal — **138 adverts stated and paged in a real tab, 21 a page, each with its two dates**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.lakodoposla.com -->
<!-- script: none -->
<!-- countries: RS -->
<!-- content: measured · **a real tab, 2026-12-10 08:26:56 UTC: `/oglasi/` states «138 rezultata vaše pretrage»; page 1 and `?page=2`, the page's own pager, hold 21 adverts each, none in common; each card carries the opening and the closing date. The sitemap holds 137 adverts** · 2026-12-10 -->
<!-- content: indeterminate · **`/oglasi/` (200, 24 178 B, 08:20:35 UTC) and `/poslovi/beograd` carry 0 adverts; an advert page is titled «LDP - undefined - undefined»; the sitemap holds 667 addresses, of which 137 have the shape of an advert** · 2026-12-10 -->
<!-- witness: none — no advert was read · 2026-12-10 -->
<!-- route: browser · 138 · 2026-12-10 -->

**What it is:** A Serbian portal named by the press (N1), in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- **The pages are shells**: title, employer and dates are filled by script.
- The next measure is one real tab: does the list display, without a sign-in or a visible challenge?

## The tab of 2026-12-10

**The recipe.** Open `/oglasi/`, read the cards, follow the numbered pager. No sign-in and no challenge.
Over plain HTTP the pages stay shells, so the tab is the route.

**Ticket:** #2189 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
