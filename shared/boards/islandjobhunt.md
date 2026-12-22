# Board adapter — IslandJobHunt (`islandjobhunt.com`, the Caribbean): a job board for several islands, one list per country — **Bahamas run on 2026-12-22: 332 jobs over 7 pages, 127 employers, 135 of them more than a month old**; adapter `islandjobhunt.py` (#2700)

<!-- verified: 2026-12-22 -->

<!-- hosts: islandjobhunt.com -->
<!-- script: islandjobhunt.py -->
<!-- countries: BS -->
<!-- terms-read: none-found · https://islandjobhunt.com/ · 2026-12-22 -->
<!-- content: measured · **`islandjobhunt.py list --country bahamas`, 2026-12-22 09:48:54–09:49:09Z, exit 0, under Claude-User — 7 pages walked (every page the pager links), 332 distinct jobs, 332 emitted, 0 that do not read, 127 employers; 306 placed in the Bahamas by the list, 26 with no place. By date: 197 aged in hours, days or weeks (posted 2026-11-24 to 2026-12-22), 135 aged «1m ago» to «5m ago», counted as more than 30 days old and emitted with no day.** The board states no count · 2026-12-22 -->
<!-- witness: the pager's own links, walked until none was left unread (7 pages); no total is stated, so none is claimed · 2026-12-22 -->
<!-- route: http · 332 · 2026-12-22 -->

**What it is:** a Caribbean job board. Employers post there, and each job is filed under a country list
(`/jobs/bahamas`, `/jobs/barbados`, `/jobs/jamaica`, `/jobs/trinidad-tobago` …, all linked from `/`). Found on
2026-12-22 by a web search during the coverage pass on the Bahamas (two adapters). Issue #2700.

**Why it matters for a user in the Bahamas:** a large, named list. On 2026-12-22 it had 332 jobs from 127 employers,
among them RelaxAway Half Moon Cay, MSC Cruises, Fidelity Bank (Bahamas), Four Seasons, Cable Bahamas and the Public
Hospitals Authority. It is more than the national service (#447, 220 on 2026-09-13) lists, and each job here names its
employer.

**`countries: BS`: the countries run, one by one** (#404). The board serves other islands too. A country slug enters
the script's table, and this line, only when its run is on the card.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 09:45:29Z): HTTP 200, 688 B, md5 `e87ed7824d6e`. `*` refuses only `/rss/` and
  asks for **`Crawl-delay: 1`**. Fifteen named crawlers (SEO and search bots) are refused everything; neither of our
  names is among them. `allowed()` opens `/` and `/jobs/`, `certain: True`, `crawl_delay: 1.0`. Our `Pace` keeps
  2 s, longer than the 1 s asked. The request goes out under **Claude-User**.
- **Terms** (read from `/`, 2026-12-22 09:45:46Z, 200, 666 281 B): the page links no terms, conditions or privacy
  page. Its footer has RSS, Jobs and Contact Us only. `none-found`.

## The route

`/jobs/bahamas` (2026-12-22 09:46:08Z, 200, 580 186 B) holds 50 jobs, each a `data-jobId` block with its page, title,
employer (a `/companies/` link), contract, place («Nassau, BS») and an age («3d ago»). The pager links `?page=N`. The
adapter walks to the lowest-numbered page linked and not yet read, and stops when every linked page is read. A linked
page that fails or holds no job makes the run partial (exit 6). It requests no job page. Only the slugs in the
script's table are requested (today `bahamas`), never a composed one, and no other query than `page=N`.

**Ages.** The list prints a relative age. **«Nm» is months, not minutes:** the list runs newest first, and «1m ago»
follows «4w ago». An age in hours, days or weeks gives `posted` (to the day for days, to the week for weeks). An age in
months or years gives none; the run counts it as more than 30 days old and still emits it. The pilote's rule for weak
boards: emit by date, and say how many are stale.
