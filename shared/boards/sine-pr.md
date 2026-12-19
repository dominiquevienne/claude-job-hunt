# Board measurement — Agências do Trabalhador do Paraná (`www.parana.pr.gov.br`, State of Paraná, Brazil): the state publishes a bulletin of open vacancies by region in PDF, a summary rather than a list, and no page of its own was found to link the newest one

<!-- verified: 2026-12-19 -->

<!-- hosts: www.parana.pr.gov.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- terms-read: none-found · https://www.parana.pr.gov.br/aen/Noticia/Parana-comeca-dezembro-com-recorde-de-271-mil-vagas-nas-Agencias-do-Trabalhador · 2026-12-19 -->
<!-- content: measured · `robots.txt` (12:08:09Z, 1 902 B) is Drupal's default for `*` plus `/print/`, `/noticias/aen/`, `/arquivo`; it refuses neither `/sites/default/arquivos_restritos/` nor `/aen/Noticia/`, and refuses everything only to `GPTBot`. The bulletin `…/documento/2026-11/vagas_por_regionais_23-11.pdf` (12:08:13Z, 236 568 B, 6 pages, created 2026-11-19): «VAGAS ABERTAS GERAL = 27.228», then each region and agency with its total and **its leading occupations only** (4 for the state, 4 for the metropolitan region), and longer lists for some agencies. The news item read (12:51:13Z, of 2025-12-01) links no bulletin · 2026-12-19 -->
<!-- witness: the bulletin's own «VAGAS ABERTAS GERAL = 27.228» for 2026-11-23 · 2026-12-19 -->

**Found by the pilote's survey of the public SINE lists in Brazil's large cities and states**
(2026-12-19). The bulletin's address came from a search result, not from a page of the host.

**Why no adapter yet:**

1. **A summary, not a list.** The bulletin gives totals by region and agency and their leading
   occupations. Most vacancies appear only inside a total. A script could emit those leading
   occupations with their counts, and nothing that would let a worker find the rest.
2. **No route from the host's own pages.** The news item read links no bulletin, and the
   bulletins seen are dated irregularly (26-10, 23-11). A script would have to build or guess
   the file name, which is not done.

**What would change this:** a page of `parana.pr.gov.br` (or of the state's labour
secretariat) that links each new bulletin, or a full list of vacancies. Measure again when one is
found.

## Terms of use

*Read 2026-12-19 for #2273.* The news item read links no terms of use. The result is
`none-found`, and the address is the page searched.
