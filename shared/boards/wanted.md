# Board adapter — Wanted (`www.wanted.co.kr`, South Korea): the IT-leaning board — **`wanted.py`, OFF BY DEFAULT: a sample, the first 20 cards of `/wdlist`, the one page of its list open to us**

<!-- verified: 2026-12-24 -->

<!-- hosts: www.wanted.co.kr, wanted.co.kr -->
<!-- script: wanted.py -->
<!-- countries: KR -->
<!-- terms-read: forbids-automation · https://www.wanted.co.kr/terms · 2026-12-24 -->
<!-- terms: forbids-automation · 제19조 7 · 2026-12-24 -->
<!-- content: measured · **Q56 reading, 2026-12-24: `/wdlist` (200, 08:21:13Z) now server-renders 20 job cards, 20 of 20 read (none on 2026-12-08); no count, no pager, no link to a further page — the rest loads from `/api/`, still refused in writing (`robots.txt`, 744 B, 08:21:05Z), as is `/search`** · 2026-12-24 -->
<!-- witness: none — no count stated; a run reads the first 20 of a list it cannot page · 2026-12-24 -->

**`wanted.py list [--limit N]`** reads **one page**, `/wdlist`, and says on every run that it read **the first 20 of a list it can't page**. That's the #2048 pattern, on the pilot's ruling of 2026-12-24.
- **Why one page:** since 2026-12-24 (or some day between the 8th and then), `/wdlist` renders its first 20 cards in the markup. It prints no count, no pager and no link to a further page. The rest of the list loads as the reader scrolls, from `/api/`, which `robots.txt` refuses in writing.
- **`/api/` and `/search` are refused by the script before any request**, whatever the user's config says, and a test pins both. No advert page (`/wd/<id>`) is opened.
- **For the whole list**, Work24 (#1466) still relays Wanted's postings with the provider named.

**The record** (the card's own data attributes and text):
- id (the position id, checked against the card's `/wd/<id>` address), address, title, employer;
- the company id, the category id, the employment type as Wanted spells it (`regular` 19, `intern` 1 on 2026-12-24);
- the place and the experience asked as printed («서울 종로구 · 경력 4-6년»), the referral reward as printed («합격보상금 100만원»), country KR.

## Refused in writing by the publisher

> «"회원"은 "회사"의 사전 허락 없이 자동화된 수단(예: 매크로 프로그램, 로봇(봇), 스파이더, 스크래퍼 등)을 이용하여 … 서비스에 게재된 다른 회원의 아이디(ID), 게시물 등을 수집하거나 … 시도하지 않아야 한다»

<https://www.wanted.co.kr/terms>, 제19조 (회원의 의무) 7; read 2026-12-10, read again 2026-12-24 (08:21:09Z), unchanged.

Scope: article 19 (the member's duties), item 7; article 21 gives general damages for a breach, and no sum is stated.

In English: without the company's prior leave, a member may not use automated means (macro programs, robots, spiders, scrapers) to collect the IDs, posts and the like that other members have put on the service.

The clause names the means, so it binds (`shared/reading-terms.md`). Nothing in it names AI, and `robots.txt` allows no AI crawler in words, so nothing more permissive stands against it (Q52).

**Off by default** (owner, 2026-12-10, Q46; Q48). Until the user writes `boards.wanted.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `wanted.py` sends nothing to this site, not even for the rules; the warning quotes the clause above.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-24 in the single Q56 reading. The pilot's lift was at 08:20:47Z, for 3 requests: rules, terms, `/wdlist` (08:21:13Z, the last). No `/api/`, `/search`, sitemap or XHR. The script has never been run against the site: it is off.

**Ticket:** #1473 (adapter).

## History: no open route on 2026-12-08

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

