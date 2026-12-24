# Board measurement — Labor Market Information System (`lmis.mol.gov.jo`, Jordan): the Ministry of Labour's statistics portal — open to us, and it publishes indicators, not adverts (#1894)

<!-- verified: 2026-12-09 -->

<!-- hosts: lmis.mol.gov.jo -->
<!-- script: none -->
<!-- countries: JO -->
<!-- route: none · non faisable — « sort du faisable », décision du propriétaire du 10.12.2026, par OBJET et non par classe (§2 sexies), Q37 — a statistics portal, not a job board: no advert to emit (measured 2026-12-09, #1894) · 2026-12-10 -->
<!-- content: measured · **`/robots.txt` 200 (`Allow: /`), `/` 200 (35 580 B, a Next.js app), `/sitemap.xml` 200 but the app shell in HTML (10 771 B, zero `<loc>`), 2026-12-09 08:17:06–08:17:33Z; the app's ten sections are all statistical, zero occurrence of vacanc / شاغر / apply / deadline — no advert to emit.** · 2026-12-09 -->
<!-- witness: none — the portal states no count of adverts; its «Job Seekers Registered» is a statistic · 2026-12-09 -->

**Named by the Jordan page** («à instruire», measured 02.09.2026: «ouvert et exploitable ; sa
carte ne l'est pas»). **Exercised 2026-12-09 by the declared client, `bin/fetch-body.py`,
provenances kept:**

```
GET /robots.txt   200   69 B      User-Agent: * / Allow: / / Sitemap: https://lmis.mol.gov.jo/sitemap.xml   08:17:06Z
GET /             200   35 580 B  «Labor Market Information System | Jordanian Labor Market Information System»  08:17:12Z
GET /sitemap.xml  200   10 771 B  the application shell in HTML, zero <loc>   08:17:33Z
```

**What it publishes.** The home page carries the app's whole message table, and its sections
are statistical:
- Labor Market Overview, Demographics, Education and Training;
- Sectoral Data («Employment and Job Opportunities» per sector);
- Social Protection, Women in the Labor Market, International Indicators;
- Employment Projects and Initiatives, and a reform tracker.

«Job Seekers Registered» is a counter in its «employment» section. Occurrences of `vacanc`,
`شاغر`, `apply`, `deadline`: **0**. The shell links nothing; the declared sitemap lists nothing.

**The Ministry's adverts are on Sajjil** (`sajjil.md`, `sajjil.py`, #1790), *withdrawn since 2026-12-24 (owner, Q96): its terms could not be read*.

Whether this host leaves the feasible denominator (`route: none`) was the owner's decision, per
object (§2 sexies). He gave it on 2026-12-10 (below).

## The owner's decision: « sort du faisable »

Decided by the owner on 2026-12-10 (Q37), relayed by the pilot, verbatim: « 24, 26, 28, 29, 37, 38, 43: je suis tes recommendations ». This host leaves the feasible — a statistics portal, not a job board: no advert to emit (measured 2026-12-09, #1894). The decision bears on this OBJECT, not on a class; a later measurement that finds adverts served here reopens it. The Ministry's adverts stay on `sajjil.md`.

## The terms of use have not been read

Not read (2026-12-12, #2273), one attempt: the home page timed out to our client and did not load in a tab. Not read is not forbidden.
