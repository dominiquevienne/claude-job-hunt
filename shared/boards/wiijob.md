# Board adapter — WiiJob (`wiijob.com`, Senegal, #2948): a WordPress job board whose offers read on 2026-12-26 were all in Dakar; `wiijob.py` reads the list and the pages it links

<!-- verified: 2026-12-26 -->

<!-- hosts: wiijob.com -->
<!-- script: wiijob.py -->
<!-- countries: SN -->
<!-- terms-read: no-clause · https://wiijob.com/conditions-generales-dutilisation/ · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:19:44Z, 168 B): Yoast's open block, `Disallow:` empty for `*`, no `Crawl-delay`. `/offres-emploi/` (2026-12-26 02:38:55Z, 237 933 B, md5 f7b2d27224fd): «1 – 10 des 18 résultats», 10 `job_listing` articles, a link to `page/2/`; all 10 in Dakar; no employer on any card (the logo is WiiJob's own). The only list page fetched; page 2 not read; **no adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — «des 18 résultats» against 10 articles and a link to a second page on the same page · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page **DR Congo** named it «à
construire», with no card and no issue. The site calls itself a board for «les grandes villes en
Afrique», but every offer read on 2026-12-26 was in Dakar, so this card declares **SN only**
(`countries:` carries the instances exercised). The DR Congo page is left for the pilot to
correct.

## What the script reads

`/offres-emploi/`, then `/offres-emploi/page/N/` only when the page links it (cap 20).

- **Each `job_listing` article becomes one record:** the title and link `/offre-emploi/<slug>/`,
  the trade (`category-job`), the place (`job-location`) and the contract (`type-job`). The
  ledger id is the WordPress post id.
- **`country`** is SN when the place is a Senegalese city the adapter knows, otherwise null, with
  the place carried.
- **The employer** is not on the card, so `employer` is null. No description is carried. An
  e-mail address or a telephone number in a title is withheld and declared.
- **Partial runs (exit 6):** an article with no title link, a linked page that fails, the page
  cap reached, or fewer offers than the first page states. A first page with no article is a
  misreading.

## Terms of use

*Read 2026-12-25 17:27:45Z* on `/conditions-generales-dutilisation/`: the operator is Beta One
RH SAS. Using, copying or reproducing its «Produits» needs its written consent. No clause names
automated access. The result is `no-clause`: a user reads for their own search, and every record
names its source and links to the offer.
