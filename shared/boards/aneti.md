# Board measurement — ANETI (`emploi.nat.tn`, Tunisia): the public employment service — the TLS handshake is cut on both host forms, indeterminate (#1788)

<!-- verified: 2026-12-08 -->

<!-- hosts: www.emploi.nat.tn, emploi.nat.tn -->
<!-- script: none -->
<!-- countries: TN -->
<!-- terms-read: unreadable · https://www.emploi.nat.tn/ · 2026-12-19 -->
<!-- content: indeterminate · **4 reads, 4 TLS handshakes cut** (`SSL: UNEXPECTED_EOF_WHILE_READING`) — `/robots.txt` and `/` on `www.emploi.nat.tn` and on `emploi.nat.tn`; no status, rules unread (`certain: False`, #283). Not probed further, not closed · 2026-12-08 -->
<!-- witness: none read · 2026-12-08 -->

**What was established:**
- The host is cited by web search together with `inscription.emploi.nat.tn`, a
  registration platform for job seekers and CIVP contracts. It was not guessed.
- Whether the portal lists vacancies at all is **not** established.
- ANETI is a national public employment service. If it keeps not answering, the owner's
  class decision (18.09, extended 06.10) puts #1788 under `blocked` with a reason.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: the TLS connection was cut for our client (`www.emploi.nat.tn`), and the tab loaded nothing. Not read is not forbidden.

## Terms of use (read 2026-12-19, #2273)

One attempt by `code-europe`, `hote-libre` first, never asked again. `bin/fetch-body.py` on the root: no answer, asked twice — the TLS connection closed during the handshake (`UNEXPECTED_EOF_WHILE_READING`), between 09:28:36 and 09:29:14Z. Not read is not forbidden, and nothing is declared closed.
