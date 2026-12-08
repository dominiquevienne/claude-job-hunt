# Board measurement — Science in Lesotho (`scienceinlesotho.com`, Lesotho): named by the country page, a single-resolver DNS negative on 2026-09-04 — **NXDOMAIN on two public resolvers today**; nothing to read; indeterminate

<!-- verified: 2026-12-07 -->

<!-- hosts: scienceinlesotho.com -->
<!-- script: none -->
<!-- countries: LS -->
<!-- route: none · non faisable — « sort du faisable », décision du propriétaire du 08.12.2026 (« 10-12 oui », question Q11, verbatim relayé par le pilote), par OBJET et non par classe (§2 sexies) — the name no longer exists: NXDOMAIN on 1.1.1.1 and on 8.8.8.8 (2026-12-07 08:32 UTC), and `bin/fetch-body.py` `nodename nor servname provided` ×2 (#1378) · 2026-12-08 -->
<!-- content: indeterminate · **`scienceinlesotho.com`: NXDOMAIN on 1.1.1.1 and on 8.8.8.8 (08:32 UTC); `bin/fetch-body.py` `nodename nor servname provided` ×2. The control the country page asked for — a second resolver — is taken** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
**Found by the Lesotho search of #1378 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1378; no composed
host names. *A measurement, not an adapter.*

```
dig A scienceinlesotho.com @1.1.1.1   NXDOMAIN
dig A scienceinlesotho.com @8.8.8.8   NXDOMAIN
```

A name that no longer exists is not a refusal; whether it leaves the feasible
set is the owner's decision.

## Décision du propriétaire — sort du faisable

**Décision du propriétaire, 08.12 (Q11) : « oui » — sort du faisable.** The owner answered «&nbsp;10-12 oui&nbsp;» on 2026-12-08 (relayed verbatim by the pilot): this host leaves the
feasible set. Reason, dated: the name no longer exists: NXDOMAIN on 1.1.1.1 and on 8.8.8.8 (2026-12-07 08:32 UTC), and `bin/fetch-body.py` `nodename nor servname provided` ×2 (#1378). The `content:` line above is the measurement the decision
rests on, kept as it was; the `route: none` line carries the decision, and `bin/country-boards.py`
reads it first.
