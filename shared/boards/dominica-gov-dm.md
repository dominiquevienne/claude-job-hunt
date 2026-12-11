# Board adapter — Government of Dominica Web Portal (`dominica.gov.dm`, Dominica): its «Vacancies» table, the vacancies whose own `Expires` has not passed; adapter `govdominica.py` (#753). Measured empty on 2026-09-21, four vacancies on 2026-12-08

<!-- verified: 2026-12-08 -->

<!-- hosts: dominica.gov.dm, www.dominica.gov.dm -->
<!-- script: govdominica.py -->
<!-- countries: DM -->
<!-- terms-read: personal-use · https://dominica.gov.dm/privacy-copyright-notices · 2026-12-10 -->
<!-- content: measured · **4 open vacancies emitted** — `govdominica.py jobs` on 2026-12-08 (after the 19:30:17Z measurement by `bin/fetch-body.py`) read the one list page `/vacancies` (rules certain, `Crawl-delay: 30`; one request a run): 4 rows, published 03–04.12.2026, `Expires` 15.01.2027 (2) and 18.01.2027 (2), 0 past, 0 unreadable; the RSS feed names the same 4 · 2026-12-08 -->
<!-- witness: the table's own columns «Title · Published · Expires» (`categorylist_header_date_expires`), and on 2026-09-21 the portal's own «There are no vacancies to display… deadlines have all expired» · 2026-12-08 -->
<!-- content-2026-09-21: measured · **2026-09-21: `dig @1.1.1.1` and `@8.8.8.8` answer NOERROR, 107.190.139.58, for `dominica.gov.dm` and `www.` (06:37 UTC); `/vacancies` 200 ×2 by the declared client (06:26:30, 06:27:01 UTC; 25 464 B, md5 moving between reads) — a Joomla category page titled «Vacancies - Government of Dominica Web Portal» whose body says «There are no vacancies to display at the moment because their respective deadlines have all expired. There are no articles in this category.»; `/vacancies?format=feed&type=rss` 200 ×2 (06:30:35, 06:31:06 UTC; 625 B) — a channel with `lastBuildDate` and no `<item>`; no JobPosting; rules read, `*` open on the path, `Crawl-delay: 30` — honoured by the two feed reads (31 s apart)** · 2026-09-21 -->
<!-- content-2026-09-18: indeterminate · **`/vacancies` — the client fails to resolve the name on two reads (08:06:06–08:06:12 UTC, `nodename nor servname provided, or not known`); `dig @1.1.1.1` and `dig @8.8.8.8` both answer `status: SERVFAIL` for `dominica.gov.dm` and `www.dominica.gov.dm` — two public resolvers, the same failure, and it is a server failure, not a name error: the zone exists and its servers do not answer; nothing read, rules not read (`_robots.allowed` → open, `certain: False`)** · 2026-09-18 -->
<!-- witness-2026-09-21: the portal's own sentence — «There are no vacancies to display at the moment because their respective deadlines have all expired» — and an RSS channel with zero items, both read twice · 2026-09-21 -->
<!-- route-2026-09-21: none · the host answers and states zero today — a route to nothing is not a coverage, and the zero is the portal's, read twice, not ours; #753 stays `blocked` with a new reason — the host answers, the portal states zero, and a script that renders nothing does not count (#404): the ticket waits for a published vacancy, next control 2026-09-28 · 2026-09-21 -->
<!-- route-2026-09-19: none · non faisable — décision du propriétaire du 18.09.2026, #753 · reason changed 2026-09-21 (the host answers, states zero) -->

**Found by the Dominica search of #615 (a country never searched),
measured 2026-09-18 08:06–08:11 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written
on #615: one search naming the Government portal and the private boards, no
composed host names. *A measurement, not an adapter.*

The Government portal is the public source the search engine names for public-sector vacancies (`/vacancies`); the country page cited a public employment service on 2026-09-03 and no card carried it until this one.

```
_robots.allowed('dominica.gov.dm', '/vacancies')   open, certain False (the rules file did not answer)
dig @1.1.1.1 dominica.gov.dm      SERVFAIL      dig @8.8.8.8 dominica.gov.dm      SERVFAIL
dig @1.1.1.1 www.dominica.gov.dm  SERVFAIL      dig @8.8.8.8 www.dominica.gov.dm  SERVFAIL
```

**A SERVFAIL is neither a refusal nor a permission, and it is not a missing delegation** — the zone's own servers failed today. Not «closed»: the next control is 2026-09-21 (a deferred task of the session that measured).

**Terms, read 2026-12-10.** The portal has two pages. `/disclaimer` holds no clause on access. `/privacy-copyright-notices`
says: «You may download, store in cache, display and copy material published on this web site only in their unaltered form and
solely for your personal and non-commercial use.» It also asks for written permission before any part of the site is
transmitted or distributed. Neither page names robots or automatic means. Reading: the clause restricts what is kept and
passed on, not the access; one person's own search is the personal use it allows.

## The control three days on — the zone answers, and the portal says «none today»

```
dig @1.1.1.1 / @8.8.8.8 dominica.gov.dm, www.   NOERROR — 107.190.139.58 (06:37 UTC)
GET https://dominica.gov.dm/vacancies                        200 ×2 (06:26:30, 06:27:01 UTC) — 25 464 B, Joomla; «There are no vacancies to display at the moment because their respective deadlines have all expired.»
GET https://dominica.gov.dm/vacancies?format=feed&type=rss   200 ×2 (06:30:35, 06:31:06 UTC) — 625 B, a channel, zero <item>
```

**The SERVFAIL of 2026-09-18 was the zone's servers; three days later they
answer and the page is served.** The board is a Joomla category of
vacancies with deadlines — the portal's own sentence says every one has
expired today, and its RSS feed has no item. That is the portal's zero,
read twice by two routes, not a reader's silence. The vacancies, when there
are some, will be Joomla articles in this category (`/vacancies/<id>-<slug>`
by convention, not observed today) and the feed's `<item>`s. Issue #753
stays `blocked`, its reason rewritten: not «the name does not resolve» but
«the portal states zero, and a script that renders nothing does not count»
(#404) — the event that lifts it is a vacancy published; next control
2026-09-28.

## 2026-12-08 — the event #753 waited for: four vacancies, and an adapter

```
_robots.allowed('dominica.gov.dm', '/vacancies')   open, certain True, Crawl-delay 30
GET https://dominica.gov.dm/vacancies                        200 (19:30:17Z) — 28 610 B, a table Title · Published · Expires, 4 rows
GET https://dominica.gov.dm/vacancies?format=feed&type=rss   200 — 4 <item>, the same 4 titles
```

**`govdominica.py jobs`** reads the one list page, one request a run, and emits each row whose
own `Expires` is today or later: title, address `/vacancies/<slug>`, `posted`, `closes`,
employer «Government of Dominica». The vacancy's page is not read; the list carries no contact.
The portal hides expired vacancies itself (its own sentence of 2026-09-21); a row past its
`Expires` is still never emitted. A table with no row is the portal's zero, said as such; a
page with neither the table nor that sentence is a misreading (exit 6). A pager link, if one
ever appears, is reported and not followed (exit 6). The slug form is
`/vacancies/<slug>`, not `/<id>-<slug>` as guessed on 2026-09-21.
