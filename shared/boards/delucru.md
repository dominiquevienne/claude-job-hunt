# Board adapter — Delucru.md («www.delucru.md», Moldova): a national generalist, **«14 430 Locuri de muncă» stated**; **its rules refuse every query string (`Disallow: /*?*`, `/*?page*`)** and no path-shaped pager exists, so `delucru.py` reads the NEWEST page only — a declared sample

<!-- verified: 2026-12-08 -->

<!-- hosts: www.delucru.md, delucru.md -->
<!-- script: delucru.py -->
<!-- countries: MD -->
<!-- terms-read: forbids-automation · https://www.delucru.md/terms-conditions · 2026-12-10 -->
<!-- content: measured · **2026-12-08 09:07:03Z: `delucru.py jobs` read page 1 of `/jobs` — 118 adverts, 0 unreadable, of the 14 430 the front states («Astăzi pe site»); every further page is `?page=N`, refused by the rules, and is not read. A DECLARED SAMPLE: the newest page (115 «Publicat azi», 3 «Ieri» at 09:06Z), 31 VIP.** Earlier, 2026-12-07: `/` 200 ×2, rules refusing every query string · 2026-12-08 -->
<!-- witness: the front states «14 436 Locuri de muncă» · 2026-12-07 -->
<!-- terms: forbids-automation · the section on the platform's security · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the section on the platform's security:

> «să utilizeze roboți, crawlere, scripturi, instrumente automate sau alte mijloace tehnice pentru colectarea, copierea, indexarea sau extragerea datelor fără acordul scris al operatorului»

In English: users are forbidden to use robots, crawlers, scripts, automated tools or other technical means to collect, copy, index or extract data without the operator's written agreement.

<https://www.delucru.md/terms-conditions>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.delucru.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `delucru.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement; the adapter followed on 2026-12-08 — see the last section.*

```
_robots.allowed('www.delucru.md', '/')   open, certain
GET https://www.delucru.md/              200 ×2 — «14 436 Locuri de muncă»
```

The refusal of `?page` is written: pagination by query string is closed to us.

## The adapter, 2026-12-08 (#1501) — the newest page, and why nothing else

Read once each with `bin/fetch-body.py`, the declared client, the guard first:

```
GET /robots.txt                 200  09:05:36Z — `*`: /*?*, /*?page*, /*type*, /jobs/form/, /api/ … refused
GET /                           200  09:05:37Z — 206 `/jobs/<facet>` links (cities, categories, companies)
GET /jobs/chisinau              200  09:05:46Z — pager `?page=2` … `?page=59` only
GET /jobs                       200  09:06:00Z — 118 cards, pager `?page=2` … `?page=79` only
_robots.allowed('www.delucru.md', '/jobs?page=2')   refused, certain
```

**No path-shaped pager exists**: every list, the facets included, pages by `?page=N`, which the
rules refuse in writing. That refusal is honoured, and **the list is never rebuilt from the first
pages of its 206 facets**: that would be a permutation of the same refused walk (the pilot's rule
for Liepin and ECyL, 2026-12-07/08). So `delucru.py jobs` reads page 1 of `/jobs` and says so on
every run, in every record's `listing_scope` and above its `RUN_CONTRACT`.

**What that page is**: newest first, 115 «Publicat azi» and 3 «Ieri» at 09:06Z, 31 with the VIP
badge. A run made late in the day sees that day's newest; it never sees the board.

Carried: title, the date the title attribute writes («poziție vacantă de la 08.12.2026»), place,
the salary AS WRITTEN (`650 EUR`, on 84 of 118), the employer the logo names, and the VIP badge.
Nothing behind `/jobs/form/` (refused) is read.

