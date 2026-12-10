# Board measurement — Adecco Germany (`www.adecco.de`): the country-sitemap pattern that works for France, Norway, Finland and Italy does NOT extend here

<!-- verified: 2026-10-07 -->

<!-- hosts: www.adecco.de, adecco.de, jobs.de.adecco.com -->
<!-- script: adeccode.py -->
<!-- countries: DE -->
<!-- terms-read: personal-use · https://www.adecco.com/de-de/nutzungsbedingungen · 2026-12-10 -->
<!-- content: measured · **2026-12-08: `adeccode.py discover` listed 3 072 adverts from the 4 pages of `jobs.de.adecco.com/sitemap-jobs.xml` (02:19:52Z); `search --since 2026-12-07 --limit 20` read 20 of 20 JobPosting (to 02:20:51Z).** Earlier: read 2026-10-06 — both host forms answer as `www.adecco.com`, the very host the French, Norwegian, Finnish and Italian fronts live on, so the pattern `sitemap-jobs-<country>-<lang>.xml` was the obvious candidate and it is REFUTED: `/sitemap-jobs-germany-de.xml` answers 404 with 146 B. the rules that govern both forms were read from `www.adecco.com` — the tool says so itself, the bare form being redirected — and they are open with no rule touching our paths and no `Crawl-delay`, and `adecco.py` refuses this country before any request in four spellings, so the German route is UNESTABLISHED rather than merely unwritten · 2026-10-07 -->
<!-- witness: none — nothing was counted on this host, and the 404 is a statement about ONE guessed path and never about what the board publishes · 2026-10-07 -->

## Measured 2026-10-06 — the guess that worked for Italy fails here

Opened under **#949**, first German tranche. *The campaign runs by tranches on the
owner's word of 2026-10-06, verbatim « oui, ouvre #949 par tranches, commence par
l'Italie » — Italy is finished and the country was chosen by MEASURING the gap
«hosts named on the page minus hosts carded», not by judgement.*

**Every host form was guarded SEPARATELY in a turn distinct from the retrieval,
because `robots.txt` binds a HOST and not a brand** — 28 forms across this tranche,
**26 open and 2 refused in writing**. *Retrieval through `bin/fetch-body.py` under
the declared identity, provenance written beside each body.* No contact value is
reproduced below; counts only.

```
adecco.de  et  www.adecco.de        repondent comme  www.adecco.com   (state: read, ouvert)
www.adecco.com/sitemap-jobs-germany-de.xml      404, 146 o, NON enregistre
use_board('de'|'DE'|'www.adecco.de'|'germany')  -> REFUSE, SystemExit 2
```

**THE SAME GUESS SUCCEEDED IN ITALY THE DAY BEFORE** — `sitemap-jobs-italy-it.xml`
answered 200 with 6 260 distinct adverts, and the Italian front became a one-line
table entry. *Here the identical reasoning, on the identical host, returns 404.*

> **A naming pattern confirmed on four fronts is still a guess on the fifth.** *And
> the cheapness of the guess is exactly what makes it tempting to call a rule.*

**Pair this with `randstad-de.md`, measured in the same tranche**: Randstad answered
**200** in Germany where it answered 404 in Italy, and Adecco answered **404** in
Germany where it answered 200 in Italy. **The pair INVERTS between the two
countries, so «it is already covered elsewhere» predicts nothing in either
direction.**

## What is NOT established

**The German route.** Nothing says Adecco Germany has no sitemap — only that it is
not at the name the other four fronts use. *Unlooked-at: `www.adecco.com/sitemap.xml`
(guarded, open, not fetched), what `adecco.de` serves at its root, and whether the
German offering lives under a `/de-de/` path as Italy's lives under `/it-it/`.*

## Shipped 2026-12-08 — `adeccode.py` (#1089)

**The reservation of 2026-10-06 is lifted: the German front has a sitemap, on its own host.** `www.adecco.com/robots.txt` declares `/jobsindex.xml`, and that index lists **60** `sitemap-jobs-<country>-<lang>.xml` files on 2026-12-08 — Austria and Switzerland in German, **no Germany**. So the 404 on `sitemap-jobs-germany-de.xml` was not a naming accident: the file does not exist. The German front, `www.adecco.com/de-de`, sends «Alle Jobs» and «Jobsuche» to **`jobs.de.adecco.com`**.

**That host welcomes us by name.** Its rules (473 B) allow everything to `*` and write `Allow: /` for `Claude-User`, `ClaudeBot` and other agents; they point to an `llms.txt` and declare `/sitemap.xml`: `sitemap-jobs.xml` and `?p=2` … `?p=4` — **3 072 adverts** — and `sitemap-job-search.xml`, search pages, not read. **Each `<lastmod>` is the advert's** (83 distinct days in the first page), so `--since` filters before any advert is read.

**The advert, `/<slug>/` (~95 KB), carries a JobPosting**: title, the agency as employer («Adecco Personaldienstleistungen GmbH»), reference («JN -102026-1187307»), town, Land, postcode, dates, contract, trade. **Run 2026-12-08: 20 of 20.** The description is never copied. A separate script rather than a row of `adecco.py`: another host, another sitemap shape. No `Crawl-delay` is written; 2 s are ours.

## What the terms of use say

Read on 2026-12-10, at the address in this card's header: the paragraphs that forbid or limit something, not every line.

> «Sie dürfen den Inhalt der Webseite nicht durch andere Mittel oder Verfahren als diejenigen, die Ihnen die Webseite zur Verfügung stellt, erhalten.»

In English: you may not obtain the content by means or procedures other than those the site makes available to you.
The next sentences forbid reproducing, extracting or reusing any part of the site. No robot is named. **The reading
applied:** public pages and a sitemap are means the site offers, and a person reads them for their own search.
**It can be disputed.**
