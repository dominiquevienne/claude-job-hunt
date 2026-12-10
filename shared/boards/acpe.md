# Board adapter — ACPE, Agence Congolaise Pour l'Emploi (`www.acpe.cg`, Congo-Brazzaville): the public employment service's offers still open, newest first; adapter `acpe.py` (#1805)

<!-- verified: 2026-12-08 -->

<!-- hosts: www.acpe.cg -->
<!-- script: acpe.py -->
<!-- countries: CG -->
<!-- terms-read: none-found · https://www.acpe.cg/ · 2026-12-10 -->
<!-- content: measured · **144 open offers emitted** — `acpe.py jobs` at 17:16:47–17:17:16Z read 15 pages, 178 cards: 144 with a deadline today or later, 34 past it (not emitted), 0 without a readable deadline, 0 unreadable; the walk stopped after 24 expired cards in a row. The list states «4063 Offre(s) enregistrée(s)», every offer ever registered, not the open ones · 2026-12-08 -->
<!-- witness: each card's own «Date limite de dépôt des candidatures», and the list's «4063 Offre(s) enregistrée(s)» · 2026-12-08 -->

**What the adapter reads:** the list `/offres-emplois?page=N`, rendered by the server, 12
cards a page, newest first. Each card states the employer, the city, the contract, the
salary as written, the title and the deadline. The advert page is not read.

**What it does not claim:** the list is ordered by registration, not by deadline. An open
offer registered before a run of 24 expired cards would be missed. That bound is declared in
the script and printed in every run.

**The rules** (2026-12-08): `User-agent: *` and an empty `Disallow:`. No `Crawl-delay`.
