# Board measurement — Empleos Públicos (`www.empleospublicos.cl`, Chile): the Servicio Civil's portal of public-service calls — **refused to our client (nginx's default 403), served in a tab; declared sample 114 identified calls on 120 cards, of «281» stated**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.empleospublicos.cl -->
<!-- script: none -->
<!-- countries: CL -->
<!-- terms-read: no-clause · https://www.empleospublicos.cl/pub/contenido/condicionesUso.aspx · 2026-12-19 -->
<!-- route: browser · 114 · 2026-12-09 -->
<!-- content: measured · **declared tab sample, closed before 21:22:06 UTC, 10 actions: «Mostrando 120 de 281», 120 cards, 114 distinct call ids (129506 to 145461); 6 cards carry no `i=` id and were not identified. Our client: `/` 403 ×2, 118 B, md5 bad2e8579dcd identical (nginx's default page), 20:51:59Z; the guard read no rules (`no-rules-403`, an absence of rules under #283)** · 2026-12-09 -->
<!-- witness: the page's own «Mostrando 120 de 281», beside 120 «Postula hasta» dates · 2026-12-09 -->

**What it is:** the calls of Chile's ministries and public services. On 2026-09-03 its `robots.txt` read
`User-agent: * / Disallow: /` (`chile-public-sector.md`). On 2026-12-09 that file answers 403, and no
rule is read. If the written rule comes back, it closes this route.

## The recipe, and the declared sample

**Read the DOM of the cards only.**

1. One navigation to `/`. The page shows 12 cards and «Mostrando 12 de N».
2. Scroll to the bottom. The page adds 12 cards by itself. Wait for them, then pause 1.5 s.
   **At most 10 actions in all**, so about 120 cards.
3. For each card, read the title, the service, the place and «Postula hasta DD-MM-YYYY». **The key is
   the `i=` number of the card's own link.** No call is opened.
4. A call whose closing date is past is counted apart, never emitted.
5. Run line: «emitted E of N, C closed set aside, U without an id».

**Sample of 2026-12-09:** one navigation and 9 scrolls. 120 cards, 120 closing dates read, from
2026-12-09 to 2026-12-14, **0 already closed**. The list runs by closing date, so the sample is the calls
that close soonest, not a cross-section. 114 cards carry an `i=` id, all distinct. **Where the other 6
point was not read.** No sign-in was asked for and no challenge appeared.

## Beside `trabajaenelestado.md`

That adapter emits 255 addresses on this host, all of them closed (#2080). The first 24 calls shown
here (ids 145024 to 145419) were compared with them: **0 in common**. The other calls of the sample were
not compared one by one. Nothing is de-duplicated.

**Never:** «Regístrate», «Ingresa», an application, a finished call, a name of an appointed person.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: `robots.txt` and the home page both answered HTTP 403 (118 bytes, not saved) at 10:59:41Z, so the page that would link the terms was not opened. Not read is not forbidden; it goes to the failure review of 2026-12-16.

## Terms of use (read 2026-12-19, #2273)

Linked from the root as «Términos y Condiciones de Uso». The client gets 403, so it was read in a tab (no challenge) on 2026-12-19. **Nothing names robots, scraping or automated means, and nothing limits reading.** Section 15 is about intellectual property: «Queda absolutamente prohibida la utilización de los contenidos, logotipos y formatos de registro que utiliza el Portal Empleos Públicos, salvo que la DNSC lo autorice en forma explícita y por escrito». That clause covers reusing the portal's contents and logos, not reading the calls (the pilote confirmed this reading on 2026-12-19). Nothing about AI, no sum.
