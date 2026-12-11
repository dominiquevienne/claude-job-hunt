# Board measurement — Mantu (`careers.mantu.com`, worldwide): the careers site of one group, Amaris and its other brands — **its terms forbid scraping, so no advert was read; no adapter yet**

<!-- verified: 2026-12-11 -->

<!-- hosts: careers.mantu.com -->
<!-- script: none -->
<!-- countries: * -->
<!-- terms-read: forbids-automation · https://careers.mantu.com/terms-of-service · 2026-12-11 -->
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

**Off by default, and there is no adapter yet.** Until the user writes `boards.mantu.terms_acknowledged: true` in their
own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab mantu` answers «off»: no tab is opened on it, since a tab that
Claude drives is automation too, and the scan report names it as not read, with the clause. **With the line, no script
reads it either: none exists, and no tab route was measured.** The line only lifts the stop; the adapter is #2349. The
refusal stands either way.

**What it is:** the careers site of the Mantu group, the parent of Amaris. It holds the posts of one group's brands, in
several countries; which ones was not measured, so `countries:` says worldwide and not a list.

**The rules** (`robots.txt`, 200, 595 bytes, 16:34 UTC): `ClaudeBot` is refused everything. `Claude-User` is not named and
falls under `*`, which refuses every address with parameters, `/jobs/results`, `/jobs/skills` and `/jobs/cities`. **The
search is therefore refused in writing as well.** A `sitemap.xml` is declared and was not opened.

**Seen in the user's own browser on 2026-12-11, before the terms were read** (#2349): an advert is at
`/brands/<brand>/jobs/<slug>-<id>`, with its whole description; a list entry gives the brand, the title, a relative age,
the town, the contract and the experience asked for.

**Not established:** the number of adverts, the countries, a dated `JobPosting`, what a closed advert looks like.

**Ticket:** #2349 (adapter).

**Never:** the application form, an account, a CV, a contact.
