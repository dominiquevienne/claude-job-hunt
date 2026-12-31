# Board — Emploi.cg (`www.emploi.cg`, Republic of the Congo, AfricaWork): the Congo-Brazzaville node of the AfricaWork network — **browser route, off by default: the publisher's «Code de bonne conduite» forbids «logiciels robot» to its registered candidates; a tab on `/recherche-jobs-congo-brazzaville`, «90 Offres d'emploi trouvées» on 2026-12-31, the pager zero-based** (#2946)

<!-- verified: 2026-12-31 -->

<!-- hosts: www.emploi.cg, emploi.cg -->
<!-- script: none -->
<!-- countries: CG -->
<!-- terms-read: forbids-automation · https://www.emploi.cg/conditions-generales-utilisation · 2026-12-31 -->
<!-- content: measured · **one tab (the pilot's), 2026-12-31 within 12:16–12:33Z, text rendered by the browser, no challenge shown (our client got a Cloudflare challenge on the terms, 2026-12-25): `/recherche-jobs-congo-brazzaville` states «90 Offres d'emploi trouvées», with facets and counts (Métiers, Secteurs d'activité, Niveaux d'études, Niveaux d'expérience, Types de contrat, Régions, Langues); the pager's «Aller à la page 2» is `?page=1` (zero-based), then page 3 and «Aller à la page suivante»; a card gives title, employer (or «N.C.»), a snippet with «+plus», «Niveau d´études requis», «Niveau d'expérience», «Contrat proposé», «Région de», «Compétences clés» and a DD.MM.YYYY date («28.12.2026»); an ad is `/offre-emploi-congo-brazzaville/<slug>-<numeric id>`.** No ad page opened · 2026-12-31 -->
<!-- witness: the list's own «N Offres d'emploi trouvées» (90 on 2026-12-31), against the distinct ids walked from `?page=0` · 2026-12-31 -->
<!-- route: browser · 90 · 2026-12-31 -->
<!-- terms: forbids-automation · § 3 «Code de bonne conduite» · 2026-12-31 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 3 «Code de bonne conduite»:

> «ne pas recourir à l'utilisation de logiciels robot ou similaires»

<https://www.emploi.cg/conditions-generales-utilisation>, read in the pilot's tab on 2026-12-31 (no challenge shown; our client got a Cloudflare challenge there, HTTP 403, on 2026-12-25 17:17:32Z).

Scope: the sentence is in what the «Membre candidat» undertakes, and § 2 defines the «Membre candidat» as «Toute personne physique non commerçante inscrite sur le Site», so it is addressed to registered candidates. The same list forbids using the services «à des fins commerciales» and divulging «les informations obtenues par le biais du présent Site à un tiers». No penalty is stated. Publisher UNICONGO; «© AFRICAWORK.COM».

**A clause written for registered members puts the board off by default all the same** — the regime the owner set for QSamruk (Q91, 2026-12-23: «désactivé par défaut avec possibilité d'activation sur demande de l'utilisateur => affichage d'un disclaimer»), applied here by the pilot (2026-12-31), as on the network's other nodes (`emploi-cd.md`, `ghanajob.md`).

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.emploi-cg.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab emploi-cg`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
in the user's name. The refusal stands either way.

## Rules

`robots.txt` (`bin/fetch-body.py` as Claude-User, 2026-12-25 17:19:36Z: 200, 2 676 B; the AfricaWork template): `/` open to Claude-User, refused to ClaudeBot. In the pilot's tab (2026-12-31, 5 073 characters, its tail after the Cloudflare block not read): `User-agent: *` / `Content-Signal: search=yes,ai-train=no,use=reference` / `Allow: /`; `ClaudeBot`, `anthropic-ai` and `Claude-Web` get `Disallow: /`; **`Claude-User` is not named, so `*` applies to it**. `ai-train=no`: nothing read is used to train a model.

## The tab (2026-12-31)

**The recipe** (the AfricaWork nodes' procedure, `ghanajob.md`).
1. `python3 "$S/checked_run.py" tab emploi-cg --url https://www.emploi.cg/recherche-jobs-congo-brazzaville` first (SKILL.md); exit 9 without the user's line → open no tab.
2. Open `https://www.emploi.cg/recherche-jobs-congo-brazzaville`. **If a check that lifts by itself is shown, wait it out and read after it (Q75); one that asks for a click, a CAPTCHA or a sign-in: stop, click nothing, and say so.**
3. Read «N Offres d'emploi trouvées» (the witness), then the cards in rendered order.
4. **The pager is zero-based:** the link labelled «2» is `?page=1`, and the first page is the bare path (`?page=0`). Follow the site's own links («Aller à la page N», «Aller à la page suivante») until a page carries no card. **A walk that starts at `?page=1` skips the first page** and comes up one page short (the trap measured on `ghanajob.md` and `namijob`).
5. Each card's own link is the record's address, **as the page gives it**: `/offre-emploi-congo-brazzaville/<slug>-<id>`; the id is the trailing number.
6. Print «n read, site states N — equal / k short».

**A card:** title; employer, or «N.C.» (not communicated); a snippet ending «+plus»; «Niveau d´études requis»; «Niveau d'expérience»; «Contrat proposé»; «Région de»; «Compétences clés»; the date, DD.MM.YYYY.

**The record:**
- `id` and `ledger_id` `emploi-cg:<id>`, the trailing number of the card's own link;
- `title`; `employer`, **null when the card says «N.C.»** (never the string «N.C.»); `place` from «Région de»; `contract`, `education`, `experience`, `skills` as printed; `url`;
- `posted_at` from the DD.MM.YYYY date;
- the snippet's length only.

**Traps:**
- **The zero-based pager** (step 4).
- **«N.C.» is not an employer.**
- The facet counts are facets, not the witness.
- The network's other nodes carry their own counts; never mix a «postes ouverts» figure of the network into this country's count.

**Not measured on 2026-12-31:** an ad page (the network's JobPosting, read tolerantly on `ghanajob.md`, is not verified here), and the tail of `robots.txt`.

**Never:** an account, the CV bank («CVthèque») or its profiles, a phone number or an e-mail address from an ad.
