# Board measurement — IISDA (`iisda.government.bg`, Bulgaria): the administrative register that publishes public-service competitions — **its TLS certificate has expired (`CERTIFICATE_VERIFY_FAILED: certificate has expired`) on two reads**; nothing read; indeterminate, a measure to redo; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: iisda.government.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- content: indeterminate · **`https://iisda.government.bg/`: `URLError [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: certificate has expired` on two reads (06:44 UTC); no rules read (`certain: False`)** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
<!-- route: none · non faisable — décision du propriétaire du 18.09.2026 (un hôte muet reçoit un ticket adapter+blocked qui dit pourquoi et ce qui lèverait), #1480 · 2026-12-07 -->
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
GET https://iisda.government.bg/   SSL: certificate has expired ×2
```

An expired certificate is not bypassed. A control read is due.
