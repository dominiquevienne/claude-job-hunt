# Board measurement — Jobbsafari (`jobbsafari.no`, Norway): a general board that also aggregates — **«12 784 ledige stillinger», 20 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobbsafari.no -->
<!-- script: none -->
<!-- countries: NO -->
<!-- terms-read: forbids-automation · https://jobbsafari.no/compliance/generelle-vilkar · 2026-12-10 -->
<!-- content: measured · **`/ledige-stillinger` (200, 07:26:47 UTC) states 12 784 openings; pages 1 and 2 hold 20 adverts each, none in common; the pager goes to 640** · 2026-12-10 -->
<!-- witness: the page's own 12 784, which fits 640 pages of 20 · 2026-12-10 -->

**What it is:** A Norwegian board run by Jobbland AS.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **It aggregates**: its adverts link out to Webcruiter, Jobbnorge and employers' sites. Keep the outgoing link as provenance and never sum it with FINN or NAV.
- Posts abroad are mixed in: one in Dubai led page 1.
- `JobPosting` with `datePosted` and `validThrough`. The sitemap holds facets only.

**No script: the terms of use forbid it.** `/compliance/generelle-vilkar` (200, read 2026-12-10 13:20:18 UTC),
under «Bruk av innhold»:

> «Brukeren kan ikke lagre, arkivere, skrape eller på annen måte systematisk kopiere innholdet i Tjenesten eller
> en vesentlig del av det, med mindre det er teknisk nødvendig for autorisert bruk av Tjenesten.»

(The user may not store, archive, scrape or otherwise systematically copy the content, or a substantial part of it,
unless that is technically necessary for authorised use.) «Bruker» is defined as every user, jobseekers included.
Plain links to single adverts are allowed. *The reading* (`shared/reading-terms.md`): the clause names scraping
itself, so it binds, though `robots.txt` leaves the list open. **The terms were read too late:** an adapter had been
written, and the list's 640 pages had been fetched the same morning (08:18 to 08:41 UTC). It was withdrawn before any
merge, and no advert is read since. Opening it needs the publisher's written consent or a decision by the owner of
this repository.

**A trap for whoever reads it one day:** on the adverts imported through NAV, `company` often holds the advert's
contact person, not the employer.

**Ticket:** #2149 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
