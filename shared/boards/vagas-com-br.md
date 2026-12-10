# Board adapter — Vagas.com (`www.vagas.com.br`, Brazil, #1836): a national board; one search's adverts, each emitted only when its own `validThrough` has not passed

<!-- verified: 2026-12-08 -->

<!-- hosts: www.vagas.com.br -->
<!-- script: vagas.py -->
<!-- countries: BR -->
<!-- terms-read: no-clause · https://www.vagas.com.br/candidatos/termos-de-uso · 2026-12-10 -->
<!-- content: measured · `/vagas-de-recepcionista` states «266» in its `<h1>`, 40 cards a page, `<link rel='next' href='?pagina=2'>`; page 2 brought 40 more, distinct; `/vagas-de-analista-de-sistemas-em-sao-paulo` states 67. Each advert page carries a JSON-LD `JobPosting` with `datePosted` and `validThrough` (e.g. 2026-08-18 → 2026-12-16). Live run 21:10:24–21:10:35Z: 5 of 5 emitted, each `validThrough` today or later (2026-12-09 to 2027-01-08) · 2026-12-08 -->
<!-- witness: the search page's own `<h1>` total («67 vagas de emprego para analista de sistemas») · 2026-12-08 -->

**What a run reads.**
- One search, at the board's own address `/vagas-de-<term>[-em-<city>]`, which is the form its
  sitemap lists: 114 such addresses on 2026-12-08, among 10 795 `<loc>`.
- `--pages` list pages of 40 cards each.
- Then **each advert's own page**, for its `validThrough`.

The card's date is not a deadline. An advert without a readable `validThrough` is counted, not
emitted.

**The rules (2026-12-08):** `*` refuses `/auth/`, `/api/`, `/v1/`, `/vagas/pesquisas`, `/users/`,
`/token/` and six more. None is asked. No `Crawl-delay`: 2 s are ours.

**Language trap:** to a client that sends no `Accept-Language`, the board answered **in Spanish**
(«266 anuncios de vacantes de empleo», «Ayer», «Hace 7 días»). The adapter asks for `pt-BR`. The
total is read on the number alone, so it holds in both languages.

**Not copied:** the description, which is the employer's text.
