# Board measurement — MojeDelo (`www.mojedelo.com`, Slovenia): cited by every source as the country's largest board — **an application shell whose own search page calls `api.mojedelo.com/job-ads-search`; read by `mojedelo.py` against the `total` that API states, with no advert address composed**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.mojedelo.com, mojedelo.com -->
<!-- script: mojedelo.py -->
<!-- countries: SI -->
<!-- terms-read: personal-use · https://www.mojedelo.com/pravila-in-pogoji-uporabe-mojedelo-com · 2026-12-10 -->
<!-- content: measured · **3371 distinct adverts read by `mojedelo.py list`, 2026-12-08 12:15:24–12:21:04 UTC, 169 pages of 20, against `total` 3 379 stated by the API — 8 short, 6 repeats met while the list moved under the walk; 3 293 in Slovenia, 72 in Austria, 6 elsewhere** · 2026-12-08 -->
<!-- content: measured · **`https://mojedelo.com/` redirects to `https://www.mojedelo.com/`, 200 ×2 (5 323 B, md5 265af8c9a3d8 identical), nginx, title «Moje delo», body a single-page application (`/assets/index-DfHqsN1M.js`, an ad tag) — no advert, no count. Rules 126 B: `*` open except the preview paths `/oglas/predogled/` and `/en/job-ad/preview/` — which name the advert shape `/oglas/…` — and `Sitemap: http://www.mojedelo.com/sitemap.xml`, which answers 404 (232 B) over https** · 2026-12-07 -->
<!-- witness: the API's own `data.total` — 3 379 at 12:15Z, 3 371 read · 2026-12-08 -->
<!-- witness: none read — a recruiter-facing review reports «over 4,500 job ads»; reported, not measured · 2026-12-07 -->
**Found by the Slovenia search of #1384 (a country never searched), measured
2026-12-07 05:50–05:52 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1384:
searches naming the public service and the private boards, and the public
service's own page listing the portals; no composed host names. *A measurement,
not an adapter.*

```
_robots.allowed('www.mojedelo.com', '/')   open, certain
GET https://mojedelo.com/                  200 ×2 via www — an application shell
GET https://www.mojedelo.com/sitemap.xml   404
```

The data route is whatever the shell's bundle calls — to be read from the
bundle, never guessed.

## The route: the search API the page calls itself

**Read for #1435, 2026-12-08 12:08–12:21 UTC.**

```
GET api.mojedelo.com/job-ads-search?pageSize=20&startFrom=N   the call /iskanje-zaposlitve makes (bundle + tab)
    without tenantId/channelId/languageId   400 «Tenant header missing»
    with them                               200 — data.items (20), data.total 3 379
headers from  api.mojedelo.com/uploaded-files/config/www.mojedelo.com/jb.globals.js
              (window.globalsConfig.appConfig — served to every visitor)
```

- The three headers are **routing identifiers, not keys**; the script re-reads
  them from the public configuration on every run and never writes them down.
- The search page carries a reCAPTCHA badge; the bundle reads a
  `recaptchaToken` before the call **but never sends it**, and the page's own
  call carries none. No token is produced or sent.
- Rules: the API path and the configuration are open, certain.

## Why no advert address is composed — do not «repair» this

**Pilot's decision, 2026-12-08 (#1435), option (b).** An item carries no address.
The page builds `/oglas/<slug>/<id>`, the slug produced from the title by the
`slugify` library of its vendor chunk (`{lower: true, strict: true}`, traced on
2026-12-08). But over HTTP the site serves the same 5 323-byte shell on every
path, with **no `/oglas/` link at all**: the links exist only after the
JavaScript has run. A composed address could therefore never be checked against
what the site serves on a given run, and an SPA answers 200 to any path, so
fetching it would prove nothing either. **`url` is the search page
`https://www.mojedelo.com/iskanje-zaposlitve`**; the advert is found there by its
title and employer. Composing the slug would be a guessed URL.

## What a run gives

```
mojedelo.py list   2026-12-08 12:15:24–12:21:04 UTC
  169 pages of 20 · 3 371 distinct adverts · 6 repeats (the list moved)
  total stated 3 379 → 8 short
  country  SI 3 293 · AT 72 · other 6
  filled   title, employer, start date 3 371 · region 3 282 · town 3 232
```

The record: id, board number (`jbqId`), title, employer (or the anonymised
name), town, region, country, categories, start date, work modes, ad type.
**Never emitted**: `adSummary`, free text a poster may fill with a contact. No
advert page is opened.

