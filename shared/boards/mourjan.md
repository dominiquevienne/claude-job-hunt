# Board adapter — Mourjan (`www.mourjan.com`, multi-country classifieds; Yemen section): **`mourjan.py` reads the job offers of `/ye/jobs/vacancies/`** — off by default, its terms forbid robots, spiders and scrapers «for any purpose»

<!-- verified: 2026-12-23 -->

<!-- hosts: www.mourjan.com -->
<!-- script: mourjan.py -->
<!-- countries: YE -->
<!-- terms-read: forbids-automation · https://www.mourjan.com/terms/ · 2026-12-19 -->
<!-- terms: forbids-automation · the prohibited uses · 2026-12-19 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script** (the board is off and the script was never run live): `/ye/jobs/vacancies/` (2026-12-23 19:05:06Z) states «فرص عمل (6)» and serves 6 adverts, no pager; the parser reads all 6: 5 offers emitted, 1 business partnership counted apart · 2026-12-23 -->
<!-- witness: «فرص عمل (6)», stated on the list itself · 2026-12-23 -->

**Opened as an adapter on 2026-12-23 (issue #2505)** under the owner's Q48/Q51 of 2026-12-11 («no board closed without recourse»).

## Refused in writing by the publisher

**Terms read**, 2026-12-19 at 13:57:06Z, before any list: `/terms/` (Arabic, read whole). Among the prohibited uses, verbatim:

> «استخدام أي روبوت أو عنكبوت إلكتروني (Spider) أو مكشطة (Scraper) أو وسائل آلية أخرى للوصول إلى "مرجان" وجمع المحتوى لأي غرض دون إذن كتابي صريح منا.»

In English: using any robot, spider, scraper or other automated means to access Mourjan and collect content, for any purpose, without its express written permission. The clause names the means, so it binds (`shared/reading-terms.md`). The `robots.txt` opens the job paths to `*`, but it does not allow AI crawlers or our names in words, so the clause holds (Q52). **Off by default** (the owner's Q46 and Q48). Until the user writes `boards.mourjan.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `mourjan.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the clause. No penalty is stated and no clause names AI.

## The route (2026-12-23, by `bin/fetch-body.py`, `code`, last request 19:05:06Z)

- **Rules** (19:04:21Z, and again by `allowed()` at 19:04:57Z): `*` refuses `/api/`, `/search/`, `/detail/`, `/post/`, `/ajax*` and every path whose second segment starts with a digit, then opens `/*/*/2/` … `/*/*/100/` again. `/ye/jobs/vacancies/` and `/ye/jobs/vacancies/2/` are open, certain. No `Crawl-delay`: 3 s of our own.
- **`/ye/jobs/`** (19:04:24Z): the section's front page, a preview of the offers that links `/ye/jobs/vacancies/`.
- **`/ye/jobs/vacancies/`** (19:05:06Z, 39 730 B): «فرص عمل (6)» beside its own name, and 6 `<article class="al">`, newest first, no pager. Each advert has a title link `/ye/<place>/<category>/vacancies/<id>/`, a snippet and `<time datetime=…>`. One of the six is a business partnership («شراكة») without a title link.
- **What the place says:** the address writes `sanaa` for most adverts, yet some titles name a job in Riyadh or Tabuk. The field is the address's slug, not a measured place.

## The adapter

```
python3 skills/job-scan/scripts/mourjan.py list [--pages N] [--limit N]
```

- **Reads `/ye/jobs/vacancies/` and the numbered pages it links**, to `--pages` (default 5; `0` = to the end). Every run says the bound and compares the adverts read with the count the list states; fewer read than stated is exit 6, named.
- **The address guard refuses anything else before sending**: no CV section, no search, no advert page, no `/api/`.
- **The record:** `mourjan:<id>`, the address, title, place and category as the address writes them, posted.
- **Never emitted:** the snippet (posters write their phone numbers in it) and the poster's account number (`data-uid`). Partnership offers are counted apart.
- **Exits:** 2 no advert read; 6 a page fails, an advert does not read, or fewer read than stated; 7 off by default, a refused rule or address; 8 unreadable rules.

## What was read, 2026-12-19

`code-europe`, the declared client, `hote-libre` first:
- **`robots.txt`** (13:57:00Z, 9 242 B): many named crawlers refused (Baiduspider, trovitBot, DataForSeoBot…). `*` comes at line 401. `allowed()`: `/ye/jobs/`, `/ye/jobs/2/` and `/ye/en/jobs/` are open, certain.
- **`/`** (13:57:00Z), then **`/terms/`** (13:57:06Z).

**Also on the site:** a «seeking-work» section («يطلب عمل», 97 on 2026-12-23), where people post their own CVs. That is personal data, out of scope whatever the terms say, and the adapter never addresses it.

**Ticket:** #2505 (adapter).

**Never:** an account, a CV or the seeking-work section, a contact.

**Found by the coverage order of 27.09** (Yemen: `yemenhr.md`, `yemenjobs-org.md`, `yemenyp.md`, `tanqeeb.md`), by a search in Arabic.
