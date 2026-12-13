# Board measurement — Workforce Australia (`www.workforceaustralia.gov.au`, Australia): the public employment service — **its rules write `User-agent: * / Disallow: /`**; closed in writing to every route, ours included

<!-- verified: 2026-12-08 -->

<!-- hosts: www.workforceaustralia.gov.au -->
<!-- script: none -->
<!-- countries: AU -->
<!-- route: none · refus ECRIT au groupe `*`, ou nous tombons : `Disallow: /` (382 B, `state: read`, `certain: True`, HTTP 200, md5 fd17e2142834, lu le 2026-12-08T22:26:57Z comme Claude-User) ; borne 1, donc ferme a toutes les voies, navigateur compris · `override_robots` disponible pour l'utilisateur · reversible le jour ou le fichier change -->
<!-- content: indeterminate · 1 host, no list read: nothing beyond `/robots.txt` (382 B) was requested, since it refuses `/` to `*` · 2026-12-08 -->
<!-- witness: none — the rules close the host before any list could be read · 2026-12-08 -->

**Measured 2026-12-08 22:26:57 UTC for Australia's order of market (public service first);
issue #1846.** `bin/fetch-body.py` read the rules and recorded the refusal without fetching
anything else (`kind: rules-refusal`, `rule_kind: host-closed`). Nothing is declared closed
by us: the host's own file says it. The file sets no `Crawl-delay`. Australia is read meanwhile by `careerone.py`,
`adzuna.py` and `caglobalint.py`.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: its `robots.txt` is `User-agent: * / Disallow: /`, which binds every route, a tab included. Not read is not forbidden.
