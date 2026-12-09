# Board measurement — IISDA (`iisda.government.bg`, Bulgaria): the administrative register that publishes public-service competitions — **its TLS certificate has expired (`CERTIFICATE_VERIFY_FAILED: certificate has expired`) on two reads**; nothing read; indeterminate, a measure to redo; no adapter yet

<!-- verified: 2026-12-09 -->

<!-- hosts: iisda.government.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- content: measured · **re-measured 2026-12-09: the certificate is FIXED — rules read (`*`, certain); `/` 200, 18 218 B (19:04:15Z), «Административен регистър», linking `/competitions/competitions_list/all_competitions`; that list 200, 31 060 B (19:05:18Z), «Общо: 80», 10 competitions a page with places («Брой свободни места»), relationship and deadline; no `<a>` pager — its continuation is to be established (#1480)** · 2026-12-09 -->
<!-- content: indeterminate · **`https://iisda.government.bg/`: `URLError [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: certificate has expired` on two reads (06:44 UTC); no rules read (`certain: False`)** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
GET https://iisda.government.bg/   SSL: certificate has expired ×2
```

An expired certificate is not bypassed. A control read is due.

## `route: none` withdrawn, the same day

The owner's rule of 18.09.2026 (extended 06.10) classes as non-feasible only a PUBLIC EMPLOYMENT
SERVICE, national or regional, that does not resolve or whose transport fails. This host is not one,
and declaring any other host closed needs the owner's express validation. The dated measure above
stands; the host stays in the feasible denominator as «a measure to redo» until the owner decides.
