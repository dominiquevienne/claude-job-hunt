# Board measurement — ANPEJ, guichet unique (`www.emploijeunes.sn`, Senegal): the youth employment agency's portal — **«Aucune offre d'emploi en cours» on its public offers page; the job search sits behind sign-in (403 with the login page)**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.emploijeunes.sn -->
<!-- script: none -->
<!-- countries: SN -->
<!-- terms-read: none-found · https://www.emploijeunes.sn/ · 2026-12-19 -->
<!-- content: measured · **0 public offers: `/offres-et-publications` (linked from the home page) 200, 11 848 B, 18:52:40 UTC, «Aucune offre d'emploi en cours»; `/trouve-emploi-salarie` 403, 20 299 B, 18:52:41 UTC, serving «Se connecter» — the rest is behind sign-in, where we stop** · 2026-12-09 -->
<!-- witness: the portal's own «Aucune offre d'emploi en cours» · 2026-12-09 -->

**What it is:** the «Guichet unique» of the ANPEJ (Agence nationale pour la promotion de l'emploi des
jeunes), the SIME portal that search results name for registering as a job-seeker.

**Rules and transport (2026-12-09, `bin/fetch-body.py`, Claude-User):** guard `*`, allowed, certain.
`/` returned 200, 22 821 B, at 18:52:32Z, «Guichet unique ANPEJ | Portail» (Drupal), with «Nos Offres
d'emplois récents — CONSULTER LES OFFRES», «Se connecter» and «Créer un compte».

**Measured:** see `content:`. Public offers: zero. The job search for salaried work answers 403 with
the sign-in page. **We stop at the first sign-in.** Other ANPEJ adverts appear on GoAfrica Senegal
(#2051), which is that board's own read.

**Never:** sign-in, account creation (`/user/register`), the CV, the appointment calendar.

**A measure to redo** when the public offers page shows offers again.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: the home page of the «Guichet unique ANPEJ» holds 604 characters in a tab and links no terms. Not read is not forbidden.

## Terms of use (read 2026-12-19, #2273)

`bin/fetch-body.py` on the root (HTTP 200, 2026-12-19 09:01Z): none of its links (menu, login, register, offers, services, partners) leads to terms of use, legal notice or conditions. Nothing else on the site was searched.
