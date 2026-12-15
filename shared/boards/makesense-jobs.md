# Board adapter — jobs that make sense (`jobs.makesense.org`, France): social-impact and NGO jobs — **4 866 French adverts in its sitemap, 1 s between requests; off by default, the terms forbid robots**

<!-- verified: 2026-12-14 -->

<!-- hosts: jobs.makesense.org -->
<!-- script: makesense_jobs.py -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://jobs.makesense.org/fr/p/conditions-generales · 2026-12-13 -->
<!-- terms: forbids-automation · robot, spider · 2026-12-13 -->
<!-- content: measured · **`makesense_jobs.py list --max-ads 3`, 2026-12-14 10:08 UTC, exit 0: 4 866 French adverts in the sitemap (9 742 addresses, each advert in French and English), 3 opened, 3 emitted: 2 CDI, 1 CDD** · 2026-12-14 -->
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

**Ticket:** #2181 (adapter), shipped 2026-12-14 as `makesense_jobs.py`, **switched off**.

## The adapter

**Written from one reading, under the owner's decision of 2026-12-14 (Q56, «1. oui»):** on a site that forbids robots in
writing, a few pages may be read once to write an adapter that ships off. The host was lifted from the development pause by
the pilot at 10:05 UTC and paused again after the reading. Nine requests, all as Claude-User with 1 s between them and no
list page: `robots.txt`, `sitemap-jobs.xml` (5 771 187 B, 10:06:01 UTC), three French adverts for the test fixtures, then
the live run (the sitemap and three adverts, 10:08 UTC).

**The route:** `sitemap-jobs.xml` lists each advert twice, `/fr/jobs/<slug>-<id>` and `/en/jobs/…`; the adapter keeps the
French address, opens the newest `lastmod` first and reads each page's `JobPosting`. At 1 s a request the 4 866 French
adverts take about 85 minutes, so a run opens 30 (`--max-ads`, or `--full`) and says how many it did not open.

**Two facts read on three adverts (denominator 3, not a frequency):**
- **The kind of contract is not in the `JobPosting`.** `employmentType` said `FULL_TIME` for two CDI and `OTHER` for an
  unsolicited application. The page shows the kind as a tag (`meta__tag`: «CDI», «Autres»); the row carries it as `kind`.
  Volunteering, civic service and skills sponsorship are emitted and counted apart on the run's last line; «Stage» and
  «Alternance» set `training`.
- **`validThrough` was `datePosted` + 30 days on all three**, and two were past it on 2026-12-14 while the sitemap still
  listed them and the page offered «Candidater» with no notice of expiry. The adapter follows the publisher's date, as every
  adapter does: such an advert is set aside as past its closing date.

**Never:** an account, a CV or a job-seeker section, a contact.

## Refused in writing by the publisher

> «utiliser un robot, notamment d'exploration (spider), une application de recherche ou récupération de sites Internet ou tout autre moyen permettant de récupérer ou d'indexer tout ou partie du contenu de la Plateforme, sauf en cas d'autorisation expresse et préalable de JTMS»

<https://jobs.makesense.org/fr/p/conditions-generales>, read 2026-12-13 by `bin/fetch-body.py`, the same text as on 2026-12-10.

In English: among what every user undertakes not to do, using a robot, notably a crawler (spider), a site search or retrieval application or any other means to retrieve or index all or part of the platform's content, without JTMS's express prior permission.

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.makesense-jobs.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.
