# Board adapter — BETA Conseils (`beta.mr`, Mauritania, #2569): the site's two recruitment lists, one server-rendered page each — **36 open on 2026-12-20 (31 jobs, 5 consultancies)**; `beta.py` reads them and never the tenders

<!-- verified: 2026-12-20 -->

<!-- hosts: beta.mr -->
<!-- script: beta.py -->
<!-- countries: MR -->
<!-- terms-read: none-found · https://beta.mr/ · 2026-12-20 -->
<!-- content: measured · `robots.txt` (11:40:40Z, 24 B): `User-agent: *` with an empty `Disallow:`, so everything is open; no `Crawl-delay`, so the 2 s are ours. `/beta/liste_offres/1` «Offres d'emploi» (11:41:06Z, 82 145 B) holds **31 cards on one page, no pager**, every deadline 2026-12-20 or later; `/beta/liste_offres/2` «Consultants» (11:41:28Z, 31 286 B) holds 5. **Live run of `beta.py` 11:42:19Z: 36 open, 0 past, 0 unread, exit 0** · 2026-12-20 -->
<!-- witness: none — the lists state no total; each is one page, and a pager link would make the run partial · 2026-12-20 -->
<!-- route: http · 36 · 2026-12-20 -->

**Found by the pilot's coverage of countries with three adapters** (2026-12-20). Mauritania's script-less card,
TECHGHIL, waits for the owner's answer to Q78 and is not replayed. BETA Conseils was found through its own offers in
search results (`beta.mr/files/offr/…`); no address was composed. The site calls itself «Premier portail de recrutement
et d'informations économiques en Mauritanie», launched in 1999 by the consultancy Beta-Conseils.

## What the script reads

`/` links its sections as `/beta/liste_offres/<n>`:

| List | Section | Read |
|---|---|---|
| 1 | «Offres d'emploi» | **yes** |
| 2 | «Consultants» («Liste des offres de recrutement des consultants») | **yes**, flagged `consultancy` |
| 3 to 7 | calls for tenders (international, local), consultations, expressions of interest, notices | **never** |

`beta.py jobs` sends **two GETs**, one per list, 2 s apart. An address guard refuses any other URL. Each list is one
server-rendered page. A card gives:
- the employer or project (`post-card-content`);
- the title (`post-card-heading`);
- the deadline in French («25 décembre 2026»), kept as shown and as an ISO date;
- the place.

The link is `/beta/offre/<slug>/<id>` or `/beta/annonces_specials/<id>` (special adverts, often those of UN agencies
and NGOs). Both are kept as given, and the id is the ledger key. Only cards whose deadline is today or later (UTC,
Mauritania's time) are emitted; past ones are counted. **Partial (exit 6)** if a card has no readable id, title or
deadline, or if a list starts writing a pager. **Broken (exit 2)** if a list answers other than 200 or holds no card.
No advert page is opened, and no description or contact is carried.

## What the terms of use say

Read on 2026-12-20: `/` and its presentation page `/beta/beta_mr` were searched for terms, conditions and legal notices.
**None is linked**, and the presentation page says nothing on copying or automated reading. Class: `none-found`.
