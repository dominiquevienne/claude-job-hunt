# Board adapter — it-jobbank (`www.it-jobbank.dk`, Denmark): shipped as `itjobbank.py` — **160 adverts in its sitemap, 155 emitted, 5 trainee places set aside**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.it-jobbank.dk -->
<!-- script: itjobbank.py -->
<!-- countries: DK -->
<!-- terms-read: no-clause · https://www.it-jobbank.dk/betingelser · 2026-12-10 -->
<!-- content: measured · **`itjobbank.py list`, 2026-12-10 13:29:47–13:35:11Z, exit 0: 160 adverts in the sitemap, 160 read, 155 emitted, 5 trainee places set aside, 0 closed, 0 unread** · 2026-12-10 -->
<!-- witness: the site's own count, `hitcount` 161 on `/jobsoegning` in the same run, one more than its sitemap; both said 160 at 13:20Z and 154 at 08:17Z · 2026-12-10 -->

**What it is:** «Computerworld it-jobbank», a Danish IT board owned by Jobindex: every page's footer links
`www.jobindex.dk/virksomhed/3873/it-jobbank-a-s` and loads a Jobindex script.

**The rules** (`robots.txt`, 1 889 bytes, read whole 2026-12-10 13:14:06Z, no comment in it): `*` refuses `/api/`,
`/c?` (the tracked link of each card), `/job/*?`, and the list with `page=`, `sort=`, `jobage=` or two parameters.
`/jobsoegning`, `/jobannonce/<id>/<slug>` and the sitemaps are open. No `Crawl-delay`; 2 s between requests are ours.

**The terms, read 2026-12-10:** `https://www.it-jobbank.dk/betingelser` (13:14:42Z) and
`https://www.it-jobbank.dk/handelsbetingelser` (13:14:45Z) say **nothing on automated access**, and nothing on giving
the content to an AI model. The second holds a property clause, addressed to employers: «Computerworld it-jobbank har
den fuldstændige ophavsret, adkomst og alle andre rettigheder til sine produkter, herunder retten til personoplysninger
og anden data». It restricts what is kept, not the reading: the advert's text is never emitted.

**The route:** the list once, for its count (it shows 25 adverts and the rules refuse the pages after it); then
`/sitemap/googleforjobs.gz`, which the rules declare through `/sitemap.gz`; then one request per advert, for its
`JobPosting`. About five and a half minutes.

**The record:** title, employer, places, country, types, posted, closes. Checked on 2026-12-10 against a second source,
the JSON of the list page: 22 of the 22 emitted adverts it also carries agree on title and both dates, 21 on the employer.

**Traps:**
- **`closes` is the last day the advert is shown.** 13 of the 25 adverts of the list take applications «as soon as
  possible» and have no deadline: their `validThrough` is the end of the display. For one advert (h1723890) the deadline
  is a day later than the last day shown.
- The employer can differ between the list and the advert: h1723484 is «Recruit IT» (the recruiter) on the list and
  «Onitio Danmark A/S» (the client) in the `JobPosting`. The adapter gives the second.
- **Trainee places** are the adverts the site types `INTERN`: 5, set aside and counted, emitted under `--with-trainees`.
  Two apprenticeships («IT-supporterelev», Forsvaret and Cyberdivisionen) are typed `FULL_TIME` by the site and are emitted.
- One advert names Roskilde and Poland: `country` is null when the advert establishes two countries.

**Jobindex: the overlap is NOT measured.** The ids have the same form as the `tid` of `jobindex` («h1723898»), but no
page read here names the advert on Jobindex, so no `same_as` is written. Never sum the two boards.

**Not carried:** the text, and any contact written in it. A telephone or an e-mail in a title is withheld and said
(none on this run); a person's name in a title would go out.

**Ticket:** #2186.

**Never:** an account, a CV or a job-seeker section, a contact.
