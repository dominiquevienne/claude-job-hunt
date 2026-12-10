# Board measurement — Colegios.es, empleo de profesores (`colegios.es`, Spain): teaching posts in private and state-funded schools — **66 open offers, the site's count and its sitemap agree, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: colegios.es -->
<!-- script: none -->
<!-- countries: ES -->
<!-- terms-read: forbids-automation · https://colegios.es/empleoprofesores/legal/ · 2026-12-10 -->
<!-- content: measured · **`/empleoprofesores/` (200, 08:15:09 UTC) states «Total de ofertas: 66», 4 pages of 20; `?pagina=2` gives 20 others, none in common; `sitemap-ofertas-abiertas-1.xml` holds 66 addresses and the 40 listed** · 2026-12-10 -->
<!-- witness: the site's 66 and the sitemap's 66 · 2026-12-10 -->

**What it is:** A Spanish schools directory with a teaching-jobs section, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The school is often hidden**: `hiringOrganization` is literally «confidential» on the advert read. Say so, never guess the name.
- The `JobPosting` is in microdata, not in JSON-LD; it gives `datePosted` and `validThrough`.
- Closed offers have their own sitemaps: not read as jobs.
- **The teachers' own pages (`empleo-docentes`, `directorio-docentes`) are never read.**
- **The terms forbid automated extraction, and extraction by hand** — <https://colegios.es/empleoprofesores/legal/>, read on 2026-12-10: the site names its job adverts as its own property and forbids their extraction «ya sea mediante medios manuales o automatizados», spiders and scraping named. Nothing in them speaks of AI. No adapter is written and nothing more is asked of the host.

**Ticket:** #2178 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
