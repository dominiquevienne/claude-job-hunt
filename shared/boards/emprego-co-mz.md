# Board adapter — emprego.co.mz (Mozambique): the adverts of its own job sitemaps, read one by one — shipped as `vagasmz.py --host emprego` (#1920), **56 open of 214 read (2026-12-09)**, none past its closing date

<!-- verified: 2026-12-09 -->

<!-- hosts: www.emprego.co.mz -->
<!-- script: vagasmz.py -->
<!-- countries: MZ -->
<!-- terms-read: personal-use · https://www.emprego.co.mz/termos-e-condicoes/ · 2026-12-10 -->
<!-- content: measured · **56 open adverts emitted of 214 modified in 60 days and read, 158 past their closing date and not emitted, 0 undated, 0 unreadable** — `vagasmz.py jobs --host emprego`, 2026-12-09 10:10:16–10:17:31Z; the job sitemaps are an archive back to 2013 (25 files), so the window bounds what is read and each advert's own date decides · 2026-12-09 -->
<!-- witness: none — the site states no total; the job sitemaps list every advert since 2013, open or not · 2026-12-09 -->

**Found 2026-12-09** by a web search for Mozambique's public employment service. It wasn't on
the Mozambique page and no issue named it.

**Access, 2026-12-09, declared client (`bin/fetch-body.py`):** `/robots.txt` 200
(09:51:39Z, served from `www.`). Its `*` group refuses the WordPress internals, the feeds,
`/api/account`, the oauth callbacks and `/*.php$`; nothing on our path. `/` 200: an
application shell that names no list endpoint, so none is guessed.

## Shipped 2026-12-09 — `vagasmz.py --host emprego` (#1920)

- **Candidates:** `sitemap_index.xml` declares 25 `job-sitemap*.xml`, back to 2013, an
  archive. Only the files and entries whose `lastmod` is inside `--days` (60 by default) are
  read. The sitemap also lists the list root `/vaga/`, which is not an advert and is skipped.
- **Each advert's JobPosting decides.** `validThrough` agreed with the page's «Expira
  DD.MM.AAAA» on every advert read. The earlier of the two is used, and both are carried.
- **Live, 10:10:16–10:17:31Z:** 214 read, **56 emitted** (the earliest closing 2026-12-10),
  158 expired, 0 undated, 0 unreadable, exit 0. Title, employer, place, posting and closing
  dates filled on every row. Maputo 16, Cabo Delgado 9, Pemba 7 the most frequent places.

No advert body is carried, so no contact is carried.
