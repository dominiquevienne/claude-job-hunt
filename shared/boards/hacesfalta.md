# Board measurement — Hacesfalta (`www.hacesfalta.org`, Spain): paid work in NGOs and the third sector — **6 offers a page, plain HTTP; no total in the HTML, and its sitemap is two years old**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.hacesfalta.org -->
<!-- script: none -->
<!-- countries: ES -->
<!-- content: measured · **`/oportunidades/remuneradas/` (200, 08:15:04 UTC) gives 6 offers and its own pager 6 others, none in common; the total is an unfilled template (`{{numResultados}}`)** · 2026-12-10 -->
<!-- witness: none from the host: the only figure is the 584 adverts `empleate.md` counted from this source in the national portal · 2026-12-10 -->

**What it is:** The job board of Fundación Hazloposible. `empleate.md` records it as a source of the Spanish national portal; its own host had no card.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The declared sitemap is stale** (last dates 2024-10-07 to 2025-01-07): it is not a route and not a denominator.
- **Volunteering is under `/voluntariado/`**: only `/remuneradas/` is read.
- `JobPosting` gives `datePosted` and `validThrough`, and the employer.
- The same adverts reach Empléate: never sum the two.

**Ticket:** #2179 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
