# Board measurement — Агенција за вработување (`av.gov.mk` → `e-rabota.av.gov.mk`, North Macedonia): the public employment service — **browser route: a tab on `OglasSearch.aspx`, its own «next» clicked — 30 offers read on pages 5–9 of «од 100» on 2026-12-09**; the callback is never composed

<!-- verified: 2026-12-09 -->

<!-- hosts: av.gov.mk, e-rabota.av.gov.mk -->
<!-- script: none -->
<!-- route: browser · 30 · 2026-12-09 -->
<!-- countries: MK -->
<!-- terms-read: none-found · https://av.gov.mk/ · 2026-12-13 -->
<!-- content: measured · **one tab, 2026-12-09 10:22:45–10:23:08 UTC: `OglasSearch.aspx` served with no interstitial (bound 0), 6 offers, «Страна 1 од 100»; the page's own pager «next» clicked, the pager advancing on each click; pages 5–9 read — 30 offers, 30 distinct, occupation / published / valid until / employer / place / municipality on 30 of 30; «Валиден до» 11.12.2026 or 07.04.2027** — a counted sample; pages 1–4 were passed by an earlier click and not read · 2026-12-09 -->
<!-- content: indeterminate · **2 hosts: `av.gov.mk` (rules 231 B, `*` open but technical folders and `*.pdf`) links `e-rabota.av.gov.mk/OglasSearch.aspx` (rules 404 — no rules, certain); the page (200, 572 576 B, 2026-12-09 00:28:34 UTC) renders 6 offers and a pager «Страна 1 од 100»; the other 99 pages are reached only through a DevExpress callback** — not built; 6 read, no count stated · 2026-12-09 -->
<!-- witness: the pager's own «Страна N од M» advancing on each click — it counts pages, never offers · 2026-12-09 -->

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

## The tab of 2026-12-09 (#1855) — the pilot's decision (c)

**The recipe.** One tab on `https://e-rabota.av.gov.mk/OglasSearch.aspx`; read the `.dxdvItem`
cards; click the page's own «next» (the element whose `onclick` carries `PBN`) and wait until
«Страна N од M» changes; at most the number of pages the user asks for; stop at the first
challenge or widget shown. **The callback is never composed** — the page makes it.

**The record — an allow-list read by label** («Label: value» lines of a card): Занимање
(occupation), Објавен на (published), Валиден до → `valid_through`, Правно лице (employer),
Место (place), Општина (municipality). **Адреса, E-mail, Телефон and Забелешка are never
read into a record.** An offer has **no link of its own**: its address is the search page.

**Measured 2026-12-09 10:22:45–10:23:08 UTC:** served (bound 0), 6 offers a page; pages 5–9
read after the page's own «next» — **30 offers, 30 distinct, the six fields on 30 of 30**.
Pages 1–4 were passed by a first click whose reading did not return, and were not read:
the sample is pages 5–9, said as such.

**Trap:** «од 100» counts pages, not offers, and may be a cap rather than the end — it is
printed beside the offers read, never multiplied into a total.

## What the terms of use say

Read on 2026-12-13: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from the agency's home page (its «Правилници» are regulations, not terms of use). Nothing was found to quote; this is not a permission.
