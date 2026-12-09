# Board measurement — Jobfind.gr (`www.jobfind.gr`, Greece): a national job board — server-rendered category lists with a `?pageid=N` pager, «Marketing (257)» on one; no challenge; adapter to build (#1972)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.jobfind.gr -->
<!-- script: none -->
<!-- countries: GR -->
<!-- content: measured · **`/JobAds/Marketing/all/GR/Theseis_Ergasias` (200, 276 494 B, 2026-12-09 15:24:40 UTC, Claude-User, no challenge marker): «(257)», 35 adverts `/JobAd/View/GR/Theseis_Ergasias/<uuid>/`, pager `?pageid=2…8`; the search page links ~20 such category lists; `*` group allows all of them, ClaudeBot under `*` too** · 2026-12-09 -->
<!-- witness: the per-category counts the lists state, e.g. 257 for Marketing — their sum overcounts adverts filed under several categories · 2026-12-09 -->

**The route:** `/` links `/JobAdsSearch/GR/Theseis_Ergasias`. That page holds no adverts of its own
and links the category lists `/JobAds/<Category>/all/GR/Theseis_Ergasias`. Each list is server-rendered,
states its count and writes its own `?pageid=N` pager. There is no JSON-LD. The advert pages are
`/JobAd/View/GR/Theseis_Ergasias/<uuid>/`.

**Rules:** Claude-User and ClaudeBot both fall under `*`, which allows the root, the search page,
the category lists, `?pageid=2` and the adverts. Each was checked by `allowed()` on the exact path.

**Also measured for GR the same day:** `www.xe.gr` (Χρυσή Ευκαιρία) names `Claude-User` and refuses
`/`. That is bound 1, so nothing was fetched.
