# Board measurement — Job.is (`www.job.is`, Iceland): **the root and the rules file both answer 429 «Vercel Security Checkpoint» ×2**; nothing read; a challenge is consigned, never defeated (borne 2); no adapter yet

<!-- verified: 2026-12-10 -->

<!-- hosts: www.job.is, job.is -->
<!-- script: none -->
<!-- countries: IS -->
<!-- terms-read: personal-use · https://www.job.is/legal/terms · 2026-12-12 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:23:05 UTC showed a challenge at first look («Vercel Security Checkpoint»). It lifted by itself within seconds, which does not make it less visible: stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: indeterminate · **re-measured 2026-12-09 (level 5, one read): the guard read no rules (`no-rules-429`); `https://www.job.is/` 429, 25 201 B, md5 348be1a9cf1b, «Vercel Security Checkpoint» at 19:04:25 UTC — the same checkpoint as the 429 ×2 of 2026-12-08. A challenge to the client is the Q40 class (pilot, 2026-12-09): listed in the Q40 inventory, no route and no tab while Q40 is open** · 2026-12-09 -->
<!-- content: indeterminate · **`https://www.job.is/` 429 ×2 (25 117 B, md5 moving, `server: cloudflare` in front of Vercel), «Vercel Security Checkpoint … verifying your browser»; `/robots.txt` the same 429 (`certain: False`)** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

## A real browser meets the same checkpoint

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
This tab showed one (2026-12-10). A later dated re-read may differ.

## What the terms of use say

Read on 2026-12-12, in a tab (version of 3 December 2026): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

Among the user's commitments: «Ekki safna gögnum frá okkur nema með skriflegu samþykki frá okkur» (not to collect data
from us without our written consent). No robot and no automated means is named. **The reading applied** (pilot, 2026-12-12,
after the owner's rule «toujours utiliser le plus permissif»): the sentence is read at its narrowest, as building a
database of the site's data. The plugin reads adverts for one person and keeps no database of the site; the same reading
as Cyprus Work and Nortempo. The challenge recorded on this host (#1457) is unchanged.
