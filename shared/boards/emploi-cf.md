# Board measurement — Emploi.cf (`www.emploi.cf`, Central African Republic): the country's node of the AfricaTalents network (sibling of `emploi-tg.md`, `emploi-cm.md`) — **served to the declared client today, «62 Offres d'emploi trouvées» on `/recherche-jobs-centrafrique`**, 25 a page; the rules refuse `ClaudeBot` and `Claude-Web` by name and leave `*` open; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.emploi.cf, emploi.cf -->
<!-- script: none -->
<!-- countries: CF -->
<!-- content: measured · **`/` 200 ×2 (72 159 B, md5 98b69467d8c5 / dcbe39540363), `server: cloudflare`, «Offres d´Emploi et Recrutement en Centrafrique | Emploi.cf», the AfricaTalents network banner. `/recherche-jobs-centrafrique` 200 ×2 (137 033 B, md5 c33823641d7b / 1174e6182ae2), «62 Offres d'emploi trouvées», 25 distinct `/offre-emploi-centrafrique…` links on page 1. Rules 5 179 B: `ClaudeBot` and `Claude-Web` named with `Disallow: /`, `Claude-User` not named, `*` open — `identity()` speaks as `claude-user` (a named refusal of ClaudeBot does not bind Claude-User). The country page had found the Cloudflare managed block on 2026-09-04** · 2026-12-07 -->
<!-- witness: the list states «62 Offres d'emploi trouvées» · 2026-12-07 -->
**Found by the Central African Republic search of #1367 (a country never
searched) — the hosts the country page already named first, then a search —
measured 2026-12-07 07:40–07:42 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written on
#1367; no composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.emploi.cf', '/')    open, certain (ClaudeBot refused by name, Claude-User not)
GET https://www.emploi.cf/recherche-jobs-centrafrique   200 ×2 — «62 Offres d'emploi trouvées»
```

Its siblings were read by a browser in September (`emploi-tg.md`: 130 against
131 stated); this node answers plain HTTP today.
