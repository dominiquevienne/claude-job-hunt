# Board measurement — Portal Público de Emprego, INEP (`emprego.inep.gov.mz`, Mozambique): the public employment service — it serves the reverse proxy's default certificate, indeterminate (#1916)

<!-- verified: 2026-12-09 -->

<!-- hosts: emprego.inep.gov.mz, inep.gov.mz -->
<!-- script: none -->
<!-- countries: MZ -->
<!-- terms-read: unreadable · https://emprego.inep.gov.mz/ · 2026-12-19 -->
<!-- content: indeterminate · **3 reads, 0 answers: `emprego.inep.gov.mz` `/robots.txt` and `/public/vagas` fail `CERTIFICATE_VERIFY_FAILED` (self-signed, `CN=TRAEFIK DEFAULT CERT`, since 2026-11-19), `inep.gov.mz/` timed out** — 2026-12-09 09:44–09:47Z; rules unread (`certain: False`, #283). Not closed; re-read 2026-12-16 · 2026-12-09 -->
<!-- witness: none read · 2026-12-09 -->

**The address:** under Decree 45/2023, employers communicate their vacancies to INEP
(Instituto Nacional de Emprego, IP) through its Portal Público de Emprego,
`https://emprego.inep.gov.mz/public/vagas`. This is cited by a published legal note (DLA Piper
Africa, «Duty to Communicate Job Vacancies and Pre-Professional Internships»), not composed.
The Mozambique page did not name it.

**Measured 2026-12-09 by the declared client, `bin/fetch-body.py`, one read each:**
- `emprego.inep.gov.mz` resolves to 197.249.4.79 (1.1.1.1 and 8.8.8.8 agree).
- **`/robots.txt` and `/public/vagas`: `CERTIFICATE_VERIFY_FAILED`, self-signed** (09:44Z).
  The certificate served is `CN=TRAEFIK DEFAULT CERT`, issued by itself, `notBefore`
  2026-11-19 14:53:40Z: the default certificate a Traefik reverse proxy serves when none is
  configured for the name. A configuration fault of the host, not a refusal aimed at a client.
- `inep.gov.mz/` (the institute's site, 197.249.241.146): **timed out**.

**TLS is never weakened, so nothing was read and nothing is closed.** The issue is `blocked`
(a public employment service that does not answer, the owner's class), with one re-read on
2026-12-16.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: the certificate failed to verify, and the tab showed the browser's privacy error; it was not bypassed. Not read is not forbidden.

## Terms of use (read 2026-12-19, #2273)

One attempt by `code-europe`, `hote-libre` first, never asked again. The root presents a **self-signed certificate** (`CERTIFICATE_VERIFY_FAILED`), 09:44:05Z. A certificate error is not passed over. Not read is not forbidden, and nothing is declared closed.
