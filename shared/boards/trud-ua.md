# Board measurement — Trud (`ua.trud.com`, Ukraine): a job site named on a list of Ukrainian boards — **the root and the rules file answer 403 «Just a moment...» ×2, a Cloudflare challenge**; nothing read; consigned, never defeated (borne 2); no adapter yet

<!-- verified: 2026-12-10 -->

<!-- hosts: ua.trud.com -->
<!-- script: none -->
<!-- countries: UA -->
<!-- terms-read: no-clause · https://ua.trud.com/ua/page/confidentiality.html · 2026-12-12 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:23:15 UTC showed a challenge at first look («Un instant…», Cloudflare): stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: indeterminate · **a real browser tab got the challenge on `https://ua.trud.com/` at 2026-12-08 12:58:2x UTC («Un instant…» / «Vérification de sécurité en cours», 403, navigate, 1 redirect): bound 2, the tab closed, nothing read** · 2026-12-08 -->
<!-- content: indeterminate · **`https://ua.trud.com/` 403 ×2 (5 451 / 5 452 B, md5 moving, `server: cloudflare`), «Just a moment...»; `/robots.txt` 403 (5 490 B), rules unread, `certain: False`. Whether it is a board or an aggregator is unmeasured** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
GET https://ua.trud.com/             403 ×2 «Just a moment...»
GET https://ua.trud.com/robots.txt   403
```

## A tab meets the challenge too

**Tab check for #1495, 2026-12-08 12:58:2x UTC** (minute read, seconds not).

```
a real browser   https://ua.trud.com/   403 «Un instant…» / «Vérification de sécurité en cours»
                                        (the challenge, in the browser's locale),
                                        navigate, 1 redirect — stopped there, the tab closed
```

- **Bound 2**: the challenge stands in front of the browser too. Under the
  pilot's rule (an interstitial, a widget or a checkbox stops the check, even
  one that would resolve by itself) the check stopped at the first sight of it.
  Nothing was solved, clicked, reloaded or bypassed; no page was read.
- **Rules still unread**: the rules file answered 403 to our client on
  2026-12-07 and the tab never reached it — under #283 that is an absence of
  rules, `certain: False`, and it decides nothing here.
- **Not established**: whether Trud is a board or an aggregator, how many
  vacancies it holds, and whether a sitemap is declared.
- **What would reopen it**: the root served without a challenge, to our client
  or to a tab — a later measurement, never a solver.

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one (2026-12-10). A later dated re-read may differ.

## What the terms of use say

Read on 2026-12-12, in a tab (the footer link «Конфіденційність і умови»): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

The page is a privacy policy under the title «Умови та конфіденційність». No robot, no rule on copying and no reserved
use is named.
