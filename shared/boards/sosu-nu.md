# Board adapter — SOSU.nu (`sosu.nu`, Denmark): shipped as `jobbank_dk.py` — **1 950 care jobs stated, 1 950 read, 1 697 emitted, 350 of them also on Akademikernes Jobbank**

<!-- verified: 2026-12-10 -->

<!-- hosts: sosu.nu -->
<!-- script: jobbank_dk.py -->
<!-- countries: DK -->
<!-- terms-read: no-clause · https://sosu.nu/page/1133/salg-og-handelsbetingelser/ · 2026-12-10 -->
<!-- content: measured · **`jobbank_dk.py list --board sosu`, 2026-12-10 13:46:26–13:47:56Z, exit 0: 39 pages of 39, 1 950 distinct adverts, 1 697 emitted, 132 trainee places set aside, 121 with no deadline and older than 60 days, 0 closed, 0 unread** · 2026-12-10 -->
<!-- witness: the board's own sitemap, `/sitemap/xml/jobs/`, read in the same run: 1 950 ids, all met on the list · 2026-12-10 -->
<!-- overlap: akademikernes-jobbank.md · 371 adverts shared, the same id naming the same advert: both sitemaps 2026-12-10, 11 351 and 1 950 ids; 369 read as cards on both sides, title, employer and dates equal 369 of 369 · 2026-12-10 -->

**What it is:** the Danish board for care workers (SOSU: social and health care), run by Move On Career ApS like
`akademikernes-jobbank`, with the same rules file, terms page and advert numbers. One script reads both: `--board sosu`.

**The rules** (626 bytes, read whole with its comments, 2026-12-10 13:14:05Z) are those of `jobbank.dk` to the byte:
`/job/` open, `/ajax/`, `/profil/`, `/link/`, `/redirect/` refused. 2 s between requests are ours.

**The terms, read 2026-12-10 13:14:40Z:** `https://sosu.nu/page/1133/salg-og-handelsbetingelser/`, the terms of sale to
employers, say **nothing on automated access**, and nothing on giving the content to an AI model.

**The route:** `/job/`, then `/job/?page=N`: 50 a page, 39 pages, a minute and a half.

**The record** comes from the card: title, employer, `through_agency`, places, `updated`, `closes`. Checked on 2026-12-10
against their own pages: 5 adverts, title and employer alike, dates alike on 4 (the fifth is the renewed one below). The card carries no type, so `types`, `phd`,
`remote` and `unpaid` are null here.

**Trainee places** are the ids of the site's own filter «Kun elevpladser» (`/job/?kategori=2`, 132 on the day), set aside
and counted; `--with-trainees` emits them. The filter is not exact: it holds at least two posts («Ruteplanlægger søges til
hjemmeplejedistrikt i Vinding», «Sosu-assistent til stillingen som oplæringsvejleder»), and 6 of the adverts emitted are
for trainees by their title («Bliv SOSU elev»). The site's word is followed both ways.

**Traps:**
- **«hurtigst muligt» has no date, and the advert page makes one up**: `validThrough` is then the day of reading plus 30.
  297 of the 1 697 emitted have no deadline; those older than 60 days since their last update are counted and not emitted.
- An employer renews an advert: one created 2023-10-12 was updated 2026-10-27. `updated` is what the list gives.
- `country` is null for 21: Greenland or the Faroes (one label for both), or a place abroad beside a Danish one.

**Never sum with `akademikernes-jobbank`**: each shared advert is emitted by both, with `same_as` naming the other's id.

**Not carried:** the summary, and any contact written in it. A telephone or an e-mail in a title is withheld and said
(none on this run); a person's first name in a title would go out.

**Ticket:** #2185.

**Never:** an account, a CV or a job-seeker section, a contact.
