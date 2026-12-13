# Board measurement — Bazar.bg (`bazar.bg`, Bulgaria): «1 218 обяви» served under «Работа», but the section MIXES employer offers with services, sales and people looking for work, and the site has no «offers» subsection: sorting not established

<!-- verified: 2026-12-09 -->

<!-- hosts: bazar.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- terms-read: none-found · https://bazar.bg/ · 2026-12-13 -->
<!-- content: indeterminate · **«Работа» (`/obiavi/rabota`, 200, 335 462 B, 18:35:18 UTC) states «1 218 обяви» and serves 68 `/obiava-<id>/<slug>` links on page 1 with a `?page=N` pager — but of the first 30 slugs, fewer than a third read as an employer's offer; the rest are services offered, buying or selling, MLM «additional income» and people looking for work; no «offers» subsection and no ad-type field exist to separate them, and a slug alone is not a classifier to emit by (pilot, 2026-12-09)** · 2026-12-09 -->
<!-- witness: the board's own «1 218 обяви» on `/obiavi/rabota`; nothing emitted · 2026-12-09 -->

**What it is:** a general free-classifieds site (cars, property, electronics, «работа»).

**Rules and transport (2026-12-09, `bin/fetch-body.py`, Claude-User):** the guard was taken on each
exact path (`*`, allowed). `/` returned 200, 126 405 B, at 18:35:05Z, and `/obiavi/rabota` returned
200, 335 462 B, at 18:35:18Z, server-rendered, with no challenge.

**The mixture, measured on the first 30 slugs of page 1:**
- Real offers: e.g. `rakovoditel-transportna-deynost`, `rabota-kato-elektrotehnik`,
  `tarsim-prodavachka-za-pavilion-…`.
- Services: `remont-na-pokrivi`, `uslugi-s-mini-bager-…`, `izpalnenie-na-torkret`,
  `elektrotehnik-predlaga-uslugi`.
- Buying and selling: `izkupuvam-tehnika`, `nowo-dazhdobran-…`.
- MLM: `dopalnitelen-dohod`, `…-oriflame`.
- **People looking for work** (personal data): `tarsia-rabota-kato-pazach-…`,
  `tarsia-rabota-kato-skladov-rabotnik`.
- Descriptions shown in the list ask the reader to phone a number.

**Subsections:** by trade (`bolnogledachi-sotsialni-rabotnitsi`, `meditsinski-rabotnitsi`,
`nadomna-rabota`, `obshti-rabotnitsi`, `rabota-proizvodstvo`) and by city only. **There is no offers
subsection.** The search form has no ad-type field (`category_id`, `city_id`, `q`, `price_from`,
`price_to`, `sort`, `urgent`…).

**What would make it a board:** a sorting the SITE provides (an offer/seeking type), never a guess on
the slug. Until then it is a card only.

**Never:** an advert page, any «търся работа» advert, the phone numbers, sign-in.

## What the terms of use say

Read on 2026-12-13: neither the home page served to plain HTTP nor the one in a browser tab links any terms of use (footer: contact, sitemap, popular searches, login).
