# Board adapter — Liberia HR Jobs (`liberiahrjobs.com`, Liberia): «the biggest job board in Liberia» by its own account — shipped as `liberiahrjobs.py`: **the newest advert sitemap's last 60 days, each advert's JobPosting read — 29 open on 2026-12-09, the same 29 the home page shows**

<!-- verified: 2026-12-09 -->

<!-- hosts: liberiahrjobs.com -->
<!-- script: liberiahrjobs.py -->
<!-- countries: LR -->
<!-- terms-read: none-found · https://liberiahrjobs.com/ · 2026-12-10 -->
<!-- content: measured · **`liberiahrjobs.py list` (default window 60 days), 2026-12-09 14:45:23–14:49:51Z, exit 0: `iwj_job-sitemap4.xml` 615 adverts, 132 within the window or without `lastmod`, 29 emitted (open), 103 past their `validThrough`, 0 without a JobPosting, 0 unread. A run over the WHOLE file (`--window 300`, 14:21:05–14:41:46Z) emitted the same 29 ids; the oldest open advert's `lastmod` was 16 days old, one had none.** ab's measurement of `/` (14:05:23Z: 29 open of 36) is kept below. · 2026-12-09 -->
<!-- witness: none — the board states no open count · 2026-12-09 -->

**Measured 2026-12-09 for Liberia's level «the lowest first»; issue #1949.** The address
comes from a web search.

**The rules** (`/robots.txt`, 200, 4 611 B, 14:06:10Z): `User-agent: *` / `Allow: /`, with
`sitemap.xml` and numbered `sitemapN.xml` declared. Nothing is refused.

**The transport:** `/` was read twice, 200 both times, with identical bodies and no challenge
marker.

**The site:** WordPress, with the InWave `injob` / `iwjob` job theme and `admin-ajax.php`. The
home page mixes expired adverts with open ones, so a deadline filter is part of the record and
not optional.

**Not established:** how the open list is walked (the theme's list page or the sitemaps,
filtered to `/job/`). The sitemaps are unread. Candidate pages and contacts are never read.

## Shipped 2026-12-09 (#1949): `liberiahrjobs.py`

**The route.** `/sitemap.xml` (the index) names numbered `iwj_job-sitemapN.xml` files; the adapter
reads **the one with the highest number**, keeps the `/job/<slug>/` entries whose `lastmod` is at
most `--window` days old (default 60) or carries none, and reads each advert's `JobPosting`
(`title`, `hiringOrganization`, `jobLocation`, `datePosted`, `validThrough`). An advert whose
`validThrough` has passed is not emitted. **Only the `KEEP` keys leave** (#75): source, country,
ledger_id, id, url, title, employer, location, posted, closes. 2 s between requests (no `Crawl-delay`).

**Why the window is 60 days.** Measured over the whole newest file (615 adverts read, 14:21–14:41Z):
29 open, and the oldest open one's `lastmod` was 16 days old. 60 days is close to four times that,
at 132 reads instead of 615, and it is the repository's convention for a window.

**Never read:** the theme's `admin-ajax.php` (a library's internal call), the candidate sitemaps,
candidate pages, and contacts. **Not covered:** an advert still open whose `lastmod` is older than
the window. The site states no open count, so the run's line names what it read and set aside.

## Repaired after the health check (2026-12-10)

The JSON-LD writes its text escaped («Legal &#038; Regulatory», «PSD Liberia (M/W) &#8211; …»), and
5 of 15 rows carried the entities as they stood (#2233). Title, employer and place are now decoded:
0 of 15 on the run of 2026-12-10.
