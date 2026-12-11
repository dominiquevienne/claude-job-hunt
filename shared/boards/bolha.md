# Board adapter — Bolha (`www.bolha.com`, Slovenia): the national classifieds site's employment category `/zaposlitve`, read page by page to its stated last page because it wraps — **1675 advertisements emitted, and the board states 1675**, 1663 of them reposted by the public employment service; adapter `bolha.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.bolha.com, bolha.com -->
<!-- script: bolha.py -->
<!-- countries: SI -->
<!-- terms-read: no-clause · https://www.bolha.com/info/disclaimer · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1440): `/zaposlitve` serves 25 cards a page and, in its JSON-LD, an `ItemList` «Oglasi na bolha.com» with `numberOfItems` 1675 and the same 25 URLs (card ids and list ids equal on pages 1, 2 and 67). The pager is JavaScript buttons; `?page=N` serves page N, and past the last page the category WRAPS: `?page=68` served page one's ids again. `bolha.py list` walks `?page=1` to `ceil(1675/25)` = 67 and also stops on a page that brings nothing new: 1675 cards, 1675 distinct ids, equal (run 11:30:35–11:31:42 UTC). Each card: id, title, date, place, category, and the ADVERTISER — 1663 of 1675 are `ZRSZ - Območna služba …` or `Zavod za zaposlovanje`, the public employment service reposting its vacancies (whose own API refuses an anonymous client, `ess-gov-si.md`); 12 are other advertisers. `ad` reads the title, the location, the description (the employer is named in it, «Naziv delodajalca») and the publication date — no `JobPosting`; the owner's contact block is never read. The rules NAME `Claude-User` in a group that refuses contact, browse and comparison paths only** · 2026-12-07 -->
<!-- witness: the JSON-LD `numberOfItems` of the category, printed by `bolha.py` beside the distinct ids — «1 675 emitted, the board states 1 675 — equal» on 2026-12-07 11:31 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1440.** Measured 11:24–11:32 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
_robots.allowed('www.bolha.com', '/zaposlitve?page=2')   open, certain (the claude-user group)
GET https://www.bolha.com/zaposlitve           200 — 25 cards, ItemList numberOfItems 1675
GET https://www.bolha.com/zaposlitve?page=2    200 — 25 other cards
GET https://www.bolha.com/zaposlitve?page=67   200 — 25 cards (67 × 25 = 1675)
GET https://www.bolha.com/zaposlitve?page=68   200 — page one's ids again: the category wraps
GET …/trgovina-redne-zaposlitve/prodajalec-maribor-melje-m-z-oglas-16944426   200 — no JobPosting; title, details, description, owner block
bolha.py list   1675 card(s) over 67 page(s); 1675 distinct id(s) — 1 675 emitted, the board states 1 675 — equal
```

**The public employment service's vacancies, readable here.** 1663 of the
1675 cards name `ZRSZ - Območna služba <town>` (eleven offices) or `Zavod za
zaposlovanje` as advertiser, and the text ends on the service's own note
(«Informacije o prostih delovnih mestih objavljamo po podatkih Zavoda RS za
zaposlovanje»). The service's own list lives behind a gateway that refuses
an anonymous client (`ess-gov-si.md`, #1431); this category republishes it.
*Observed, not concluded:* whether Bolha carries every ZRSZ vacancy is not
measured — the gateway's count route is behind the same refusal.

*What it never gives:* the owner's contact block. The description passes the
contact scrub; the employer's postal address, when the text names it, stays.

## Before the adapter — the measurement of the page's named host

**Found on the Slovenia page itself — a host it named that the #1384 search
had not measured — measured 2026-12-07 06:04–06:05 UTC by the declared client,
the guard on the exact path first, `bin/fetch-body.py`, two reads.** *A
measurement, not an adapter.*

```
_robots.allowed('www.bolha.com', '/zaposlitve')   open, certain (the claude-user group)
GET https://www.bolha.com/              200 ×2
GET https://www.bolha.com/zaposlitve    200 ×2 — «1675 oglasov»
```

*A refusal that names us is a decision about us*: the contact paths it closes
are paths an adapter never needs.
