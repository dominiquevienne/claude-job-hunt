# Board adapter — Hagvangur (`www.hagvangur.is`, Iceland): a recruitment agency's vacancies («Laus störf»), WordPress, rules open — **12 cards on `/jobs/` (11 vacancies and the open application), the same 12 on the front page's slider**; the employer is never written as text; adapter `hagvangur.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.hagvangur.is, hagvangur.is -->
<!-- script: hagvangur.py -->
<!-- countries: IS -->
<!-- terms-read: none-found · https://www.hagvangur.is/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1460): `/jobs/` («Laus störf – Hagvangur») server-renders every vacancy as a `job-item-short` card, no pager; the front page's slider carries them again. `hagvangur.py list` (22:40 UTC): 12 cards — 11 vacancies and «Almenn umsókn», the open application, emitted with `kind: general_application` — and the slider carries the same 12 addresses, equal. The card gives title, address and a short text; the employer appears only as a logo image (and in some titles after «–»), never as text, so no employer field is emitted. Two cards are talent pools («Vegna fjölda fyrirspurna…»), kept as vacancies. No contact on the card. Rules 117 B, only `/wp-admin/` refused; the declared `wp-sitemap.xml` has no job type** · 2026-12-07 -->
<!-- witness: the set of addresses on `/jobs/` against the set the front page's slider carries — two lists kept by the site itself; no count stated · 2026-12-07 -->
**Shipped 2026-12-07 for #1460.** Measured 22:30–22:40 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET /jobs/            200 — 12 job-item-short cards, no pager
GET /                 200 — the slider: the same 12 addresses
GET /wp-sitemap.xml   200 — post, page, staff, category, users; no job type
hagvangur.py list     12 emitted (11 vacancies + the open application) — the slider equal
```

*What it never gives:* the employer as text, the ad page (deadline, place),
contacts.

## Before the adapter — the country search that found it

**Found by the Iceland search of #1373 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
06:27–06:29 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1373; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.hagvangur.is', '/')   open, certain
GET https://www.hagvangur.is/              200 ×2
```

An agency names no employer as a rule; whether Hagvangur's vacancies do is
the first thing an adapter would read.
