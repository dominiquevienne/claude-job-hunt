# Board measurement — Агенция по заетостта (`www.az.government.bg`, Bulgaria): the national Employment Agency — **the declared client cannot complete the TLS handshake (`DH_KEY_TOO_SMALL`: the server offers a Diffie-Hellman key below the client's floor), while curl reaches the root at 200**; nothing read by our tool; indeterminate, a client-side TLS question; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.az.government.bg, az.government.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- content: indeterminate · **`https://www.az.government.bg/`: `URLError [SSL: DH_KEY_TOO_SMALL] dh key too small` on two reads by the declared client (06:44 UTC); no rules read (`certain: False`). The same URL answers HTTP 200 to curl (LibreSSL), status only, no body kept — so the site is up and it is our TLS floor that refuses its key exchange** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
GET https://www.az.government.bg/   SSL: DH_KEY_TOO_SMALL ×2 (declared client)
curl -A '…Claude-User…' (status only)   200
```

**Neither a refusal nor a closure: our client declines a weak key exchange.**
Whether to lower that floor for one public host is a decision, not a
workaround to take silently.
