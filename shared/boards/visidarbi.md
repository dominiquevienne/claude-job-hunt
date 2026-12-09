# Board measurement — VisiDarbi (`www.visidarbi.lv`, Latvia): an aggregator of Latvian vacancies — «Atrastas 11516 vakances», 17 adverts server-rendered, no pager in the HTML; adapter to build (#1977)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.visidarbi.lv -->
<!-- script: none -->
<!-- countries: LV -->
<!-- content: measured · **`/darba-sludinajumi/kur:latvija` (200, 278 793 B, 2026-12-09 15:36:15 UTC, Claude-User, no challenge marker): «Atrastas 11516 vakances», 17 adverts `/darba-sludinajums/<slug>`, no pager link — «Vairāk iespēju» buttons only; `*` group allows root and list** · 2026-12-09 -->
<!-- witness: the board's own «11516» — an aggregate that overlaps the other Latvian boards · 2026-12-09 -->

**What it is:** EURES names VisiDarbi among Latvia's boards. It gathers vacancies from other
sites, so its count overlaps cv-lv, cvmarket-lv and cvvp-lv. Any adapter names the source of an
aggregated advert and never deduplicates silently.

**The open question:** the HTML holds no pager. Before any code, find the data address the page's
own script uses for the next results, and check it against the rules before any tab is opened.
