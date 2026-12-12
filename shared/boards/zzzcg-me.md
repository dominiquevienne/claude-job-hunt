# Board adapter — Zavod za zapošljavanje Crne Gore (`www.zzzcg.me`, Montenegro): the public employment service — `zzzcg.py list`, **every page of the list (244 = 244), 8,767 cards but 6,520 distinct ads: the pager repeated 2,247 cards, and the ads it never showed are not measured — at most 2,247 if its stated total is exact; a run takes eight minutes; only ads at most `--max-age` days old (60 by default) are emitted: 1,995**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.zzzcg.me, zzzcg.me -->
<!-- script: zzzcg.py -->
<!-- countries: ME -->
<!-- terms-read: none-found · https://www.zzzcg.me/ · 2026-12-12 -->
<!-- content: measured · **`zzzcg.py list` read `/slobodna-radna-mjesta/` and `/srm/?e-page-740d986=2…244` on 2026-12-09 03:30:41–03:38:51 UTC: 244 of the 244 pages the list states, 8,767 cards, 6,520 distinct ads — 2,247 cards repeated an ad of an earlier page; 17 pages held an ad posted after the oldest of an earlier page. 1,995 emitted (posted 2026-10-12…2026-12-07), 4,525 older counted and never emitted** — title, employer, municipality, education level, kind and `posted` on 1,995 of 1,995, category on 1,975; 520 employers, 25 municipalities (Podgorica 438, Nikšić 160, Bijelo Polje 140, Budva 126); contacts withheld on 0 · 2026-12-09 -->
<!-- witness: `data-max-page="244"` on page 1, `data-page="244"` on the last, which holds 19 cards — 243 × 36 + 19 = 8,767 cards, read equal; the distinct ads are fewer, and the difference is named · 2026-12-09 -->

**Montenegro's public employment service, for the country's second-adapter level, after
`zaposli.py` and `prekoveze.py`. Measured 2026-12-09 03:24:05–03:38:51 UTC; issue #1858. The
address comes from the agency's own published reports.**

```
rules        /robots.txt     `*` withholds /wp-admin/ only; the list and its pager open
                             (certain); no Crawl-delay — the pace is ours, 2 s
the list     /slobodna-radna-mjesta/   «Slobodna radna mjesta», canonical /srm/
                             (WordPress, Elementor): 36 `e-loop-item` cards a page
the pager    the page's own `e-load-more-anchor` — data-page, data-max-page, data-next-page
                             (/srm/?e-page-740d986=N); the last page still names N+1
sitemaps     /sitemap_index.xml   312 `oglas-sitemap*.xml` (200 ads each, 2021 → August
                             2026): the archive of ad pages, not a route — none of December
the ad page  /oglas/<number>/      «Važi do», salary, terms — and the employer's telephone,
                             e-mail and street: never opened
```

**«Current» is a label, not a state.** Every card is tagged `srm_tip-aktuelna`, and the
taxonomy page `?srm_tip=aktuelna` agrees (877 pages of 10); but page 244 of 244 was dated
**January 2026**. The list is the year's archive. **The window** (`--max-age DAYS`, 60 by
default, the age counted in Europe/Podgorica, as for PunaJuaj, #1853): only ads posted at most
that many days ago are emitted; the older are counted and never emitted.

**The whole list is walked, every time.** The list is not reliably newest first: on the first
run page 23 held an ad of 23 November after one of 13 November on an earlier page, and on the
full walk 17 pages did the same. No page can be taken as the last one inside the window, so
the walk reads all the pages the list states and filters after. **This board is slow: a run
takes about eight minutes** (244 pages at two seconds a page; 03:30:41–03:38:51 UTC on
2026-12-09), whatever `--max-age` says — only `--pages N` shortens it, as a declared sample. The pages that break the order are counted and printed.

**The pager's hole.** Every ad of a day carries the same date (the taxonomy page shows
`datetime="2026-12-07T00:00:00+02:00"` on all of them), and the pager does not order a day's
ads the same way from one page to the next: **page 2 repeated 30 of page 1's 36 cards, on two
requests out of two** — deterministic, not a race. Each repeated card fills a slot another ad
could have held: **2,247 repeats counted on 2026-12-09, a quarter of the cards. How many ads
were never shown, to us or to anyone browsing, is NOT measured — at most 2,247, if the total
the list states (244 pages of 36) is exact.** The run prints the repeats; it does not recover
anything (the pilot's decision, 2026-12-09: the taxonomy list `?srm_tip=aktuelna` has the same
ties and no employer, so it is not walked as a complement). The page's filters (municipality, category) are script buttons whose calls would have to
be composed — never done. The sitemaps stop in August.

**What never leaves.** Each card carries a **street address** (`POLJE BB`) under a marker
icon; the adapter reads each line by its icon (building, calendar) and never reads that one.
The site's footer lists the agency's own address and e-mail as plain list lines, without
those icons, so no line of it is read. Title and employer are scrubbed of telephones and e-mails all the
same (none on the run).

**Fields.** `id` and `ledger_id` (`zzzcg:<ad number>`), `url`, `title`, `employer`,
`municipality`, `category`, `education`, `kind` and `srm_tip` as the site's own slugs
(`bijelo-polje`, `vii-1`), and `posted`. 20 of the 1,995 carry no category class.

**Exit codes.** 2: the first page in error or without a card (read twice, ten seconds apart).
6: a later page in error or without a card, or a next page that is not the list's own; the
rows read are printed. 7/8: the rules refuse or cannot be read.

## What the terms of use say

Read on 2026-12-12: the links of the page were searched for terms, conditions and legal notices.

The site links no terms of use from its home page. The privacy page it links was read too. Nothing was found to quote; this is not a permission.
