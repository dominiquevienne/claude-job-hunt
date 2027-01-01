# Board adapter — Alerte Job (`alertejob.org`, West Africa): a job-offer platform run from Ouagadougou — **«60 results» on 2026-12-21, 60 of 60 emitted, in Burkina Faso, Senegal, Côte d'Ivoire, Togo, Mali, Niger, Benin and Ethiopia**; adapter `alertejob.py` (#2624)

<!-- verified: 2026-12-21 -->

<!-- hosts: alertejob.org -->
<!-- script: alertejob.py -->
<!-- countries: BF SN CI TG ML NE BJ ET -->
<!-- terms-read: no-clause · https://alertejob.org/terms/ · 2026-12-21 -->
<!-- content: measured · **`alertejob.py list`, 2026-12-21 01:52:20–01:52:31Z, exit 0, under Claude-User — «Showing 1 – 10 of 60 results», 6 pages, 60 emitted, 60 distinct, 0 unreadable.** By location: Burkina Faso 18, Senegal 18, Côte d'Ivoire 8, Togo 4, Mali 3, Niger 2, Benin 1, Ethiopia 1 (one job names three countries); 7 name only «AFRIQUE» or nothing. Contract: CDD 50, CDI 3, Full Time 3, none 4 · 2026-12-21 -->
<!-- witness: the list's own «of 60 results», against the distinct posts read · 2026-12-21 -->
<!-- route: http · 60 · 2026-12-21 -->
<!-- counts: BF 18 · SN 18 · CI 8 · TG 4 · ML 3 · NE 2 · BJ 1 · ET 1 · 2026-12-21 -->

**What it is:** a job-offer platform run from Ouagadougou («Plateforme de diffusion d'offres d'emplois»), on the
WordPress Superio theme. Most offers come from NGOs, international organisations and companies in francophone West
Africa. Found by the pilote's national pass on the Central African Republic (2026-12-21, a Bangui notice in the
search results); the pilote assigned it for Burkina Faso. Issue #2624.

**Why these countries:** `countries:` lists the location names that the 60 cards carried on 2026-12-21. The site files
each job under one or more countries plus «AFRIQUE», its catch-all. A location name the adapter does not know stays in
the record's `locations` and is named in the run's note; it is added to the table when it appears.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-21 01:49:39Z): HTTP 200, **0 bytes** — no rules. The adapter waits 2 s between
  requests. The request goes out under **Claude-User**.
- **Terms** (`/terms/`, 01:49:48Z): four sections («Terms», «Limitations», «Revisions and Errata», «Site Terms of Use
  Modifications»), **all lorem ipsum** — the theme's placeholder, never filled in. Read, and no clause: `no-clause`.
  If real terms replace it, they are read again.

## The route

`/job-list/` states «Showing 1 – 10 of N results» and links its pages (`/job-list/page/<n>/`). Each page's own links
name the pages; the next page read is the lowest-numbered page linked and not yet read. The distinct jobs are counted
against N, and a shortfall is exit 6. The first run (01:51Z) found 58 of 60: two cards link their job page by a slug
(`/job/chef-de-projet-prucac/`) instead of the post number, and the adapter now accepts both.

## The record

The post number, the title, the job page, the categories, the locations, the ISO2 codes of the known location names
(`country` when there is exactly one), the contract type. **The cards carry no employer name and no date**, and no job
page is read, so `employer` is null and the records have no posting or closing date.
