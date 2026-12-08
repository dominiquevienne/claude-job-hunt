# Board measurement — Empregos.com.br (`www.empregos.com.br`, Brazil): a national board, its list rendered server-side; what makes an advert open is not yet established (#1835)

<!-- verified: 2026-12-08 -->

<!-- hosts: www.empregos.com.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- content: measured · rules 200 (21:16:17Z), nothing refused under `/vagas/`, `claude-user` in ordinary HTTP; `/vagas/ajudante-geral` 200, 534 552 B (21:16:41Z): «52.620 vagas de emprego para Ajudante Geral em todo o Brasil», `rel=next` `/vagas/ajudante-geral/2`, 40 links to the application form `/formulario-curriculo?…&vg=<id>`; `__NUXT_DATA__` holds 20 advert objects with `active`, `status`, `createdAt`, `lastUpdatedAt` and **no expiry field** · 2026-12-08 -->
<!-- witness: the page title's own total («52.620 vagas de emprego para Ajudante Geral») · 2026-12-08 -->

**Not an adapter yet:** an advert is open by a flag (`active: true`), not by a date, and the
only address the list gives is the application form. #1835 lists what must be settled first.
