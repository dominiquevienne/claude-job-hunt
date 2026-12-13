# Board measurement — Karieri.bg (`www.karieri.bg`, Bulgaria): the board aimed at senior roles — **the declared client gets a Cloudflare challenge; a real browser tab is served `/jobs` directly: 10 adverts, no count, no pager, against the 11 of its job sitemap**: a small board, a browser route

<!-- verified: 2026-12-08 -->

<!-- hosts: www.karieri.bg, karieri.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- terms-read: forbids-automation · https://www.economedia.bg/show.php?guid=550170&lang=bg · 2026-12-13 -->
<!-- terms: forbids-automation · Economedia terms § 5: bots, spiders, scrapers, crawlers, AI training · 2026-12-13 -->
<!-- content: measured · **10 adverts `/job/<id>_<slug>` on `https://www.karieri.bg/jobs` in a real browser tab, 12:49:30–12:51:30 UTC — the document answered 200 itself (`navigate`, 0 redirect), no interstitial and no widget; the page states no count and has no pager. The declared job sitemap (`sitemap_jobpositions.xml` → `sitemap_jobpositions_0.xml.gz`, lastmod 2026-11-26) lists 11: 8 in common, 2 newer only on the list (5231, 5233), 3 only in the sitemap (5224–5226)** · 2026-12-08 -->
<!-- content: indeterminate · **`https://www.karieri.bg/` 403 ×2 (5 481 / 5 484 B, md5 moving, `server: cloudflare`), «Just a moment...»; `/robots.txt` 200 (1 316 B), `*` open on `/`, three sitemaps declared — `sitemap_jobpositions.xml` answers 403 (5 580 B), the same challenge** · 2026-12-07 -->
<!-- witness: the declared job sitemap — 11 entries, 8 shared with the 10 listed · 2026-12-08 -->
<!-- route: browser · 10 · 2026-12-08 -->
<!-- witness: none read · 2026-12-07 -->

## The browser is served the whole list on one page

**Read for #1485, 2026-12-08 12:48:40–12:51:30 UTC, one tab.**

```
a real browser   /       200 (navigate, 0 redirect, history 2), no interstitial
                 /jobs   200 (navigate, 0 redirect), «Обяви за работа - Karieri.bg»
                         10 adverts /job/<id>_<slug> — ids 5128 … 5233
                         no count stated, no pager; a scroll loads nothing more
                 sitemap_jobpositions.xml   200, one child, sitemap_jobpositions_0.xml.gz
                         (read from the page and decompressed in memory, no download)
                         11 adverts — ids 5128 … 5230, every lastmod 2026-11-26
compared         8 in both · only on the list 5231, 5233 · only in the sitemap 5224, 5225, 5226
```

- **Bound 1**: the rules (1 316 B) are read by our tool and open, certain, on
  `/jobs`, `/jobs?page=2` and the sitemap.
- **Bound 2**: the challenge stands in front of the CLIENT. The tab was served
  at once. Nothing was solved, clicked or bypassed. **A tab that ever shows the
  challenge is recorded as such, and the sweep stops there.**

**A small board.** The ten adverts are the whole list. The sitemap is a
dated rebuild (every `lastmod` the same day), so it lags: the two newest
adverts are not in it yet, and three it still lists are no longer shown.
It is a second enumeration, not a count to equal.

### The recipe a sweep follows

1. Open `https://www.karieri.bg/jobs` in the user's browser (take the guard on
   that exact path first). **If the page shows «Just a moment...» or a
   checkbox, stop: `checked_run.py browser karieri --antibot`.**
2. Each advert is a link `/job/<id>_<slug>`. Read the title, the employer, the
   place and the contract from the card.
3. Read the declared job sitemap the same way (index, then its `.gz` child,
   from the page). Report both counts and both differences. Neither is said to
   be the board's total.

**Not established**: whether a longer list would page (`/jobs?page=2` was
not requested; nothing links it), and what an advert page adds (none was
opened).
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.karieri.bg', '/')        open, certain
GET https://www.karieri.bg/                   403 ×2 «Just a moment...»
GET https://www.karieri.bg/sitemap_jobpositions.xml   403
```

A tab next — never a solver.

## Refused in writing by the publisher

> «Всяко автоматизирано извличане, индексиране, сканиране, сваляне или анализиране на текст, данни, изображения или друго съдържание от Сайтовете и Приложенията на Икономедиа без изричното писмено съгласие е строго забранено. Забраната обхваща използването на каквито и да било автоматизирани системи, софтуер, роботи (bots), паяци (spiders), скриптове (scripts), "scrapers" или "crawlers".»

<https://www.economedia.bg/show.php?guid=550170&lang=bg>, read 2026-12-13 in a tab, § 5 «Защита срещу автоматизирано анализиране и обучение на ИИ». Karieri.bg's own terms (<https://www.karieri.bg/terms>, read the same day) say that they form ONE contract with «Общите условия за ползване на сайтовете на Икономедиа», so this clause binds the board.

In English: any automated extraction, indexing, scanning, downloading or analysis of text, data, images or other content from Economedia's sites without express written consent is strictly forbidden; the ban covers any automated system, software, robots (bots), spiders, scripts, scrapers or crawlers. The same section forbids using the content to train AI.

§ 6 announces technical blocking and a claim for all damages, and names no sum. The rules file names no AI agent as allowed (it refuses GPTBot, ChatGPT-User, CCBot and others), so nothing more permissive stands against the clause (Q52).

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.karieri.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.
