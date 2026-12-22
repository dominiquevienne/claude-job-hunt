# Board — Acción Trabajo, Cuba (`cu.acciontrabajo.com`): **Cloudflare serves a challenge to our client and to a real tab alike — the tab showed a checkbox that did not lift by itself in 8 s (2026-12-22)**; no route until a fresh tab reads without one on another day (#2738)

<!-- verified: 2026-12-22 -->

<!-- hosts: cu.acciontrabajo.com -->
<!-- script: none -->
<!-- countries: CU -->
<!-- terms-read: unreadable · https://cu.acciontrabajo.com/ · 2026-12-22 -->
<!-- content: indeterminate · **0 pages of the board read on 1 host: `robots.txt` answered our client 403 with Cloudflare's «Just a moment…» page (`cType: 'interactive'`, 11:58:35Z, 5 528 B); a real tab on the same address (~11:59Z) showed «Vérification de sécurité en cours» and, after 8 s of waiting, a checkbox — not clicked.** Neither the rules, nor the terms, nor the list were read · 2026-12-22 -->
<!-- route: none · a challenge shown to a real browser that did not lift by itself (Q40: stopped, nothing clicked; Q75 does not apply). Remeasure on 2026-12-23 or later: a fresh tab, `robots.txt` then `/` only · 2026-12-22 -->

**What it is:** the Cuban subdomain of `acciontrabajo.com`, a free job board for candidates and companies with a page per
place («La Habana (Cdad)» and others). The network runs other countries on other subdomains; this card is the Cuban one
only (#404). Found on 2026-12-22 by a web search during the coverage pass on Cuba. Issue #2738.

## What was measured

- **Our HTTP client** (`bin/fetch-body.py`, Claude-User, 11:58:35Z): `robots.txt` → **403**, Cloudflare's challenge page.
  The read missed, so the rules are absent with `certain: False` (#283). Nothing else was sent.
- **A real tab** (~11:59Z, `robots.txt`): «Vérification de sécurité en cours». After 8 s of waiting with no click, a
  checkbox challenge was showing. Under Q40 the tab was closed and nothing was clicked. The owner's Q75 (a check that
  lifts by itself is read after) does not reach a check that waits for a click.

## What would change it

A fresh tab on another day that shows `robots.txt`, then `/`, with no challenge: then the rules, the terms from `/` and
the list are read in that order, and the card gets its route (a browser route at least). If the checkbox shows again,
the card stays `none`.
