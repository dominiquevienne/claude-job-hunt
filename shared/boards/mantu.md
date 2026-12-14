# Board adapter — Mantu (`careers.mantu.com`, worldwide): the careers site of one group, Amaris and its other brands — **adverts listed in its declared sitemap, each with a `JobPosting`; off by default, the terms forbid scraping**

<!-- verified: 2026-12-14 -->

<!-- hosts: careers.mantu.com -->
<!-- script: mantu.py -->
<!-- countries: IT FR ES -->
<!-- terms-read: forbids-automation · https://careers.mantu.com/terms-of-service · 2026-12-11 -->
<!-- content: measured · **one reading under Q56, 2026-12-14 17:30:23–17:30:40 UTC, five requests as Claude-User: `robots.txt` (595 bytes, unchanged), `sitemap.xml` (410 advert addresses `/brands/<brand>/jobs/<slug>-<id>`, 381 of them Amaris, no `lastmod`), and adverts 46068, 45221 and 46092: each a `JobPosting` with its date, its brand, its town and its ISO country (IT, FR, ES)** · 2026-12-14 -->
<!-- content: indeterminate · **four pages read on 2026-12-11 between 16:34 and 16:36 UTC: `robots.txt`, the home page, the terms, the privacy policy; neither the sitemap nor an advert was opened** · 2026-12-11 -->
<!-- witness: none: no total was read · 2026-12-11 -->
<!-- terms: forbids-automation · «Obligations of the user» · 2026-12-11 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Obligations of the user»: users may not use the website for

> «Crawling or scraping data»

<https://careers.mantu.com/terms-of-service>, read 2026-12-11. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: the terms set no sum, but the same section says that the user «will cover all our losses and costs resulting from the breach of this clause».

The terms were read whole. They cover `www.mantu.com` «and all its related websites and sections». They allow
displaying the content, or printing one copy, «for your own personal, non-commercial use». No clause speaks of artificial
intelligence. The privacy policy says nothing of robots.

**Off by default.** Until the user writes `boards.mantu.terms_acknowledged: true` in their
own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab mantu` answers «off»: no tab is opened on it, since a tab that
Claude drives is automation too, and the scan report names it as not read, with the clause. **With the line, `mantu.py` reads it**
(below). The refusal stands either way.

**What it is:** the careers site of the Mantu group, the parent of Amaris. It holds the posts of one group's brands, in
several countries; which ones was not measured, so `countries:` says worldwide and not a list.

**The rules** (`robots.txt`, 200, 595 bytes, 16:34 UTC): `ClaudeBot` is refused everything. `Claude-User` is not named and
falls under `*`, which refuses every address with parameters, `/jobs/results`, `/jobs/skills` and `/jobs/cities`. **The
search is therefore refused in writing as well.** A `sitemap.xml` is declared and was not opened.

**Seen in the user's own browser on 2026-12-11, before the terms were read** (#2349): an advert is at
`/brands/<brand>/jobs/<slug>-<id>`, with its whole description; a list entry gives the brand, the title, a relative age,
the town, the contract and the experience asked for.

**Not established on 2026-12-11:** the number of adverts, the countries, a dated `JobPosting`, what a closed advert looks like. The first three were read on 2026-12-14 (below).

## The adapter, 2026-12-14 (#2349, Q56)

**The owner's decision of 2026-12-14 (Q56):** on a site that refuses robots in writing, a few pages may be read once to
write an adapter that ships switched off. The pilot lifted the host's pause for that reading only. Five requests were sent,
none with a `?` and none under `/jobs/results`; the sitemap that `robots.txt` declares came first.

- **The route:** `sitemap.xml`, then each advert's `JobPosting`. The search stays refused by `robots.txt` and is never asked.
- **The order:** the sitemap carries no `lastmod`, so the run opens the highest ids first: 46068 and 46092 were posted on
  2026-12-14, 45221 on 2026-12-01. 30 adverts by default, 2 s apart (our pace: the rules set none); `--full` opens all.
- **The row:** the brand that hires as `employer`, the town, the ISO country of each advert, the date, the contract
  (`INTERN` marks `training`). The advert's text is not emitted.
- **`countries:`** names the three countries of the adverts read. The sitemap does not say where its other 407 are.
- **Not established:** what a closed advert answers. A 404 or 410 is set aside as gone; anything else without a
  `JobPosting` is named as unread.

**Ticket:** #2349 (adapter), shipped 2026-12-14 as `mantu.py`, **switched off**.

**Never:** the application form, an account, a CV, a contact.
