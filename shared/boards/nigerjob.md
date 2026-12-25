# Board adapter — Nigerjob (`nigerjob.net`, Niger, AfricaWork): Cloudflare challenges our client; **a tab reads the list (71 on 2026-12-24)** — off by default, its terms refuse robots

<!-- verified: 2026-12-24 -->

<!-- hosts: nigerjob.net, www.nigerjob.net -->
<!-- script: none -->
<!-- countries: NE -->
<!-- terms-read: forbids-automation · https://www.nigerjob.net/conditions-generales-utilisation · 2026-12-10 -->
<!-- route: browser · 71 · 2026-12-24 -->
<!-- terms: forbids-automation · «logiciels robot ou similaires» · 2026-12-10 -->
<!-- content: measured · **in a tab, 2026-12-24 before 11:06Z (the pilote's, at the owner's own request in chat; Q94): `https://www.nigerjob.net/recherche-jobs-niger` → «71 Offres d'emploi trouvées», 25 cards on page 1, pager «Page : 1 2 3», zero-based (`?page=1` is page 2); no challenge shown. `robots.txt` read 10:55:20Z by `fetch-body.py` (200, 2 676 B): `*` Allow /, `Claude-User` not named, `ClaudeBot` Disallow /** · 2026-12-24 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:26:30 UTC showed a challenge at first look («Un instant…», Cloudflare): stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: indeterminate · **`https://nigerjob.net/` 403 ×2 (5 379 B, the body varies), Cloudflare, «Just a moment...», `challenge-platform` in the body. Rules open for this path. The country page had recorded a transport refusal on 2026-09-04 under a rules file shared to the bit with three other countries** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 19:00Z: «ne pas recourir à l'utilisation de logiciels robot ou similaires». No script is shipped, and no request goes to this host (#2273).

**Found by the Niger search of #1382 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:42–08:43 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1382; no composed
host names. *A measurement, not an adapter.*

```
GET https://nigerjob.net/   403 ×2 — Cloudflare challenge
```

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one (2026-12-10). A later dated re-read may differ.

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use:

> «ne pas recourir à l'utilisation de logiciels robot ou similaires»

In English: not to resort to robot software or the like.

<https://www.nigerjob.net/conditions-generales-utilisation>, read 2026-12-10.

Scope: the sentence is in the rules a registered candidate accepts; the text does not say whether it binds a reader without an account, so it is read strictly.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.nigerjob.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab nigerjob`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
in the user's name. The refusal stands either way (owner, Q46/Q48; the tab itself allowed by Q94, 2026-12-24).

## The procedure a session follows — `ghanajob.md`'s six steps, with this host's paths

The same AfricaWork template as `emploiburkina.md` and `emploi-ma.md` (French labels), so the procedure is `ghanajob.md`'s:

1. guard `www.nigerjob.net` on `/recherche-jobs-niger` and on `/offre-emploi-niger/…` first;
2. `navigate https://www.nigerjob.net/recherche-jobs-niger` in the session's own tab. **A check that lifts by itself
   («Vérification … réussie», no click) is waited out and the list read after it (Q75); a check that asks for a click,
   a CAPTCHA or a sign-in: stop, click nothing.** Read «N Offres d'emploi trouvées»: **N is the list's count. The home
   page's «1348 postes ouverts» is the network's, not Niger's: never report it**;
3. from the tab, `fetch('/recherche-jobs-niger?page=P')` for **P = 0, 1, 2, …** until a page carries no card,
   1.5 s apart; collect the distinct `/offre-emploi-niger/<slug>-<id>` addresses (the id is the trailing number);
4. print **«n emitted, site states N — equal / k short»**;
5. one advertisement page for the body: the JSON-LD JobPosting read tolerantly, else the labelled lines
   («Niveau d´études requis», «Niveau d'expérience», «Contrat proposé», «Région de», «Compétences clés»);
6. close the tab, then `checked_run.py browser nigerjob …` with the count and the first advert.

**Never read or emit the «Derniers profils sur la CVthèque»** that the home page lists: those are candidates, not
advertisements.

## What this card does not establish

- **A walk of the pager.** The tab of 2026-12-24 read page 1 only (25 cards of 71); «n emitted, site states 71» is
  the first session's to print.
- **The advertisement's JobPosting** on this host: assumed from the template, not read here.
- **No script ships.** The route is the user's own tab; this session ran none (its tab was refused by the classifier on
  2026-12-24 at 10:55Z).
