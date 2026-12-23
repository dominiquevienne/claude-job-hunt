# Board adapter — Boletim Oficial de Cabo Verde (`boe.incv.cv`, Cape Verde): the public service's competition notices, «Anúncio de Concurso», read through the site's own GET search form (Q88) — `gazette_cv.py`, 152 of «152» and 0 urgent of «0» on 2026-12-22, none current (#2707)

<!-- verified: 2026-12-22 -->

<!-- hosts: boe.incv.cv -->
<!-- script: gazette_cv.py -->
<!-- countries: CV -->
<!-- terms-read: no-clause · https://boe.incv.cv/Documents/Index/7 · 2026-12-22 -->
<!-- content: measured · **`gazette_cv.py list`, 2026-12-22 15:01:42–15:02:05Z, exit 0: «Anúncio de Concurso» — «152 resultados» stated, 152 distinct acts over 11 pages, 152 emitted — all published more than 60 days ago (newest 2026-10-20; 37 from 2026, 115 from 2025), 29 internal (serving staff only), 36 entities; «Anúncio de concurso urgente» — the site's own «Não existem Boletins Oficiais que correspondam aos critérios de pesquisa», a stated zero.** A competition's deadline runs from its publication: today none is likely open · 2026-12-22 -->
<!-- witness: stated — per act type: «152 resultados», read 152, met; urgent «Não existem…», read 0, met · 2026-12-22 -->
<!-- route: http · 152 · 2026-12-22 -->

**What it is:** the Official Gazette of Cape Verde, published by the Imprensa Nacional (INCV). Its Part II carries the
public service's competition notices for ministries, municipalities, courts and public bodies. It is the same kind of
source as the Sri Lanka, Maldives and New Zealand gazettes. Issue #2707.

## The owner's decision that opens the route

The list of acts (`/Bulletins`) is not filtered by any link. Its search form, «Filtrar resultados», is a **GET** form with
no side effect and no account. **The owner decided on 2026-12-22 (Q88, «oui») that such a form counts as reading:
its address may be replayed.** A form sent by POST is still never submitted.

So the first request is exactly what that form sends when a reader picks only:

- the act type «Anúncio de Concurso» (`IdxType=45`);
- the part «I1 - Administração Pública - concursos para cargos dirigentes ou para ingressos e acessos» (`Part=9`);

with every other field left empty (`Query=&Series=&…&Highlight=false`). **A second request does the same with
«Anúncio de concurso urgente» (`IdxType=38`)**: the same nature and the same form, so Q88 covers it (the pilote,
2026-12-22). It is walked and counted apart, and its records carry `urgent: true`. The pages after each are the result's
own pager links (`/Bulletins?part=9&idxType=<t>&highlight=False&page=N&rows=15`). The request leaves for nothing else.
On 2026-12-22 the urgent type gave «Não existem Boletins Oficiais que correspondam aos critérios de pesquisa» in Part I1,
and also with no part chosen (one read at 15:00:22Z): the run reads that sentence as a stated zero. A first page with
no row and without that sentence is INDETERMINATE.

## The terms

«Termos e condições» (`/Documents/Index/7`, linked from `/`, read 2026-12-22) name no robot or automated access.
Clause 6 forbids copying:

> «É proibida a cópia, total ou parcial do site, incluindo qualquer conteúdo ou formato digital pertencente ao site da INCV, sem a prévia autorização da INCV»

In English: copying the site, in whole or in part, including any of its content, is forbidden without the INCV's prior
leave. **`no-clause`**, read as Kalibrr's case (`shared/reading-terms.md`): a copy clause restricts storing and
publishing, not reading. The record carries the act's title, bulletin, date, entity and the list's own one-line summary,
and sends the reader to the act. It carries no act text. **The summary stays one line**: it is the only field that
names the post, so it does the work of a title (the pilote, 2026-12-22), and it never grows into the act's text.

## The rules and the name we send

`robots.txt` answers **404** (2026-12-22 10:20:11Z, an 852 737 B error page): no rules, for certain. No crawl delay;
our `Pace` keeps 2 s. The request goes out under **Claude-User**.

## The route

15 rows a page, newest first, each about 1 MB of page. Each row gives:

- the act (`/Bulletins/View?id=<n>`, the ledger key);
- its title, with the bulletin, series and date («Anúncio de Concurso n.º 01/CMP/2026 - Boletim Oficial n.º 201, II
  Série de 20-10-2026»);
- its entity («MUNICÍPIO DO PAÚL > Câmara Municipal»);
- the list's one-line summary, which names the post or the procedure.

The run walks the linked pages until none is left. It is whole when the distinct acts equal the stated «N resultados»;
short of it, with a failed page or an unreadable row, it exits 6. A first page with no row is INDETERMINATE (exit 6).
An act published more than 60 days ago is emitted and counted as likely closed. A notice whose summary says «interno»
(an internal competition for promotion or reclassification) is open only to serving staff: it is emitted with
`internal: true` and counted.

**How weak it is today:** the newest notice is from 2026-10-20, and the filter holds 152 since 2025-02. The board is
kept for the next notice, not for what it holds now.
