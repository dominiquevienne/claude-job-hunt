# Board measurement — Catho (`www.catho.com.br`, Brazil): the rules permit our path, and the host answers 403 to our client on every path, the root included

<!-- verified: 2026-12-08 -->

<!-- hosts: www.catho.com.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- content: indeterminate · refused at the transport, not by the rules — `robots.txt` read (200, 1 325 B, 21:06:25Z): `*` permits `/vagas/…` and refuses `/buscar/vagas/` among 30 paths; a named group lets GPTBot, ChatGPT-User, Claude-Web, anthropic-ai, Googlebot… `Allow: /`. Then **403, 118 B, `server: nginx`, md5 `bad2e8579dcdb79399aac2064216a37d`** on `/vagas/recepcionista/` twice (21:07:51Z, 21:08:14Z) and on `/` (21:08:17Z): the same body to the byte · 2026-12-08 -->
<!-- witness: none read — no page came past the refusal · 2026-12-08 -->

**The refusal is at the transport, not in the rules.** The rules permit `/vagas/…` to
everyone, and name AI clients only to allow them. The refusal is one 118-byte nginx body,
identical on three requests and two paths.

**Not done:**
- **Bound 0 is unsettled:** whether this 403 targets our client or everyone. No other client
  was tried.
- **The browser route is not measured.** The doctrine allows it (no `Disallow` on our path, and
  no antirobot met so far), but it is a separate, dated step.
