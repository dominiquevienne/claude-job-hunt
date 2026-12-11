# Board adapter — Job.nc (`job.nc`, New Caledonia): «Trouvez un emploi en Nouvelle Calédonie», the territory's private board — shipped as `jobnc.py`, **10 offers per page on `/offres`**, read to the last page its pager declares, at the host's `Crawl-delay: 10`

<!-- verified: 2026-12-07 -->

<!-- hosts: job.nc -->
<!-- script: jobnc.py -->
<!-- countries: NC -->
<!-- terms-read: personal-use · https://job.nc/conditions-dutilisation · 2026-12-11 -->
<!-- content: measured · **`jobnc.py jobs` read 98 distinct offers on pages 0–9, the last page the pager declares, 2026-12-07 23:44:32–23:46:05Z, at the host's `Crawl-delay: 10`.** Earlier the same day: **`https://job.nc/` 200 ×2 (49 476 B, md5 5b3d5c07c6c8 identical), nginx, «Job.nc – Trouvez un emploi en Nouvelle Calédonie». `https://job.nc/offres` 200 ×2 (46 245 B, md5 0d1bd5fba924 identical): 10 distinct `/offres/<slug>` links and a pager reaching `page=9`. Rules 90 lines (the page had counted 32 Allow, 36 Disallow), `/offres` open, `Crawl-delay: 10` honoured (reads 13 s apart)** · 2026-12-07 -->
<!-- witness: none — no total stated · 2026-12-07 -->
**Found by the New Caledonia search of #1381 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 08:35–08:38 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads, each host's `Crawl-delay` honoured.** The
method is written on #1381; no composed host names. *A measurement, not an
adapter.*

```
_robots.allowed('job.nc', '/offres')   open, certain — Crawl-delay: 10
GET https://job.nc/offres              200 ×2 — 10 offers, pager to 9
```

## Shipped 2026-12-07 — `jobnc.py` (#1567)

**The route.** `/offres` is a Drupal view («les dernières offres») of ten rows a page, paged by `?page=N` from 0; its pager names its own end — «dernier »» → `/offres?page=9`. No total is stated, so the declared last page is the witness, and a page in that range that answers no row makes the run PARTIAL (exit 6).

**Run against the live host, 2026-12-07 23:44:32–23:46:05Z: ten pages, 98 distinct offers**, every one with a title, an address and a date; 90 with «Posté par» (the employer) and «Lieu»; the contract type on all 98. The host's `Crawl-delay: 10` is read by `Pace` and sets the rate.

**A trap worth naming:** the view writes `<tr  class=` with two spaces — a row pattern written `<tr class=` reads zero rows from a valid page.

**Each row's identifier is its slug** (`/offres/chef-de-rang`), the only one the board shows; it is the ledger key. The teaser (the advert's first line) is free text and goes through the e-mail and telephone scrub (six digits and more, the New Caledonian length; dates kept).

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the whole text.

> «une autorisation de visualisation de son contenu à titre personnel et privé, à l'exclusion de toute visualisation ou diffusion publique»

In English: permission to view the content personally and privately, with no public showing or distribution. Any other use
needs prior written agreement. No robot is named. **The reading applied:** one person, their own search, nothing published.
