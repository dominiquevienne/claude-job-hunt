# Board adapter — KarirJakarta (`karir.jakarta.go.id`, Indonesia): the job portal of the DKI Jakarta provincial government — **36 adverts read on 2026-12-20 in 2 pages of 18, newest first and undated; off by default, the terms forbid robots**

<!-- verified: 2026-12-20 -->

<!-- hosts: karir.jakarta.go.id -->
<!-- script: karir_jakarta.py -->
<!-- countries: ID -->
<!-- terms-read: forbids-automation · https://karir.jakarta.go.id/terms-condition · 2026-12-20 -->
<!-- terms: forbids-automation · 03. Users · 2026-12-20 -->
<!-- content: measured · **one reading under Q56 by `bin/fetch-body.py`, 2026-12-20: `/jobs` and one «load more» batch (`/loadmore?page=1&id=3953`) gave 36 adverts in 2 pages of 18, none in common, from 20 employers; contract «Full Time» 27, «Kontraktual» 4, «Part Time» 3, «Magang» 2; place «Indonesia» and pay «Competitive» on all 36** · 2026-12-20 -->
<!-- witness: none — the list states no total · 2026-12-20 -->

**What it is:** the job portal of the DKI Jakarta provincial government, Indonesia's capital, named by a search on 2026-12-20 as the manpower office's portal and the sign-up address of the 2026 Jakarta job fair. Employers post their own adverts. It also links `/karirhub-jobs`, the national Karirhub (`karirhub.md`), which refuses our client. The site runs on the Jobpilot theme. Added by issue #2538.

**Rules** (`/robots.txt`, 2026-12-20): `User-Agent: *` / `Allow: *`. Its `Sitemap:` line names the theme's demo host, not this one, and is not followed.

## Refused in writing by the publisher

> «Using automated computer code, program processes, robots, net crawlers, spiders, data processors, trawlers or alternative screen scraping computer code, processes, programs or systems»

<https://karir.jakarta.go.id/terms-condition>, section «03. Users», read 2026-12-20 by `bin/fetch-body.py`. It is one of the cases in which the user «may not use this site». The same section limits use to «personal and non-commercial purposes». No sum of money and no clause on AI.

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.karir-jakarta.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.

## The adapter

**Written from one reading, under the owner's decision of 2026-12-14 (Q56):** on a site that forbids robots in writing, a few pages may be read once to write an adapter that ships off. Six requests, all as Claude-User: `robots.txt`, `/`, `/terms-condition`, `/jobs`, one batch and one advert page.

- **The route is the list's own button** «Muat Lebih Banyak» (load more). `/jobs` gives 18 cards and the cursor `data-page="1" data-id="3953"`. `GET /loadmore?page=1&id=3953` gives the next 18 cards and a hidden `#get-id-page` with the next `data-id` (3931). As in the page's own script, the page number goes up only when that id is 0. A batch with no card ends the walk; `--pages` (5) caps it.
- **A card has no date.** The advert's page has one, in a `JobPosting` (`datePosted`, `validThrough`), but that block is not valid JSON: a comma is missing before `hiringOrganization` (the one page read). The adapter opens no advert, so rows are undated. The slugs that carry a Unix time (`…-1797408199-…`) go down from page to page: the list is newest first.
- **What a card gives:** title, employer, contract and address. The «Baru» (new) badge is not the contract. «Magang» is an internship. The place and the pay say nothing (always «Indonesia» and «Competitive»), so neither is emitted.

**Tests**: `tests/test_karir_jakarta.py`, offline.

**Found by the coverage order** of the countries with 4 adapters (pilote, 19.12), public service first: Karirhub (`karirhub.md`) refuses our client and tabs, and Central Kalimantan's job exchange did not answer (`robots.txt` and `/` timed out, 08:23–08:26Z). Other Indonesian boards: `dealls.md`, `kalibrr.md`, `kitalulus.md`, `loker-id.md`, `jobstreet-id.md`.
