# Board adapter — Jobsquare (`www.jobsquare.ma`, Morocco; its Laâyoune and Dakhla pages for Western Sahara) — `jobsquare.py`, on its own list and city pages: **Laâyoune 2 of «2», Dakhla 8 of «8», equal; the whole list 1 599 of «1 615», 16 short (2026-12-23)** (#2809)

<!-- verified: 2026-12-23 -->

<!-- hosts: www.jobsquare.ma -->
<!-- script: jobsquare.py -->
<!-- countries: MA EH -->
<!-- terms-read: personal-use · https://www.jobsquare.ma/terms-of-use/ · 2026-12-23 -->
<!-- content: measured · **`jobsquare.py list --city laayoune` and `--city dakhla`, 2026-12-23 15:27:16Z, exit 0: 2 of «2» and 8 of «8», equal, all 10 placed in Laâyoune-Sakia El Hamra or Dakhla-Oued Ed-Dahab (EH), dated 2026-11-04 to 2026-12-17. `jobsquare.py list`, 15:27:22–15:30:03Z, exit 6: 81 pages, 1 599 distinct offers against «1 615 offres disponibles», 16 short, 0 unreadable, 0 older than 60 days, dated 2026-10-30 to 2026-12-23.** The 16 are not explained · 2026-12-23 -->
<!-- witness: stated — «N offres disponibles» on each list; Laâyoune 2 = 2, Dakhla 8 = 8, the whole list 1 599 against 1 615 · 2026-12-23 -->
<!-- route: http · 1599 · 2026-12-23 -->
<!-- counts: EH 10 · 2026-12-23 -->

**What it is:** Jobsquare, a Moroccan job board run by Skills Square SARL. It has city and region pages, including
Laâyoune and Dakhla, which it files under Morocco's regions. Found on 2026-12-23 by a web search during the coverage
pass on Western Sahara (1 adapter before this one, `bayt.md`; the country was searched in #412). Issue #2809.

## The rules and the terms

- **`robots.txt`** (15:25:27Z, 200, 5 005 B):
  - A group names Claude-User (with other AI agents) and allows `/`.
  - CV pages, search parameters (`searchID`, `searchId`, `backPage`, `user_group_id`), admin and listing-editing paths are refused. `?page=N` is not.
  - No `Crawl-delay`; our `Pace` keeps 2 s.
- **Terms of use** (`/terms-of-use/`, «mise à jour : 12/12/2026», read 15:25:43Z, before any list):
  - §2 allows consulting the content and downloading «une copie unique à des fins strictement personnelles et non commerciales».
  - §3 forbids disrupting the site or overloading it unreasonably.
  - Nothing names robots, scraping, automated access or AI.
- **Legal notice** (`/mentions-legales/`, «22 décembre 2026», read 15:25:46Z): «Toute reproduction ou réutilisation du contenu du site sans autorisation écrite préalable est interdite».
- **Class `personal-use`:** the user reads for their own job search, keeps one copy and republishes nothing. One request every 2 s is not a load.

## The route

- **Which pages:**
  - `/jobs/` is the whole board, linked from `/`.
  - `--city laayoune` reads `/cities/emploi-laayoune/` and `--city dakhla` reads `/cities/emploi-dakhla/`. Both are linked from `/`. No other city is named, and nothing is composed.
- **What each page holds:** each states «N offres disponibles» and shows 20 cards a page.
- **The pager** links `?page=K` in a window. The walk follows `?page=K+1` while the page it is on links it.
- **A card** is `<div class="sj-job-card" id="<id>">`, with the title, the company, the place («City, Region, Maroc»), the contract type and the date shown.
- **The ledger key is `jobsquare:<id>`.**
- **No closing date is shown.** A card dated more than 60 days ago is emitted and counted as likely stale (0 on 2026-12-23).
- **`country` is `EH`** only for a card whose place names Laâyoune-Sakia El Hamra or Dakhla-Oued Ed-Dahab, and `MA` otherwise. The place as written is kept.
- **Partial runs (exit 6):** a count that differs from the stated N, a failed or empty page, an unreadable card, or no stated count.

**The whole list was 16 short on 2026-12-23**: 1 599 distinct offers against «1 615», over 81 pages in 2 min 41 s.
The cause is not established. Offers moving between pages while new ones are posted during the walk would produce
it, but that was not measured. The city pages, read in one page each, were equal.
