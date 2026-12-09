# Board measurement — Агенција за вработување (`av.gov.mk` → `e-rabota.av.gov.mk`, North Macedonia): the public employment service — **6 offers served on page 1, «Страна 1 од 100»; pages 2–100 only through a DevExpress callback, not built**; no adapter

<!-- verified: 2026-12-09 -->

<!-- hosts: av.gov.mk, e-rabota.av.gov.mk -->
<!-- script: none -->
<!-- countries: MK -->
<!-- content: indeterminate · **2 hosts: `av.gov.mk` (rules 231 B, `*` open but technical folders and `*.pdf`) links `e-rabota.av.gov.mk/OglasSearch.aspx` (rules 404 — no rules, certain); the page (200, 572 576 B, 2026-12-09 00:28:34 UTC) renders 6 offers and a pager «Страна 1 од 100»; the other 99 pages are reached only through a DevExpress callback** — not built; 6 read, no count stated · 2026-12-09 -->
<!-- witness: none — the pager's «од 100» counts pages, not offers, and only page 1 was read · 2026-12-09 -->

**Measured 2026-12-09 00:28:12–00:28:34 UTC, first in the order for North Macedonia's
second-adapter level; issue #1855.** Rules: `av.gov.mk/robots.txt` sets no `Crawl-delay`;
`e-rabota.av.gov.mk/robots.txt` is a 404 — no rules, certain.

**What the page serves**: «Тековни огласи», an ASP.NET WebForms page with DevExpress
controls. The data view `dvOglasiSearch` renders 6 offers (`dxdvItem`), each with
occupation («Занимање»), «Објавен на» (published), «Валиден до» (valid until), employer,
place and municipality — **and the employer's street address, e-mail and telephone, which
never leave**.

**What it does not serve to a plain request**: pages 2 to 100. The pager calls
`aspxDVPagerClick('…dvOglasiSearch','PBN')`, a POST of the whole form — `__VIEWSTATE`
(112 064 characters), `__EVENTVALIDATION` — with a callback argument whose encoding is the
library's (`DXR.axd` scripts), not an address the page writes. **Never composed**:
rebuilding a library's callback protocol is composing a request, and it breaks with the
library.

**The pilot's decision (c), 2026-12-09 (#1855): a page route, not a script.** The page makes
the callback itself when its pager is clicked, so the route is a tab — open
`OglasSearch.aspx`, read the 6 cards, click the page's own «next», at most N pages, as a
declared sample — like the browser routes of other boards. **One condition, not yet met: a
tab served with no interstitial, measured at a later slot.** Until then this card stays a
measurement. When the route is written, each card maps «Валиден до» to `valid_through`
(and «Објавен на» to `posted`); the employer's address, e-mail and telephone are never
emitted. North Macedonia is read meanwhile by `vrabotuvanje` and `kariera-mk`.
