# Board adapter — MMO Emprego (`emprego.mmo.co.mz`, Mozambique): the jobs section of the Mozambican site MMO — **26 vacancies, every one the declared sitemap lists, on 2026-12-21**; adapter `mmoemprego.py` (#2643)

<!-- verified: 2026-12-21 -->

<!-- hosts: emprego.mmo.co.mz -->
<!-- script: mmoemprego.py -->
<!-- countries: MZ -->
<!-- terms-read: personal-use · https://emprego.mmo.co.mz/termos/ · 2026-12-21 -->
<!-- content: measured · **`mmoemprego.py list`, 2026-12-21 02:51:38–02:52:33Z, exit 0: 27 addresses in the declared `job_listing-sitemap.xml`, 26 vacancy pages read, 26 emitted, 0 unreadable; every page states `addressCountry` MZ; posted 2026-12-14 to 2026-12-21** · 2026-12-21 -->
<!-- witness: none stated — the site writes no count; the list `/vagas-em-mocambique/` showed 12 links at 02:47Z, its first page only · 2026-12-21 -->
<!-- route: http · 26 · 2026-12-21 -->

**What it is:** MMO Emprego (`emprego.mmo.co.mz`), the jobs section of the Mozambican news and services site MMO,
built on WordPress with a job-board plugin. NGOs, companies and recruiters post there; each vacancy page carries a
schema.org `JobPosting`. Found by the national pass on Mozambique (2026-12-21). Issue #2643.

**Rules (`robots.txt`, 2026-12-21 02:47Z):** one `*` group that refuses only `/wp-admin/`, `/app/`, `/livros/`,
`*/feed*` and `/*.pdf$`; no AI agent named; no crawl delay (2 s is ours). It **declares** two sitemaps, `sitemap.xml`
and `job_listing-sitemap.xml`; the adapter reads the second from that declaration, never by composing it.

**Terms (`/termos/`, read 2026-12-21 02:47Z): `personal-use`.** «O Utilizador poderá descarregar ou copiar material
estritamente para uso pessoal», and any other «cópia, reprodução, difusão» needs MMO's express authorisation.
Nothing names robots, scraping, automatic means or AI, and no sum is set. **So nothing beyond the record's fields is
copied:** title, employer, place, country, dates, address. The `description` the `JobPosting` carries (4 398
characters on the page measured) is never kept.

**Route:** `robots.txt` → the declared `job_listing-sitemap.xml` (one `<url>` block per address, its first `<loc>`
taken, so an `<image:loc>` is never counted) → each `/vaga/<slug>/` page for its `JobPosting`. The one other address
(`/vagas/`, the archive page) is counted and set aside. A vacancy page that is not 200 or carries no readable
`JobPosting` is named in the note, and the run exits 6.

**What the run read (2026-12-21):** 26 of 26, all MZ; Maputo 10 (plus 2 «Marracuene, Maputo»), Cabo Delgado 8
(Palma 3, Pemba 4, Montepuez 1), Beira 2, Nampula, Chimoio, Tete, Niassa 1 each. The sitemap held a week of
vacancies (`lastmod` 2026-12-13 to 2026-12-20): it is the live list, not an archive. One read came from a cache 350 h
old (the rules file); the vacancy pages came from the origin.

**Not to confuse:** `emprego.co.mz` (card `emprego-co-mz.md`, `vagasmz.py`) is another board with a similar name.
