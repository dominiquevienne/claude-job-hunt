# Board measurement — Carga de Trabalhos (`cargadetrabalhos.pt`, Portugal): a board for communication, design and audiovisual — **129 adverts stated, 20 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: cargadetrabalhos.pt -->
<!-- script: none -->
<!-- countries: PT -->
<!-- terms-read: forbids-automation · https://cargadetrabalhos.pt/termos-e-condicoes/ · 2026-12-10 -->
<!-- content: measured · **`/ofertas/` (200, 07:22:17 UTC) states «1–20 de 129 ofertas»; its pager goes to 7 and page 2 repeats none of page 1; the jobs sitemap holds 141 adverts** · 2026-12-10 -->
<!-- witness: the page's own 129 against 141 in the sitemap; 12 featured adverts would explain the difference, an inference · 2026-12-10 -->

**What it is:** A Portuguese sector board. Guides still link the older `.net` host, which was not asked.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- The 12 featured adverts sit outside the 129: take the sitemap as the walk.
- Publication and closing dates are on the advert, as microdata, not as a `JobPosting`.
- Places are entered by hand: «Lisboa» and «Lisbon» coexist.
- Internships are marked by the job type. The sitemap also declares CVs: never opened.
- **The terms forbid automated access** — <https://cargadetrabalhos.pt/termos-e-condicoes/>, read on 2026-12-10: «É proibido o uso de robôs, bots ou qualquer ferramenta automatizada para aceder ou manipular o site.» Nothing in them speaks of AI. No adapter is written and nothing more is asked of the host.

**Ticket:** #2141 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
