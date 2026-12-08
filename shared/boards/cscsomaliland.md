# Board measurement — Civil Service Commission (`cscsomaliland.com`, Somaliland): named by the country page, a single-resolver DNS negative on 2026-09-04 — **NXDOMAIN on two public resolvers today**; nothing to read; indeterminate

<!-- verified: 2026-12-07 -->

<!-- hosts: cscsomaliland.com -->
<!-- script: none -->
<!-- countries: SOL -->
<!-- route: none · non faisable — « sort du faisable », décision du propriétaire du 08.12.2026 (« 10-12 oui », question Q12, verbatim relayé par le pilote), par OBJET et non par classe (§2 sexies) — the name no longer exists: NXDOMAIN on 1.1.1.1 and on 8.8.8.8 (2026-12-07 08:49 UTC) (#1383) · 2026-12-08 -->
<!-- content: indeterminate · **`cscsomaliland.com`: NXDOMAIN on 1.1.1.1 and on 8.8.8.8 (08:49 UTC). The control the country page asked for — a second resolver — is taken** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
**Found by the Somaliland search of #1383 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 08:49–08:53 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1383; no
composed host names. *A measurement, not an adapter.*

```
dig A cscsomaliland.com @1.1.1.1   NXDOMAIN
dig A cscsomaliland.com @8.8.8.8   NXDOMAIN
```

## Décision du propriétaire — sort du faisable

**Décision du propriétaire, 08.12 (Q12) : « oui » — sort du faisable.** The owner answered «&nbsp;10-12 oui&nbsp;» on 2026-12-08 (relayed verbatim by the pilot): this host leaves the
feasible set. Reason, dated: the name no longer exists: NXDOMAIN on 1.1.1.1 and on 8.8.8.8 (2026-12-07 08:49 UTC) (#1383). The `content:` line above is the measurement the decision
rests on, kept as it was; the `route: none` line carries the decision, and `bin/country-boards.py`
reads it first.
