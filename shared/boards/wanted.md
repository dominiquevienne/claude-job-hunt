# Board measurement — Wanted (`www.wanted.co.kr`, Korea): the IT-leaning board, a Next.js front served — **its rules file, which the country page found refused (403), answers 200 today** (718 B, open, a sitemap declared); no adapter yet

<!-- verified: 2026-12-09 -->

<!-- hosts: www.wanted.co.kr, wanted.co.kr -->
<!-- script: none -->
<!-- countries: KR -->
<!-- terms-read: forbids-automation · https://www.wanted.co.kr/terms · 2026-12-10 -->
<!-- content: indeterminate · **re-measured 2026-12-09 (level 5, one read): guard on `/sitemap.xml` `*`, allowed, certain; `https://www.wanted.co.kr/sitemap.xml` 403, 919 B, md5 1797911b6282 (19:04:14Z) — the sitemap is now refused at the transport; the list routes stay under the written `Disallow: /api/`** · 2026-12-09 -->
<!-- content: indeterminate · **no open route lists the postings (2026-12-08): the list routes the front calls sit under `Disallow: /api/` and `/search` (written, certain); `/wdlist` carries no `/wd/<id>` link; the one declared sitemap answers 403 — to our client (CloudFront `Error from cloudfront`, 919 B) AND to a real browser tab at 14:34:45 UTC («ERROR: The request could not be satisfied», 981 B): refused to everyone, not to the client. Wanted's postings reach the plugin through Work24 (#1466), provider named** · 2026-12-08 -->
<!-- content: measured · **`/` 200 ×2 (212 627 B, md5 70a7b530ad45 / 0f2fe01c151c), Next.js (`__NEXT_DATA__`), no count in the markup. `/robots.txt` 200 (718 B), `*` open on `/`, `Sitemap: https://www.wanted.co.kr/sitemap.xml`** · 2026-12-07 -->
<!-- witness: none — no count stated · 2026-12-07 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 18:23Z: The terms name automated means (macro programs, robots, spiders, scrapers) and forbid, without the company’s prior leave, collecting what is posted on the service: «자동화된 수단(예: 매크로 프로그램, 로봇(봇), 스파이더, 스크래퍼 등)을 이용하여 … 서비스에 게재된 다른 회원의 아이디(ID), 게시물 등을 수집». No script is shipped, and no request goes to this host (#2273).

**Found by the Korea search of #1376 (a country never searched) — the hosts
the country page already named first, then two searches — measured 2026-12-07
06:18–06:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1376; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.wanted.co.kr', '/')   open, certain
GET https://www.wanted.co.kr/              200 ×2
```

## No open route lists the postings — the sitemap is refused to a tab too

**Measured for #1473: ab 2026-12-07 22:58–23:02 UTC and cd 2026-12-08 08:44
UTC by `bin/fetch-body.py`, the declared client; ab's tab 2026-12-08 14:34 UTC.**

```
rules            /robots.txt     200, 718 B — `*` open on `/`; `Disallow: /api/`, `Disallow: /search`;
                                 `Sitemap: https://www.wanted.co.kr/sitemap.xml`
our client       /wdlist         200, 174 KB — no `/wd/<id>` link; the list is filled from `/api/`
                 /sitemap.xml    403, 919 B, `x-cache: Error from cloudfront` (recorded without a body)
a real tab       /sitemap.xml    403, 981 B, «ERROR: The request could not be satisfied»
```

- **The sitemap refuses everyone**: the tab gets the same CloudFront 403 as our
  client, so the refusal is not aimed at the client (bound 0 answered: no).
  There is no browser route to it.
- **The list routes are refused in writing**: `/api/v4/jobs` and
  `/api/chaos/navigation/v1/results` fall under `Disallow: /api/`, which binds
  every route, the browser included, unless the user sets `override_robots`.
- **`/wd/<id>` is open**, but nothing open enumerates the ids, and an id is
  never composed.
- **What reaches Wanted's postings today**: Work24 (#1466) relays them with the
  provider named («정보제공처 원티드», ids `CWT:<n>`; 31 of the first 50 rows of
  a «python» search on 2026-12-07).
- **What would reopen it**: the declared sitemap answering 200, or the user's
  `override_robots` on `/api/`. Nothing is declared closed (the owner's call).

