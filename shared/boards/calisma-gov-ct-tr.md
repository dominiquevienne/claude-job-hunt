# Board measurement — KKTC Çalışma Dairesi (`calisma.gov.ct.tr`, Northern Cyprus): the Labour Department, served over plain HTTP only — **the host answers again and its front page still names no vacancy list**. No adapter, and the reason is the site, not the route

<!-- verified: 2026-12-10 -->

<!-- hosts: calisma.gov.ct.tr -->
<!-- script: none -->
<!-- countries: CYN -->
<!-- terms-read: no-clause · http://calisma.gov.ct.tr/Terms · 2026-12-19 -->
<!-- content: measured · **the host answers again on plain HTTP and its front page still names no vacancy list: the top-level menu is the same as in September, and none of the job-advert words searched appears in the text of the page; one read of `http://calisma.gov.ct.tr/`, 200, 87 398 B, 03:11:12 UTC, `bin/fetch-body.py`** · 2026-12-10 -->
<!-- content: measured · **the site answers in the clear and publishes NO list**; what would reopen it is a page of vacancies; it does NOT say the Department has no employment service, nor the country no public route. What the five menu entries carry instead: work permits, statistics, legislation, press releases. **`https://` fails the TLS handshake on two reads (`SSL: UNEXPECTED_EOF_WHILE_READING`, 07:20:45–07:20:52 UTC) and to curl (exit 35); `http://calisma.gov.ct.tr/` answers 200 ×2 (89 639 B, md5 dcc118a0a4ba / 8705b2e55cde — a rendered element moves), a DotNetNuke portal («KKTC Çalışma Dairesi») whose front links its pages as `/ANASAYFA/PgrID/N/PageID/N` and carries the foreign-worker employment request forms (İSTİHDAM TALEP FORMU), no vacancy list, no count, no JobPosting; `_robots.allowed('calisma.gov.ct.tr','/')` → open, `certain: False` (`no-rules-tls`)** — measured 2026-09-18; **CONTROL OF 2026-09-22 09:1x UTC, two reads: nothing has moved.** `https://` still fails the handshake (`SSL: UNEXPECTED_EOF_WHILE_READING`); `http://` answers 200 ×2, **89 639 B both**, md5 3c7ae412b06e / eae02e85422b (a DotNetNuke antiforgery token moves). The site's own menu has **five top-level entries** — ÇALIŞMA DAİRESİ MÜDÜRLÜĞÜ, BASIN VE HALKLA İLİŞKİLER, ÇALIŞMA DAİRESİ İSTATİSTİKLERİ, e-MEVZUAT, and the news pager `/ANASAYFA/PgrID/13073/PageID/1..10` — and **not one job-ad word appears anywhere in the page's text** (`iş ilan`, `ilan pano`, `açık iş`, `kadro`, `münhal`: zero). **Plain HTTP is a ROUTE, not a verdict** — the site is reachable and readable; what it does not carry is a list of posts. · 2026-09-22 -->
<!-- witness: none — CONTROL OF 2026-10-24 15:3x UTC, AND THE HOST HAS MOVED SINCE THE CONTROL BELOW: `http://calisma.gov.ct.tr/` answers **HTTP 503, 326 B** where 2026-09-18 and 2026-09-22 both read **200 ×2, 89 639 B, read whole**. The host is REACHABLE and the application unavailable — a 503 is neither a refusal aimed at this project nor a closure, so the content verdict below is not refuted: it has become UNVERIFIABLE until the site answers again, and that is a dated availability and not a new verdict. Rules: `allowed('calisma.gov.ct.tr','/')` → open, `certain: False`, and `rules_fingerprint` reports `schemes_tried ['https','http']` with `scheme: None` — so the plain-HTTP fallback of 2026-10-17 (`43d44667`) IS exercised and NEITHER scheme answers; `kind` has moved from `no-rules-tls` to `no-rules-connection`. Under the owner's decision of 2026-09-13 (#283) an unreadable rules file is an ABSENCE of rules, hence open and `certain: False` — a FINAL verdict, not an indeterminate to retake. No advert was read, and none could be · 2026-10-24 -->
<!-- witness: none — the department publishes no vacancy list on this site; the control of 2026-09-22 read its whole menu · 2026-09-22 -->

**Found by the Northern Cyprus search of #606 (a country never searched),
measured 2026-09-18 07:20–07:22 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written
on #606: two searches in Turkish naming the Labour Department and the
private boards, no composed host names. *A measurement, not an adapter.*

The public labour administration of Northern Cyprus; its front is an administrative portal (work permits, forms), and whether it publishes vacancies on an inner page is unknown — the front does not link one by name.

```
_robots.allowed('calisma.gov.ct.tr', '/')   open, certain False (no-rules-tls)
GET https://calisma.gov.ct.tr/   TLS: UNEXPECTED_EOF_WHILE_READING ×2 (client), exit 35 (curl)
GET http://calisma.gov.ct.tr/    200 ×2 — a DotNetNuke portal, forms, no list
```

The adapter's first line: the portal's page tree (`PageID`) for a vacancy page, if any — over plain HTTP, which the plugin only does where the site offers nothing else.

## The host answers again, and still names no vacancy list

Re-read once on plain HTTP on 2026-12-10, after the 503 of 2026-10-24. The front page has the same menu as in
September. Its inner pages were not walked. #718 stays blocked: what would reopen it is a page of
vacancies that the site names.

## The control of 2026-09-22 (#718) — no adapter, and why

```
GET https://calisma.gov.ct.tr/   TLS handshake closed (UNEXPECTED_EOF), as on 2026-09-18
GET http://calisma.gov.ct.tr/    200 ×2, 89 639 B both — the department's site, read whole
    menu: ÇALIŞMA DAİRESİ MÜDÜRLÜĞÜ · BASIN VE HALKLA İLİŞKİLER · İSTATİSTİKLER · e-MEVZUAT
    job-ad words in the page text (iş ilan | ilan pano | açık iş | kadro | münhal): 0
```

**The route is fine and the content is not there.** *Plain HTTP is a route, not
a verdict*: the site answers, it is complete, it is readable — and what it
publishes is the Department's administration (employment-permit forms for
foreign workers, labour statistics, legislation, press releases), not posts to
apply for. **An adapter here would have nothing to emit**, and a script that
returns nothing does not count (#404).

**What would open it**, and it is a measurement rather than a hope: a page of
the Department's own carrying posts — the site's menu would name it, as it names
the four sections it has — or a separate host of the employment service that a
search surfaces. *Neither exists in this reading; the issue says so with its
date, and the control is the way it will be reopened.*

**What is NOT claimed:** that the Department has no employment service, or that
Northern Cyprus has no public route. This card measures one site on two days.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: no answer to plain HTTP (transport failure, robots.txt included), and a browser tab showed an error page. Not read is not forbidden.

## Terms of use

*Read 2026-12-19 for #2273.* Linked from the root as «Terms Of Use» (the host answers on plain HTTP). `bin/fetch-body.py`, HTTP 200, 2026-12-19 09:28:53Z. The page is a generic template («AGREEMENT BETWEEN USER AND KKTC Çalışma Dairesi»). **Nothing names robots, scraping or automated means, and nothing limits copying to personal use.** «NO UNLAWFUL OR PROHIBITED USE» forbids using the site «in any manner which could damage, disable, overburden, or impair» it. Among the rules for its Communication Services, one forbids to «Harvest or otherwise collect information about others, including e-mail addresses, without their consent», which is about personal data. Nothing about AI, no sum.
