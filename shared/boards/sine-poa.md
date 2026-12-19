# Board measurement — Sine Municipal de Porto Alegre (`prefeitura.poa.br`, Porto Alegre, Brazil, #1833): the city's SINE posts publish each week's open vacancies as a PDF attached to a news item

<!-- verified: 2026-12-19 -->

<!-- hosts: prefeitura.poa.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- terms-read: none-found · https://prefeitura.poa.br/smidh/noticias/sine-municipal-inicia-semana-com-cerca-de-11-mil-vagas-de-emprego · 2026-12-19 -->
<!-- content: measured · the «Sine Municipal» tag page `/taxonomy/term/11489` (11:02:28Z) lists the weekly notices; the latest, «Sine Municipal inicia a semana com cerca de 1,1 mil vagas de emprego» (11:02:37Z), links two PDFs under `/sites/default/files/usu_doc/noticias/2026/12/11/`: `VAGAS 11_20 DEZ 2026.pdf` (11:02:45Z, 23 258 B, 3 pages, created 2026-12-11) and the same week's list for people with disabilities (not read). **84 rows, 1 064 posts read = 1 064 stated** on the sheet's last line; each row is an occupation and a count, nothing else; 0 e-mail, 0 telephone, 0 employer name · 2026-12-19 -->
<!-- witness: the sheet's own closing figure, 1 064, equal to the sum of its 84 rows · 2026-12-19 -->

**Found for #1833**, which asked for the regional SINE lists that are public, read without a
gov.br login. The national route (`sine-emprega-brasil.md`) stays closed: the TLS cipher is not
weakened and no gov.br wall is crossed. Belo Horizonte's list already has an adapter
(`sine-bh.md`, #1845), and Minas Gerais sends its vacancies to the national portal
(`sine-mg.md`).

**Read on 2026-12-19 by `bin/fetch-body.py` as Claude-User**, with `hote-libre.py` before each
request, and one read per address.

**The rules.** `/robots.txt` (11:02:19Z, 1 594 B) is Drupal's default for `*`. It closes
`/core/`, `/profiles/`, `/admin/`, `/search/`, `/user/…`, `/node/add/`, `/comment/reply/` and
their `/index.php/` twins. Neither `/taxonomy/`, `/smidh/noticias/` nor `/sites/default/files/`
is closed, and no token of ours is named.

## Terms of use

*Read 2026-12-19 for #2273.* No terms of use, legal notice or privacy policy is linked from the
notice page or the tag page. The only footer link goes to the city's IT company,
`procempa.com.br`. The result is `none-found`, and the address is the page that was searched.

## What the sheet holds

- **One row per occupation**, with the number of posts: «Auxiliar de logística 203», «Atendente
  de padaria 76», «Advogado 1». There is no place (all are Porto Alegre's posts), no salary, no
  education, no experience and no employer.
- **A week, not a day.** The file name gives the window, 11 to 20 December 2026, and the notice
  goes out at the start of each week. A row is open for the window its sheet names.
- **Applying is in person or through the national tools.** The sheet carries no link per row;
  the worker goes to the Sine Municipal or uses Sine Fácil.

**An adapter is possible and would be thin.** The tag page gives the latest notice, the
notice gives the PDF, and the PDF gives occupation and count, checked against the closing
figure. Whether that is worth a script is the pilot's call. No issue `adapter` is opened by
this card.
