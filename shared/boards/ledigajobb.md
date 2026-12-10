# Board adapter — Ledigajobb (`ledigajobb.se`, Sweden): shipped as `ledigajobb.py` — **718 list pages, 35 451 distinct adverts emitted**; mostly a mirror of Platsbanken, marked only where the advert itself carries the id

<!-- verified: 2026-12-10 -->

<!-- hosts: ledigajobb.se -->
<!-- script: ledigajobb.py -->
<!-- countries: SE -->
<!-- terms-read: competing-use · https://ledigajobb.se/anvandningsvillkor · 2026-12-10 -->
<!-- content: measured · **`ledigajobb.py list`, pages served 2026-12-10 08:00:09–08:26:15Z, exit 0: 718 pages of 718, 0 unread, 35 451 emitted (178 paid cards), 442 repeats of an id; the site states 70 844 «lediga tjänster», which are vacancies.** `list --pages 1 --details 45`, 08:27:41–08:29:12Z: 45 adverts opened, 0 unread, 45 with a closing day, 3 with a `same_as` · 2026-12-10 -->
<!-- witness: the unit of the stated total, on one municipality: Kalix states 307, its two pages hold 63 adverts, and the «Antal platser» of the 63 sum to 299 · 2026-12-10 -->

**What it is:** a private Swedish job site. It sells paid adverts («Annons», 178 in the walk) and
relays a large part of the public ones. Server-rendered.

**The rules:** one group, `*`, refusing `/sok?*` (the search), `/jobb-red/*` and `/cdn-cgi/`. The
list, its pager and the adverts are allowed. The search is never asked, nor
`recruit.ledigajobb.se` (the employers' side), nor any apply link.

**Terms of use:** <https://ledigajobb.se/anvandningsvillkor>, § 8, read 2026-12-10 13:28:03Z. The user promises never to:

> «På något sätt, manuellt eller automatiskt via exempelvis bots/crawlers, granska eller samla information om Ledigajobb.se-tjänsten
> i syfte att reproducera Tjänsten eller skapa en ny eller liknande tjänst baserat på Tjänsten.»

In English: in any way, by hand or automatically, for example with bots or crawlers, examine or collect information about the
service **in order to reproduce it or to create a new or similar service based on it**.

**The reading applied** (`shared/reading-terms.md`): the whole prohibition hangs on that purpose, and it covers reading by hand as
well. It is a clause against building a competing service, not against the means, and one person's own job search does not
serve that purpose. It restricts what is kept: the record holds the fields named here and never the advert's text, and nothing
is republished. Whoever reads the clause otherwise can contest it from the quotation above. Nothing in the terms speaks of AI
models.

**The route:** `/lediga-jobb`, 50 cards a page, and `/lediga-jobb/<n>` up to the last page the pager
names. The whole walk took 26 minutes at 2 s a request. `--pages N` and `--limit N` stop it earlier,
and the run line says so. New adverts push cards down during the walk: they come back as repeats and
are emitted once. The declared `jobb.xml` is not the stock: it holds 396 addresses.

**70 844 is not a number of adverts.** The page says «70 844 lediga tjänster»: vacancies. One advert
can hold several («Antal platser»). 35 451 adverts is the whole list, not half of it.

## What the card gives, and what only the advert gives

| Field | Source |
|---|---|
| title, employer, place, paid or not | the card, filled on all 35 451 but for 497 places: 5 remote, 492 «Obestämd ort» (unspecified) |
| `hours` | the card, only when it is not plain full time: null on 28 566 |
| `posted` | the card, a day **without its year**. Read as the latest such day not in the future. The unpaid cards run newest first; where that order breaks the year is not established and `posted` is null (5 adverts, the last five; the two opened date from 2025) |
| `closes`, `positions`, `same_as` | **the advert only**: null on a default run, filled by `--details N` for the first N adverts |

So **a default run emits every advert of the list without its closing day**. With `--details`, an
advert past its closing day is counted and not emitted. 3 198 of the emitted were posted before
2026-10-11: the oldest adverts opened still had a closing day ahead (2027-01-31).

Checked on 68 adverts opened on 2026-12-10: title and employer equal the card's on 68. The posted day
is equal on 64; two are the two above without a year, and two posted just after midnight show the
day before on the card. The place on the card is the municipality where the advert may name a
locality («Kalix» for «Båtskärsnäs»).

**The country** comes from the place link: `/lediga-jobb/<kommun>` is Swedish, `/jobba-utomlands/<land>`
is not. 34 760 in Sweden; 194 abroad (Norway 80, Spain 24, Denmark 21, Switzerland 14, Malta 13,
France 9, Greece 8, and 12 others with 5 or fewer); 497 with no place, so no country.

## The overlap with Platsbanken

**Measured on 2026-12-09 on 20 adverts read 17:48–17:50Z, Platsbanken queried the same day: 13 were
Platsbanken adverts, 1 was close, 6 were not found.** One sample of 20 from the top of one list: a
shape, not a rate.

- **`same_as` is set only from the advert's own apply link**, when it is an advert of a board read
  here: `varbi:<host>:<id>`, `teamtailor:<tenant>:<id>` or `platsbanken:<id>`. 7 of the 68 adverts
  opened had one, none to Platsbanken: that form has not been met, only provided for.
- **Titles are never matched**, so a run cannot say which adverts are on Platsbanken. The close match
  of 2026-12-09, and one advert shown under two cities, are why.
- **Uncertain:** 14 249 of the 35 451 cards show an employer logo served by Arbetsförmedlingen. That
  points to a relayed advert and gives no id; the run line counts them and sets nothing.
- Nothing is dropped for being a likely copy. The reader chooses.

2 692 adverts repeat the title and employer of another, 829 of them in the same place. Each has its
own id and is emitted.

**Never carried:** the advert's text, and the employer's phone and street address of its
`JobPosting`; `withheld_fields` names them on an opened advert. A telephone or an e-mail written in a
title is replaced and declared (`title:telephone`). **Adverts posted more than 60 days ago are emitted and
counted in the run line:** 3 198 of the walk. Each advert has a closing day, but only on its own page; the three
oldest, opened, were still open. The site has no section for tenders, grants or CVs;
nothing is set aside as such.
