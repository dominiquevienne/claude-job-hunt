# Board measurement — Le Forem (`www.leforem.be`, Belgium): Wallonia's public employment service — **its rules refuse `/recherche-offres/`, where the search and every ad live, to every client**; no adapter

<!-- verified: 2026-12-09 -->

<!-- hosts: www.leforem.be, leforem.be -->
<!-- script: none -->
<!-- countries: BE -->
<!-- content: indeterminate · **refused by the rules on our path: `/robots.txt` read and certain (200, 2 035 B, 2026-12-09 06:23:10 UTC); `Claude-User` is not named and falls under `*`, which refuses `/recherche-offres/` and `/HotJob/`; the search `/recherche-offres/resultat-recherche-offre` and the ads `/recherche-offres/offre-detail/<n>` are both under it; the declared sitemaps list no offer** — nothing of the inventory was read · 2026-12-09 -->
<!-- witness: none — the rules refuse the list · 2026-12-09 -->

**Measured 2026-12-09 for Belgium's level 3; issue #1877.** The address comes from search
results on `leforem.be`; nothing was composed. `leforem.be` redirects to `www.leforem.be`,
and both serve the same rules file.

**The rules** name groups for several AI clients. `PerplexityBot`, `ChatGPT-User` and
`Claude-Web` are allowed `/` except `/recherche-offres/`, `/HotJob/` and a few others;
`GPTBot`, `ClaudeBot`, `Google-Extended`, `CCBot` and `Bytespider` are refused `/`; `*` is
refused `/recherche-offres/` and `/HotJob/`. Whatever the client, the offers are withheld.

**What was read:** `/citoyens/offres-emploi.html` and `/citoyens/jobs-a-la-une.html` are
allowed and only link into `/recherche-offres/`. `/sitemap.xml` lists pages about the
service, trades and training, and no offer.

**Where it stands:** a `Disallow` read on our path blocks every route, the browser included;
only `override_robots`, set by the user, would open it. Le Forem's search also shows VDAB's
and Actiris's offers, and those two are read directly (`vdab.md`, `actiris.md`), so what stays
out of reach is Wallonia's own inventory.
