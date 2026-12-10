# Board measurement — Wantedly (`www.wantedly.com`, Japan): `/projects` is a list of recruitment adverts — **«187,702件の募集», on plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.wantedly.com -->
<!-- script: none -->
<!-- countries: JP -->
<!-- content: measured · **`/projects` (200, 03:10:59 UTC, `bin/fetch-body.py`) lists 10 adverts a page under «187,702件の募集を掲載中», with a written pager; sorted by recency, pages 1 and 2 are in descending date order and share 0 ids. The total counts adverts posted, not adverts proven open** · 2026-12-10 -->
<!-- witness: the site's own total, which moves between pages: 187 702, then 189 370 and 191 376 on the recency sort · 2026-12-10 -->

**This card was wrong until 2026-12-10.** On 2026-09-12 it said «not a board», from the site's description of
itself as a business social network, and said `/projects` had not been walked. Walked, it is a list of
recruitment adverts, each with a post, a company and an employment type.

**The list:** robots `User-agent: *`, no rule on `/projects`, its pager or its adverts. The site's
«新着» button, pressed once in a tab, leads to `/projects?new=true&page=1&order=recent`; that address then
answers plain HTTP.

**An advert** carries a `JobPosting`: title, company, `datePosted`, employment type, country. The one read
has no closing date, and the list holds adverts published in 2024. Sweep by recency with a declared
window.

**Traps:**
- The default sort is a recommendation and repeats ids from page to page.
- Employment types are mixed: mid-career, new graduates, side jobs, freelance, part-time, internships.
  Internships are counted apart.
- **An advert names team members. They are never emitted.**
- `/projects/*/show_supplement.js` is refused in writing. The GraphQL gateway is not used.
- `/projects.xml`, linked in September, answered 404.

**Ticket:** #2095 (adapter).

**Never:** an account, messages, profiles, a person's name. The English and Singapore editions were not
measured.
