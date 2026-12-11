# Board adapter — Academic Work Sweden (`www.academicwork.se`, Sweden): the Nordic staffing and recruitment network's Swedish front — `academicwork.py --host se`, **the same stack as the Norwegian front under its own tenant; the consultant's name and e-mail (`owningCm`) never emitted**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.academicwork.se -->
<!-- script: academicwork.py -->
<!-- countries: SE -->
<!-- terms-read: no-clause · https://www.academicwork.se/om-oss/anvndarvillkor · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **`academicwork.py list --host se --limit 20` on 2026-12-09 06:32:19–06:33:02 UTC: 20 emitted of the 399 the site states on `/lediga-jobb` («399 lediga jobb», `totalItems` 399), 399 job rows in the sitemap, 0 gone; title, place, role, category, extent, dates and texts filled on 20 of 20, `contacts_withheld` on 20 of 20 (`owningCm` on every advert), no «@» in the output** — the 20 walked by request; a full run reads the 399 at 2 s · 2026-12-09 -->
<!-- witness: emitted against the listing's `totalItems` and the sitemap's job rows — printed by every run · 2026-12-09 -->

**Sweden's fourth adapter, for the country's level 3. Measured 2026-12-09 06:30–06:33 UTC;
issue #1878.** The host is the one `academicwork.py` named as a known front of the same stack
(`academicwork-no.md`, #370); nothing was composed.

**The rules** (319 B, 06:30:53 UTC) have the Norwegian front's shape: `*` allowed `/`,
refused `/api/`, `/admin/`, `/auth/`, `*/auth/`, `/_next/`, `/public/` and the `/<lang>/auth/`
paths; `Sitemap: /sitemap.xml`; no Crawl-delay, 2 s is ours.

**The inventory.** `/sitemap.xml` holds 700 rows, 399 of them `/lediga-jobb/j/<slug>/<ID6>`.
`/lediga-jobb` (363 722 B) states «399 lediga jobb» and carries `totalItems` 399 in its flight
data: the two agree. The ad page ships the same `advert` object as in Norway — the first one
read had `country` `SE` and `language` `en` — with `owningCm` on it.

**One output shape for NO and SE** (the pilot, 2026-12-09): the same record as
`academicwork-no.md`, texts included after the scrub. The Swedish front adds a scrub of
Swedish telephone numbers (`+46 (0)8-…`, `070-…`, `0480-…`) to the Norwegian one, in every
text; dates are left alone. Each front asks in its own language (`Accept-Language: sv`).
