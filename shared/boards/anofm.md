# Board measurement — ANOFM (`anofm.md`, Moldova): the National Employment Agency's site (Drupal), served, rules open — it publishes the vacancy counts (`Piata muncii … .docx`); the vacancy portal it points to is «angajat.md»; no adapter

<!-- verified: 2026-12-07 -->

<!-- hosts: anofm.md, www.anofm.md -->
<!-- script: none -->
<!-- countries: MD -->
<!-- terms-read: none-found · https://anofm.md/ · 2026-12-13 -->
<!-- route: none · non faisable — « sort du faisable », décision du propriétaire du 10.12.2026, par OBJET et non par classe (§2 sexies), Q43 — this site publishes bulletins only, counts and not a list; the list is the card `angajat-md.md` (measured 2026-12-07) · 2026-12-10 -->
<!-- content: measured · **`https://anofm.md/` 200 ×2 (66 386 B, md5 349d14d6386b identical), nginx, «Home | Anofm site». Rules 2 141 B, `*` open on `/`. The agency publishes labour-market bulletins as `.docx` files («Piata muncii <date>.docx»); a search engine reports «11023» vacancies declared in its 6 March 2026 bulletin — reported, not measured** · 2026-12-07 -->
<!-- witness: none read on the site · 2026-12-07 -->
**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('anofm.md', '/')   open, certain
GET https://anofm.md/              200 ×2
```

A bulletin is a count, not a list: the list is `angajat-md.md`.

## The owner's decision: « sort du faisable »

Decided by the owner on 2026-12-10 (Q43), relayed by the pilot, verbatim: « 24, 26, 28, 29, 37, 38, 43: je suis tes recommendations ». This host leaves the feasible — this site publishes bulletins only, counts and not a list; the list is the card `angajat-md.md` (measured 2026-12-07). The decision bears on this OBJECT, not on a class; a later measurement that finds a vacancy list served here reopens it. `angajat-md.md` and its adapter are not touched.

## What the terms of use say

Read on 2026-12-13 by `bin/fetch-body.py`: the home page links no terms of use. Its footer gives the agency's own documents («Regulamentul ANOFM» is the agency's statute), data protection, and contacts.
