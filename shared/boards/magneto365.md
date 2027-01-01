# Board adapter — Magneto365 (`www.magneto365.com`, twelve instances: CL, CO, CR, EC, GT, HN, MX, NI, PA, PE, SV, VE): a Colombian job platform with a list per country — **192 adverts emitted from the first page of each list; 327718 stated in Colombia, 1144 in Mexico, 36 in Venezuela**; adapter `magneto365.py` (#2601)

<!-- verified: 2026-12-20 -->

<!-- hosts: www.magneto365.com -->
<!-- script: magneto365.py -->
<!-- countries: CL CO CR EC GT HN MX NI PA PE SV VE -->
<!-- terms-read: permitted-in-writing · https://www.magneto365.com/co/politicas?content=terminos-condiciones-uso-plataforma-magneto · 2026-12-20 -->
<!-- content: measured · **`magneto365.py list`, 2026-12-20 15:34:57–15:35:27Z, exit 0, every request under ClaudeBot — 192 emitted, 0 unreadable, 0 past expiry; emitted / first page / stated: CO 20 / 20 / 327718, MX 20 / 20 / 1144, HN 20 / 20 / 237, PE 20 / 20 / 209, CL 2 / 2 / 110, GT 20 / 20 / 73, SV 20 / 20 / 57, CR 17 / 17 / 55, VE 10 / 10 / 36, EC 12 / 12 / 32, NI 20 / 20 / 27, PA 11 / 11 / 13; AR states 0.** Posted 2026-07-07 to 2026-12-20; 29 with a confidential employer · 2026-12-20 -->
<!-- witness: `searchResponse.totalHits` in each list page's own payload, against the rows and the cards of its first page · 2026-12-20 -->
<!-- route: http · 192 · 2026-12-20 -->
<!-- counts: CO 20 · MX 20 · HN 20 · PE 20 · CL 2 · GT 20 · SV 20 · CR 17 · VE 10 · EC 12 · NI 20 · PA 11 · 2026-12-20 -->

**What it is:** Magneto (Magneto Global S.A.S., Colombia) runs a job platform with a list per country. A search named it
for Venezuela on 2026-12-20. Issue #2601.

## The rules and the name we send

`robots.txt` (200, 2 000 B, 2026-12-20 14:46:34Z): `*` allows `/` and refuses `/*?` (except `/*paginator[page]`) and
`/manager/*`. **`ClaudeBot`, `anthropic-ai`, `GPTBot`, `ChatGPT-User`, `CCBot`, `PerplexityBot`, `Google-Extended` and
`Applebot-Extended` each get `Allow: /`.** Owner, Q41 (2026-12-10): the more permissive of our two names, and the request
goes out under it. So the adapter sends **ClaudeBot** on every request and guards every URL for `claudebot`.

## What the terms of use say

**Two texts of this publisher disagree.** The «Términos y condiciones de uso» (linked by `/`, read 2026-12-20 14:46:44Z)
forbid it in two places:

> «El contenido de estos Sitios Web no puede ser copiado, reproducido, posteado, transmitido, republicado, scrappeado […]»

> «Utilizar "spiders", "site copiers" o cualquier otro dispositivo, programa, algoritmo o método para acceder, adquirir,
> copiar o monitorear cualquier parte o Contenido de los Sitios Web.»

Allowed in writing: «User-agent: anthropic-ai […] Allow: / […] User-agent: ClaudeBot […] Allow: /»

**The reading:** the more permissive text applies, because it allows AI crawlers in words (owner, Q52,
`shared/reading-terms.md`). The board is not off by default. If that group goes, the terms apply again and the board is
to be turned off. No sum of money is named.

**Personal data:** the terms also forbid any «extracción manual y/o automatizada» of the personal data on the platform.
The adapter reads none and emits none: no description, no recruiter, nothing beyond the advert's own fields. A confidential
employer is `null`, with `employer_confidential: true`.

## The route

`/` writes each instance's list, `/<cc>/trabajos/buscar` (AR, CL, CR, EC, GT, HN, MX, NI, PA, PE, SV, VE), and for Colombia
a landing, `/co`, which writes its own. No address is composed. The list page is server-rendered (Next.js). Its payload
carries a `searchResponse`: `totalHits` (the instance's count) and `rows` (the first page's adverts, with `id`, `title`,
`jobSlug`, `companyName`, `confidential`, `cities`, `departments`, `publishDate`, `expirationDate`, the contract and the
salary). The adapter reads the rows, and counts the page's cards beside them.

**The first page only:** the list writes no address for page 2 (a button its script drives), and `?paginator[page]=N`,
though the rules allow it, is never composed. So a run says «10 of the 36 stated». The page holds 20 rows at most, and
some instances serve fewer (Chile: 2 of 110).

**The record:** id, title, employer (null when confidential), place, region, remote, contract, salary («a convenir» when
the board says so), posting date, expiry date, and the advert's address. A row past its expiry date is set aside and
counted. A row with no id, title or slug makes the run partial.
