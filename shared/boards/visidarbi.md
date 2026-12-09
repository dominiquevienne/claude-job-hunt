# Board measurement — VisiDarbi (`www.visidarbi.lv`, Latvia): an aggregator of Latvian vacancies — «Atrastas 11516 vakances», 17 adverts server-rendered, 823 pages reached by the page's own navigation `?page=N`; adapter to build (#1977)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.visidarbi.lv -->
<!-- script: none -->
<!-- countries: LV -->
<!-- content: measured · **`/darba-sludinajumi/kur:latvija?page=2` (200, 278 646 B, 2026-12-09 15:42:19 UTC, Claude-User, no extra header): the same page with page 2 active, 16 adverts of which 13 not on page 1; guard on the exact URL `*`, token `claude-user` (ClaudeBot under `*` too)** · 2026-12-09 -->
<!-- content: measured · **`/darba-sludinajumi/kur:latvija` (200, 278 793 B, 2026-12-09 15:36:15 UTC, Claude-User, no challenge marker): «Atrastas 11516 vakances», 17 adverts `/darba-sludinajums/<slug>`, no pager link — «Vairāk iespēju» buttons only; `*` group allows root and list** · 2026-12-09 -->
<!-- witness: the board's own «11516» — an aggregate that overlaps the other Latvian boards · 2026-12-09 -->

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
