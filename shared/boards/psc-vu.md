# Board adapter — Public Service Commission vacancies (`psc.gov.vu`, Vanuatu): the civil service's vacancy timeline — **one notice, its deadline 18 March 2026 past: 0 open emitted, said as such**; the State as employer; adapter `psc_vu.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: psc.gov.vu -->
<!-- script: psc_vu.py -->
<!-- countries: VU -->
<!-- terms-read: none-found · https://psc.gov.vu/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1587): `https://psc.gov.vu/index.php/vacancies` (Joomla, SP Page Builder) lists the Commission's notices as a timeline — «Deadline 18th March 2026», a title, a PDF (`/images/2026/Vacancy/Advert.pdf`). `psc_vu.py list` (14:46 UTC): one notice, past its own deadline — 0 open emitted, and the run says «0 open today — the newest notice … closed 2026-03-18». Only notices whose deadline is today or later are emitted; the PDF is their address and is never read. Rules open. Other ministries publish on their own `*.gov.vu` hosts, not read here** · 2026-12-07 -->
<!-- witness: none stated — the notices on the page against the open ones emitted, the newest deadline printed on a zero: 1 notice, 0 open on 2026-12-07 14:46 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1587.** Measured 14:42–14:48 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://psc.gov.vu/index.php/vacancies   200 — one timeline notice, «Deadline 18th March 2026», one PDF
psc_vu.py list   1 notice(s) on the page, 0 open emitted, 1 past its own deadline — the newest closed 2026-03-18
```

A zero here is the Commission's state that day, not a failure (#1398); the
adapter emits a notice the day the page carries one whose deadline is not
past. *What it never gives:* the PDF's text, contacts, the other
ministries' `*.gov.vu` pages.

## Before the adapter — the country search that found it

**Found by the Vanuatu search of #1387 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
09:09–09:13 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1387; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('psc.gov.vu', '/index.php/vacancies')   open, certain
GET https://psc.gov.vu/index.php/vacancies              200 ×2 — one advert, deadline 18 March 2026
```
