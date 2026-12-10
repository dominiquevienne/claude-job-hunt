# Board measurement — Work in Finland, Open jobs (`www.workinfinland.com`, Finland): the State's site for foreign talent — **«There are 1195 open jobs right now», 12 a page, read in a real tab; every advert lives on another board**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.workinfinland.com -->
<!-- script: none -->
<!-- countries: FI -->
<!-- terms-read: personal-use · https://www.workinfinland.com/en/terms-of-use/ · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10 08:12:42 UTC: `/en/open-jobs/` states 1195 open jobs, «Page 1 of 100»; pages 1 and 2 hold 12 adverts each, none in common. Their links go to tyomarkkinatori.fi (13), jobly.fi (7), thehub.fi (3) and one employer (1)** · 2026-12-10 -->
<!-- content: indeterminate · **`/fi/open-jobs/…` (200, 2 114 097 B, 07:21:25 UTC) carries 0 adverts in its HTML; its sitemap (07:20:48 UTC) lists pages, not adverts** · 2026-12-10 -->
<!-- witness: none — no advert was read · 2026-12-10 -->
<!-- route: browser · 1195 · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 18:10Z: «Unauthorized use or distribution of material contained herein may violate copyright»; published announcements may be reused in public communication with the source named. No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**The list’s source**, 2026-12-10 at 19:18Z: the page `/en/open-jobs/` fills itself from `/api/jobs/?limit=&page=` on the same host, plain GET, no key. Our client gets 200: 1 218 jobs on 102 pages, 12 a page, and pages 1 and 2 share none. Fields: `title`, `employer` (name, city), `expireDate`, `externalUrl`. The adverts live on other sites (`externalUrl`), so this list repeats adverts of Jobly and Työmarkkinatori: name the source and never merge in silence.

**What it is:** Business Finland's site to attract foreign workers, with an «Open jobs» section.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- Its adverts probably come from another board: to establish in one real tab, before any adapter.

## The tab of 2026-12-10

**The recipe.** Open `/en/open-jobs/`, read the cards, follow «Next page».

- **It owns no advert.** It gathers the ones for English speakers from Työmarkkinatori, Jobly and The Hub: keep the target as
  provenance, and never sum it with those boards.
- «Go to job site» leaves the host: the target has its own rules, so it is not followed.

**Ticket:** #2133 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
