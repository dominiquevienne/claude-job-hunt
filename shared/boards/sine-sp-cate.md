# Board measurement — Cate, São Paulo's municipal SINE posts (`cate.prefeitura.sp.gov.br`, São Paulo, Brazil): the city's vacancy portal answers 403 to our client AND in a tab, so nothing was read

<!-- verified: 2026-12-21 -->

<!-- hosts: cate.prefeitura.sp.gov.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- terms-read: unreadable · https://cate.prefeitura.sp.gov.br/ · 2026-12-21 -->
<!-- content: indeterminate · `/robots.txt` HTTP 403, 118 B (12:06:00Z), so the rules are unread (`certain: False`); `/` HTTP 403, 118 B (12:07:45Z) to `bin/fetch-body.py`; the same `/` in a tab (12:08:5xZ) showed a bare «403 Forbidden», with no challenge and nothing clicked. **Measured again 2026-12-21:** `/robots.txt` (14:48:28Z) and `/` (14:48:34Z) HTTP 403, 118 B, md5 `bad2e8579dcdb79399aac2064216a37d`, `Server: awselb/2.0`; the same `/` in a tab (14:48:4xZ) again showed a bare «403 Forbidden», with no challenge and nothing clicked · 2026-12-21 -->
<!-- witness: none read · 2026-12-21 -->
<!-- route: none · 403 to every client tried from here, the tab included: not a refusal of our client but of where we stand; to measure again from another hour, the same on 2026-12-21 at another hour; never worked around · 2026-12-21 -->

**Found by the pilote's survey of the public SINE lists in Brazil's large cities and states**
(2026-12-19). The city's news items («Cate inicia semana com mais de 2 mil vagas…»,
`prefeitura.sp.gov.br`) send the worker to this portal or to a Cate office.

**Measured again 2026-12-21**, two days later and in the afternoon instead of around noon. `/robots.txt`
(14:48:28Z) and `/` (14:48:34Z) both answered HTTP 403, 118 B, md5 `bad2e8579dcdb79399aac2064216a37d`, from
AWS's load balancer (`awselb/2.0`). A tab on `/` (14:48:4xZ) showed the same bare «403 Forbidden», with no
challenge (Q40) and nothing clicked. Every client tried from here is still refused.

## Terms of use

*Read 2026-12-19 for #2273.* Not read: no page of the host answered. Read them in a tab before
any script, if the host ever answers.
