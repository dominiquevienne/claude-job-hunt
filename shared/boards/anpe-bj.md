# Board measurement — ANPE Bénin (`anpe.bj`, Benin): the Agence nationale pour l'emploi, whose server answered 503 to every request on 2026-12-19, in a tab too, and again on 2026-12-21

<!-- verified: 2026-12-21 -->

<!-- hosts: anpe.bj -->
<!-- script: none -->
<!-- countries: BJ -->
<!-- terms-read: unreadable · https://anpe.bj/ · 2026-12-21 -->
<!-- content: indeterminate · `robots.txt` (15:22:25Z) and `/` (15:47:58Z) both answered **HTTP 503, 37 578 B, the same md5 `f4bcbe3e2ffcfb6d2fd9937413d86f00`**, served by `nginx/1.24.0 (Ubuntu)`. The rules file unread is an absence of rules, `certain: False` (#283). Two navigations of a tab to `/` (15:48Z) never left the blank page. Nothing was clicked. **Measured again 2026-12-21:** `robots.txt` (09:19:12Z) and `/` (09:19:24Z), one attempt each, gave the same 503, the same 37 578 B and the same md5, from the same server · 2026-12-21 -->
<!-- witness: none — nothing was listed · 2026-12-19 -->

**Found by the pilote's coverage of countries with three adapters** (2026-12-19). The ANPE is
Benin's public employment agency. The press (Benin Web TV, November 2026, before the SALEC job
fair) says candidates «consult the ANPE's offers and file online», and its activity reports
are hosted on `anpe.bj`.

**State:** the same 503 body on two paths, 25 minutes apart, and a tab that did not load. This
reads as the server being unavailable, not as a refusal aimed at our client. That was not
established, because the tab showed nothing to compare. **What would change this:** a 200 on
`/`.

**Measured again 2026-12-21** (two days later, in the morning instead of the afternoon, by HTTP only): `robots.txt` at 09:19:12Z and `/` at 09:19:24Z, one attempt each, both answered HTTP 503 with the same 37 578 B and md5 `f4bcbe3e2ffcfb6d2fd9937413d86f00`, from `nginx/1.24.0 (Ubuntu)`. Nothing has changed. Neither the terms nor the list was requested.

## Terms of use

*Read 2026-12-19 for #2273, tried again 2026-12-21.* Not read: the host answered 503 both times. The result is `unreadable`.
