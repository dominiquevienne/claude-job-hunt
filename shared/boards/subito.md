# Board measurement — Subito (`subito.it`, Italy): the classifieds board's employment section — 42 adverts a page and a total of 42 172 the payload states ITSELF

<!-- verified: 2026-12-07 -->

<!-- hosts: www.subito.it, subito.it -->
<!-- script: subito.py -->
<!-- countries: IT -->
<!-- terms-read: forbids-automation · https://www.subito.it/robots.txt · 2026-12-10 -->
<!-- route: http · 42396 · 2026-10-07 -->
<!-- content: measured · **42 annonces par page et un REFUS qui tire : `cerco-lavoro` est la catégorie SŒUR où des PERSONNES se proposent, et l'adaptateur `subito.py` ne l'ouvre jamais (#1061).** *La question est celle de korgar, posée ici et répondue sur les octets déjà détenus : `cerco-lavoro` apparaît **15 fois** dans la charge de la section des offres et les quinze sont des liens de catégorie SŒURS — `?q=badanti`, `/bergamo/` — pendant que les **42 annonces du jeu de résultats sont 42 sur 42 sous `/offerte-lavoro/`**.* **Rien dans le fichier de règles de cet hôte n'interdit cette catégorie, exactement comme les 105 octets de korgar n'interdisaient rien en exposant 34 894 CV — et un hôte qui n'interdit rien n'a pas consenti à ce que nous prenions tout ce qu'il expose.** L'ADVERTISER EST LE PROBLÈME D'EXPURGATION, compté sur les 42 de la page une et **aucune valeur reproduite** : `advertiser.phone` **REMPLI sur 8 de 42** (un champ dont le SENS est connu, donc RETIRÉ), `advertiser.userId` **9 chiffres sur 42 de 42** (un identifiant de PERSONNE, jamais émis), `advertiser.shopName` rempli sur 6 (un nom de SOCIÉTÉ, qui voyage), et `advertiser.name` **rempli sur 17 et TOUJOURS quand `shopName` manque (17/17), 1 à 4 mots, dont 9 sur 17 SANS aucune marque de société** — ***donc il n'est pas reproduit : l'enregistrement dit CE QUE l'annonceur est (drapeau société, type) et jamais QUI.*** *Deux corps disent « sono un privato », donc des particuliers publient ici.* **ET LA RÈGLE DE CHIFFRES NE TOUCHE QUE LA PROSE, pour une raison mesurée ici et non transportée : l'identifiant d'annonce est 9 chiffres sur 42 de 42 (`663545106`) et `userId` aussi** — une règle lâchée sur l'enregistrement détruirait les deux, ce qui est le défaut madrilène (la même règle non ancrée détruisait un identifiant d'offre sur 314 de 314) et le birman (« neuf chiffres » détruisait 113 salaires sur 115). **UNE RUE DANS LA PROSE, ET `via` EST AUSSI UNE PRÉPOSITION ITALIENNE** : un corps des 42 porte `Via Spluga 2` et **quatre** disent « via email », « VIA MAIL », « via whatsapp » — *le motif a été mesuré sur le CORPUS RÉEL avant d'être écrit, 4 emplois prépositionnels contre 1 rue, et il exclut les objets connus PAR LEUR NOM en exigeant une majuscule : son coût est de RATER une rue, jamais d'en fabriquer une.* **LE CHAMP D'ARGENT N'EST PAS APPELÉ UN SALAIRE** : l'hôte l'étiquette « Prezzo » et 8 000 est sur un poste de ménage à l'heure là où 24 000 et 30 000 sont sur des postes pleins — *annuel, mensuel et un taux horaire ne se distinguent pas sur trois lectures, donc `price_declared` ne revendique aucune unité.* LA CHARGE SE LIT PAR ACCOLADES ÉQUILIBRÉES ancrées sur `"urn"` — **42 sur 42 analysées, 0 échec** — donc le piège de `self.__next_f` (un chunk déclarant 1 259 caractères lu sur 77 434) ne se présente pas ici, et l'adaptateur COMPTE ses échecs d'analyse plutôt que de les sauter en silence. LE TOTAL ÉNONCÉ A ENCORE BOUGÉ : 42 172, puis 42 306, puis **42 396 à 08:2x UTC le 07.10** sur 1 414 pages, soit 29,98 par page — *une lecture avec son heure, jamais une taille de board.* CE QUI N'EST PAS ÉTABLI : **il n'est pas établi que ces 42 396 soient toutes des OFFRES** ; ce qui est établi est que `total` suit la REQUÊTE, que les 42 de la page une sont 42 sur 42 sous `/offerte-lavoro/`, et que la catégorie des demandeurs est refusée. *L'unité de `price_declared` reste inconnue, et les codes `contract` / `work_hour` / `work_level` voyagent tels que l'hôte les écrit — l'un lit `zzzzzother`, un artifice de tri, et ce n'est pas une corruption de notre côté.* · 2026-10-07 -->
<!-- content: measured · **2 sections fetched to attribute one number, and that was the whole question this card left open.** *`total` and `totalPages` sit together in the Next.js payload of the listing, so the pair is the host's own statement about the query it just answered.* THE TWO READINGS, by `bin/fetch-body.py` under the declared identity, 2026-10-06 17:26 UTC: `/annunci-italia/vendita/offerte-lavoro/` → 200, 319 107 B, `total` **42 306**, `totalPages` **1 411**; `/annunci-italia/vendita/informatica/` → 200, 414 431 B, `total` **298 478**, `totalPages` **9 950**. ***They differ, so `total` follows the query — it is the SECTION's count and not the site's, and the witness this card declined to attribute is now attributed.*** **A single section could never have settled it: one number alone is consistent with both readings, and that is exactly why the card was right to refuse it this morning.** *And the two fields check each other at 30 per page on both sections (29.98 and 30.00) — an arithmetic that is the HOST's, not ours, which is the kind of witness «720 emitted, the board states 744» needs and most boards do not offer.* **THE FIGURE MOVES AND IS NOT A BOARD SIZE: 42 172 this morning, 42 306 at 17:26 UTC, +134.** THE RULES: read (`state: read`) on both host forms, nothing refuses our paths, `claude-user` / ordinary HTTP — guard taken on the exact paths in a turn distinct from the retrievals. WHAT IS NOT ESTABLISHED: **no advertisement page was fetched**, so the per-advert shape is unread and the adapter is not written; whether the 42 306 are all job OFFERS or include job-seeker posts is unread; and the payload's chunk structure was not decoded. *An adapter needs a margin this slot did not have — see the commit message* · 2026-10-06 -->
<!-- content: measured · **read 2026-10-06: `/annunci-italia/vendita/offerte-lavoro/` answers 200 with 347 378 B (md5 `708509b70d60`)** and is the richest Italian listing of this tranche: a Next.js `__NEXT_DATA__`, **42 `<article>` elements**, and — the part that matters — **a total of 42 172 STATED IN THE PAYLOAD ITSELF, which is a witness that is not our extraction.** *A board that states its own count is the case this repository keeps asking for and rarely gets.* Rules `state: read`, `certain: True` on both host forms, no refusal naming us, **no `Crawl-delay`**, so the 2 s of our own pace apply. What is NOT established: whether 42 172 counts employment adverts or the whole classifieds section, the pagination, and the advert shape — **so 42 172 is recorded as the host's statement and never as a count of jobs** · 2026-10-06 -->
<!-- witness: 42 306 stated by the host for the employment section, and **ATTRIBUTED** — the reserve this card carried («whether it counts the employment section or the whole site is the first thing to establish, and until then it bounds nothing») is LIFTED. *The discriminant is a SECOND section: `offerte-lavoro` answers `total` 42 306 with `totalPages` 1 411, `informatica` answers 298 478 with 9 950 — so `total` TRACKS THE QUERY and counts the section interrogated, not the site.* **And the host's own two fields check each other: 42 306 / 1 411 = 29.98 and 298 478 / 9 950 = 30.00, the same 30 per page on both** — a consistency that belongs to the host and not to our extraction. **The figure MOVES: this card recorded 42 172 this morning and the same key reads 42 306 at 17:26 UTC, +134 in a few hours** — so it is a reading with an hour and never a board size · 2026-10-06 -->
<!-- witness: the payload's own stated total, 42 172 — **not our extraction, and not yet attributed**: whether it counts the employment section or the whole site is the first thing to establish, and until then it bounds nothing · 2026-10-06 -->
<!-- terms: forbids-automation · comment in robots.txt · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in a comment of its `robots.txt`:

> «It is expressively forbidden to use search robots or other automatic methods to access Subito.it. Only if Subito.it has given such permission can be accepted.»

<https://www.subito.it/robots.txt>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.subito.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `subito.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

## The pagination is closed to everyone — measured 2026-12-07 (#1452)

`robots.txt` writes **`Disallow: */?o=*`** to `User-agent: *`. The listing's
only pagination route is `?o=<n>`, so page two and every page after it are
refused to everyone, while the section's first page stays open.
`_robots.allowed` answers `True` on `/annunci-italia/vendita/offerte-lavoro/`
and `False` on the same path with `?o=2`.

**What `subito.py list` covers:**
- the section's newest page only: 42 adverts on 2026-12-07 06:34Z, against
  35 140 stated over 1 172 pages;
- the walk asks the rules before requesting page two and never sends it;
- it ends with exit 0 and says « the pagination is CLOSED by the host's
  rules », quoting the rule. This is the same reading as `meteojob.md` and
  `hellowork.md`: the cap, not the result count.

**What it does not do:** nothing renames the parameter to pass the rule, because
the rule's intention is the rule. Before 2026-12-07 the walk requested page two
and died with exit 7, a refusal for a run that had read its page.

## Measured 2026-10-06 under the declared identity, one guard per host form

Opened under **#949**, tranche 2 — the six Italian generalists and classifieds.
*The owner opened the campaign by tranches on 2026-10-06, verbatim « oui, ouvre
#949 par tranches, commence par l'Italie ».*

**The guard was taken on EVERY host form separately, in a turn distinct from the
retrieval, because `robots.txt` binds a HOST and not a brand.** *Thirteen forms
were guarded across this tranche and they returned THREE different states —
`read`, `no-rules` and `unrecognised` — all open, which is why `state` and not
the verdict is what each card records.*

**No adapter is declared here, and that is the finding rather than an
omission.**
