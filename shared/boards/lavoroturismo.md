# Board adapter — LavoroTurismo (`www.lavoroturismo.it`, Italy): tourism, hotel and restaurant jobs — shipped as `lavoroturismo.py`, **the offers sitemap (426 addresses on 2026-12-08), then each advert's server-rendered JobPosting**

<!-- verified: 2026-10-06 -->

<!-- hosts: www.lavoroturismo.it, lavoroturismo.it -->
<!-- script: lavoroturismo.py -->
<!-- countries: IT -->
<!-- terms-read: no-clause · https://www.lavoroturismo.it/condizioni-generali-di-servizio-candidati · 2026-12-10 -->
<!-- content: measured · **2026-12-08: `sitemap-offers.xml` lists 426 advert addresses (00:57:27Z); `lavoroturismo.py search --since 2026-12-07` read 179 JobPosting of the 180 adverts with that lastmod, 00:50:47–00:56:58Z.** Earlier: read 2026-10-06 — the root answers 200 with 1 662 277 B and only 4 578 characters of text outside any script, with `_nuxt` among its paths, so the bulk is JavaScript and the page is client-rendered; 14 of its 76 `href` sit under `/offerte-lavoro`, and this verdict is about the ROOT ALONE and says nothing about what an advert page serves · 2026-10-06 -->
<!-- witness: none measured — the board states no total in this reading, and 14 is a link count on the root · 2026-10-06 -->

## Measured 2026-10-06 — a client-rendered root, and that verdict does not travel


Opened under **#949**, tranche 3 — the Italian staffing agencies, the ATS and the
sector board. *The owner opened the campaign by tranches on 2026-10-06, verbatim
« oui, ouvre #949 par tranches, commence par l'Italie ».*

**The guard was taken on EVERY host form separately, in a turn DISTINCT from the
retrieval, because `robots.txt` binds a HOST and not a brand.** Eleven forms were
guarded across this tranche; nine answered `state: read` and two `unrecognised`,
all open, **and not one carries a `Crawl-delay`** — so the pace is ours, and an
absent delay is not an absence of rate limiting. *Retrieval through
`bin/fetch-body.py` under the declared identity, provenance written beside each
body.* No contact value is reproduced anywhere below; counts only.

```
www.lavoroturismo.it/   200   1 662 277 B   md5 248771075c20
texte hors <script>/<style>        4 578 caracteres       <- 0,28 % du corps
href                               76        dont /offerte-lavoro 14, /_nuxt 9
ld+json 0 · __NEXT_DATA__ 0 · data-page 0 · self.__next_f 0 · __doPostBack 0
```

**THIS IS WHY THE VERDICT IS WRITTEN ABOUT THE ROOT AND NOT ABOUT THE SITE.**
*Measured on another host on 2026-10-06: a card recorded «a Next.js shell,
client-rendered» and asked for «the route the shell calls» — **it had been measured
on `/`**. An ADVERT page of the same host answered 523 641 B with three JSON-LD
blocks including a complete `JobPosting` and 2 455 characters of visible text:
server-rendered.* **A shell on the home page predicts nothing about an advert
page**, and the fourteen `/offerte-lavoro` links are the obvious next reading.

## What this card is, and is not

- **Not a verdict that the host is closed** — that is the owner's, on his express
  validation (rule of 2026-09-08). Here: one client, one day, one PATH.
- **#1001 covers Hosco worldwide in hospitality. This is a DIFFERENT board** on its
  own Italian host, and nothing here claims to cover what #1001 covers.
- What reopens it: an advert page read from the fourteen links above.

## Shipped 2026-12-08 — `lavoroturismo.py` (#1083)

**The list page is a Nuxt application whose data is a FUNCTION.** `/offerte-lavoro` (1.65 MB) carries its offers in `window.__NUXT__=(function(a,b,c,…){…})`, which only running it would read; this adapter does not run it. **The advert is not client-rendered**: the reserve of 2026-10-06 is lifted — each `/offerte-lavoro/offerta-<slug>` page carries a complete JSON-LD **JobPosting** (title, employer, place and region, contract type, and on some a salary range: `EUR` a `MONTH`, 1 600–2 200 on the one read).

**The enumerator is the sitemap the rules declare**: `sitemap.xml` → `sitemap-offers.xml`, **426 addresses with their `lastmod`** on 2026-12-08 (233 in December). Two slugs end in mixed case (`…-qmjVB5mD`); a lowercase-only pattern read 424.

  `discover` — the sitemap, one request: address, lastmod, ledger key (the slug).
  `search --since D` — then each advert's JobPosting. **An advert weighs about 1.5 MB**: the whole board is some 640 MB, so `--since` is the intended use. **Run 2026-12-08 00:50:47–00:56:58Z, `--since 2026-12-07`: 179 of 180 read**, one without a readable JobPosting (declared, exit 6).

**The site writes `datePosted: null` and `validThrough: null` on recent adverts** (177 of the 179): carried as empty, and the sitemap's `lastmod` is the freshness signal. The description is never copied; its length is given. The rules: `*` open with `Content-Signal: … use=reference`, `ClaudeBot` refused by name, `Claude-User` not named; no `Crawl-delay`, 2 s are ours.

**Not Hosco (#1001)**: a distinct Italian board on its own host.

## Repaired after the health check (2026-12-10)

The JSON-LD writes its text escaped («Housekeeping &amp; Pulizie»), and 3 of 14 rows carried the
entities as they stood (#2233). Title, employer, place and region are now decoded: 0 of 15 on the
run of 2026-12-10.
