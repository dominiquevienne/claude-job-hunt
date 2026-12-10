# Board measurement — Maliemploi (`maliemploi.org`, Mali) — **adapter SHIPPED 2026-11-06 (#1279), reading each advert's own `JobPosting` and walking BOTH declared enumerators**: on 2026-09-12 every path answered with the front page — seven posts, no addresses, a one-item feed; **on 2026-11-06 the host serves a WordPress site running `wpjobportal`, with its own advert paths, a faceted list and a DECLARED feed — and a CV database that no rule protects**

<!-- verified: 2026-11-06 -->

<!-- hosts: maliemploi.org, www.maliemploi.org -->
<!-- script: maliemploi.py -->
<!-- countries: ML -->
<!-- terms-read: none-found · https://maliemploi.org/ · 2026-12-10 -->
<!-- route: http · 4 · 2026-11-06 -->
<!-- witness: the two enumerators the site DECLARES, read 2026-11-06 and AGREEING: the feed `/feed/wpjobportal_jobsfeed/` (200, 7 466 B, 4 items) and `/emplois/` (200, 84 766 B, 4 links) both yield ids **{26, 51, 54, 56}**, and those four are EXACTLY the adverts whose `validThrough` is still to come. **A FIRST READING SAID THEY WERE DISJOINT, AND THAT WAS A DEFECT IN OUR OWN MOTIF**: a non-anchored `[a-z0-9-]*?(\d+)\b` takes the FIRST number in the slug, and `grand-recrutement-50-agents-...-bamako-54` carries «50» from its own TITLE — so the feed read {26, 50, 51, 56}. Anchored on the end it takes the id. Nothing caught it by reading: the adapter's anchored motif DISAGREED with the hand-rolled one on the same held bytes. **And the fifth advert the host holds is listed by NEITHER and still answers 200** — id 50, `validThrough 2026-10-24`, thirteen days past — so the enumerators track expiry and a per-id address does not. The count 4 is what the route ENUMERATES; the board states no total anywhere, so its size is not established as a count · 2026-11-06 -->
<!-- content: measured · **the three routes have now been WALKED, which the line below said they had not.** Each advert page carries its own `application/ld+json` `JobPosting` — 5 of 5 read — while the ROOT carries none, so a verdict of rendering taken on `/` says nothing about an advert page. **THREE of its fields are STAND-INS, measured on the population and not inferred from a specimen: `hiringOrganization.name` is the board's own name on 5 of 5 — the BOARD's own name, never the employer — and `baseSalary.currency` is «$» on 5 of 5 with an EMPTY value, on a market whose currency is the CFA franc.** So the employer is ABSENT rather than false and a salary needs its VALUE filled. `employmentType` is `CDI` and `addressLocality` is `Bamako` on 5 of 5, so neither discriminates anything today. **The contacts are real and heavily exercised: an e-mail on 3 of 5 and a telephone on 2 of 5** — and the one long bare run of digits in the corpus is NOT a number but an App Store app id inside a URL (`id6755939312`), which only reading its clause said; the rule is therefore anchored on the +223 code or on separated pairs, never on a digit count, the CFA franc being written in those magnitudes. **The SAFETY BORNE holds unchanged and was exercised**: `/cvtheque/` and `/deposer-cv/` are named on the pages we hold (3 and 4 occurrences) and are NEVER requested · 2026-11-06 -->
<!-- route: http · WordPress + `wpjobportal`: the adverts have their own paths (`/offre/?wpjobportalme=job&wpjobportallt=viewjob&wpjobportalid=<N>`), the list is `/emplois/` with facets, and a feed is DECLARED at `/feed/wpjobportal_jobsfeed/` — none of the three has been walked, so no count is published · 2026-11-06 -->
<!-- content: measured · **the « every path is the front page » of 2026-09-12 is PERIMEE, and so is the count that rested on it** — the host now serves a WordPress site running `wpjobportal`: root **200, 132 382 B, md5 `0f13c8dae42c`**, 3 795 visible characters, and « Publié il y a » returns ZERO occurrence against the 7 timestamps counted on 2026-09-12, so the seven posts that card counted are not on the page any more. The adverts have their own paths (`/offre/?wpjobportalme=job&wpjobportallt=viewjob&wpjobportalid=<N>`), the list is `/emplois/` with facets, a feed is DECLARED at `/feed/wpjobportal_jobsfeed/`, and NONE of them has been walked — so no count of ours is published. **SAFETY BORNE, a condition and not an optimisation: `/cvtheque/` and `/deposer-cv/` are a database of CVs of REAL PEOPLE behind a `robots.txt` that forbids NOTHING** — the family of the Tajik board where 34 894 of 42 851 `<loc>` were candidates' CVs — so an adapter here filters its paths to the job ones, and « the rules permit » is not « it is ours to take » · 2026-11-06 -->
<!-- witness: none — the site states no count, the 7 of 2026-09-12 cannot be recounted (« Publié il y a » now returns zero), and the declared `wpjobportal` feed has not been walked, so neither a figure of ours nor one of the host's stands today · 2026-11-06 -->
<!-- content: measured · **7 job posts on the front page** (6 «Publié il y a 1–2 jours», 1 «18 heures»; 5 CDI, 2 Stage; all Bamako), and no other page exists to read — `/robots.txt`, `/wp-json/wp/v2/types` and `/` answer the same 193 913-byte document (md5 `9978fa37…`), the RSS feed holds one item, «Hello world!»; four requests with the declared client, all HTTP 200 · 2026-09-12 -->
<!-- witness: none — the site states no count and links every post to `/`; the seven were counted by the «Publié il y a» stamps on the one page the site serves · 2026-09-12 -->

