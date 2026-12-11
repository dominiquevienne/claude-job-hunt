# Board adapter — HZZ, Burza rada (`burzarada.hzz.hr`, Croatia): the Croatian Employment Service's job exchange, ASP.NET on IIS, read through its own occupation tree once its cookie probe is passed with a cookie jar — **6 001 postings read against «Aktivnih oglasa 6001» on 2026-12-08**; adapter `hzz_burzarada.py`

<!-- verified: 2026-12-08 -->

<!-- hosts: burzarada.hzz.hr, www.hzz.hr, hzz.hr -->
<!-- script: hzz_burzarada.py -->
<!-- countries: HR -->
<!-- terms-read: personal-use · https://www.hzz.hr/uvjeti-koristenja/ · 2026-12-11 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1444): the cookie probe (302 to `?AspxAutoDetectCookieSupport=1`) passes with a cookie jar — `/Posloprimac_RadnaMjesta.aspx` then answers 200 (266 466 B) and the landing page states «Aktivnih oglasa 6001». Its search shows only the 300 newest (12 pages of 25, 4 of 75), so `hzz_burzarada.py list` goes by the landing page's occupation tree: 20 categories, 246 groups, each a WebForms postback stating its own «Pronađeno oglasa»; a category within 300 is read whole, one above it group by group; each list at 75 a page through its pager's postbacks. 00:43:06–00:53:05 UTC: 163 lists, 198 pages, 6 001 distinct postings = 6 001 stated, none above the cap; title, place, workers sought, employer, deadline on all 6 001; no contact on the rows, no posting page opened.** Earlier: **`https://burzarada.hzz.hr/` 302 ×2 (160 B, md5 e42053e37550 identical, `Microsoft-IIS/8.5`) to `/default.aspx?AspxAutoDetectCookieSupport=1`; `/Posloprimac_RadnaMjesta.aspx` (the jobseeker's vacancy list) 302 (176 B) to the same probe on itself — ASP.NET's cookieless-session detection, which sets a cookie and expects it back. `/robots.txt` 404 (absent, certain). `https://www.hzz.hr/` 200 ×2 (85 181 B, md5 2d8c6b36a7e1 identical), WordPress, «HZZ – Hrvatski zavod za zapošljavanje», links to `burzarada.hzz.hr`, `/Poslodavac_CVSearch.aspx`, `/niasprijava.aspx`** · 2026-12-08 -->
<!-- witness: «Aktivnih oglasa» on the landing page against the distinct postings read (6 001 = 6 001); the lists above the 300 cap are named by the run · 2026-12-08 -->
**Found by the Croatia search of #1372 (a country never searched) — the
hosts the country page already named first, then two searches — measured
2026-12-07 06:10–06:12 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1372; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('burzarada.hzz.hr', '/')   open, certain (404: no rules file)
GET https://burzarada.hzz.hr/                              302 ×2 → /default.aspx?AspxAutoDetectCookieSupport=1
GET https://burzarada.hzz.hr/Posloprimac_RadnaMjesta.aspx  302 → ?AspxAutoDetectCookieSupport=1
GET https://www.hzz.hr/                                    200 ×2
```

**A cookie probe is not a challenge and not a refusal**: it is a session
mechanism. Whether a client that keeps the probe's cookie is served the list
is the next measure.

## The adapter (2026-12-08, #1444)

**The probe is a session mechanism, and a cookie jar passes it**: the first
request is redirected, the cookie set, and the list served. The search, though,
is capped: an empty term shows the 300 newest whatever the page size, its pages
overlapping under the default date sort (232 distinct out of 300 rows). The
landing page's occupation tree is the exchange's own partition, and each of its
lists states its count:

```
hzz_burzarada.py list      2026-12-08 00:43:06–00:53:05 UTC
  20 categories, a category above 300 walked by its groups: 163 lists, 198 pages
  6 001 distinct postings — «Aktivnih oglasa 6001», equal; no list above the cap
```

Each page beyond the first is the postback its pager link names, posted with the
page's own form fields, as a browser would; two seconds between requests. The
record is the row: posting code, title, address, place, workers sought, employer,
application deadline. No contact is on the row and no posting page is opened.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

> «Djelomična ili potpuna reprodukcija sadržaja, bez prethodnog pisanog dopuštenja Zavoda, strogo je zabranjena»

In English: reproducing the content, in part or whole, is forbidden without the service's prior written permission. No robot is
named. **The reading applied:** it restricts what is kept and published, not the reading.
