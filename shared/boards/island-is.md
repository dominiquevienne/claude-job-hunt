# Board measurement — Ísland.is (`island.is`, Iceland): «Laus störf», the State portal where the Directorate of Labour (Vinnumálastofnun) and Starfatorg now publish vacancies — **all three addresses answer 403 «Request blocked» from CloudFront to the declared client, the rules file included**; nothing read; a transport refusal, a browser candidate; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: island.is, www.starfatorg.is, starfatorg.is, vinnumalastofnun.is -->
<!-- script: none -->
<!-- countries: IS -->
<!-- content: indeterminate · **`https://island.is/skoda-laus-storf` 403 ×2 (919 B, md5 moving, `server: CloudFront`), «ERROR: The request could not be satisfied … Request blocked»; `https://www.starfatorg.is/` redirects to `https://island.is/starfatorg` and `https://vinnumalastofnun.is/` to `https://island.is/redirects/vinnumalastofnun.is/` — both the same 403. `/robots.txt` answers the same 403 (`certain: False`). Under the labour-market law the Directorate keeps the register of vacancies for the whole country** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
**Found by the Iceland search of #1373 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
06:27–06:29 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1373; no composed
host names. *A measurement, not an adapter.*

```
GET https://island.is/skoda-laus-storf   403 ×2 «Request blocked» (CloudFront)
GET https://www.starfatorg.is/           → island.is/starfatorg, 403
GET https://vinnumalastofnun.is/         → island.is/redirects/…, 403
GET https://island.is/robots.txt         403
```

**A transport refusal does not stop the browser route** (`shared/robots-policy.md`),
under its bounds: whether the 403 aims at this client or at everyone, and no
written `Disallow` read — both are the next measure.