## What the host serves now, and the borne that comes with it

**Measured by the declared client, the guard on each exact URL in a tour DISTINCT from the
retrieval, one token (`claude-user`): open and certain, no written rule, no `Crawl-delay`.**
The reading lives in #1279.

What the header said until today, kept because a correction cites what it corrects:

    verified: 2026-09-12
    content:  measured · **7 job posts on the front page** … and no other page exists to read · 2026-09-12
    witness:  none — the site states no count and links every post to `/` · 2026-09-12

**« Links every post to `/` » is what stopped being true**, and with it the only reason this card
gave for having no list to read. The catch-all is gone; the paths exist; the feed is declared by
the host itself.

**And the borne is the part that must not be read as an optimisation.** The rules file forbids
nothing, so a guard permits `/cvtheque/` exactly as it permits `/emplois/` — and behind it are
the CVs of real people. An adapter that walked whatever the rules allow would exfiltrate them.
*A host that forbids nothing has not consented to our taking everything it exposes.*

**Mali's named board, in the #222 candidate list as «403 Apache
intermittent» from the country page** — *four requests with the declared
client on 2026-09-12 12:17 UTC, four HTTP 200; no refusal was met, so no
browser was opened.* What was met instead decides the rest of this card.

## What the host serves — the same page on every path

```
GET /                       200, 193 913 B, md5 9978fa37a742a4f71d599513206d8fc2 — WordPress 7.1, «Job» theme, French
GET /robots.txt             200, 193 913 B, the same md5 — the guard reads it as `unrecognised` and permits by absence (certain: False)
GET /wp-json/wp/v2/types    200, 193 913 B, the same md5
GET /?feed=rss2             200, 1 794 B — one <item>: «Hello world!», the WordPress default post, link /?p=1
```

**Every path is the front page.** *A catch-all this complete means there
is no listing page, no post page and no API to find: the seven cards on
the front page link to `/` (42 of 42 internal links), and the feed knows
one post that is not a job.* The «403 intermittent» of the country page was
not reproduced in four requests; the failure this host actually has is
that it serves nothing but one document.

## The seven posts

```
AVIS DE RECRUTEMENT – BAMAKO               CDI     Bamako   il y a 18 heures   (20 places, 2 500 FCFA/jour, apply by WhatsApp)
Stagiaire Santé – Sécurité au Travail      Stage   Bamako   il y a 1 jour
Stagiaire Comptable                        Stage   Bamako   il y a 1 jour
Comptable clients et fournisseurs          CDI     Bamako   il y a 1 jour
Agent de Gardiennage et de Surveillance    CDI     Bamako   il y a 1 jour
Ingénieur Génie Civil                      CDI     Bamako   il y a 1 jour
APPEL A CANDIDATURE                        CDI     Bamako   il y a 2 jours
```

Each card carries title, contract type, city, a relative date and the
body; three carry an employer's e-mail in the body (`sandvik.com`,
`neutron-mali`, `sa-i.com`). **No stable id exists**: no URL, no post id in
the markup read, and the relative date moves. A row here would be keyed on
the title alone, which is not an identifier.

## What an adapter would be, and why none is built

*Reading the front page and cutting it into cards is a two-request
adapter; keying its rows is the problem.* **Without an address per post
the ledger cannot say «seen before», and without a second page the count
is whatever fits on one front page** — 7 today, all posted within two days,
which is either the whole board or its newest slice, and the site cannot
say which. **The finding is the catch-all, and it is dated**: a WordPress
whose permalinks resolve to the front page is a configuration, and the day
it is fixed the addresses appear and this card is re-measured — the first
line to run is `GET /wp-json/wp/v2/types` and whether it returns JSON.

## What this card does not establish

- **Whether the 403 of the country page ever occurs** — not in four
  requests; «intermittent» is the country page's word.
- **Whether the seven are the whole board** — no second page, no count.
- **The browser route** — not opened: nothing refused the client, and a
  tab would be served the same single document.
