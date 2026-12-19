# Board measurement — SINE, Portal Emprega Brasil (`servicos.mte.gov.br`, Brazil): the public employment service; the TLS handshake fails on a cipher our client refuses, and the vacancies live in the worker's gov.br account (#1833)

<!-- verified: 2026-12-09 -->

<!-- hosts: servicos.mte.gov.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- terms-read: unreadable · https://servicos.mte.gov.br/ · 2026-12-10 -->
<!-- content: indeterminate · **re-checked 2026-12-09 ~19:00 UTC (level 5): the guard on `/` returns `no-rules-tls` — the TLS handshake still fails; not probed, never bypassed** · 2026-12-09 -->
<!-- content: indeterminate · **2 reads, 2 `TLS_ALERT_HANDSHAKE_FAILURE`** on `/` (21:04:48Z, 21:05:30Z), rules unread (`certain: False`); `openssl s_client` connects in TLS 1.2 with `AES256-GCM-SHA384` — an RSA key-exchange cipher without forward secrecy, which Python's default context refuses: a cipher mismatch, not a refusal of our client. gov.br describes the vacancies as shown **in the worker's own registration** (portal, Carteira de Trabalho Digital app, SINE offices) · 2026-12-08 -->
<!-- witness: none read — no answer came past the TLS handshake · 2026-12-08 -->

**The terms were not read**, 2026-12-10: The TLS handshake failed; nothing was bypassed. Read them before any script.

**Two obstacles, stated apart.**

1. **The cipher.** Getting through would mean allowing a weaker cipher for this one host.
   Verification would stay intact, but the class of change is not ours to decide alone: a
   question for the owner, nothing done meanwhile.
2. **The login.** gov.br's own page («Buscar emprego no Sistema Nacional de Emprego — SINE»)
   says the vacancies appear in the worker's registration, filtered on their municipality
   and profile. A login wall is never got past, whatever the cipher.

**The regional lists, each on its own card.** Belo Horizonte's daily sheet has an adapter,
`sine-bh.md` (#1845); on 2026-12-19 at 11:03Z it read the sheet for 21 December and emitted 106
rows. Minas Gerais sends its vacancies here, to the national portal (`sine-mg.md`). Porto
Alegre publishes a weekly sheet, measured 2026-12-19 and not yet scripted (`sine-poa.md`).
