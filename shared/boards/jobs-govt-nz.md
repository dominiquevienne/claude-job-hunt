# Board adapter — NZ Government Jobs (`jobs.govt.nz`, New Zealand): the public service's job board — shipped as `jobsgovtnz.py`, **its server-rendered results and its own pager form, 1 366 vacancies read against the 1 366 it states**

<!-- verified: 2026-12-08 -->

<!-- hosts: jobs.govt.nz -->
<!-- script: jobsgovtnz.py -->
<!-- countries: NZ -->
<!-- terms-read: no-clause · https://jobs.govt.nz/portal/copyright.html · 2026-12-10 -->
<!-- content: measured · **`jobsgovtnz.py list` read the results and 68 further sets through the page's own form on 2026-12-08 21:38:53–21:44:58 UTC: 1 366 distinct vacancies, no repeat** — title, agency, place, contract, date listed and closing date on all 1 366; pay on 210 (the other rows print `<MIN_SAL_PA>` placeholders); 58 agencies, Health New Zealand – Te Whatu Ora first (Lakes 124, Southern 120, Auckland 109); 63 places, Auckland 296 · 2026-12-08 -->
<!-- witness: the page's own «Results 1 to 20 of N», compared with the distinct rows read — 1 366 of 1 366, read in full (a first run at 21:30:35–21:36:44 read 1 364 of 1 364 with one repeat: the list moved by one row under the walk) · 2026-12-08 -->

**New Zealand's public service job board, run for Te Kawa Mataaho (the Public Service
Commission) on the «jobtools» recruitment software. Second in the pilot's order for NZ: the
public employment service, MyMSD Jobs (#1838), answers our client 403 and waits on the
owner's decision. Measured 2026-12-08 21:20–21:45 UTC; issue #1839.** The data's address
was read in the page before any tab; no tab was opened.

```
rules        jobs.govt.nz/robots.txt           `*` refuses only /jobtools/ print, e-mail and login tools
                                               and a LinkedIn callback; no Sitemap
the page     /jobtools/jncustomsearch.searchResults?in_organid=16563&in_jobDate=All
                                               the «Find a job» link of the home page; server-rendered:
                                               «Results 1 to 20 of N», a table of 20 rows
the pager    POST /jobtools/jncustomsearch.searchAction
                                               the page's own `resultsform`: its hidden fields, `in_pg`
                                               20, 40, … and `in_nav=next_set`, as its page links set them
the row      title and link, «at <agency>», salary spans, contract (the row's `highlight`
             class), location, date listed, closing date
```

## The walk

The pager is a form, not a link: `jobsgovtnz.py` sends exactly the fields the page writes,
with our own identity and no header of the page's. It stops when the distinct rows reach
the stated N. A set of repeats only does not stop it; a set that comes back EMPTY before N
is read once more, ten seconds later, and the re-read is printed — empty again, the walk
stops and says where. Exit 6 when fewer than N are read.

## What is never emitted

No vacancy page is opened — neither `jncustomsearch.viewFullSingle?…` nor `/jobs/<place>/<ref>`,
the two link forms the rows carry (1 011 and 355 on the final run); the link is the
record's identity. Title and agency are scrubbed of e-mail addresses and telephone numbers.
A New Zealand fixed number is a one-digit area code and a **seven-digit** subscriber number
(ITU plan T02020000990003, communication of 18.XI.2025: geographic N(S)N of 8 digits),
written locally as «385 5999» — so the scrub takes a bare seven-digit number too. **A
training-year range is not a number**: «Surgery Registrars - 2027-2028 - Wellington Region»
lost its years to the scrub on the first run and keeps them now (two years 19xx/20xx, the
second 0 to 5 after the first; a number beside them is still withheld). No contact was found
on the final run.

## What the dates say

`posted` is the date the row lists; the oldest goes back to 2024-06-05 (an open-ended
pool). `closes` is on every row: filter on it for what is still open.
