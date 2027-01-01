# Board adapter — IslandJobHunt (`islandjobhunt.com`, the Caribbean): a job board for several islands, one list per country — **eight countries run on 2026-12-22, 1 226 jobs; two linked lists (Dominican Republic, Suriname) not national and not read**; adapter `islandjobhunt.py` (#2700)

<!-- verified: 2026-12-22 -->

<!-- hosts: islandjobhunt.com -->
<!-- script: islandjobhunt.py -->
<!-- countries: AW BB BS GY JM KN LC TT -->
<!-- terms-read: none-found · https://islandjobhunt.com/ · 2026-12-22 -->
<!-- content: measured · **`islandjobhunt.py list --country <slug>`, 2026-12-22, every run exit 0, under Claude-User — Bahamas 332 (09:48:54Z), Aruba 52, Barbados 209, Guyana 299, Jamaica 11, St Kitts & Nevis 5, St Lucia 40, Trinidad & Tobago 278 (09:57:26–09:58:22Z): 1 226 distinct jobs, 0 that do not read; each run's pages, employers, placed share and stale share are in «The runs» below.** The board states no count · 2026-12-22 -->
<!-- witness: the pager's own links, walked until none was left unread (7 pages); no total is stated, so none is claimed · 2026-12-22 -->
<!-- route: http · 1226 · 2026-12-22 -->
<!-- counts: BS 332 · AW 52 · BB 209 · GY 299 · JM 11 · KN 5 · LC 40 · TT 278 · 2026-12-22 -->

**What it is:** a Caribbean job board. Employers post there, and each job is filed under a country list
(`/jobs/bahamas`, `/jobs/barbados`, `/jobs/jamaica`, `/jobs/trinidad-tobago` …, all linked from `/`). Found on
2026-12-22 by a web search during the coverage pass on the Bahamas (two adapters). Issue #2700.

**Why it matters for a user in the Bahamas:** a large, named list. On 2026-12-22 it had 332 jobs from 127 employers,
among them RelaxAway Half Moon Cay, MSC Cruises, Fidelity Bank (Bahamas), Four Seasons, Cable Bahamas and the Public
Hospitals Authority. It is more than the national service (#447, 220 on 2026-09-13) lists, and each job here names its
employer.

**`countries:` lists the countries run, one by one** (#404). `/` links ten country lists. Eight were run and
entered. Two were run and left out (below). A slug enters the script's table, and that line, only when its run is on
the card.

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

## The runs

One run per country, 2026-12-22, each exit 0, under Claude-User, 2 s between requests. «Placed» means the list itself
places the job in that country; the rest carry no place, or a place elsewhere (remote roles posted to several lists).
«Old» means more than 30 days, an age in months included.

| Country (`--country`) | Time (UTC) | Pages | Jobs | Employers | Placed in the country | Old | Dated from–to |
|---|---|---|---|---|---|---|---|
| Bahamas (`bahamas`) | 09:48:54–09:49:09 | 7 | 332 | 127 | 306 | 135 | 2026-11-24 – 2026-12-22 |
| Aruba (`aruba`) | 09:57:26–09:57:30 | 2 | 52 | 25 | 49 | 17 | 2026-11-24 – 2026-12-22 |
| Barbados (`barbados`) | 09:57:30–09:57:40 | 5 | 209 | 88 | 185 | 79 | 2026-11-24 – 2026-12-22 |
| Guyana (`guyana`) | 09:57:45–09:57:58 | 6 | 299 | 122 | 207 | 122 | 2026-11-24 – 2026-12-22 |
| Jamaica (`jamaica`) | 09:57:58–09:58:00 | 1 | 11 | 11 | 8 | 1 | 2026-12-01 – 2026-12-22 |
| St Kitts & Nevis (`st-kitts-nevis`) | 09:58:00–09:58:02 | 1 | 5 | 2 | 0 (none placed) | 5 | none (all in months) |
| St Lucia (`st-lucia`) | 09:58:02–09:58:05 | 1 | 40 | 25 | 0 (none placed) | 13 | 2026-12-01 – 2026-12-20 |
| Trinidad & Tobago (`trinidad-tobago`) | 09:58:10–09:58:22 | 6 | 278 | 144 | 205 | 142 | 2026-11-24 – 2026-12-22 |

St Lucia and St Kitts & Nevis place no job, but their employers are local: Government of Saint Lucia, The Landings
Resort, Digicel; Pizza Boys and Church's Chicken franchises. Guyana's 92 unplaced jobs are partly remote roles, 48 of
them from one recruiter (Bluelight).

**Two lists run and not read.** `dominican-republic` (09:57:40–09:57:45Z, 2 pages, 99 jobs) placed 1 job in the
Dominican Republic and 78 in the United States (Miami, Boca Raton, Fort Lauderdale …). `suriname` (09:58:05–09:58:09Z,
2 pages, 84 jobs) placed 1 in Suriname and 70 in the United States. They read as keyword matches (bilingual and Spanish
roles, «Dominium», «Dominion»), not national lists. Neither is in the script's table or in `countries:`. A Dominican
or Surinamese user would get one local job among a hundred.

