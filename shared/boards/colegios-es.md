# Board adapter — Colegios.es, empleo de profesores (`colegios.es`, Spain): teaching posts in private and state-funded schools — **`colegios_es.py`, OFF BY DEFAULT: the open offers against their stated count (80), 20 a page, 4 pages**

<!-- verified: 2026-12-23 -->

<!-- hosts: colegios.es -->
<!-- script: colegios_es.py -->
<!-- countries: ES -->
<!-- terms-read: forbids-automation · https://colegios.es/empleoprofesores/legal/ · 2026-12-23 -->
<!-- terms: forbids-automation · Propiedad intelectual e industrial · 2026-12-23 -->
<!-- content: measured · **Q56 reading, 2026-12-23: `/empleoprofesores/` (200, 20:31:03Z) states «Total de ofertas: 80» and «Página 1 de 4» and holds 20 cards; `?pagina=2` (200, 20:31:07Z) holds 20 others, 0 in common; all 40 «Oferta abierta», all from Colegios.es**; on 2026-12-10 it stated 66 · 2026-12-23 -->
<!-- witness: the site's own «Total de ofertas: 80» · 2026-12-23 -->

**What it is:** A Spanish schools directory with a teaching-jobs section for private and concertado schools. Mostly Madrid and Barcelona.

**`colegios_es.py list [--pages N] [--limit N]`** reads `/empleoprofesores/`, then `/empleoprofesores/?pagina=2`… It stops at the first of: the last page the list names («Página N de M»), no link to the next page, a page with no card it had not read, or `--pages` (10 by default). Every run prints which one stopped it, and what it read against the count stated.

**The record** (from the card; no advert page is opened):
- id (the slug), address, title, the day posted (`dd/mm/yyyy` → ISO);
- province and region as printed («Madrid / Comunidad de Madrid»), the card's categories;
- its terms as printed («Jornada completa», «Trabajo temporal», «No se requiere experiencia»);
- country ES.

**No school (`employer` is null):** the card prints none, and the one advert read on 2026-12-10 gave `hiringOrganization` as literally «confidential». Said, never guessed.

**Counted apart and not emitted, and named in the run's last line** (the issue's «Done when»):
- a card whose badge is not «Oferta abierta» («closed»);
- a card whose «Origen de los datos» is not Colegios.es («elsewhere»).

On 2026-12-23 neither occurred on the 40 cards read. A card with no address, title, day or province is counted and makes the run partial (exit 6).

**The rules** (`robots.txt`, read 2026-12-23 20:30:58Z, 15 661 bytes): `*` has `Allow: /` and refuses WordPress internals, uploads and document files. SEO crawlers and `jobrapido` are refused by name; **neither of our names is**. The script asks the guard for `claude-user` and sends under that name.

**Traps:**
- **The page declares UTF-8 and serves ten Latin-1 bytes**, in the comments of an inline script («cajet\xedn»). A strict decoder falls to cp1252 for the whole page and every accented title turns to mojibake («tecnologÃ­a»). The script reads with `decode_body_readable`, which re-reads it as UTF-8 with those ten bytes replaced (none sits in a card); a test pins it.
- The list cards carry no `JobPosting`: it is on the advert pages, in microdata, and those are never opened.
- Closed offers have their own sitemaps: never read.
- **The teachers' own pages (`empleo-docentes`, `directorio-docentes`) are never read**, and the script refuses them before sending.

## Refused in writing by the publisher

> «Queda expresamente prohibida cualquier forma de reproducción, extracción, reutilización, distribución, comunicación pública o apropiación, total o parcial, del contenido de este sitio web, ya sea mediante medios manuales o automatizados (incluyendo, sin carácter limitativo, spiders, técnicas de scraping, herramientas de indexación o extracción de datos)»

<https://colegios.es/empleoprofesores/legal/>, section «Propiedad intelectual e industrial»; read 2026-12-10, read again 2026-12-23 (20:31:01Z), unchanged.

Scope: the job-offer information is named the exclusive property of Sitialia SitiosWeb S.L., and an infringement «podrá dar lugar al ejercicio de acciones legales, tanto civiles como penales»; no sum is stated.

In English: any reproduction, extraction, reuse, distribution, public communication or appropriation, whole or partial, of the site's content is expressly forbidden, by manual or automated means (spiders, scraping, indexing or data-extraction tools included).

**The clause forbids extraction by hand as well**, and it names legal action, civil and criminal. It names no sum, so it is not a penalty clause in the sense of Q51, but the warning quotes it. Nothing in it names AI. The rules file repeats none of it, so `allowed()` cannot see it.

**Off by default** (owner, 2026-12-10, Q46; Q48). Until the user writes `boards.colegios-es.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `colegios_es.py` sends nothing to this site, not even for the rules; the warning quotes the clause above.

**Read** by `bin/fetch-body.py` as Claude-User: on 2026-12-10, and on 2026-12-23 in the single Q56 reading. The pilot's lift was at 20:30:42Z, for 4 requests: rules, terms, `/empleoprofesores/` and `?pagina=2` (20:31:07Z, the last). The teachers' pages were not read. The script has never been run against the site: it is off.

**Ticket:** #2178 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact, the teachers' pages, an advert page, a category or a filtered list.
