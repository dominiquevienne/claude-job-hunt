# Board measurement — BEP, Bolsa de Emprego Público (`www.bep.gov.pt`, Portugal): the public service's vacancy exchange — **102 offers for one search term, 10 a page, read in a real tab; no advert has an address**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.bep.gov.pt -->
<!-- script: none -->
<!-- countries: PT -->
<!-- terms-read: none-found · https://www.bep.gov.pt/pages/SobreBep/PrivacidadeSeguranca.aspx · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10 08:13:39 UTC: the page's own search, with the word «técnico», gives «Página 1 de 11 - Nº Total de Registo(s):102» and 10 offers with code, contract type, career, district, body, level and closing date** · 2026-12-10 -->
<!-- content: indeterminate · **`/default.aspx` (200, 07:20:56 UTC) shows «Últimas 5 Ofertas de Emprego», 5 offers with code, career, body and closing date; the senior-management page states 2. The search page carries no list in its HTML** · 2026-12-10 -->
<!-- witness: none — no overall total was read · 2026-12-10 -->
<!-- route: browser · 102 · 2026-12-10 -->

**No terms of use found**, 2026-12-10 at 18:24Z: The only legal page is on privacy and security.

**What it is:** Portugal's official exchange of public-service vacancies, linked by the employment service. Its rules path answers 404: no rules.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- **Every advert opens through a script that posts a form**: there is no address to give. Cite the code (`OE202612/0259`).
- The tab is the likely route: the page's own search, a declared sample, no sign-in.

## The tab of 2026-12-10

**The recipe.** Open `/pages/oferta/Oferta_Pesquisa_basica.aspx`, type one of the user's words, click «Pesquisar», read the table,
follow its pager. The page can show 10, 25 or 50 rows.

- **102 is one word's count, not the exchange's.**
- An advert has no address: cite its code (`OE202612/0089`).
- «Fazer Login» and «Registar Organismo» are never clicked.

## Why no script searches

Read on 2026-12-10, 20:32:29–20:32:45Z, with plain GETs only; no form was sent.

- The search posts a form that must carry `__VIEWSTATE`, a value the server issues with each page: it is not copied into a client.
- The two linked lists, `Pesquisa_Resultados.aspx` and `ListaOfertasPRR.aspx`, carry no offer code when they are only read.
- Over plain HTTP there remain the 5 latest offers of `/default.aspx`. The tab stays the route.

**Ticket:** #2142 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
