# Board measurement — Emplois en ligne, fonction publique du Québec (`emplois.carrieres.gouv.qc.ca`, Canada): Québec's civil-service vacancies — **281 results stated and read in a real tab, 25 a page, closing date on each row**

<!-- verified: 2026-12-10 -->

<!-- hosts: emplois.carrieres.gouv.qc.ca -->
<!-- script: none -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://emplois.carrieres.gouv.qc.ca/plateforme-emploi/conditions-utilisations · 2026-12-10 -->
<!-- content: measured · **a real tab, 08:29:53 UTC: `/plateforme-emploi` states «281 résultats», 12 pages; 25 rows, each with the closing date, the kind of offer, the title, the ministry and the number** · 2026-12-10 -->
<!-- witness: the site's own 281; 12 pages of 25 agree with it · 2026-12-10 -->
<!-- route: browser · 281 · 2026-12-10 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 18:30Z: «extraction de données non autorisées». No script is shipped, and no request goes to this host (#2273).

**What it is:** The recruitment platform of Québec's civil service, linked by quebec.ca. In no card and no issue before; not the public employment service, which has its own card.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**The recipe.** Open the host's home page, read the table, follow the numbered pager. «Plus de filtres» narrows it.

**Traps:**
- **Our client is answered 403** (a plain refusal, 118 bytes, twice); the rules file too, which is an absence of rules, not certain. The tab displays without a challenge.
- **Student posts are a kind of their own** («Offre d'emploi étudiant»): count them apart. Offers reserved to staff may be listed too.
- «Connexion» is never clicked.

**Ticket:** #2222 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
