# Board measurement — Colejobs (`www.colejobs.es`, Spain): **our client gets a challenge page (403), and a real tab shows it too**: no route

<!-- verified: 2026-12-10 -->

<!-- hosts: www.colejobs.es -->
<!-- script: none -->
<!-- countries: ES -->
<!-- terms-read: personal-use · https://www.colejobs.es/condiciones-generales/ · 2026-12-12 -->
<!-- content: indeterminate · **one tab `navigate` to `/ofertas-de-empleo/` on 2026-12-10 at 08:25:26 UTC showed a challenge at first look («Un instant…»); our client had been answered 403 by the same kind of page: 0 adverts read, stopped there, nothing clicked** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->

**What it is:** A Spanish board for teaching posts, in no card and no issue before. `colegios-es` covers the same trade over plain HTTP.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Q40, decided.** The owner answered on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab
displays **without a visible challenge**; if it shows one, stop and click nothing. This one showed it.

**Traps:**
- A challenge that shows is a stop: never clicked, never waited out.
- A later dated re-read may differ: one `navigate`, then the title, nothing more.

**Ticket:** #2231 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.

## What the terms of use say

Read on 2026-12-12, in a tab (the home page showed no challenge that day): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

The contents grant no right of «explotación, reproducción, distribución o comunicación pública», and the publisher
states «la oposición expresa que exceda una utilización meramente privada». No robot is named. **The reading applied:**
one person's own search is a private use.
