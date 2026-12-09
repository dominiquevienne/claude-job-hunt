# Board adapter — Lavoro per te (`lavoroperte.regione.emilia-romagna.it`, Italy): the Emilia-Romagna region's employment portal — shipped as `lavoroperte.py`, read on its PUBLIC search (`/offerte-lavoro/vacancy/cerca`), **354 of the 355 offers the search states on 2026-12-09**

<!-- verified: 2026-12-09 -->

<!-- hosts: lavoroperte.regione.emilia-romagna.it -->
<!-- script: lavoroperte.py -->
<!-- countries: IT -->
<!-- content: measured · **`lavoroperte.py jobs` read 354 distinct offers of the 355 the search states (`rowCount:355`), 71 pages of 5, and every advert page for its dates, 2026-12-09 12:18:54–12:33:07Z; one card was read twice (the list, sorted by publication, moved under the walk), so the run exited 6 and said so.** All 354 carry `validThrough` and the «Scade il» the page shows, equal on every one; none was closed. The root still leads to a CAS login; the search is public. Rules (122 B, 12:12:15Z) refuse only `/MyAccount/register/confirm/`. · 2026-12-09 -->
<!-- witness: the search's own `rowCount` (355 on 2026-12-09 12:16:05Z), printed beside the count emitted · 2026-12-09 -->

## Shipped 2026-12-09 (#1059)

**The premise of 2026-10-06 held, and the answer to its reserve is yes.** The root still
redirects into `/MyPortal/faces/secure/welcome`, which now lands on a CAS login
(`/MyCas/login`). **That login page itself links to `/offerte-lavoro`**, a public search
(«Cerca lavoro») that asks for no session beyond the cookie it sets.

**The list is the page's own postbacks.** The search is JSF/PrimeFaces 6.2. Its grid is empty
and hidden until the search is submitted. `lavoroperte.py`:

1. sends the search button's own `PrimeFaces.ab` (its source id read from the page on every run, keyword empty);
2. turns the pages as PrimeFaces 6.2's `DataGrid.handlePagination` builds the request (read in `components.js`), carrying the `ViewState` each answer returns;
3. reads each advert's `JobPosting` (`datePosted`, `validThrough`) and the «Scade il ( DD-MM-YYYY )» the page shows, takes the **earlier** as `closes`, and **does not emit an advert already closed**.

| 2026-12-09, live | |
|---|--:|
| stated by the search (`rowCount`) | 355 |
| pages of 5 read | 71 |
| distinct offers | 354 (one card read twice) |
| emitted | 354 |
| closed, not emitted | 0 |
| `validThrough` ≠ «Scade il» | 0 of 354 |
| provinces (top) | BO 69, FC 64, RA 49, RN 42, MO 37 |

**Not only the region:** 10 of the 354 are placed outside Emilia-Romagna (RM 4, CN 4, PD 2).
The place is emitted as written, and no region is inferred.

**Never emitted:** the advert's `applicationContact` and `description`, the card's description
excerpt, the application form. No free text leaves, so no contact can.

**What it does not do:** filter by keyword or province (the run reads everything the search
states; the selection is the scorer's).

## Measured 2026-10-06 under the declared identity, one guard per host

Opened under **#949**, tranche 1 — the five Italian public employment
services. *The owner opened the campaign by tranches on 2026-10-06, verbatim
« oui, ouvre #949 par tranches, commence par l'Italie ».*

**The guard was taken on each host form separately, in a turn distinct from the
retrieval, because `robots.txt` binds a HOST and not a brand.** *That is the
`gva.es` lesson: there a parent's refusal named five of our tokens and did not
bind its child; the same applies to a parent's PERMISSION.*

**No adapter is declared here, and that is the finding rather than an
omission** — what an adapter needs is named in the `content:` line above, and
the issue carries it as its reserve.
