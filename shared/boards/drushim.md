# Board measurement — Drushim (`www.drushim.co.il`, Israel): the second-largest board — **the root and the rules file answer 403 «Forbidden» with a Radware transaction ID ×2**; nothing read; a transport refusal, a browser candidate, not a closure; no adapter yet

<!-- verified: 2026-12-08 -->

<!-- hosts: www.drushim.co.il, drushim.co.il -->
<!-- script: none -->
<!-- countries: IL -->
<!-- terms-read: unreadable · https://www.drushim.co.il/ · 2026-12-10 -->
<!-- content: indeterminate · **the browser is refused too**: in a tab (`navigate` only, 2026-12-08 ~15:3xZ) `/robots.txt` and `/` both render «403 Forbidden — Transaction ID: …» (Radware), not a challenge page. The refusal is not aimed at our client alone; whether it is a geographic restriction is not established. No route; never worked around · 2026-12-08 -->
<!-- content-2026-12-07: indeterminate · **`https://www.drushim.co.il/` 403 ×2 (334 B, md5 moving, `server: rdwr` — Radware), «403 Forbidden — Transaction ID: …»; `/robots.txt` the same 403 — rules unread, `certain: False`. The country page had recorded the same refusal on 2026-09-02** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

**The terms were not read**, 2026-12-10 at 18:52Z: 403 to our client and 403 in a tab. Read them before any script.

**Found by the Israel search of #1374 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:24–07:26 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1374; no composed
host names. *A measurement, not an adapter.*

```
GET https://www.drushim.co.il/   403 ×2 (Radware, a transaction ID)
```

A refusal with a per-request transaction ID is a bot-management answer, not a
written rule: consigned, never defeated (borne 2); a tab next.
