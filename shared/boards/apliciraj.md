# Board adapter — Apliciraj.mk (`apliciraj.mk`, North Macedonia): a national board — `apliciraj.py list`, **its whole active-ads list through the pager's own links, plus the premium box outside it: 31 distinct ads (28 + 3 premium) on 2 pages; no count stated**

<!-- verified: 2026-12-09 -->

<!-- hosts: apliciraj.mk, www.apliciraj.mk -->
<!-- script: apliciraj.py -->
<!-- countries: MK -->
<!-- terms-read: forbids-automation · https://apliciraj.mk/uslovi-na-upotreba/ · 2026-12-10 -->
<!-- content: measured · **`apliciraj.py list` read `/oglasi/` and `/oglasi/page/2/` on 2026-12-09 00:39:40–00:39:42 UTC: 31 rows, 31 distinct ads — 28 from the list, 3 from the premium box (`premium: true`), none of the 3 in the list** — title, employer, place and `posted` on all 31 (2026-11-23 to 2026-12-07); Скопје 24; no contact found · 2026-12-09 -->
<!-- witness: none stated — page 1 links page 2, page 2 links no page 3; the location facet's `data-count` (3 188 over 76 places) and `oglas-sitemap.xml` (808 URLs, none of the 28 listed) are not counts of the list, and neither is used as a denominator · 2026-12-09 -->
<!-- terms: forbids-automation · 0.2 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, 0.2:

> «Да користите било кој робот, пајак, или други автоматски уреди, процес, или средства за пристап кон Услугата за било која намена, вклучувајќи следење или копирање на сите материјали за Услугата.»

In English: you agree not to use any robot, spider or other automatic device, process or means to access the service for any purpose, monitoring or copying its material included.

<https://apliciraj.mk/uslovi-na-upotreba/>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.apliciraj.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `apliciraj.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Second national board read by script for North Macedonia's second-adapter level, after
`vrabotuvanje`; the public service is `av-gov-mk.md` (#1855, a page route pending a tab).
Measured 2026-12-09 00:34:09–00:36:25 UTC; issue #1856.** Named, with `najdirabota.com.mk`,
by a web search: **that host's TLS certificate is not valid for its name**
(`CERTIFICATE_VERIFY_FAILED`, hostname mismatch, 2026-12-09) — never bypassed, no other
form of the name guessed; it has no card.

```
rules        /robots.txt        253 B — `*` withholds /wp-json/ and /?rest_route=; no Crawl-delay
the list     /oglasi/           «Огласи за работа — Сите активни огласи…», section oglasi-regular,
                                18 `div.listing-box` cards; page 2 holds 10 and links no page 3
the sitemap  oglas-sitemap.xml  808 ad URLs, none of the 28 listed — an archive, not the route
```

**Read**: the `oglasi-regular` cards, **and the «Премиум Огласи за работа» box of the right
sidebar** — 3 real cards (title in an `h3`, the employer bare in `div.company-name`) that are
**not in the regular list**, repeated on every page: emitted once, with `premium: true`.
The sidebar's image banners (`a.gofollow`, 13 on page 1) point at the same `/oglas/` pages
and are never read. The next page only when the page links it. Each card: title, employer, places, and «N д.» (days) turned into `posted`;
another form is kept verbatim as `posted_label`. The id is the ad's `<company>/<slug>`.

**Not read**: ad pages, logos, banners. Title and employer are scrubbed of contacts.
