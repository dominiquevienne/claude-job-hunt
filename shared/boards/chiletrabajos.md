# Board adapter — Chiletrabajos (`www.chiletrabajos.cl`, Chile): a generalist Chilean board whose RSS feed holds the whole board — **16 426 adverts of the last 30 days emitted, of the 35 696 in the feed, in one request**; adapter `chiletrabajos.py` (#2613)

<!-- verified: 2026-12-20 -->

<!-- hosts: www.chiletrabajos.cl -->
<!-- script: chiletrabajos.py -->
<!-- countries: CL -->
<!-- terms-read: no-clause · https://www.chiletrabajos.cl/terminos-y-condiciones · 2026-12-20 -->
<!-- content: measured · **`chiletrabajos.py list` (30 days), 2026-12-20 17:22:09–17:22:16Z, exit 0, under Claude-User — 16 426 emitted of the 35 696 items in `/rss.xml` (21 254 424 B, built Thu 17 Dec 2026 10:34:01 -0300); 19 270 published before 2026-11-20; 0 unreadable.** The feed spans 2026-10-03 to 2026-12-17; Santiago 8 813 of the 16 426 · 2026-12-20 -->
<!-- witness: the feed's own `<item>` count and `<lastBuildDate>`, against the window · 2026-12-20 -->
<!-- route: http · 16426 · 2026-12-20 -->

**What it is:** Chiletrabajos (Chiletrabajos S.A.) is a generalist job board for Chile. A search named it on 2026-12-20,
while Chile had eight adapters. Issue #2613.

## The rules, the terms and the name we send

`robots.txt` (200, 206 B, 2026-12-20 17:20:59Z): `*` refuses `/partners/` and `/ofertasmuchomas`; `Scrapy,proximic` are
refused `/`. Neither of our names is named, and `/` and `/rss.xml` are allowed. The request goes out under **Claude-User**.

**Terms** («Términos y condiciones», read 17:21:05Z): no clause on automated access, robots or the reuse of the adverts.
Their clauses bind what users submit (a licence to the site) and the brand. So: `no-clause`.

## The route: one feed for the whole board

`/` writes `/rss.xml`. On 2026-12-20 the feed held **35 696 `<item>`s** (21 MB), from 2026-10-03 to 2026-12-17, with every
`guid` unique. Its `lastBuildDate` (17 Dec) is a few days behind, so the newest adverts reach the feed late. Each item gives
`category`, `title` («<post> | <city>»), `link` (`/trabajo/<slug>-<id>`), a short `description`, `pubDate` (ISO) and
`guid` (the id). The adapter emits the items published within `--days` (**30** by default). One run makes two requests:
`/`, then the feed.

**The record:** id, title, city (split from the title), category, posting date, and the advert's address. The
description, an excerpt of the advert, is not carried. The feed is read with patterns, not an XML parser: it is a
stranger's 21 MB document. An item with no numeric guid, no title, or no link on this board makes the run partial.

**Gender-inclusive titles:** 34 titles write «Ejecutiv@», «Cajer@» and the like. They are not addresses: no title in the
run contains an email address.
