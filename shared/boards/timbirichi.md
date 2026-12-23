# Board adapter — Timbirichi (`www.timbirichi.com`, Cuba): the classifieds' «Ofrezco Empleo» rubric — `timbirichi.py`, 95 adverts on 2026-12-22, **the newest 3 years old** (#2749)

<!-- verified: 2026-12-22 -->

<!-- hosts: www.timbirichi.com -->
<!-- script: timbirichi.py -->
<!-- countries: CU -->
<!-- terms-read: no-clause · https://www.timbirichi.com/pagina/condiciones-de-uso · 2026-12-22 -->
<!-- content: measured · **`timbirichi.py list`, 2026-12-22 17:30:55Z, exit 0: 95 distinct adverts over 2 pages (the pager's highest: 2), 95 emitted, all 95 older than 60 days — «hace 3 años» to «hace 9 años» (1 095 to 3 285 days by our reckoning of the relative age); 4 titles carried a telephone, withheld; 47 state a price.** The rubric is a weak board, kept by the standing rule · 2026-12-22 -->
<!-- witness: pager — the highest `/pagina/N` linked (2), every linked page read; the board states no total · 2026-12-22 -->
<!-- route: http · 95 · 2026-12-22 -->

**What it is:** a Cuban classifieds site. Its employment section has two rubrics: «Ofrezco Empleo», where an employer
offers a job, and «Busco Empleo», where a person looks for one. **Only «Ofrezco Empleo» is read**; «Busco Empleo» holds
people's own CVs and is never sent. Found on 2026-12-22 by a web search during the coverage pass on Cuba. Issue #2749.

**How weak it is:** on 2026-12-22 the newest advert is 3 years old and the oldest 9. Nobody seems to post jobs here any
more. The adapter exists by the standing rule (every board gets one, weak ones included): each advert is emitted and
counted by its age, so a new advert will show at once.

## The terms

`/pagina/condiciones-de-uso` (linked from `/`, read 2026-12-22) is about accounts, what may be advertised and moderation.
Nothing names robots, scraping, automated means or copying: **`no-clause`**.

## The rules and the name we send

`robots.txt` (17:29:22Z, 200, 175 B, md5 `76fd8c506d1a`): `*` refuses `/buscar/`, `/etiqueta/`, `/form/`, `/ajax/` and
`/confirm/`; one sitemap. The list's path is allowed. **No `Crawl-delay`**; our `Pace` keeps 2 s. The request goes out
under **Claude-User**.

## The route

`/empleos/ofrezco-empleo` and the pages its pager links (`/pagina/N`) hold 50 cards a page (`a.anuncio-list`), newest
first. The walk reads the lowest linked page until none is left; the board states no total, so the witness is the
pager. The request leaves for nothing else: no advert page, no search (`/buscar/` is refused by the rules anyway).

Each card gives the advert's page (its slug ends in a key of 8 letters, the ledger key), the title, a snippet, the age
(«hace N años»), the place, a view count, the poster's name and a price.

- **The age is relative.** The record carries it as written and as `age_days` (a year 365 days, a month 30). Older
  than 60 days counts as likely stale.
- **The poster's name never leaves:** it is a private person's. `withheld_fields` names `advertiser:name` on every
  record. A telephone or an e-mail in the title is replaced («[telephone withheld]») and named; then `contacts_withheld`
  is `true` (4 of 95 on 2026-12-22).
- The snippet and the view count are not emitted.
- A failed page or an untitled card makes the run partial (exit 6). A first page with no card is INDETERMINATE (exit 6).
