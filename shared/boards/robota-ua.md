# Board measurement — robota.ua (`robota.ua`, Ukraine): one of the two largest Ukrainian boards — **the declared client gets a Cloudflare challenge; a real browser tab is served the national list `/zapros/ukraine` directly: «95 594 вакансії», 4 780 pages**: a browser route

<!-- verified: 2026-12-08 -->

<!-- hosts: robota.ua, www.robota.ua -->
<!-- script: none -->
<!-- countries: UA -->
<!-- terms-read: no-clause · https://images.cf-rabota.com.ua/2026/08/terms_of_use_seeker_08.2026.pdf · 2026-12-13 -->
<!-- content: measured · **95594 vacancies stated by `https://robota.ua/zapros/ukraine` («95 594 вакансії») in a real browser tab, 12:55:40–12:56:50 UTC — the document answered 200 itself (`navigate`, 0 redirect), no interstitial and no widget; pager `/zapros/ukraine/params;page=N` up to 4 780. The root states «95 594 актуальних вакансій від 25 710 компаній». Rules read from the tab (616 B): `*` refuses only `/data/content/`, `/cvphotos/`, `/banner.aspx`, `/Export/*`** · 2026-12-08 -->
<!-- content: indeterminate · **`https://robota.ua/` 403 ×2 (5 493 / 5 492 B, md5 moving, `server: cloudflare`), «Just a moment...»; `/robots.txt` 403 (5 533 B), rules unread, `certain: False`. A press study reports 108 100 active vacancies at the end of August — reported, not measured** · 2026-12-07 -->
<!-- witness: the list's own «95 594 вакансії» · 2026-12-08 -->
<!-- route: browser · 95594 · 2026-12-08 -->
<!-- witness: none read · 2026-12-07 -->

## The browser is served the national list directly

**Read for #1492, 2026-12-08 12:55:30–12:57:00 UTC, one tab.**

```
a real browser   /                 200 (navigate, 0 redirect, history 2), no interstitial
                                   «95 594 актуальних вакансій від 25 710 компаній»
                 /robots.txt       read from the page: 200, 616 B — groups *, bingbot, slurp,
                                   googlebot, yandex, jooblebot; Claude not named;
                                   * refuses /data/content/, /cvphotos/, /banner.aspx, /Export/*
                                   Sitemap: https://robota.ua/sitemap.xml (not read)
                 /zapros/ukraine   200 (navigate, 0 redirect), no interstitial, no widget
                                   «Робота в Всій Україні — 95 594 вакансії»
                                   pager /zapros/ukraine/params;page=N … 4780 (20 a page)
```

- **Bound 1**: our client cannot read the rules (403, `certain: False`, an
  absence under #283). **The rules that count here are the ones the browser
  was served.** The list and its pager are covered by none of the `*` lines.
  `/cvphotos/` is refused and is never requested; résumés are never read.
- **Bound 2**: the challenge stands in front of the CLIENT. The tab was served
  at once. Nothing was solved, clicked or bypassed. **A tab that ever shows the
  challenge is recorded as such, and the sweep stops there.**

### The recipe a sweep follows

1. Open `https://robota.ua/zapros/ukraine` in the user's browser (take the
   guard on that exact path first). **If the page shows «Just a moment...» /
   «Un instant…» or a checkbox, stop: `checked_run.py browser robota-ua
   --antibot`.**
2. Read «<n> вакансії». `<n>` is the witness.
3. Each advert is a link `/company<id>/vacancy<id>`. Read the title, the
   employer, the city and the pay from the card. Follow the pager's own
   `params;page=N` links.
4. 95 594 at 20 a page is 4 780 pages. **By default a sweep is a DECLARED
   SAMPLE** (the first pages, newest first, at a steady pace). The full walk is
   an explicit option. A total is never rebuilt from filters or cities.
   Pass the distinct adverts read as `--listed` and `<n>` as `--witness`.

**Not established**: whether the declared sitemap lists the vacancies (not
read), and what an advert page adds (none was opened).
**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
GET https://robota.ua/             403 ×2 «Just a moment...»
GET https://robota.ua/robots.txt   403
```

A tab next — never a solver.

## What the terms of use say

Read on 2026-12-13 by `bin/fetch-body.py` (the PDF the footer's «Умови користування» link opens), in Ukrainian: the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in the page's language too) were searched, then their paragraphs read.

The terms for job seekers, Robota International LLC, § 3.4: no malicious software, no action that disrupts the site, no unlawful collection or processing of other users' personal data, no spam. No robot, no rule on reading or copying the adverts is named.
