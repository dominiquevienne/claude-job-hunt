# Board measurement — HZZ, Burza rada (`burzarada.hzz.hr`, Croatia): the Croatian Employment Service's job exchange, ASP.NET on IIS — **every path answers 302 to `?AspxAutoDetectCookieSupport=1`, a cookie probe a client without a cookie jar cannot pass**; no rules file (404); the agency's own site `www.hzz.hr` is served and links to it; nothing of the list read; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: burzarada.hzz.hr, www.hzz.hr, hzz.hr -->
<!-- script: none -->
<!-- countries: HR -->
<!-- content: indeterminate · **`https://burzarada.hzz.hr/` 302 ×2 (160 B, md5 e42053e37550 identical, `Microsoft-IIS/8.5`) to `/default.aspx?AspxAutoDetectCookieSupport=1`; `/Posloprimac_RadnaMjesta.aspx` (the jobseeker's vacancy list) 302 (176 B) to the same probe on itself — ASP.NET's cookieless-session detection, which sets a cookie and expects it back. `/robots.txt` 404 (absent, certain). `https://www.hzz.hr/` 200 ×2 (85 181 B, md5 2d8c6b36a7e1 identical), WordPress, «HZZ – Hrvatski zavod za zapošljavanje», links to `burzarada.hzz.hr`, `/Poslodavac_CVSearch.aspx`, `/niasprijava.aspx`** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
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
