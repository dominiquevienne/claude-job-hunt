# Board measurement — Wantedly (`www.wantedly.com`, Japan): `/projects` is a list of recruitment adverts — **«187,702件の募集», on plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.wantedly.com -->
<!-- script: none -->
<!-- countries: JP -->
<!-- terms-read: forbids-automation · https://service-terms.wantedly.com/user_terms/ja_JP · 2026-12-10 -->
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

**No script: the terms of use forbid what a sweep does with the adverts.** `service-terms.wantedly.com/user_terms/ja_JP`
(200, read 2026-12-10 13:27:56 UTC) lists two prohibited acts side by side:

> «本サービスまたはその一部のコンテンツを、機械学習モデルまたは AI モデルに取り込む行為»

(feeding the service or part of its content into a machine-learning or AI model), and crawling or scraping by an
automated system, «AI またはエージェント型 AI 等を含みます» (AI and agentic AI included), without prior consent, **except**
crawling «robots.txt ファイルに定める範囲においてのみ» (only within the range its `robots.txt` sets). *The reading*
(`shared/reading-terms.md`): the second clause would let the list be read, since `robots.txt` leaves it open. The first
has no exception, and scoring an advert is handing it to a model. A reading that gets round that is strained, so the
answer is the restrictive one. **The terms were read too late:** an adapter had been written and the list read for it; it was withdrawn before any
merge, and no advert is read since. Opening it needs the publisher's written consent or a decision by the owner of
this repository.

**Ticket:** #2095 (adapter).

**Never:** an account, messages, profiles, a person's name. The English and Singapore editions were not
measured.
