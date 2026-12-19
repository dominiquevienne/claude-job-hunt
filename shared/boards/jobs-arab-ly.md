# Board adapter — Jobs-Arab, Libya section (`www.jobs-arab.com/ly/`, Libya): the Sudan section's template — **the list states 529 adverts on 2026-12-19; page 1 is served and `/page/2/` is refused by Cloudflare (403), so `jobs_arab.py list --section ly` reads the 17 newest and ends as partial**

<!-- verified: 2026-12-19 -->

<!-- hosts: www.jobs-arab.com -->
<!-- script: jobs_arab.py -->
<!-- countries: LY -->
<!-- terms-read: none-found · https://www.jobs-arab.com/ · 2026-12-10 -->
<!-- content: measured · **`jobs_arab.py list --section ly`, 2026-12-19 13:26:30–13:26:32 UTC, exit 6: 17 distinct cards on page 1, the list states 529; 17 emitted, posted 2026-11-22 to 12-10 (Tripoli 8, Benghazi 8, Jabal al Gharbi 1); then `/page/2/` HTTP 403 from Cloudflare, named and not read — re-read once at 13:26:48Z, still 403 (md5 `3494160a…`, 5 751 B, body not kept)** · 2026-12-19 -->
<!-- witness: 529 · `"numberOfItems":529` in the list page's own JSON-LD `ItemList` · 2026-12-19 -->

**Terms:** the same host as `jobs-arab-sd.md`, where the site was searched for terms on 2026-12-10 (`none-found`); one host, one reading.

## The adapter

**One script, two sections** (#2499): `jobs_arab.py list --section ly`. Sudan stays the default.
- **The list:** `/ly/job-location/ليبيا/` (the place percent-encoded, as the page writes it), 17 cards a page, newest first.
- **What each card carries:** title, `/ly/jobs/<n>/`, place, posting day («10 ديسمبر 2026»).
- **The key** is `jobs_arab:ly:<n>`.
- **Cards of the other section are not read.** A card that links into `/sd/` is not a Libyan card, and the reverse holds too.

**The walk stops** at the first page whose every dated card was posted before the window (`--days`, 60). The list is newest first, so nothing after that page is younger.
- The site's own `job--notvalid` mark counts by its date too.
- An undated card keeps the walk going.
- With 529 adverts, about 32 pages, this is what keeps a full run from reading 31 pages of the old. The Sudan list, 29 cards, never reached the cut.

**What does not read today.** `/page/2/` and beyond answer 403 from Cloudflare to the declared client. Page 1 is served.
- **Where the run stops:** at page 2, exit 6 (partial), with the URL named.
- **What is read:** page 1 only, which holds the 17 newest adverts, 18 days of posting on 2026-12-19.
- **The tab, 2026-12-19 13:36Z (Q40, pilot's go):** `hote-libre`, then a connected tab on `/ly/job-location/ليبيا/page/2/`. It showed Cloudflare's challenge, «Vérification de sécurité en cours», titled «Un instant…». **Stopped, nothing clicked, the tab closed.** Page 1 stays the reach.
- **Sudan is hit too:** `/sd/job-location/السودان/page/2/`, read once over HTTP at 13:36:05Z, answers 403 from Cloudflare (5 794 B, md5 `a90bd960…`, body not kept). It was read on 2026-12-09. `jobs-arab-sd.md` is not changed here; its walk names the page and exits 6, as here.

**The rules:** `robots.txt` (13:25:28Z) refuses only WordPress paths, `/author/` and `?department=` to `*`. `allowed()` on the list path: open, certain.

**Found by the coverage order of 27.09** (Libya: `libyanjobs-ly.md`, `jobaat-ly.md`, and the regional `bayt.md` and `naukrigulf.md`), by a search in Arabic. The search also named Foras, a UNDP and HRDF matching platform launched in February 2025. Its address was not found: the UNDP page answered 403, and a domain is not guessed.
