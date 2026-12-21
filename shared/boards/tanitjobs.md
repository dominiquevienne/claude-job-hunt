# Board adapter — Tanitjobs (`www.tanitjobs.com`, Tunisia): the national board, through the list its own site renders — shipped as `tanitjobs.py`: 2 895 of 2 934 stated, the shortfall measured and explained

<!-- verified: 2026-12-21 -->

<!-- hosts: www.tanitjobs.com, tanitjobs.com -->
<!-- script: tanitjobs.py -->
<!-- countries: TN LY MR -->
<!-- terms-read: personal-use · https://www.tanitjobs.com/terms-of-use/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1787): `tanitjobs.py jobs` at 16:09:33–16:14:31Z read 148 pages of `/jobs/?page=N`, the list stating 2934 offres: 2 895 distinct, 2 895 emitted, 0 unreadable, exit 6 (39 short).** The sitemap names 2 767 adverts, of which 37 never appeared in the walk; walk ∪ sitemap = 2 932. The list shifts while it is paged, as #1130 Hanploi. **Run of 2026-12-21, 02:28:10–02:32:39Z (#2635, the country read from each card's place): 135 pages, «2669» stated, 2 617 distinct, exit 6 (52 short, the same shift). Countries read: TN 2 565, LY 6, FR 4, CD 3, MR 3, CM 2, MA 1, QA 1, and 32 places naming none (null)** · 2026-12-21 -->
<!-- witness: «N offres disponibles» (`<p class="sj-results-count">`), printed beside the distinct count; 20 `sj-job-card` a page after three featured cards · 2026-12-08 -->

**Not only Tunisia (#2635, 2026-12-21).** Until that day every record said `country: TN`. Page 1 then held
«Benghazi, Libye», and the search for Mauritania found TanitJobs ads in Nouakchott. The country now comes from the
last segment of the card's own place (after a comma or a « - »). A place that names no country, or a name not in the
script's table, gives `null`, and nothing is guessed: that covers «Tunis» on its own, and «Tripoli», which may be
Libya or Lebanon. The 2026-12-21 run read eight countries (counts on the `content:` line). **`countries:` keeps TN, LY and MR
only** (pilot's decision, 2026-12-21): it names a market the board exercises, not an ad that strayed. The criterion
applied to that run is Tunisia and its Maghreb neighbours with ads in it (LY 6, MR 3). FR 4, CD 3, CM 2, MA 1 and QA 1
are isolated ads; their records keep their real country, and only the declaration leaves them out.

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
