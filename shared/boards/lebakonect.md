# Board adapter — Lebakonect (`lebakonect.gov.vu`, Vanuatu): the public job board of the Department of Labour and Employment Services, supported by IOM — **110 cards on its «Search All Jobs» page on 2026-12-19, 17 of them open; `lebakonect.py` reads them in one request**

<!-- verified: 2026-12-19 -->

<!-- hosts: lebakonect.gov.vu -->
<!-- script: lebakonect.py -->
<!-- countries: VU -->
<!-- terms-read: none-found · https://lebakonect.gov.vu/about-us · 2026-12-19 -->
<!-- content: measured · **`lebakonect.py list`, 2026-12-19 00:29:03–00:29:33 UTC, exit 0, one request: 110 cards on `/search`, 107 distinct, 90 said «Application closed», 0 that do not read, 17 emitted** · 2026-12-19 -->
<!-- content: measured · **re-measured 2026-12-18 16:44:30 UTC, one read: `/search` answers 200, 538 316 B, «Leba Konect», 114 distinct `/job/<slug>` links, each card with «Posted N days ago», «Apply before: <date>» and the employer — the application that failed with HTTP 500 on 2026-12-09 serves its list again; an HTTP route is now possible (no adapter yet)** · 2026-12-18 -->
<!-- content: indeterminate · **re-measured 2026-12-09 04:15:28–04:17:50 UTC, one read each: `/robots.txt` 404 (absent, certain); `/search`, `/job/list` (the menu's «Find Jobs») and `/` all answer HTTP 500, 12 174 B, the ASP.NET page «Error. An error occurred while processing your request.» with a Request ID — each after about 45 s; 0 job links** — the host that timed out on 2026-12-07 now answers, and its application fails on every page · 2026-12-09 -->
<!-- content: indeterminate · **`https://lebakonect.gov.vu/search`: `TimeoutError: The read operation timed out` on two reads at 20 s (09:09 UTC); its rules path answered 404 (`absent`, certain). A search showed Port Vila listings with application deadlines in July 2025** · 2026-12-07 -->
<!-- witness: none — 110 is the number of cards on the page, open and closed together · 2026-12-19 -->

**No terms of use found**, 2026-12-19 at 00:27Z: The pages link «About Us», «User Guides» and «Contact», and no terms of use. «About Us» (read 2026-12-19 00:27:23Z, 200) says the site was built by the Department of Labour and Employment Services with IOM Vanuatu and aims to make job-market information «fully accessible»; it sets no condition on reading. (On 2026-12-10 the home page answered HTTP 500, and nothing could be read.)

## The adapter

**The reading (2026-12-19, `code-europe`, 2 requests):** `/about-us` for the terms, then one run of `lebakonect.py list`. The structure was read on the list fetched on 2026-12-18 (#2467); no advert page was opened.

**The route.** `/search` («Search All Jobs» in the menu) serves every card in one page (538 316 B on 2026-12-18). Each card carries the title and its `/job/<slug>` address, the employer and its `/company/<slug>`, the province, the field, «Job Nature», a salary range in VUV (often empty), «Posted N days ago», and either «Apply before: M/D/YYYY h:mm:ss PM» or «Application closed». `robots.txt` answers 404 (no rules, certain).

**What the adapter does with it.**
- A card that says «Application closed», or whose «Apply before» date is past, is counted and not emitted. A card with neither, posted more than `--max-age` days ago, is set aside.
- **The address is not an identifier**: on 2026-12-18 two employers' cards share `/job/cashier`, and 17 cards share their address with another. The ledger key is `lebakonect:<company slug>/<job slug>`.
- Some titles are typed in mathematical bold letters (three cards on 2026-12-18, «𝗘𝗦𝗤𝗔𝗟 …»): the title is folded to plain letters (NFKC). Addresses with entities (`&#x2013;`) are decoded.
- The province goes in `region`; the card's text is not emitted (it can name people).
- 200 without any card is a misreading (exit 2), never an empty board; a card that does not read makes the run partial (exit 6).

**What the run of 2026-12-19 saw**: the 17 open cards come from two employers (Iririki Island Resort and Spa, 5, closing 2026-12-23; Au Bon Marche Limited, 12, closing 2027-01-02). The 90 closed ones are kept on the page by the site, some posted 547 days earlier.

**Found by the Vanuatu search of #1387 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
09:09–09:13 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1387; no composed
host names. *A measurement, not an adapter.*

```
GET https://lebakonect.gov.vu/search   read timeout ×2
```

**Re-measured 2026-12-09 (issue #1586), one read per path:**

```
GET https://lebakonect.gov.vu/robots.txt   404 — absent (certain)
GET https://lebakonect.gov.vu/search       500, 12 174 B — «An error occurred while processing your request.»
GET https://lebakonect.gov.vu/job/list     500, 12 174 B — the same page (the menu's «Find Jobs»)
GET https://lebakonect.gov.vu/             500, 12 174 B — the same page
```

**An application in error, not a refusal**: the page is the framework's generic error page with
a fresh Request ID each time (the md5 moves with it), on the home page as on the lists; it
names no client and no challenge. It says the board's own application failed on that night,
from where our client runs. Not retried in a loop; a later re-measure — or a tab — says whether
it is back.
