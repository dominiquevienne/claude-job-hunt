# Board measurement — Editus (`www.editus.lu`, Luxembourg): **not a job board — the national business directory («Annuaire & Pages Jaunes»)**, served 200 to the declared client where the page had recorded a DataDome challenge; out of domain, nothing to adapt

<!-- verified: 2026-12-07 -->

<!-- hosts: www.editus.lu, editus.lu -->
<!-- script: none -->
<!-- countries: LU -->
<!-- terms-read: permitted-in-writing · https://webfiles.luxweb.com/files/cgu-cgv/cgu-fr.pdf · 2026-12-13 -->
<!-- route: none · non faisable — « sort du faisable », décision du propriétaire du 08.12.2026, par OBJET et non par classe (§2 sexies), Q7 — out of domain: the national business directory, not a job board (measured 2026-12-07) · 2026-12-08 -->
<!-- content: measured · **`https://www.editus.lu/` redirects to `/fr`, 200 ×2 (66 277 B, md5 8ba39cabe35d / 4a2152984a32), «Editus | Annuaire & Pages Jaunes Luxembourg» — search for a professional, a person, a reverse number; its only employment link is a directory CATEGORY (`/fr/enseignement-formation-et-emploi-20s`). Rules open `/` and refuse search and catalogue paths** · 2026-12-07 -->
<!-- witness: none — a directory states no job count · 2026-12-07 -->
**Found on the Luxembourg page itself — a host it named that the #1379 search
had not measured — measured 2026-12-07 05:59 UTC by the declared client, the
guard on the exact path first, `bin/fetch-body.py`, two reads.** *A
measurement, not an adapter.*

```
_robots.allowed('www.editus.lu', '/')   open, certain
GET https://www.editus.lu/              200 ×2 via /fr — a business directory
```

*The challenge the page recorded is not seen today*: the directory is served,
and it is not a board.

## `route: none` withdrawn, the same day

The owner's rule of 18.09.2026 (extended 06.10) classes as non-feasible only a PUBLIC EMPLOYMENT
SERVICE, national or regional, that does not resolve or whose transport fails. This host is not one,
and declaring any other host closed needs the owner's express validation. The dated measure above
stands; the host stays in the feasible denominator as «a measure to redo» until the owner decides.

## The owner's decision: « sort du faisable »

Decided by the owner on 2026-12-08 (Q7), relayed by the pilot: this host leaves the feasible — out of domain: the national business directory, not a job board (measured 2026-12-07). The decision bears on this OBJECT, not on a class; a later measurement that finds a job board served here reopens it.

## What the terms of use say

**Two texts of this publisher disagree.** Its «Conditions générales d'utilisation des sites et applications d'Editus» (PDF linked by the footer's «CGU», updated 02/2024), read on 2026-12-13 by `bin/fetch-body.py`, forbid automated access in the opening warning: «l'accès au service d'Editus est limité à une utilisation manuelle et tout usage de robot est interdit». The same host says the opposite in its `robots.txt`, read the same day at 10:3x UTC: a group headed «Autoriser les IA (entraînement et recherche)» names `anthropic-ai`, `ClaudeBot`, `Claude-Web`, `Claude-User` and `Claude-SearchBot` with `Allow: /`.

Allowed in writing: «# --- Autoriser les IA (entraînement et recherche) --- […] User-agent: ClaudeBot […] User-agent: Claude-User […] Allow: /»

**The reading:** the more permissive text applies, because it allows AI crawlers in words (owner, Q52, `shared/reading-terms.md`). The board is not off by default. If that group goes, the terms apply again and the board is to be turned off. No sum of money is named (the CGU speak of «sanctions pénales» for automatic extraction).
