# Board adapter — Sine Municipal de Porto Alegre (`prefeitura.poa.br`, Porto Alegre, Brazil, #2483): the city's SINE posts publish each week's open vacancies as a PDF attached to a news item; `sinepoa.py` emits its rows while the week is open, the sum checked against the sheet's total

<!-- verified: 2026-12-19 -->

<!-- hosts: prefeitura.poa.br -->
<!-- script: sinepoa.py -->
<!-- countries: BR -->
<!-- terms-read: none-found · https://prefeitura.poa.br/smidh/noticias/sine-municipal-inicia-semana-com-cerca-de-11-mil-vagas-de-emprego · 2026-12-19 -->
<!-- content: measured · the «Sine Municipal» tag page `/taxonomy/term/11489` (11:02:28Z) lists the weekly notices; the latest, «Sine Municipal inicia a semana com cerca de 1,1 mil vagas de emprego» (11:02:37Z), links two PDFs under `/sites/default/files/usu_doc/noticias/2026/12/11/`: `VAGAS 11_20 DEZ 2026.pdf` (11:02:45Z, 23 258 B, 3 pages, created 2026-12-11) and the same week's list for people with disabilities, `…_PESSOAS COM DEFICIÊNCIA.pdf` (11:27:51Z, 6 131 B, 1 page: **12 rows, 66 posts = 66 stated**). **84 rows, 1 064 posts read = 1 064 stated** on the sheet's last line; each row is an occupation and a count, nothing else; 0 e-mail, 0 telephone, 0 employer name. **Live run of `sinepoa.py jobs` with both lists, 11:55:31–11:55:42Z: 96 rows emitted, 84 general (1 064 = 1 064) and 12 reserved for people with disabilities (66 = 66), 0 stray line.** Earlier live run of `sinepoa.py jobs`, 11:16:16–11:16:24Z: 84 rows emitted, 1 064 posts read = 1 064 stated, 0 stray line, window 2026-12-11 to 2026-12-20** · 2026-12-19 -->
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

## The adapter, `sinepoa.py` (#2483)

The pilote approved it on 2026-12-19: every board deserves an adapter, even a thin one.

- **The chain:** tag page → the newest notices, in the page's order, at most four → the first
  PDF whose name gives a week (the disabilities list and a fair's list are passed over) → the
  rows. Three requests on 2026-12-19, plus one for a notice that linked no week.
- **The check:** the rows' sum against the sheet's closing line. A difference, a line that
  joins no row, or no closing line makes the run partial (exit 6).
- **What is open:** a row is emitted while today in Porto Alegre (UTC−3) is not past the
  window's last day; `open_by: weekly-sheet`, `window`, no `closes`. Past 7 days after the
  window, the run is partial.
- **What a record does NOT carry, said plainly:** `location`, `salary` and `employer` are null;
  `url` is the sheet; `service` names the Sine Municipal, which handles the posts and is not the
  place of work. A reader who wants the place must ask the Sine Municipal.
- **The list for people with disabilities** (second step of #2483, 2026-12-19). The same notice
  links it, with the same window in its name and «PESSOAS COM DEFICIÊNCIA» after it. It has the
  same shape and is checked the same way, against its own closing line. **What its row carries:**
  an occupation, a number of posts, and the fact that the posts are reserved for people with
  disabilities (`reserved_for: "people with disabilities"`). **What it does not carry:** a place,
  a salary, an employer, the kind of disability accepted, or any adjustment to the post. Its id is
  drawn apart, so «Vigia» on both lists keeps two ids. A week whose notice links no such list
  emits the general list and says so; a list named for another window is not taken.
