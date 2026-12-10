# Board adapter — rabota.kz (`rabota.kz`, Kazakhstan): an independent national board, not the HeadHunter network — shipped as `rabotakz.py`, **the whole list through its numbered pages, 7 474 vacancies emitted + 420 index entries without a record = the 7 894 the page states**

<!-- verified: 2026-12-08 -->

<!-- hosts: rabota.kz -->
<!-- script: rabotakz.py -->
<!-- countries: KZ -->
<!-- terms-read: no-clause · https://rabota.kz/pages/terms · 2026-12-10 -->
<!-- content: measured · **`rabotakz.py list` walked `/job/list?page=1..396` on 2026-12-08 20:43:22–21:00:43 UTC: 7 474 distinct vacancies emitted, no repeat, and 420 index entries carrying no record (`fromMongo: null`), counted and never emitted** — title, city, experience, `posted` and `updated` on all 7 474; employer on 7 462; pay floor on 6 477 (KZT 6 725, USD 87, RUB 33, EUR 23, none printed 606); expiry on 315; 63 cities, Алматы 3 818, Астана 1 692 · 2026-12-08 -->
<!-- witness: the list state's own `count` (7 894), compared with the rows emitted plus the index entries that carry no record — 7 474 + 420 = 7 894, read in full; page 395 brought 14 rows and page 396 none, twice, ten seconds apart · 2026-12-08 -->

**Kazakhstan's leading national board outside the HeadHunter network: the operator named
in its user agreement (`/pages/terms`, read 2026-12-08 20:11:22 UTC) is TOO
«E-solutions.kz», and no hh host appears in its pages. Second in the pilot's order for KZ:
`hh.md` is excluded (owner, 14.09) and every listing route of `enbek-kz.md`, the public
service, is refused in writing. Measured 2026-12-08 20:10–21:00 UTC; issue #1830.** The
data's address was read in the page's own server state before any tab; no tab was opened.

```
rules        rabota.kz/robots.txt              `*` ; Disallow /auth, /fav, /note, /my (the account) and the
                                               `?after=` / `&after=` cursor on /cv/* and /job/* ;
                                               Sitemap /sitemap/index.xml
the page     /job/list?page=N                  server-rendered; `window.ssrRelayCache` carries the
                                               `JobListPaginationQuery` entry: {count, items: [20]},
                                               sorted by `userTouchedAt` (the employer's last touch)
the pager    ?page=N, the links the page writes   ~395 pages; the refused `?after=` cursor is never used
the record   items[].fromMongo                 position, company, location, salary, experience,
                                               employment, createdAt, userTouchedAt, expiredAt
```

## The 420 entries without a record

The list comes from a search index: each item is `{_id, _score, highlight, fromMongo}`, and
`fromMongo` is the vacancy itself. On 2026-12-08, **420 of the 7 894 items carried
`fromMongo: null`** — an id and a score, no title, no employer, no date (3 of 20 on page
250; none on pages 1, 100, 350, 394). They are the board's state, not a failure of the
walk: the stated count includes them. `rabotakz.py` never emits them, counts them, and names
the pages they were on. What they are (withdrawn vacancies still indexed, most likely) is not
measured.

## The walk

The order is the employers' last touch, so the list can move while it is read. A page of
repeats only does not stop the walk (repeats are counted and printed). A page that comes
back EMPTY before the count is reached is read once more, ten seconds later, and the re-read
is printed; empty again, the walk stops and says where. On 2026-12-08 20:19 UTC page 45 came
back empty once and full when read again — the reason for the rule. Pages with fewer than 20
rows before the last are listed one by one. Exit 6 when the rows emitted plus the entries
without a record fall short of the count.

## What is never emitted

No vacancy page (`/job/list/<id>`) is opened, and `/cv/` is never touched. The description
(`description`, `descriptionRaw`), the duties the cards print (`skills`) and the employer's
cabinet data are never emitted. Title and employer are scrubbed of e-mail addresses and
telephone numbers: a Kazakh fixed number is written locally with **seven digits** after the
area code («272-34-56» in Almaty; ITU plan, 298 localities, 11 digits internationally), so
the scrub starts at seven. On the run of 2026-12-08, 10 fields lost a telephone number
(`withheld_fields: ["telephone"]`, `contacts_withheld: true`). Requests go through `_gated`,
one second apart.

## What the dates say

`posted` is `createdAt`: it goes back to 2017-05-19, because a vacancy the employer renews
keeps its first date and climbs the list by `updated` (`userTouchedAt`). Filter on
`updated` for what is current.
