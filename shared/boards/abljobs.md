# Board adapter — ABLJobs (`abljobs.com`, worldwide): an index of vacancies taken from employers' own careers pages, one page per country, town and field — **Bahamas run on 2026-12-22: «425 live listings», 316 distinct reached and emitted, 109 behind a page the rules refuse**; adapter `abljobs.py` (#2697)

<!-- verified: 2026-12-22 -->

<!-- hosts: abljobs.com -->
<!-- script: abljobs.py -->
<!-- countries: BS -->
<!-- terms-read: none-found · https://abljobs.com/ · 2026-12-22 -->
<!-- content: measured · **`abljobs.py list --country bahamas`, 2026-12-22 09:31:43–09:32:07Z, exit 0, under Claude-User — the country page states «425 live listings»; 13 pages read (the country page and the 12 town and field pages it links), 316 distinct employer addresses, 316 emitted, 0 rows that do not read, 76 employers, first seen by ABLJobs from 2026-09-10 to 2026-12-21.** 109 of 425 are not reachable: each page shows its latest 50 and «See all» leads to `/login.php`, which the rules refuse · 2026-12-22 -->
<!-- witness: the country page's own «425 live listings» against the distinct employer addresses read over its pages · 2026-12-22 -->
<!-- route: http · 316 · 2026-12-22 -->

**What it is:** a worldwide index run by ABL Digital Technologies. Its crawler reads employers' own careers pages and
files each vacancy under a country, a town and a field. Every listing links to the employer's own job page. ABLJobs
holds no ad of its own and takes no application. Found on 2026-12-22 by a web search during the coverage pass on the
Bahamas (two adapters). Issue #2697.

**Why it matters for a user in the Bahamas:** employers who recruit on their own sites appear here and on no national
board: Atlantis, John Bull, EY, United Airlines and dozens more (76 on 2026-12-22). Of the 316 emitted, the national
service (#447) names no employer.

**`countries: BS`: the countries run, one by one.** The board is worldwide. Under the standing rules (#404) a
multi-country adapter counts in each country it is run on, and `countries:` carries only the instances exercised. The
same class as CareerMine (#2684): Q82 (`countries: *`) is not extended. A country slug enters the script's table, and
this line, only when its run is on the card.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 09:28:23Z): HTTP 200, 2 658 B, md5 `30cc556c5449`. `*` allows `/` and refuses
  `/login.php`, `/counter.php`, `/track_jobs.php`, `/archive_export.php`, `/admin_jobs.php`, `/lib/` and
  `/config.sample.php`. A comment says AI crawlers are welcome, deliberately. **No `Crawl-delay`** in the file; our
  `Pace` keeps 2 s between requests. `allowed()` opens `/jobs/bahamas/` and `/jobs/bahamas/nassau/`, `certain: True`.
  The request goes out under **Claude-User**.
- **Terms** (read from `/`, 2026-12-22 09:28:32Z, 200, 48 795 B): the page links no terms or conditions, only
  «Privacy» (`/privacy.html`, 09:29:42Z, «Last updated: 13 December 2026»). That page says visits are recorded to count
  visitors and to keep out automated scrapers; it states no condition of use and forbids nothing. `none-found`.

## The route

`/jobs/<country>/` states «<N> live listings» and shows its latest 50 under «Newest openings». Each row carries the
employer's job address, title, employer, place and the date ABLJobs first saw it. The page links its town and field
pages (`/jobs/bahamas/nassau/`, `/jobs/bahamas/field/sales/` …), each with its own latest 50. The adapter reads the
country page and every such page it links, once each, and removes repeats by the employer's address. «See all N» leads
to `/login.php`, which the rules refuse, so listings beyond those latest 50s are not reachable. The run says how many
of N it reached. Only the slugs in the script's table are requested (today `bahamas`), never a composed one. No
employer page is requested. A linked page that fails, or that has no «Newest openings», makes the run partial (exit 6).

**Measured on 2026-12-22:** `/jobs/bahamas/nassau/` (09:29:54Z, 200, 46 803 B): «63 Openings», 50 rows, links to
`johnbullltde2.applytojob.com` (29), `jobs.inspirededu.com` (13), `careers.ey.com` and others. `/jobs/bahamas/`
(09:30:27Z, 200, 49 007 B): «425 live listings», 50 rows, 12 town and field pages. The page's JSON-LD `ItemList`
(`numberOfItems`) repeats the same count; the adapter reads the visible rows.
