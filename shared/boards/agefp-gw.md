# Board adapter — AGEFP (`agefp.gw`, Guinea-Bissau): the Agência Guineense de Emprego e Formação Profissional, the country's public employment and vocational-training agency — **«2 Itens Encontrados» on 2026-12-21, both past their deadline: 0 emitted**; adapter `agefp.py` (#2681)

<!-- verified: 2026-12-21 -->

<!-- hosts: agefp.gw -->
<!-- script: agefp.py -->
<!-- countries: GW -->
<!-- terms-read: none-found · https://agefp.gw/ · 2026-12-21 -->
<!-- content: measured · **`agefp.py list`, 2026-12-21 21:00:11–21:00:14Z, exit 0, under Claude-User — «2 Itens Encontrados», 1 page, 2 distinct: 0 emitted, 2 past their «Prazo final» (2026-03-17 and 2026-03-25), 0 undated, 0 unreadable.** The agency's list is live and its two adverts are expired; the adapter emits what the agency posts next · 2026-12-21 -->
<!-- witness: the list's own «2 Itens Encontrados», against the distinct `data-listing_id` read · 2026-12-21 -->
<!-- route: http · 0 · 2026-12-21 -->

**What it is:** the national agency for employment and vocational training. Its site lists training centres,
courses and scholarships, and publishes vacancies and traineeships for employers in the country. Its site (WordPress, the Directorist
plugin) has a «Vagas de Emprego & Estágios» list. Found on 2026-12-21 by a web search in Portuguese, during the
coverage pass on the countries with one adapter; the country search of 2026-09-13 (#421) had not met it. Issue #2681.

**Why it matters for a user:** Guinea-Bissau had one working adapter (CA Global, a pan-African agency). BueloJobs
(#1809) fails TLS and Mercado Gratis (#550) is an empty category. The public employment service is the board a user
there would be sent to first, so it is read even when it is thin.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-21 20:58:13Z): HTTP 200, 436 B, md5 `5b10697a7c4c`. Two `*` groups, WordPress's
  and Yoast's; together they refuse only WooCommerce files, `?add-to-cart=` and `/wp-admin/`, and declare
  `sitemap_index.xml`. `allowed()` opens `/`, `/vagas-de-emprego/` and `/all-listings/`, `certain: True`. No
  `Crawl-delay` in either group (`crawl_delay: None`); the adapter waits 2 s between requests. The request goes out under **Claude-User**.
- **Terms** (read from `/`, 2026-12-21 20:58:25Z, 200, 270 168 B): the page links no terms, conditions or privacy
  page. Its footer says «Todos os direitos reservados», which reserves the content and sets no rule on reading it:
  `none-found`.

## The route

`/vagas-de-emprego/` (2026-12-21 20:58:38Z, 200, 258 573 B) states «2 Itens Encontrados» and renders two cards. When
the list grows past a page, the page links `/vagas-de-emprego/page/<n>/`; the adapter reads the lowest-numbered page
linked and not yet read, so no path is composed, and counts the distinct listings against the stated number (exit 6
when short). Only the list and its pages are requested; a listing page, a query string or another host is never
sent.

**The record:** from each card, the listing id (`data-listing_id`), the title and its page, «Posição aberta»,
«Tipo de trabalho», the place, «Endereço», the external link the card carries, and «Prazo final» (read in English,
Portuguese or ISO form). A card past its deadline is counted apart and not emitted; a card without one is emitted and
counted; a deadline that does not read makes the run partial. **The card also shows the name of the person who
posted it: the adapter never reads it.** `employer` is null: the cards name the employer only inside the title, when
at all.

**Measured on 2026-12-21:** the two cards are «Anúncio de vaga» (a local coordinator in Cacheu, deadline 17 March
2026) and «Anúncio de vaga "Damini Transfer"» (a general secretary in Bissau, deadline 25 March 2026). Both external
links are the same truncated placeholder (`…/coordenador…/job`), kept as the card gives it.
