# Board measurement — All eyes on me (`alleyesonme.jobs`, Luxembourg): the employer-branding board — **the declared client gets a Vercel Security Checkpoint (429), a real browser tab is served the list `/en/jobs` directly (200, no reload): «more than 3,380 jobs», 24 a page, 142 pages**: a browser route

<!-- verified: 2026-12-08 -->

<!-- hosts: alleyesonme.jobs, luxembourg.alleyesonme.jobs -->
<!-- script: none -->
<!-- countries: LU -->
<!-- terms-read: personal-use · https://alleyesonme.jobs/terms-of-service · 2026-12-10 -->
<!-- content: measured · **«more than 3,380 jobs» stated by `https://alleyesonme.jobs/en/jobs` in a real browser tab, 12:05:40–12:05:56 UTC — the document answered 200 itself (navigation type `navigate`, no redirect, no reload: no checkpoint ran), no checkpoint text in the page; 24 adverts a page `/en/jobs/<slug>`, pager by path `/en/jobs/page/N` up to 142. The declared client still gets 429 «Vercel Security Checkpoint» twice at 12:06:00Z (25 117 / 25 118 B, md5 moving)** · 2026-12-08 -->
<!-- content: indeterminate · **`https://luxembourg.alleyesonme.jobs/en` 200 ×2 (40 713 B, md5 2c167023306f identical), a Webflow site titled «Work in Luxembourg: Jobs, Municipalities & Resources» whose «Find a job» links lead to `https://alleyesonme.jobs/en/jobs`; that page answers 429 ×2 (25 123 / 25 118 B, `server: Vercel`, «Vercel Security Checkpoint … Enable JavaScript to continue»). `alleyesonme.jobs/robots.txt` (215 B) opens `/` and refuses facet paths (`*/contractType/`, `*/employment/`, …); its declared `/sitemap.xml` is served (200, 349 B, three members: pages, jobs, companies) and `/jobs/sitemap.xml` answers the same 429 checkpoint. The Luxembourg front's rules file answers 200 with 0 bytes (`certain: False`)** · 2026-12-07 -->
<!-- witness: the list's own «more than 3,380 jobs» — a floor, not a count · 2026-12-08 -->
<!-- route: browser · 3380 · 2026-12-08 -->
<!-- witness: none read — a search engine reports «over 2,000 job offers already published»; reported, not measured · 2026-12-07 -->

## The browser is served the list directly

**Read for #1426, 2026-12-08 12:05:40–12:06:01 UTC.**

```
our declared client  /en/jobs   429 ×2 «Vercel Security Checkpoint»   12:06:00Z
                     25 117 / 25 118 B, md5 moving
a real browser       /en/jobs   200 on the document itself — navigation type
                     `navigate`, 0 redirect, no reload: the checkpoint never ran
                     «Discover more than 3,380 jobs in Luxembourg»
                     24 adverts a page  /en/jobs/<slug>
                     pager  /en/jobs/page/2 … /en/jobs/page/142
```

- **Bound 1** — the rules are open to us on `/en/jobs` and its pages
  (`_robots.allowed`, certain); the facet paths they refuse are not used.
- **Bound 2** — the checkpoint stands in front of the CLIENT. The tab was
  served at once: the document's own status was 200, with no interstitial and
  no reload. Nothing was solved, clicked or bypassed. **A tab that ever shows
  the checkpoint (or reloads through it) is recorded as such, and the sweep
  stops there.**

### The recipe a sweep follows

1. Open `https://alleyesonme.jobs/en/jobs` in the user's browser (the guard on
   that exact path first). **If the page shows «Vercel Security Checkpoint» or
   reloads through it, stop: `checked_run.py browser alleyesonme --antibot`.**
2. Read «more than <n> jobs» — a floor, not an exact count.
3. Each advert is a link `/en/jobs/<slug>` (24 a page); read the title, the
   employer and the date from the card. Follow `/en/jobs/page/N` to the last
   page the pager names.
4. Pass the distinct adverts read as `--listed`; the stated figure is a floor,
   so it is said, not passed as `--witness`.

**Not established**: what an advert page adds (none was opened).
**Found by the Luxembourg search of #1379 (a country never searched), measured
2026-12-07 05:39–05:42 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1379:
three searches naming the public service and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('luxembourg.alleyesonme.jobs', '/en')   open, certain False (empty rules file)
GET https://luxembourg.alleyesonme.jobs/en              200 ×2
GET https://alleyesonme.jobs/en/jobs                    429 ×2 «Vercel Security Checkpoint»
GET https://alleyesonme.jobs/sitemap.xml                200 — three members
GET https://alleyesonme.jobs/jobs/sitemap.xml           429 — the same checkpoint
```

The checkpoint answers the board and its job sitemap alike; the index above it is
served. A tab next — never a solver.
