# Board measurement — LiberiaWorks (`liberiaworks.org`, Liberia): the Ministry of Labour's national employment platform — **its pages load their adverts from `/api/v1/public/vacancies`, a path its `robots.txt` refuses to everyone (`Disallow: /api/`)**; two adverts in its sitemap on 2026-12-19; no route without `override_robots`

<!-- verified: 2026-12-19 -->

<!-- hosts: liberiaworks.org, www.liberiaworks.org -->
<!-- script: none -->
<!-- countries: LR -->
<!-- terms-read: no-clause · https://www.liberiaworks.org/terms · 2026-12-19 -->
<!-- content: measured · **`/sitemap.xml` (200, 1 751 B, 2026-12-19 12:55:37Z) lists 2 adverts, `/jobs/<uuid>`, both `lastmod` 2026-12-19T11:31:47Z; `/jobs` (12:55:31Z) and one advert page (12:55:45Z) serve only a shell, «Loading jobs…» / «Loading job details…» — the advert's title is in `<title>` alone («Course Coordinator (medical doctor/midwife/nurse) at CapaCare Liberia»)** · 2026-12-19 -->
<!-- witness: none — 2 is the count of advert addresses in the sitemap; the site states no total · 2026-12-19 -->
<!-- route: none · #2494 — the list and each advert are fetched by the page from `liberiaworks.org/api/v1/public/vacancies` (and `…/vacancies/<id>`), read in the site's own bundle; `robots.txt` refuses `/api/` to `*` — a refusal on our path closes every route, a tab included, since the tab would make the same request; open only if the user writes `override_robots` · 2026-12-19 -->

**Terms read**, 2026-12-19 at 12:55:21Z, before any list: `/terms` («Last updated: 15 October 2026», read whole). It forbids false credentials, impersonation, spam and attempts to «interfere with or compromise the security, data, or operation of the system»; it says nothing of automated reading. `/privacy` (12:55:22Z) says Cloudflare «runs the security check on our website forms that tells people from automated programs» — forms, not pages. The platform is «operated on behalf of the Ministry of Labour by Rise Talent Group».

## What was read, 2026-12-19

`code-europe`, the declared client, `hote-libre` first:
- **`robots.txt`** (12:55:03Z, 970 B): `User-Agent: *`, `Allow: /`, then refusals. Among them are the account areas (`/auth/`, `/me/`, `/dashboard/`…), **`/vacancies/`** (the employers' side) and **`/api/`**. `/jobs` and `/jobs/<id>` are open; `allowed()` reads the rules from `liberiaworks.org`, the address `www.` redirects to.
- **`/`, `/terms`, `/privacy`, `/jobs`, `/sitemap.xml`, one advert page.**
- **The page's own scripts** (`/_next/static/chunks/*.js`), to find where the route lives. The public calls are `/api/v1/public/vacancies`, `/api/v1/public/vacancies/${id}` and `…/similar`. The rest of `/api/v1/` is the account side.

**What a route would need:** the user's `override_robots`, then the public list endpoint; nothing else serves the adverts. The sitemap alone gives addresses and the title of each page, no employer, place or date.

**Found by the coverage order of 27.09** (Liberia: `liberiawork.md`, `liberiahrjobs.md`). Note the near-homonym: **LiberiaWork** (`liberiawork.com`, the AfricaWork network) is another board.
