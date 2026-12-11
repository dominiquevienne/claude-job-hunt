# Board adapter — SINE BH (`prefeitura.pbh.gov.br`, Belo Horizonte, Brazil, #1845): the municipal SINE posts' vacancies, from the day's PDF sheet the city links; each section checked against its own «TOTAL DE VAGAS»

<!-- verified: 2026-12-08 -->

<!-- hosts: prefeitura.pbh.gov.br -->
<!-- script: sinebh.py -->
<!-- countries: BR -->
<!-- terms-read: personal-use · https://prefeitura.pbh.gov.br/politica-de-privacidade · 2026-12-10 -->
<!-- content: measured · `/desenvolvimento/vagas-de-emprego-nos-postos-municipais-do-sine` (22:23:58Z) links `…/trabalho-e-emprego/divulgacao-da-planilha-09.12.2026.pdf` (22:24:14Z, 515 617 B, iLovePDF, Type0 font + ToUnicode). Live run 22:28:27–22:28:32Z: 4 sections, 135 rows, **1 638 posts read = 1 638 stated** (1 020 / 1 / 555 / 62), 135 emitted, 0 unreadable; 0 e-mail and 0 telephone in the rows · 2026-12-08 -->
<!-- witness: the sheet's four «TOTAL DE VAGAS» (1 020, 1, 555, 62), checked section by section on every run · 2026-12-08 -->

**A daily sheet, subject to change.** The service publishes one sheet a day, dated in its
header. Its footer says the vacancies «poderão sofrer alterações ao longo do dia, portanto o
encaminhamento não é garantido». A row is emitted only when the sheet is dated today or later,
declared `open_by: daily-sheet` with its `sheet_date`, and never presented as a deadline.

**Found in the site, never guessed:** `/` → «Oportunidades de Trabalho» → the SINE page → the
sheet's link. The file name changes form over the months, so it is always read from the link.

**No address per vacancy:** the sheet is the only address (`url`). The `id` is a digest of the
row's cells, stable from one day's sheet to the next.

**GO BH** (`gobh.pbh.gov.br`), the platform the same page points to, is **not used**. Its
`robots.txt` path answers the application's shell (`unrecognised`, `certain: False`). Its API
sends `Authorization: Bearer` with a token from a Firebase authentication the page configures
itself (project `go-recife`): the page's own token, which is the owner's class. Nothing was sent.
