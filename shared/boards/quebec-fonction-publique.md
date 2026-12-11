# Board measurement — Emplois en ligne, fonction publique du Québec (`emplois.carrieres.gouv.qc.ca`, Canada): Québec's civil-service vacancies — **281 results stated and read in a real tab, 25 a page, closing date on each row**

<!-- verified: 2026-12-10 -->

<!-- hosts: emplois.carrieres.gouv.qc.ca -->
<!-- script: none -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://emplois.carrieres.gouv.qc.ca/plateforme-emploi/conditions-utilisations · 2026-12-10 -->
<!-- content: measured · **a real tab, 08:29:53 UTC: `/plateforme-emploi` states «281 résultats», 12 pages; 25 rows, each with the closing date, the kind of offer, the title, the ministry and the number** · 2026-12-10 -->
<!-- witness: the site's own 281; 12 pages of 25 agree with it · 2026-12-10 -->
<!-- route: browser · 281 · 2026-12-10 -->
<!-- terms: forbids-automation · the conditions of use · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the conditions of use:

> «extraction de données non autorisées»

In English: unauthorised extraction of data.

<https://emplois.carrieres.gouv.qc.ca/plateforme-emploi/conditions-utilisations>, read 2026-12-10.

Scope: only these words of the sentence were copied when the page was read, so how far it reaches is not settled, and it is read strictly.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.quebec-fonction-publique.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab quebec-fonction-publique`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
as before, in the user's name. The refusal stands either way. What follows was measured before the sentence was found (#2273).

## What was measured

**What it is:** The recruitment platform of Québec's civil service, linked by quebec.ca. In no card and no issue before; not the public employment service, which has its own card.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**The recipe.** Open the host's home page, read the table, follow the numbered pager. «Plus de filtres» narrows it.

**Traps:**
- **Our client is answered 403** (a plain refusal, 118 bytes, twice); the rules file too, which is an absence of rules, not certain. The tab displays without a challenge.
- **Student posts are a kind of their own** («Offre d'emploi étudiant»): count them apart. Offers reserved to staff may be listed too.
- «Connexion» is never clicked.

**Ticket:** #2222 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
