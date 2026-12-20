# Board adapter — EmploiTogo.info (`www.emploitogo.info`, Togo, #2590): a WordPress job board read through the feed its home page links — **10 posts in the feed, 7 of them on 19.12, all emitted on 2026-12-20**

<!-- verified: 2026-12-20 -->

<!-- hosts: www.emploitogo.info -->
<!-- script: emploitogo.py -->
<!-- countries: TG -->
<!-- terms-read: none-found · https://www.emploitogo.info/ · 2026-12-20 -->
<!-- content: measured · `/robots.txt` (13:47:13Z, 194 B): `*` refuses `/wp-admin/` only. `/feed/` (13:53:15Z, 22 457 B): **10 items, newest 19 Dec 2026 17:35, 7 of them on 19.12**. **Live run of `emploitogo.py jobs` 13:54:09Z: 10 emitted, 0 past their deadline, 0 not a job, 0 unread, exit 0** · 2026-12-20 -->
<!-- witness: none — the feed states no total; it carries the newest posts only · 2026-12-20 -->
<!-- route: http · 10 · 2026-12-20 -->

**Found by the pilote's coverage of countries with four adapters** (2026-12-20), from a search result. The ANPE Togo
names this site as one that carries its notices. No address was composed: `/feed/` is linked by `/`.

## What the script reads

`emploitogo.py jobs` sends **one GET, `/feed/`**, and an address guard refuses any other URL. Each RSS item gives:
- a title, a post link (`/<slug>/`), a `pubDate` and categories (`emploi-lome`, `emploi togo`, the employer);
- often the deadline, at the end of the title: «YASEMAKE recrute-26/12/2026».

Items are emitted with id (the slug), URL, title, `posted` in UTC, the deadline when the title writes one, and the
categories. **Togo keeps UTC all year**, so «today» is the UTC date.
- A written deadline already past → set aside and counted. A deadline of today is still open.
- A title naming a scholarship («bourse») or a call for tenders («appel d'offres») → set aside and counted, never
  emitted as a job: `/` links both kinds next to the jobs.
- **Partial (exit 6)** if an item has no title, no post link on this host, or no readable date. **Broken (exit 2)** on a
  non-200 or an empty feed. The description is not carried.

**Scope:** the feed holds the newest posts only (10), not the board's store. A daily run follows the board.

**The sitemaps are never read.** `sitemap_index.xml` (declared in `robots.txt`) lists `post-`, `job-` and `resume-`
sitemaps, all last modified in July 2026: they are stale, and the `resume-` ones hold CVs.

## What the terms of use say

Read on 2026-12-20: `/` was searched for terms, conditions, legal notices and privacy. **None is linked.** Class: `none-found`.
