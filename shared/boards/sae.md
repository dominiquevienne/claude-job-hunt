# Board adapter — SAE, Andalucía (`saempleo.es`, Spain): the regional employment service's published offers in ONE request, each with its monthly salary floor — shipped as `sae.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: saempleo.es, www.juntadeandalucia.es, juntadeandalucia.es -->
<!-- script: sae.py -->
<!-- host-forms: saempleo.es -->
<!-- host-forms-basis: read — `saempleo.es/robots.txt` answers 404, state `absent`, `certain: True`: no file, no rules, no `Crawl-delay`, so the 2 s are ours; the portal `www.juntadeandalucia.es` (272 `Disallow`) never names this host; `sae.py:HOST`, a single literal · 2026-12-07 -->
<!-- countries: ES -->
<!-- terms-read: no-clause · https://saempleo.es/portalsae/proteccion-datos · 2026-12-12 -->
<!-- content: measured · 555 offers read by `sae.py jobs` on 2026-12-07 in one POST, 555 distinct `idOferta`, every one with a monthly gross salary floor, a start and an end date; all 515 Andalusian offers of the Sistema Nacional de Empleo's PDF the same evening are among them (`sne.py`); 3 with a contact withheld from the free text; 577 offers on 2026-10-05 · 2026-12-07 -->

<!-- witness: none — the host states no total; the answer is the whole list the application pages in the browser, and 555 is our count by identifier · 2026-12-07 -->

## Shipped 2026-12-07 — `sae.py`

**The route.** `POST /ags/api/MS-HERMES/hermes/ofertas/ofertaspublicadas` with the body `{}` — what the candidates' application itself posts (`postListOffersPublicWeb({})`, measured in its bundle on 2026-10-05, see `servicios-regionales-es-2.md`). Filtering, sorting and paging are client-side, so one answer is the list.

**What it emits.** `idOferta` as `id`, and `national_id` in the Sistema Nacional de Empleo's 12-digit form (`01-2026-12345` → `012026012345`); `denominacionPuesto` as the title; occupation, municipality, province, other and itinerant locations; contract, workday, category; `puestosOfertados` as `positions` (an offer is not a post); `salarioMensualBrutoMinimo` as `salary_min` with `salary_currency` EUR, `salary_period` MONTH and `salary_gross`; `fechaInicio`/`fechaFin` as `posted`/`closes`.

**The address.** The application has a public detail route, `/lista-ofertas-publicas/detalle-oferta`, but the parameter naming the offer was not found in `main.5f4194eaf967cac6.js` and is not guessed; `url` is the public list, whose own text filter matches `idOferta`.

**Contacts.** The payload declares no e-mail, telephone or employer; the free text `textoLibreDifusion` goes through the scrub, and 3 of 555 carried an address or a number on 2026-12-07, withheld and declared.

*Hosts `www.juntadeandalucia.es`, `juntadeandalucia.es` joined this card on 2026-12-08 from the grouped card `servicios-regionales-es-2.md`, re-split by #1733 so that no host is declared by two cards (#1102). They were measured there on 2026-10-05.*

## What the terms of use say

Read on 2026-12-12: the page the footer calls «Aviso legal y política de privacidad» was searched for the same words.

It is a notice on personal data. It names no robot and sets no limit on reading or copying the adverts.
