# Board adapter — Jobnet (`jobnet.dk`, Denmark): the public employment service, shipped as `jobnet_dk.py` — **20 486 emitted from 21 002 distinct adverts read, the site states 21 002**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobnet.dk -->
<!-- script: jobnet_dk.py -->
<!-- countries: DK -->
<!-- terms-read: none-found · https://jobnet.dk/ · 2026-12-10 -->
<!-- content: measured · **`jobnet_dk.py list`, 2026-12-10 07:36:15–07:46:01Z, exit 0: 20 486 emitted from 21 002 distinct adverts on 293 pages; 516 set aside (no deadline, published more than 60 days before), 0 closed, 0 page unread.** A first walk the same morning (07:25:56–07:35:58Z, exit 6): 20 474 emitted from 20 990 read, 516 set aside, one page lost to an HTTP 500 · 2026-12-10 -->
<!-- witness: the list's own `totalJobAdCount`, 21 002 in this run · 2026-12-10 -->

**What it is:** the job list of the Danish public employment service (STAR): its own adverts and
those of other boards and employers' sites it relays. Not to be confused with Jobnet in Israel
(`jobnet-il.md`) or in Myanmar (`jobnet-mm.md`).

**The rules:** `jobnet.dk/robots.txt` answers 404, so no rule is written. The adapter still asks the
guard, and sends nothing but `GET /bff/FindJob/Search`, the address the search page itself calls.

**The header `X-CSRF: 1`.** Without it the address answers 401. It is the fixed, public anti-forgery
header the site's page sends for every anonymous visitor: not a key, not a token, not a challenge.
The project's owner ruled on 2026-12-10 (#1789) that the adapter may send it, under limits: this
host only, the list the page reads, a normal pace, and a stop if it no longer works. A 401, 403 or
429 stops the run at once; no other identity is tried.

**The ceiling — one list serves 10 000 adverts and says nothing.** At 100 a page, page 100 is full
and page 101 answers 200 with an empty list and the same total (2026-12-10 07:23Z). A total above
10 000 is therefore cut by the facets each run reads in its first answer:

1. the occupation areas (22 on 2026-12-10, the largest 2 998), which summed to 20 396 of 21 003;
2. the occupations still short of their stated count, 20 to a request. Every advert has one
   occupation, and those counts sum to the total.

`--query` and `--region` use the site's own search. A total of 10 000 or less is read as one list. A
full walk takes about ten minutes. The list moves while it is read, so a run can end a few adverts
short of the total; it says how many, and exits 6.

**The record:** title, occupation, employer, CVR number, place, municipality, postal code, country,
`posted`, `closes`, part time, kind, address.

- **`url`** is the employer's or source board's page when Jobnet marks the advert external
  (`external: true`), else `/find-job/<id>`, the address the site's page builds. An external advert
  can also be on the board it comes from; nothing is de-duplicated.
- **`country`** is the ISO code from the answer's own country facet. 20218 of the 20486
  emitted are in Denmark; 268 are in 30 other countries, Greenland first (101).
- **`closes`** is empty on about 9 % of the adverts. Those are kept for 60 days from publication
  (`--max-age`), then counted and not emitted.
- **`municipality`** is empty on about a third; `place` is then the postal district, when given.

**Never carried:** the advert's text, which can name people, and the street (`workPlaceAddress`),
declared in `withheld_fields`. **What can still slip through:** titles and employer names are
emitted as written. No e-mail or eight-digit phone number was found in them on 2026-12-10.
