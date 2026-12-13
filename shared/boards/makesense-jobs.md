# Board measurement — jobs that make sense (`jobs.makesense.org`, France): social-impact and NGO jobs — **4 997 adverts in its sitemap, plain HTTP, 1 s between requests**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobs.makesense.org -->
<!-- script: none -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://jobs.makesense.org/fr/p/conditions-generales · 2026-12-13 -->
<!-- terms: forbids-automation · robot, spider · 2026-12-13 -->
<!-- content: measured · **`sitemap-jobs.xml` (200, 08:17:38 UTC) holds 4 997 adverts in French and the same number in English, `lastmod` from 2026-10-27 to 2026-12-09; one category list states 69 and its two first pages hold 20 and 19, none in common** · 2026-12-10 -->
<!-- witness: the sitemap's 4 997; the site itself only says «more than 10 000» · 2026-12-10 -->

**What it is:** The job board of the makesense association, in no card and no issue before. Its rules ask for a 1 s delay.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Each advert has two addresses, French and English**: keep one.
- **`?items_page=1` is the second page**: the pager counts from zero.
- A list page weighs more than 5 MB: prefer the sitemap, then the adverts.
- Training adverts are inserted among the jobs; volunteering, civic service, internships and freelance work share the site: count them apart.
- `JobPosting` gives `datePosted`, `validThrough` and the employer.

**Stopped on 2026-12-10: the terms of use.** Read that day at `https://jobs.makesense.org/fr/p/conditions-generales`. The user undertakes not to «utiliser un robot, notamment d'exploration (spider)» to retrieve or index the content, without prior agreement. The same list forbids extracting the adverts. Our reading (`shared/reading-terms.md`): the clause names robots, so it binds the sweep itself. No adapter is delivered and nothing more is asked of this host until the project's owner decides.

**Ticket:** #2181 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.

## Refused in writing by the publisher

> «utiliser un robot, notamment d'exploration (spider), une application de recherche ou récupération de sites Internet ou tout autre moyen permettant de récupérer ou d'indexer tout ou partie du contenu de la Plateforme, sauf en cas d'autorisation expresse et préalable de JTMS»

<https://jobs.makesense.org/fr/p/conditions-generales>, read 2026-12-13 by `bin/fetch-body.py`, the same text as on 2026-12-10.

In English: among what every user undertakes not to do, using a robot, notably a crawler (spider), a site search or retrieval application or any other means to retrieve or index all or part of the platform's content, without JTMS's express prior permission.

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.makesense-jobs.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.
