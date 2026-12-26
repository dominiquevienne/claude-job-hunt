# Board adapter — Built In (`builtin.com`, United States, #2910): a national board of tech and startup jobs; `builtin.py` reads a declared sample of its list — **off by default, refused in writing by the publisher**

<!-- verified: 2026-12-26 -->

<!-- hosts: builtin.com -->
<!-- script: builtin.py -->
<!-- countries: US -->
<!-- terms-read: forbids-automation · https://builtin.com/legal/community-terms-of-use · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:01:51Z, 7 802 B, md5 16734f4cb9b9): `/` open to both our tokens, 14 sitemaps; `/jobs` permitted with `certain: True`, no `Crawl-delay`. `/jobs` (2026-12-26 02:51:50Z, 354 208 B, md5 7920aed6e24a): 21 job cards, `ItemList.numberOfItems` 21, pager links to pages 2–5 and 1000, no total stated; every place in the USA, a company on all 21, a salary on 18. The only list page fetched (Q56: one reading to build an adapter shipped off); **no adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — the page's own `ItemList.numberOfItems` (21) against the 21 cards read · 2026-12-26 -->
<!-- terms: forbids-automation · § 3 (f) · 2026-12-25 -->

## Refused in writing by the publisher

The publisher refuses automated access in its Community Terms of Use, § 3, item (f); the
sentence is in the list of what a user of the Site agrees not to do:

> «access, use or copy any portion of the Site or Services through the use of bots, spiders,
> scrapers, web crawlers, indexing agents, or other automated devices or mechanisms»

<https://builtin.com/legal/community-terms-of-use>, read 2026-12-25. No directive of
`robots.txt` repeats it, so `allowed()` cannot see it. The board is **off by default**: the
adapter sends nothing, not even for `robots.txt`, until the user writes
`boards.builtin.terms_acknowledged: true` in their own `config.yml` (#2273). The adapter was
built on one reading of the list, under the owner's Q56 (2026-12-14).

## What the script reads

`/jobs`, then `/jobs?page=N+1` only when the page links it, up to `--pages` (default 3). It is a
**declared sample**: the board states no total, and its pager runs to page 1000.

- **Each card becomes one record:** title, link `/job/<slug>/<id>` (the id is the ledger key),
  company (`employer`), workplace, place, salary as shown, seniority and the age as shown.
- **Places:** a card marked «N Locations» gives its places in a tooltip, which the adapter reads
  into `locations`. `country` is US only when every place is in the USA.
- The site's own summary of the job is not carried. An e-mail address or a telephone number in a
  title is withheld and declared.
- **Partial runs (exit 6):** a card with no title link, fewer cards than the page's own
  `numberOfItems`, or a linked page that fails. A first page with no card is a misreading.
