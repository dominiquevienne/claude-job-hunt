# Board measurement — Mourjan (`www.mourjan.com`, multi-country classifieds; Yemen section `/ye/jobs/`): **its terms forbid robots, spiders, scrapers and «other automated means» «for any purpose» without written permission** — any script would be off by default; the list was not read

<!-- verified: 2026-12-19 -->

<!-- hosts: www.mourjan.com -->
<!-- script: none -->
<!-- countries: YE -->
<!-- terms-read: forbids-automation · https://www.mourjan.com/terms/ · 2026-12-19 -->
<!-- content: indeterminate · **no list was read: the terms (2026-12-19 13:57:06Z) forbid automated access before any list; a search named `/ye/jobs/seeking-work/3/`, a page of people seeking work (CVs), and the Yemen job section** · 2026-12-19 -->
<!-- witness: none — nothing read · 2026-12-19 -->

**Terms read**, 2026-12-19 at 13:57:06Z, before any list: `/terms/` (Arabic, read whole). Among the prohibited uses, verbatim:

> «استخدام أي روبوت أو عنكبوت إلكتروني (Spider) أو مكشطة (Scraper) أو وسائل آلية أخرى للوصول إلى "مرجان" وجمع المحتوى لأي غرض دون إذن كتابي صريح منا.»

In English: using any robot, spider, scraper or other automated means to access Mourjan and collect content, for any purpose, without its express written permission. The clause names the means, so it binds (`shared/reading-terms.md`). The `robots.txt` opens the job paths to `*`, but it does not allow AI crawlers or our names in words, so the clause holds (Q52). **Regime (owner, 10.12 Q46 and 11.12 Q48/Q51):** a script would be off by default, carry the clause in the grouped warning, and read only if the user writes `terms_acknowledged: true`.

## What was read, 2026-12-19

`code-europe`, the declared client, `hote-libre` first:
- **`robots.txt`** (13:57:00Z, 9 242 B): many named crawlers refused (Baiduspider, trovitBot, DataForSeoBot…). `*` comes at line 401. `allowed()`: `/ye/jobs/`, `/ye/jobs/2/` and `/ye/en/jobs/` are open, certain.
- **`/`** (13:57:00Z), then **`/terms/`** (13:57:06Z).

**Also on the site:** a «seeking-work» section, where people post their own CVs. That is personal data, out of scope whatever the terms say.

**Found by the coverage order of 27.09** (Yemen: `yemenhr.md`, `yemenjobs-org.md`, `yemenyp.md`, `tanqeeb.md`), by a search in Arabic.
