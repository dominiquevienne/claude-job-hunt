# Board adapter — «Вакансии для хороших людей» (`vdhl.ru`, Russia), media, design, marketing and creative vacancies in Moscow and Saint Petersburg: **`vdhl.py` reads the vacancy posts on the home page and its pages `/page/N`, and nothing else**

<!-- verified: 2026-12-23 -->

<!-- hosts: vdhl.ru -->
<!-- script: vdhl.py -->
<!-- countries: RU -->
<!-- terms-read: none-found · https://vdhl.ru/about · 2026-12-23 -->
<!-- content: measured · **`vdhl.py list`, 2026-12-23 14:44:22–14:44:31 UTC, exit 0: 50 vacancies read on 5 pages (the default bound), posted 2026-11-09 to 2026-12-21, 13 of them freelance**; the site states no count, and the archive runs to some 470 pages · 2026-12-23 -->
<!-- witness: the newest post on the home page — `post-137289`, «Финансовый менеджер в благотворительный фонд «Онкологика».», 21.12.2026 · 2026-12-23 -->

**Found by the RU coverage pass of 23.12** (issue #2798), through a link in Lifehacker's list of Russian job sites (`lifehacker.ru/sajty-poiska-raboty/`). The site's own «О нас» says it was founded in 2014 and covers media, design, creative work, marketing, advertising, architecture, internet technologies and PR, in Moscow and Saint Petersburg. Employers pay to publish.

## Terms (2026-12-23)

No terms are linked from the root (14:10:02Z). The only document is `/about` (14:43:39Z, 1 238 characters of text). It describes the site and its paid publishing, and says nothing about automated access, copying or reuse: `none-found`.

## Rules, and why only the home page (2026-12-23)

`vdhl.ru/robots.txt` (14:38:07Z): `User-agent: *` refuses `/category/`, `/tag/`, `/archive/`, every query string (`/*?*`), the feeds and the WordPress internals. It leaves the posts, the home page and `/page/N` open, and declares a sitemap. No `Crawl-delay`; the run paces itself at 2 s.

**The reading of the pilot, 2026-12-23, applying existing doctrine rather than an owner's decision (also on #2798):**
- Our «holed Disallow» rule applies when a `Disallow` clearly designates a resource and misses it by prefix.
- Here nothing designates the home page or `/page/N`. The refused paths are the standard WordPress SEO set (taxonomies, archives, query strings, feeds), and the Yandex group gets the identical lines. That is duplicate-content control, not «no listings».
- **Conditions:**
  - read only `/` and `/page/N`, keeping only the `category-vacancy` articles;
  - never touch `/category/`, `/tag/`, `/archive/`, any `?` or the feeds;
  - a page bound instead of walking all ~470 pages by default.
- **The owner can overturn this reading.** If they do, the adapter stops and the board gets route none.

## The route

- **The home page** lists 11 posts, newest first: 10 vacancies and one article about job hunting (`category-oow`).
  - Each vacancy is an `<article class="… category-vacancy category-full|category-freelance …">` with:
    - an `<h1 class="entry-title">` link (the heading is often generic: «работа в нко»);
    - `span.date` (`21.12.2026`);
    - `span.salary` («собеседование» when none is given);
    - an excerpt whose **first paragraph names the position** («Финансовый менеджер в благотворительный фонд «Онкологика».»).
- **`<link rel="next">`** leads to `/page/2`, `/page/3`, … The script's address guard refuses any other path before sending, so `/category/…`, which `fetch-body` was refused on at 14:38Z, is never asked.

## The adapter

```
python3 skills/job-scan/scripts/vdhl.py list [--pages 5] [--limit N]
```

- **The walk:** the home page, then the `rel="next"` page only, up to `--pages` (default 5). The bound is said, exit 0.
- **The site states no count:** the run says what it read.
- **The record:**
  - id (`post-<n>`), address (never opened);
  - `title` = the first paragraph, or the heading when there is none, and `heading`;
  - day, salary as written, `freelance`.
  - The rest of the excerpt is not kept.
- **Exits:**
  - 2: an HTTP error, or a page with no post at all (a changed page or a challenge).
  - 6: a vacancy post without its id, address, day or title.
  - 7: a refused rule, or an address that is not the home page or one of its pages.
  - 8: unreadable rules.
