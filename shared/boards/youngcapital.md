# Board adapter — YoungCapital (`www.youngcapital.nl`, Netherlands): shipped as `youngcapital.py` — a staffing agency's board for student, side and starter jobs: the 120 result pages `/vacatures?page=N`, dated by the declared sitemap, **2 792 emitted of 3 593 stated**; 742 set aside as unchanged for 60 days

<!-- verified: 2026-12-10 -->

<!-- hosts: www.youngcapital.nl -->
<!-- script: youngcapital.py -->
<!-- countries: NL -->
<!-- terms-read: no-clause · https://www.youngcapital.nl/over-yc/algemenevoorwaarden · 2026-12-10 -->
<!-- content: measured · **`youngcapital.py list`, 2026-12-10 08:01:02–08:05:07Z, exit 0: 3 609 in the sitemap; the list states 3 593 on 120 pages; 3 534 distinct cards read, 59 met again, 0 misread, 0 pages unread; 742 not changed since 2026-10-11 set aside; 2 792 emitted, 1 319 without a named client; 4 435 in the inactive sitemap, counted apart.** Earlier measurement (#2068): `job_openings.xml` 200, 831 531 B, 2026-12-09 20:15:12Z, 3 712 adverts · 2026-12-10 -->
<!-- witness: the list's own «3593 resultaten» (2026-12-10 08:01Z), and the 3 609 adverts of the declared `job_openings.xml` · 2026-12-10 -->

**What it is:** YoungCapital's job site: student jobs, side jobs, traineeships, temporary and first
full-time jobs, a few of them volunteer work or freelance pools. The type is emitted as the card
states it (`employment`).

**The rules:** `robots.txt` (200, 1 402 B, read whole on 2026-12-10). Claude-User and ClaudeBot both
fall under `*`, which allows `/vacatures`, `/vacatures?page=N`, the adverts and the sitemaps. It
refuses `/api`, `/zoeken?*`, `/*&search*`, the CV database, `/kandidaat*` and about twenty category
prefixes. None of these is asked for. No `Crawl-delay`: 2 s between requests. A 403 or a 429 ends the
run at once.

**Terms of use:** <https://www.youngcapital.nl/over-yc/algemenevoorwaarden>, read 2026-12-10 13:28:03Z. The page links one
document, the General Terms between the agency and its client companies (English PDF read 13:28:23Z): nothing on using the
site, automated access or copying adverts.

**The route:** the two sitemaps, then every result page, about 120 requests and four minutes. A
walk of the adverts would take 3 600 requests for little more. The card gives id, title, client,
place, type, hours, pay and category.

**The pager loses a few adverts.** Pages overlap: on 2026-12-10, 59 cards were met twice, and
3 534 + 59 is exactly the 3 593 stated. The adverts pushed out by these repeats are read on no page.
The run line counts them against the sitemap: 79, of which 16 changed in the last 60 days. The share varies: a second walk (08:12:33Z) met 47 twice and
emitted 2 793.

**The date on an advert is false past 30 days.** `datePosted` and «Gepubliceerd op» then read «now
minus 30 days». An advert last changed on 2024-09-27, fetched at 07:59:09Z, said
`2026-11-10T08:59:09+01:00`. On 150 adverts spread over the list, 60 showed the 30-day date and none an
older one. So the age is read from the sitemap's `lastmod`, which on those 150 was never earlier than a
true posting day. An advert unchanged for more than 60 days is at least that old: counted, not emitted
(`--max-age 0` keeps it, although the site still shows it as open). `lastmod` leaves as `updated`. A
recent `updated` does not prove a recent advert: the agency edits old pools. No deadline is stated.

**Who employs:** `employer` is the client the card names. 1 319 of 2 792 cards (47 %) name none:
`employer` is null, and `agency` is always «YoungCapital». The field is typed by the agency, so it
can hold a label («LST - poolvacature Logistiek Medewerker Zuid-Limburg»), and «YCvestigingen» is the
agency's own branches. The advert's JobPosting names YoungCapital as the hiring organisation even
where the card names the client (60 of the 86 sampled adverts with a client).

**`--details`** opens each emitted advert (2 s each; use `--limit`). It adds `posted` when it is a
true day, a client the card did not name, and `country`.

**The country is null by default:** the card states a place, not a country. With `--details` it is
read from the region code of every place («NL-OV»): NL on 141 of the 150 sampled adverts, null on 9.
**`addressCountry` is not used: it says «NL» on all 150**, among them adverts for Sofia, Luik and
Riemst (Belgium) and Aken (Germany). Without `--details`, look at the place: some jobs are abroad.

**Never carried:** the advert's text, and the recruiter's name in the page data (filled on 124 of
150 adverts), declared in `withheld_fields` when an advert is opened. No e-mail or phone was found in
the 2 792 titles. A client's or a person's name written in a title leaves as written.
`inactive_job_openings.xml` is counted, never emitted; `/sitemap/job_guides/vacatures-in.xml` holds
facets by place, not adverts, and is not read.

## What the terms of use say

Read on 2026-12-10, at the address in this card's header: the page and the PDF it links were searched.

The document binds the agency and its client companies. It holds no rule for a reader of the adverts.
