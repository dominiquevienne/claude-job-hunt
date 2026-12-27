# Board adapter — Malipages (`www.malipages.com`, Mali, #2940): a Malian directory and job board whose offers are reached through the contract-type pages its declared sitemap names; `malipages.py` reads them as a declared sample

<!-- verified: 2026-12-26 -->

<!-- hosts: www.malipages.com -->
<!-- script: malipages.py -->
<!-- countries: ML -->
<!-- terms-read: no-clause · https://www.malipages.com/mentions-legales/ · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:16:05Z, 952 B): `/` open to both tokens; `Sitemap: https://www.malipages.com/sitemap_index.xml`. `sitemap_index.xml` (2026-12-26 03:46:47Z, 7 455 B, md5 1dd2cd7771c9): 55 files, among them 15 `job_listing-sitemap` and one `job_listing_type-sitemap`. `job_listing_type-sitemap.xml` (03:47:04Z, 992 B, md5 5641e6aeb21c): `avis-de-formation`, `cdd`, `stage`. `/type-emplois/cdd/` (03:47:18Z, 86 004 B, md5 b486a4741f53): «2275 offres trouvées», 10 cards — **1 `status-publish`, 9 `status-expired`** — and a link to `page/2/`. `job_listing-sitemap15.xml` (03:47:01Z) was read to see the newest offers: 395 entries, `lastmod` to 2026-12-26. **No adapter run** · 2026-12-26 -->
<!-- witness: each type page's own «N offres trouvées», printed beside what was read — those totals include expired offers, so they are not a match · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Mali named it «à
construire». The site links no main job list. The pilot ruled (Q-d, 2026-12-26) that the
declared sitemap index is read first.

## What the script reads

`sitemap_index.xml`, then `job_listing_type-sitemap.xml`, then the first `--pages` pages of each
contract type it names (default 3), following `page/N+1/` only when the page links it. Requests
are paced at 2 s. `avis-de-formation` (training notices, not offers) is never read.

- **Each card becomes one record**, once across types: title, company, place, contract badge,
  `posted` (from «Publié le») and `closes` (from «Date limite»). The offer's slug is the ledger
  key.
- **Expired offers are left out:** any card not `status-publish`, or whose deadline has passed.
  The lists hold mostly expired offers (9 of 10 on the first CDD page, 26.12), so a run yields
  few live ones.
- **A declared sample.** The stated totals count expired offers.
- An e-mail address or a telephone number in a title or a company is withheld and declared.
- **Partial runs (exit 6):** a type page that fails, a first page with no card, or a card with
  no title link. A type sitemap that names no type is a misreading.

## Terms of use

*Read 2026-12-25 17:17:16Z* on `/mentions-legales/` («Conditions d'Utilisation et Informations
Légales»): reproduction of the site's content without permission is forbidden. No clause names
automated access. The result is `no-clause`. Records point to the offer on Malipages; nothing is
republished.
