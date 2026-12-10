# Board adapter — Tanitjobs (`www.tanitjobs.com`, Tunisia): the national board, through the list its own site renders — shipped as `tanitjobs.py`: 2 895 of 2 934 stated, the shortfall measured and explained

<!-- verified: 2026-12-08 -->

<!-- hosts: www.tanitjobs.com, tanitjobs.com -->
<!-- script: tanitjobs.py -->
<!-- countries: TN -->
<!-- terms-read: personal-use · https://www.tanitjobs.com/terms-of-use/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1787): `tanitjobs.py jobs` at 16:09:33–16:14:31Z read 148 pages of `/jobs/?page=N`, the list stating 2934 offres: 2 895 distinct, 2 895 emitted, 0 unreadable, exit 6 (39 short).** The sitemap names 2 767 adverts, of which 37 never appeared in the walk; walk ∪ sitemap = 2 932. The list shifts while it is paged, as #1130 Hanploi · 2026-12-08 -->
<!-- witness: «N offres disponibles» (`<p class="sj-results-count">`), printed beside the distinct count; 20 `sj-job-card` a page after three featured cards · 2026-12-08 -->

**The rules (2026-12-08):** `/robots.txt` → 200, 3 774 B. `User-agent: *` gets `Allow: /`.
The rules refuse the keyword search (`/*keyword`), the `searchID`/`backPage` lists, the CVs
and the private areas, each with the site's own reason written beside it. Those paths are
never asked. Only PetalBot is named, and there is no `Crawl-delay`, so 2 s are ours.

**The route:** `/jobs/?page=N`, rendered server-side.
- The cards after the results header are read: 20 of the list, plus three featured cards
  that open every page.
- The featured cards carry an empty date and are outside page 1's JSON-LD `ItemList`. They
  are real adverts of the board, so each is emitted once with `posted: null`.

**Each advert:** id, address `/job/N/<slug>/`, title, employer, place, contract, date
(dd/mm/yyyy). The recruiter's teaser is counted, never copied.

**Why a full run is partial:** the list is ordered by activation date and slides while it is
paged, so about 1 % of the adverts are never served. The sitemap shows it: 37 adverts it
names were never seen in the walk. The sort menu goes through `searchId`, which the rules
refuse. The run states the shortfall and exits 6, and nothing is guessed.
