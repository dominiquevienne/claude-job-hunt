# Board adapter — Rabota.md («www.rabota.md», Moldova): the country's largest board — shipped as `rabotamd.py`, **the newest 19 pages** of its list `/ro/jobs-moldova` — the depth its load balancer serves — against the «6486 joburi» it states (2026-12-08); **«ejobs.md» and «www.jobs.md» both redirect to it** (one board, three names); rules open with `Crawl-delay: 2`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.rabota.md, rabota.md, ejobs.md, www.jobs.md, jobs.md -->
<!-- script: rabotamd.py -->
<!-- countries: MD -->
<!-- terms-read: forbids-automation · https://www.rabota.md/ro/rules · 2026-12-10 -->
<!-- content: measured · **`/ro/jobs-moldova` states «6486 joburi», forty cards a page by `/page-N`; `rabotamd.py jobs` at 2 s read 678 distinct on 19 pages, then the load balancer (`awselb/2.0`) answered a 118-byte HTTP 403 on page 20, 2026-12-07 23:56:29–23:57:08Z.** Earlier the same day: **`https://www.rabota.md/` redirects to `/ro/`, 200 ×2 (856 518 B, md5 b03aec7e0fa8 / f8dee0127c34), nginx, title «Lucru în Moldova - 15 557 job|15 557 joburi|15 557 joburi în Chișinău pe site-ul de joburi — Rabota.md». `https://ejobs.md/` and `https://www.jobs.md/` land on the same `/ro/` page (856 518 B). Rules 531 B, `*` open on `/ro/`** · 2026-12-07 -->
<!-- witness: the title states «15 557 joburi» · 2026-12-07 -->
<!-- terms: forbids-automation · the section on unauthorised automated collection, a) · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the section on unauthorised automated collection, a):

> «Fără acordul prealabil scris al furnizorului de servicii, se interzice: a) colectarea masivă sau sistematică automatizată a datelor de pe platforma Rabota.md prin intermediul boților, parserelor, scripturilor, crawlerelor, sistemelor de inteligență artificială și al altor mijloace software sau tehnice, cu încălcarea punctului 2.11 din prezentele Termeni și Condiții»

In English: without the provider's prior written agreement, the mass or systematic automated collection of data from Rabota.md by bots, parsers, scripts, crawlers, artificial intelligence systems or other software or technical means, in breach of point 2.11 of these terms, is forbidden.

<https://www.rabota.md/ro/rules>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: the clause names AI systems, and letter b) forbids feeding them with data collected this way.

§ 2.11 forbids extracting a substantial part of the database, or parts of it repeatedly and systematically, without
written agreement. Letter b) of the same section also forbids feeding the data to AI systems. The other
domains of this card are the same publisher's.

**Off by default.** Until the user writes `boards.rabota-md.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `rabotamd.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. **For now the line changes nothing here: its terms also forbid feeding AI systems with the data, and the owner has not settled that clause.** What follows was measured before the
sentence was found (#2273).

**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.rabota.md', '/ro/')   open, certain
GET https://www.rabota.md/   200 ×2 via /ro/ — «15 557 joburi»
GET https://ejobs.md/        → www.rabota.md/ro/
GET https://www.jobs.md/     → www.rabota.md/ro/
```

## Shipped 2026-12-07 — `rabotamd.py` (#1500)

**The route.** `/ro/jobs-moldova` («Lucru în toată Moldova») states «**6486 joburi**» and pages by `/ro/jobs-moldova/page-N`, forty cards a page. The site's title advertises «15 557 joburi», a figure this list does not claim to hold: the witness is the list's own count. `/ro/ajax/*` is refused by the rules and is not used.

**The rate is not the one written.** The rules write `Crawl-delay: 2`; at 2 s the sweep read 19 pages (678 distinct, 74 promoted cards repeated across pages) and the 20th answered **HTTP 403, 118 bytes, `server: awselb/2.0`** (2026-12-07 23:57:08Z; the same page refused again at 23:57:47Z, recorded by `fetch-body.py`, body not kept, md5 `bad2e8579dcd`). **A second sweep at 6 s (2026-12-08 00:09:04–00:10:58Z) read the same 19 pages and the same 678 distinct, and `/page-20` answered the same 403: a DEPTH limit, not a rate.** The pace is the host's 2 s again; `jobs` reads the newest 19 pages (about 760 adverts, 678 distinct that night), never requests page 20, writes `listing_scope` on every record and ends PARTIAL (exit 6) against the stated 6 486. Reading the rest through the filters (cities, categories) would rebuild a list the host stops serving; it is not done without a decision.

**Each card**: the id (`data-vacancyId`, the ledger key), the address, the title, the employer by name, the place, and the excerpt. The excerpt is free text and goes through the e-mail and telephone scrub (8+ digits); **a salary («Salariu de la 15 000 - 20 000 lei», «ЗП от … нетто»), a span of years or of hours is kept**, because a first reading had withheld them. The card shows only a relative age («Actualizat: 54 minute în urmă»), which is not carried.

