# Board adapter — Ministry of Finance vacancies (`www.finance.gov.ls`, Lesotho): the government's vacancy grid — **the pager states 37 items, the first page serves 12, all 12 emitted** (all past their own closing date on 2026-12-07); the 25 others and the PDF adverts are named as unread; adapter `finance_gov_ls.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.finance.gov.ls -->
<!-- script: finance_gov_ls.py -->
<!-- countries: LS -->
<!-- terms-read: none-found · https://www.finance.gov.ls/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1565): `https://www.finance.gov.ls/vacancies` is a Blazor Server page with a Syncfusion grid — row id, «Vacancy Title», «Short Description», the uploader's government e-mail, «Date Published», «Valid until Date», a «Download» button. The pager states «1 of 4 pages (37 items)»; the first page is served in the HTML, 12 rows, newest first. `finance_gov_ls.py list` (14:18 UTC): 12 rows emitted — 8 vacancies, 2 application forms, 2 job profiles — all 12 past their own «Valid until Date» (latest 04-12-2026, flagged `expired`). The other three pages are a Blazor interaction, not a URL: 25 rows not read. Each advert is a PDF behind a Blazor button: not read. The uploader's e-mail column is never emitted. No rules file (404, `absent`)** · 2026-12-07 -->
<!-- witness: the pager's own «(37 items)» against the 12 rows served — «25 NOT READ» printed each run, 2026-12-07 14:18 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1565.** Measured 14:13–14:20 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://www.finance.gov.ls/vacancies     200 — Blazor Server, Syncfusion grid, «1 of 4 pages (37 items)», 12 rows served
finance_gov_ls.py list   12 emitted (8 vacancy, 2 form, 2 profile), 0 open, 12 expired; 25 NOT READ
```

*What it never gives:* the uploader's e-mail (a grid column — never kept),
the grid's pages 2–4 (a live Blazor connection, not an address), and the
PDF adverts (a Blazor button, not a link). *What the 14 rows of 08:32
were:* 12 data rows plus the header and filter rows of the grid.

## Before the adapter — the country search that found it

**Found by the Lesotho search of #1378 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1378; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.finance.gov.ls', '/vacancies')   open — no rules file (404)
GET https://www.finance.gov.ls/vacancies              200 ×2 — 14 rows
```

## Only what is open is emitted

*(#2168, #2169)* On 2026-12-10 the 12 rows of the first page were all past their «Valid until Date»: none emitted,
and the run says «0 open today». An advert past its closing date is counted and never emitted; with
no closing date, it stops 60 days after its posting (`--max-age`).
