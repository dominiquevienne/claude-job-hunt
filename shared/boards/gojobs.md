# Board measurement — 나라일터 Narailteo (`www.gojobs.go.kr`, Korea): the Ministry of Personnel Management's portal for central and local government posts — the root is a script redirect to `/mainIndex.do`, which is served (130 KB); **the rules file addresses only Googlebot, with no `*` group — silence towards us**; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.gojobs.go.kr -->
<!-- script: none -->
<!-- countries: KR -->
<!-- terms-read: none-found · https://www.gojobs.go.kr/mainIndex.do · 2026-12-11 -->
<!-- content: measured · **`https://www.gojobs.go.kr/` 200 ×2 (283 B, md5 d6f5f6368276 identical), «나라일터», `document.location.href="/mainIndex.do"`; `/mainIndex.do` 200 (130 334 B), no count in the markup. Rules 69 B: one group, `User-agent : Googlebot`, `Disallow: /../../search/search.do` — no `*` group and no record for this project: `_robots.allowed` → open, certain** · 2026-12-07 -->
<!-- witness: none — no count stated · 2026-12-07 -->

**No terms of use found**, read in a tab once the page was whole, 2026-12-11 at 05:54Z: of 104 named links and buttons, one leads to a legal page, the privacy policy (개인정보처리방침). None leads to terms (약관) or a copyright policy (저작권); the footer only says «ALL RIGHTS RESERVED».

**Found by the Korea search of #1376 (a country never searched) — the hosts
the country page already named first, then two searches — measured 2026-12-07
06:18–06:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1376; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.gojobs.go.kr', '/mainIndex.do')   open, certain (rules addressed to Googlebot only)
GET https://www.gojobs.go.kr/               200 ×2 — a redirect page
GET https://www.gojobs.go.kr/mainIndex.do   200
```
