# Board adapter — Empregos.com.br (`www.empregos.com.br`, Brazil, #1835): a national board; one search's adverts that the board flags `active` — open according to the board, since no advert states a closing date

<!-- verified: 2026-12-08 -->

<!-- hosts: www.empregos.com.br -->
<!-- script: empregos.py -->
<!-- countries: BR -->
<!-- terms-read: no-clause · https://www.empregos.com.br/contrato · 2026-12-10 -->
<!-- content: measured · `/vagas/ajudante-geral` (21:16:41Z) and `/vagas/auxiliar-administrativo` + page 2 (live run 21:46:34–21:46:38Z): a server-rendered Nuxt page, 20 adverts a page in `__NUXT_DATA__`, the board's own `rel=next` `/vagas/<term>/N`; 39 emitted on 2 pages (one id repeated across pages, read once), 0 not flagged active, 0 unreadable. Every object carries `active`, `status`, `createdAt`, `lastUpdatedAt` and **no expiry**; the advert page `/vaga/<id>/<slug>` (21:45:21Z, 200) carries a JSON-LD `JobPosting` with `datePosted` and **no `validThrough`** · 2026-12-08 -->
<!-- witness: the page title's own total («52.620 vagas de emprego para Ajudante Geral em todo o Brasil», «103.272» for «auxiliar administrativo») · 2026-12-08 -->

**Openness is the board's flag, not a deadline.** No advert states when it closes. An advert is
emitted only when the board flags it `active: true`. The record says so (`"open_by":
"board-active-flag"`) and carries no `closes` (pilot, 2026-12-08). An object without
`active: true` is counted, never emitted. No `active: false` object has been met yet.

**The address is the board's own.** The list links to `/vaga/<id>/<slug>` itself, and so do its
share buttons. The adapter takes it from the list's links and never builds it.
`/formulario-curriculo?vg=<id>` is the application form, not the advert.

**The rules (2026-12-08):** `*` refuses `/bin/`, `/m/`, `/curriculos/`, `/cursos/`, `/pagamento/`…
None is asked. The sitemap they declare, `/sitemap-index.xml`, answers **404** (21:45:04Z).

**Not copied:** the description. On 2026-12-08, 2 of 20 descriptions carried a phone-like
number and none an e-mail. A number in a title or an employer's name is withheld and declared.
