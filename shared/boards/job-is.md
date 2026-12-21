# Board measurement — Job.is (`www.job.is`, Iceland): **a browser recipe (#1457): on 2026-12-21 a real tab, no challenge shown, `/jobs` revealed 186 distinct adverts by scrolling, each with its closing date**; our client gets a «Vercel Security Checkpoint» (429), so the route is the browser, under Q75

<!-- verified: 2026-12-21 -->

<!-- hosts: www.job.is, job.is -->
<!-- script: none -->
<!-- countries: IS -->
<!-- route: browser · 186 · 2026-12-21 -->
<!-- terms-read: personal-use · https://www.job.is/legal/terms · 2026-12-12 -->
<!-- content: measured · **a real tab, 2026-12-21 07:07:20–07:08:25 UTC (`date -u` before, the page's clock after): `/` served as `navigate` 200, no checkpoint text, no challenge on the screenshot; `/jobs`, the page's own link «Störf», showed 24, then by scrolling 36, 48 … 180, 186 distinct `/jobs/<employer>/<slug>-<8 hex>` cards, stable four times; 186 of 186 with a closing date, 27 employers; the page states no total** · 2026-12-21 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:23:05 UTC showed a challenge at first look («Vercel Security Checkpoint»). It lifted by itself within seconds, which does not make it less visible: stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: indeterminate · **re-measured 2026-12-09 (level 5, one read): the guard read no rules (`no-rules-429`); `https://www.job.is/` 429, 25 201 B, md5 348be1a9cf1b, «Vercel Security Checkpoint» at 19:04:25 UTC — the same checkpoint as the 429 ×2 of 2026-12-08. A challenge to the client is the Q40 class (pilot, 2026-12-09): listed in the Q40 inventory, no route and no tab while Q40 is open** · 2026-12-09 -->
<!-- content: indeterminate · **`https://www.job.is/` 429 ×2 (25 117 B, md5 moving, `server: cloudflare` in front of Vercel), «Vercel Security Checkpoint … verifying your browser»; `/robots.txt` the same 429 (`certain: False`)** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

## The recipe a sweep follows (#1457, 2026-12-21)

**Q75, decided by the owner on 2026-12-21:** a challenge that lifts by itself in the tab, without a click (an automatic reload, the «Vercel Security Checkpoint» passed by the browser itself), does not stop the reading; the page shown after it is read. In the owner's words: «il faut donc fournir un adaptateur». **A challenge that asks for a click, or stays on screen, still stops everything (Q40): click nothing.** No HTTP script: the 429 to our client is a challenge we do not defeat.

**Exercised once on 2026-12-21 by `code-europe`**, every address through the pause list first. That morning the tab showed no checkpoint at all (`navigate`, not `reload`).

0. **On by default.** The terms (`personal-use`, below) name no robot.
1. Open `https://www.job.is/` in the user's browser. If a checkpoint lifts by itself, go on (Q75). If it asks for anything or stays, stop: `checked_run.py browser job-is --listed 0 --antibot`.
2. Follow «Störf» (`/jobs`). Bring the last advert into view, about 2.5 s apart, **until the count stays the same three times** (13 scrolls on 2026-12-21, 24 → 186). The page states no total, so the count is the witness of the walk alone.
3. Read each `a[href^="/jobs/"]` whose address ends in `-<8 hex>` once. **The ledger key is `job-is:<8 hex>`.** A card gives, in this order: «Fyrir N dögum» (posted N days ago), title, employer, kind («Fullt starf», «Hluta starf»…), place, and the closing date `DD. mán.` in Icelandic, without a year (`05. jan.`, `31. des.`, `02. júní`). **The year is the next one that puts the date on or after today.** A card that closes before today is not emitted. On 2026-12-21, 169 cards had these six lines; 15 had a seventh and 2 had five, so read the closing date as the LAST line and the posting age as the first.
4. `checked_run.py browser job-is --listed <distinct ids> --title <first card's title> --url <its address> --list-only`: an advert page is not opened, and the run says so.

**Never:** sign-in («Innskráning»), sign-up, the employer side, «Tala við AI», or any URL composed outside the page's own links. No `Crawl-delay` could be read (the rules file answers 429 to our client: absence of rules, `certain: False`, #283); the pace is ours, one scroll every 2.5 s.

## A real browser meets the same checkpoint (2026-12-08, before Q75)

**Read for #1457, 2026-12-08 12:28:50–12:29:40 UTC, one tab, no reload of ours.**

```
a real browser   https://www.job.is/
                 the first read found a document still without a body
                 the document then read was a `reload` (performance navigation type),
                 history length 3, title «Finnum draumastarfið þitt», 200
```

The tab was not reloaded by us. A self-reload after a bodiless first document
is how the «Vercel Security Checkpoint» measured on 2026-12-07 hands over once
it is satisfied. **The pilot's rule for tab checks is that any interstitial
stops the check, even one that resolves itself in seconds.** So nothing past
that point was read: no list, no count, no advert. The tab was closed. This is
recorded as **bound 2**: a challenge, consigned and never defeated. No browser
route is declared.

Rules: `robots.txt` answers 429 to our client. Since #283 that counts as an
absence of rules (`certain: False`). It was not read in the tab.
**Found by the Iceland search of #1373 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
06:27–06:29 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1373; no composed
host names. *A measurement, not an adapter.*

```
GET https://www.job.is/             429 ×2 «Vercel Security Checkpoint»
GET https://www.job.is/robots.txt   429
```

A tab next — never a solver.

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one (2026-12-10). A later dated re-read may differ. **Superseded on 2026-12-21 by Q75** (above): a checkpoint that lifts by itself no longer stops the reading.

## What the terms of use say

Read on 2026-12-12, in a tab (version of 3 December 2026): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

Among the user's commitments: «Ekki safna gögnum frá okkur nema með skriflegu samþykki frá okkur» (not to collect data
from us without our written consent). No robot and no automated means is named. **The reading applied** (pilot, 2026-12-12,
after the owner's rule «toujours utiliser le plus permissif»): the sentence is read at its narrowest, as building a
database of the site's data. The plugin reads adverts for one person and keeps no database of the site; the same reading
as Cyprus Work and Nortempo. The challenge recorded on this host (#1457) is unchanged.
