# Board adapter — UNjobnet (`www.unjobnet.org`, worldwide): the vacancies of the UN system, development banks, EU agencies and international NGOs, filed by duty station — **4 963 stated on 2026-12-21; twelve countries run, 124 of 124 emitted**; adapter `unjobnet.py` (#2622)

<!-- verified: 2026-12-21 -->

<!-- hosts: www.unjobnet.org -->
<!-- script: unjobnet.py -->
<!-- countries: * -->
<!-- terms-read: permitted-in-writing · https://www.unjobnet.org/terms · 2026-12-21 -->
<!-- content: measured · **`unjobnet.py list --country <ISO2>`, 2026-12-21 01:34:23–01:35:23Z, exit 0 for each, under Claude-User — YE 37 of 37 (2 pages), CF 22 of 22 (2 pages), SO 19, LY 11, LR 10, DJ 6, BZ 6, GM 5, GW 3, CV 2, BS 2, CU 1: 124 emitted, each equal to the total its own page states, 0 expired, 0 unreadable; every record carries the flag of the country asked for.** 33 of the 124 have no closing date · 2026-12-21 -->
<!-- witness: each country page's own `pager.total`, against the distinct `JobID`s read · 2026-12-21 -->
<!-- route: http · 124 · 2026-12-21 -->

**What it is:** an aggregator of international-organisation vacancies — UN agencies, funds and programmes, development
banks, EU agencies, international NGOs and foundations — each filed under its duty station. «4,963 jobs» on `/jobs` at
01:32:03Z. Found by the pilote's coverage pass on the countries with one or two adapters (2026-12-21); the Eritrea search
had already read its country page on 2026-09-13 (#420). Issue #2622.

**A worldwide board that counts in no country** (owner, 2026-12-21, Q82: «Mondial»): UNjobnet, like every
aggregator of UN vacancies, is declared `countries: *`. It sits in the «world» rows and adds to no country's count.
`list --country <ISO2>` stays a sweep filter, and each record keeps the country of its duty station.

**Why it matters for a user:** in many small or crisis-affected countries the international organisations are among
the few employers that publish their vacancies at all. The twelve countries run first (BS BZ CF CU CV DJ GM GW LR LY
SO YE) are those of the coverage pass that the index shows today; Eritrea, Equatorial Guinea and Eswatini had no card on
2026-12-21. `unjobnet.py countries` says which countries have jobs on a given day.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 200, 963 B, 2026-12-21 01:31:31Z): `*` refuses `/jd/` (description PDFs), `/salaryscale/` and
  `/go/` (affiliate redirects) and nothing else. No crawl delay; the adapter waits 2 s between requests. A comment in the
  file reads «AI assistants are ALLOWED (2026-08-26)». The request goes out under **Claude-User**.
- **Terms** (`/terms`, 200, 50 211 B, 01:31:42Z), § 3 «Prohibited Use»: «use any robot, spider, scraper, crawler, or
  other automated means to access, monitor, copy, or extract data from the Service, except for public search engines
  operating within our published robots.txt directives and reasonable request rates». The page names no sum of money.

Allowed in writing: «AI assistants are ALLOWED (2026-08-26)»

**The reading:** the same publisher allows AI assistants in words in its `robots.txt`, and the more permissive text
applies (`shared/reading-terms.md`; the owner's Q52). The board is not off by default. If that sentence goes, the terms
apply again and the board is to be turned off.

## The route

`/countries` shows one card per country that has jobs: the link (`/countries/<slug>`), the flag (an ISO2 class,
`fflag-SO`), the name and «N jobs». `list --country SO` takes the link from the card whose flag is SO; a country without
a card is refused, and no path is composed. The country page embeds its list as JSON (`jobs: [...]`, 20 a page) and a
`pager` (`total`, `next`); `next` is followed as the page writes it. The run fails (exit 6) when the distinct jobs read
fall short of `total`. The index card's count can lag its page by one (Central African Republic: «23 jobs» on the index,
22 on its page at 01:35Z); the page's own total is the one checked.

## The record

`JobID`, the title, the organisation (long and short name), the places as written («Somalia,South Africa»), the ISO2
codes of every flag the job carries (a job can sit in several countries; `country` is the first), grade, level, type
(«Staff position», «Consultancy»…), schedule, posted date, closing date in UTC (`DeadlineUtc`; none for 33 of the 124),
remote, and the job page's address. **No job page is read**, and `/jd/` and `/go/` are never requested. A job the page
marks expired or gone is set aside and counted.
