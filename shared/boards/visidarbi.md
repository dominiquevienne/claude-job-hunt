# Board adapter — VisiDarbi (`www.visidarbi.lv`, Latvia): an aggregator, shipped as `visidarbi.py` — **a 10-page sample by default (140 emitted), `--full` for the 822 pages under the host's 10 s Crawl-delay**; the overlap declared from the site's own «Avots» attribution; an aggregated card names its source (`aggregated_from`), but no source id is written, so no `same_as`

<!-- verified: 2026-12-09 -->

<!-- hosts: www.visidarbi.lv -->
<!-- script: visidarbi.py -->
<!-- countries: LV -->
<!-- terms-read: forbids-automation · https://www.visidarbi.lv/dokuments/lietosanas-noteikumi-un-privatuma-politika · 2026-12-10 -->
<!-- content: measured · **`visidarbi.py list` (default sample), 2026-12-09 18:50:39–18:53:54Z, exit 0: 10 pages of 822, 0 unread; 140 distinct (30 repeated on a later page), 0 past their deadline; 140 emitted; the page states 11 505, attributed by «Avots» to VisiDarbi.lv 157, NVA.gov.lv 3 784, SS.com 3 662, CV.lv 1 805, Prakse.lv 1 739, Izglitiba.riga.lv 174, Rimi.lv 151, Maxima.lv 32, LikeIT.lv 1.** · 2026-12-09 -->
<!-- content: measured · **`/darba-sludinajumi/kur:latvija?page=2` (200, 278 646 B, 2026-12-09 15:42:19 UTC, Claude-User, no extra header): the same page with page 2 active, 16 adverts of which 13 not on page 1; guard on the exact URL `*`, token `claude-user` (ClaudeBot under `*` too)** · 2026-12-09 -->
<!-- content: measured · **`/darba-sludinajumi/kur:latvija` (200, 278 793 B, 2026-12-09 15:36:15 UTC, Claude-User, no challenge marker): «Atrastas 11516 vakances», 17 adverts `/darba-sludinajums/<slug>`, no pager link — «Vairāk iespēju» buttons only; `*` group allows root and list** · 2026-12-09 -->
<!-- witness: the board's own «11516» — an aggregate that overlaps the other Latvian boards · 2026-12-09 -->
<!-- terms: forbids-automation · the paragraph on the database, before § 2.6 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the paragraph on the database, before § 2.6:

> «Lietotājs nav tiesīgs izveidot nekādus Datubāzes izrakstus vai kopijas vai izmantot to jebkādiem citiem nolūkiem, tajā skaitā, bet ne tikai, izmantojot jebkādas datorprogrammas (lietotnes, šifrus, komandrindu pieprasījumus utt.).»

In English: users may not make any extract or copy of the database, nor use it for any other purpose, by any computer program (applications, ciphers, command-line requests and so on) among other means.

<https://www.visidarbi.lv/dokuments/lietosanas-noteikumi-un-privatuma-politika>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The paragraph lets users read the adverts to contact employers and apply.

**Off by default.** Until the user writes `boards.visidarbi.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `visidarbi.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**What it is:** EURES names VisiDarbi among Latvia's boards. It gathers vacancies from other
sites, so its count overlaps cv-lv, cvmarket-lv and cvvp-lv. Any adapter names the source of an
aggregated advert and never deduplicates silently.

**Where `?page=N` comes from (provenance, pilot's ruling 2026-12-09: navigation, the DYPA class):**
1. The list writes its pager as `<a href="#" data-page="2">` … `<a href="#" data-page="823">Pēdējā</a>`.
   There is no `href`.
2. The site's own `/build/front/front_search_js.918606f3.js` (200, 5 236 B, 15:40:42 UTC) handles the
   click as `var t=a(this).attr("data-page");if(t){var i=l();i.page=t,s(i)}`. Then `s()` ends in
   `window.location.href=Routing.generate(t,e)+"#results"`, with route `front_search_location.lv`
   when a location slug is set. **That is a full-page navigation, not an AJAX call.**
3. The route table the page loads (`/js/routing?callback=fos.Router.setData`, 200, 39 189 B,
   15:41:13 UTC) gives `front_search_location.lv` the tokens `/darba-sludinajumi/kur` + `:{slug}`.
   FOSJsRouting puts parameters that are not tokens into the query string, giving
   `/darba-sludinajumi/kur:latvija?page=2`.
4. One read confirmed it (above): the same page, page 2 active, new adverts. No header was borrowed.

**Weight:** 823 pages. The adapter reads a sample by default (the first pages, with the count
it stands for) and walks every page only under `--full`, as `quebec-emploi` does.

## Shipped 2026-12-09 (#1977): `visidarbi.py` — an aggregator, declared as one

**The route:** `/darba-sludinajumi/kur:latvija?page=N`, the page's own navigation, with the last
page read from «Pēdējā» (822). **The host asks a 10 s `Crawl-delay`**, which is honoured, so 822
pages take about 2 h 20 min. The default therefore reads a declared **sample of 10 pages**, and
`--full` reads them all.

**The overlap is declared, not deduplicated** (pilot, 2026-12-09). The page's «Avots» filter
attributes the stated count to its sources, and the run line prints that attribution:

| Source | Adverts |
|---|--:|
| NVA.gov.lv | 3 784 |
| SS.com | 3 662 |
| CV.lv | 1 805 |
| Prakse.lv | 1 739 |
| VisiDarbi.lv | 157 |
| Four smaller sources | 358 |

The sources sum exactly to the stated 11 505 (18:50Z). **An aggregated card names its source**
(`<span class="source">avots: cv.lv</span>`), carried as `aggregated_from`; VisiDarbi's own and
premium cards name none. **The source's own id is written nowhere**: not on the card, and not on
the advert page, whose application is a modal on VisiDarbi itself. So no record carries
`same_as`. *Corrected 2026-12-09 19:2xZ: this card first said no card names its source; the four
advert pages checked were right, the cards had not been read.* An advert that another board also lists is emitted here as VisiDarbi
shows it. Prakse.lv's own card records the same overlap from its side.

**The list shows VisiDarbi's own adverts first.** The default sample (the first 10 pages) held
140 of its own 157 and **no aggregated card**, so a sample is not representative of the stated
count; the run line says so. Only `--full` is.

**The first adapter misread the aggregated cards.** A `--full` walk (16:58:23–19:16:45Z, exit 6)
read 821 pages and found only 157 adverts, VisiDarbi's own, plus **4 204 cards without a readable
title**: aggregated cards use a bare `class="item"` and an absolute link, which the patterns did
not accept. Both are fixed and tested on a real aggregated card from page 300.

**Some list pages render empty.** The same walk
met **57 pages that answer 200 with the site's shell and no card**. They begin at page 358 and
grow denser deeper in, with every page from 543 to 546 empty. This is the site's own behaviour,
not a reaction to our pace: page 403, re-read alone at 18:49Z, was empty again, while page 404
held 12 cards. By the end of the walk, **164 pages** were unread, the last ones answering HTTP
500. Each such page is named as unread, and the run exits partial (6).

