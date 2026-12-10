# Board adapter — Akademikernes Jobbank (`jobbank.dk`, Denmark): shipped as `jobbank_dk.py` — **11 351 adverts stated, 11 351 read, 9 914 emitted**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobbank.dk -->
<!-- script: jobbank_dk.py -->
<!-- countries: DK -->
<!-- terms-read: no-clause · https://jobbank.dk/brugerbetingelser · 2026-12-10 -->
<!-- content: measured · **`jobbank_dk.py list --board jobbank`, 2026-12-10 13:46:26–14:05:39Z, exit 0: 568 pages of 568, 11 351 distinct adverts, 9 914 emitted, 14 career posts and 336 trainee places set aside, 1 087 with no deadline and older than 60 days, 0 closed, 0 unread** · 2026-12-10 -->
<!-- witness: the board's own sitemap, `/sitemap/xml/jobs/`, read at the end of the same run: 11 351 ids, all met · 2026-12-10 -->
<!-- overlap: sosu-nu.md · 371 adverts shared, the same id naming the same advert: both sitemaps 2026-12-10, 11 351 and 1 950 ids; 369 read as cards on both sides, title, employer and dates equal 369 of 369 · 2026-12-10 -->

**What it is:** the job board of Danish graduates, run by Move On Career ApS, which also runs `sosu-nu`: the two hosts
serve the same `robots.txt` to the byte (md5 `a03b62e51d8f`, «robots.txt for jobbankerne»), the same terms page and
the same advert numbers. One script reads both; `--board jobbank` is the default.

**The rules** (626 bytes, read whole with its comments, 2026-12-10 13:14:05Z): `*` refuses `/profil/`, `/ajax/`,
`/link/`, `/redirect/`, `/job-arkiv/`, `/gfx/`… and allows `/job/`. No `Crawl-delay` for `*`; 2 s between requests
are ours.

**The terms, read 2026-12-10:** `https://jobbank.dk/brugerbetingelser` (13:14:35Z) and
`https://jobbank.dk/page/1133/salg-og-handelsbetingelser/` (13:14:37Z) say **nothing on automated access**, and nothing
on giving the content to an AI model. The first is a privacy policy, the second the terms of sale to employers.

**The route:** `/job/`, then `/job?&page=N` as the pager writes it: 20 a page, 568 pages, about twenty minutes. The
total on page 1 counts «job og karriereopslag» together.

**The record** comes from the card: title, employer, `through_agency` (the card writes «via» instead of «hos»), places,
types, `phd`, `remote`, `updated`, `closes`. Checked on 2026-12-10 against their own pages: 7 adverts, title, employer
and dates alike.

**Set aside, on the site's own types:** a card whose types are all «Studieprojekt/speciale» or «Iværksætterprojekt» is a
career post; one whose types are all among those and «Praktikplads» is a trainee place (`--with-trainees` emits it). A
Ph.D. place is a job: `phd: true`, counted.

**Traps:**
- **The order of the list moves while it is read.** On the walk of 13:25–13:44Z, 47 adverts came twice (pages 138 to 148)
  and 47 others of the same two days never came. The adapter compares with the sitemap at the end, reads the pages the
  repeats span once more, and prints what is still missing: on the run above, 20 repeats, 3 pages read again, 20 adverts
  found, none missing.
- **The type is the employer's choice, and sometimes wrong.** The 4 cards typed only «Event» were 4 posts (an event
  coordinator, a customer success manager…): they are emitted. Among the 21 typed «Studieprojekt/speciale» two read as
  jobs («Member of the GTM Team - Deal Owner», «Videnskabelig assistent…»), and they ARE set aside, on the site's word.
- **«snarest muligt» has no date, and the advert page makes one up**: `validThrough` is then the day of reading plus 30
  (an advert of 2021-01-25 said 2027-01-09 when read on 2026-12-10). Such adverts fall under `--max-age` (60 days), on the
  date of the last update, which an employer can renew.
- The list gives «Opdateret», not the day of creation: `updated`, never `posted`.
- **`country` is null when the places do not establish one**: «Udlandet (øvrige)» (elsewhere abroad), «Grønland &
  Færøerne», two countries at once, or a cut list («Fyn +5 andre», `places_more`). On this run: 8130 DK, 197 SE, 76 NO, 1511 null (15 %).
- Now and then a region is missing from the card without a «+N»: 3 of the 369 adverts also read on sosu.nu.
- A few cards are standing invitations («Unsolicited Application», «Talent Pool»): the site types them as jobs, they are
  emitted.

**Never sum with `sosu-nu`**: the shared adverts are emitted by both, each with `same_as` naming the other's id.

**Not carried:** the summary, and any contact written in it. A telephone or an e-mail in a title is withheld and said
(none on this run); a person's name in a title would go out.

**Ticket:** #2184.

**Never:** an account, a CV or a job-seeker section, a contact.
