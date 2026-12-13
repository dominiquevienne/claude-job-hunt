# Board measurement — Emplea+, FEDECAMARA (`empleamas.fedecamarahn.org`, Honduras): the chambers of commerce's job exchange — **138 offers read in a real tab, 55 of them 60 days old or less**

<!-- verified: 2026-12-13 -->

<!-- hosts: empleamas.fedecamarahn.org, app.fedecamarahn.org -->
<!-- script: none -->
<!-- countries: HN -->
<!-- terms-read: none-found · https://empleamas.fedecamarahn.org/ · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10 08:14:09 UTC: `/offers_public_available` shows 7 pages, 138 offers (6 × 20 + 18), newest first; 36 are 30 days old or less, 55 are 60 days old or less, and the oldest is 786 days old** · 2026-12-10 -->
<!-- content: indeterminate · **`app.fedecamarahn.org/offers_public_available`, linked from the home page (200, 1 681 B, 07:22:51 UTC), carries 0 offers: the list is filled by script. The app's rules path serves the same shell, so no rules were read** · 2026-12-10 -->
<!-- witness: none — no offer was read · 2026-12-10 -->
<!-- route: browser · 55 · 2026-12-10 -->

**No terms of use found**, 2026-12-10 at 19:01Z: In a tab, 15 links: none to terms. The vacancies are on the application host, whose sign-up was not opened.

**What it is:** The job exchange of the Honduran Federation of Chambers of Commerce.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- The path's name suggests a public list without an account. One real tab would say; stop at the first sign-in.

## The tab of 2026-12-10

**The recipe.** Open `/offers_public_available`, read the cards, use the numbered buttons, and **stop at the first card older than
60 days** (page 3). The age is on the card («9d»).

- **«20 oferta(s) encontrada(s)» counts the page, not the board.**
- **Old offers are never removed**: 83 of 138 are over 60 days old, set aside and counted.
- Many employers are hidden («Empresa requiere contratar»).
- «Postular» needs an account: never clicked.

## 2026-12-13: the request that carries the list (#2135)

**Read by `code` in a real tab, 19:18:07Z, navigation only.** There was no challenge and no sign-in. `app.fedecamarahn.org/robots.txt` serves the app shell (19:16:59Z, 1 681 B): no rules.

- `/offers_public_available` shows «20 oferta(s) encontrada(s)» (the page, not the board), newest first: 1 and 2 days old at the top.
- **The list is loaded by `POST https://api.fedecamarahn.org/api/OfertaLaboral/GetOfertasLaboralesPublic`** (200), beside a `POST …/countofertaslaborales`.
- Host and path are recorded; nothing was replayed. **It is a POST to a filtered search, and this project never POSTs a filter form**, so the route stays the browser and the recipe above holds.

**Ticket:** #2135 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
