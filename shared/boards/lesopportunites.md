# Board adapter — LesOpportunités (`www.lesopportunites.com`, Chad): «Opportunités du Monde», a WordPress site of recruitment notices, mostly Chadian — **30 notices on the first three pages of the 3 844 its list links, 29 in Chad, on 2026-12-21**; adapter `lesopportunites.py` (#2629)

<!-- verified: 2026-12-21 -->

<!-- hosts: www.lesopportunites.com -->
<!-- script: lesopportunites.py -->
<!-- countries: TD -->
<!-- terms-read: no-clause · https://www.lesopportunites.com/conditions-generales-dutilisation/ · 2026-12-21 -->
<!-- content: measured · **`lesopportunites.py list --pages 3`, 2026-12-21 02:11:52–02:12:02Z, exit 0: 30 emitted, 0 unreadable, 30 distinct over 3 pages of the 3 844 the list links; 29 cards say «Tchad», 1 «Suisse»; the feed dated the newest 10 (16 to 19 Dec 2026)** · 2026-12-21 -->
<!-- witness: ten cards on every page the run read, the size of a full WordPress page here, against the pager's last page · 2026-12-21 -->
<!-- route: http · 30 · 2026-12-21 -->

**What it is:** «Opportunités du Monde» (`www.lesopportunites.com`), a WordPress site run from Chad. It publishes
recruitment notices («Avis de recrutement»), internships, volunteering, calls and scholarships. Its recruitment
list is mostly Chadian: NGOs, embassies, companies in N'Djamena and the provinces. Found by the national pass on Chad
(2026-12-21). Issue #2629.

**Why `countries: TD`:** 29 of the 30 cards the run read say «Tchad». The one other («Suisse») is a stray, and
`country` carries its code in the record. The site's other types (scholarships, calls) are not read.

## The rules, the terms, the name we send

- **Rules** (`robots.txt`, 2026-12-21 02:09:28Z, 200, 181 B): a Yoast block. The `*` group has an empty `Disallow:`
  and the file names a sitemap index. Nothing is refused and no AI agent is named. No crawl delay; the adapter waits
  2 s. Claude-User.
- **Terms** (`/conditions-generales-dutilisation/`, linked from `/`, read 2026-12-21 02:09:42Z): the only restricting
  sentence is «Toute reproduction partielle ou totale des pages de ce site web est strictement interdite» (no part of
  the site's pages may be reproduced). Nothing names robots, scraping, automatic means or AI, and no sum is set:
  **`no-clause`**. The reproduction ban is read as Kalibrr's is (`shared/reading-terms.md`): the record keeps the
  title, the country and the address, **never the text of a notice**, and no notice page is read.

## The route

1. `/` links `/type/avis-de-recrutement/`; the adapter stops if the link is gone.
2. The list writes **ten cards a page** and links pages `…/page/<n>/`. The last page linked was 3 844 on 2026-12-21:
   the archive goes back years, so a sweep reads only `--pages N` (default 3, about ten days at the measured rate).
   The next page read is the lowest-numbered page linked and not yet read; no path is composed.
3. The list names its RSS feed `…/feed/` as `rel="alternate"`. The feed holds the newest ten with `pubDate`.
   **The list carries no date**, so only those ten records have `posted`; the rest have none.

**The count:** there is no stated total. A page with other than ten cards before the pager's last page is a partial
run (exit 6), and so is a card that cannot be named.

## The record

Title, the address `/opportunite/<pays>/avis-de-recrutement/<domaine>/<slug>/` (the slug is the id), the domain from
the address (`chauffeur`, `administration`…), the country name the card writes and its ISO2 code from the script's
table (null for a region such as «Afrique», and the note names any unknown country). **No employer field**: the
employer is in the title only.
