# Board adapter — TiConsiglio (`www.ticonsiglio.com`, Italy): shipped as `ticonsiglio.py` — **one row per article on a public competition or a recruiting employer: 540 articles read, 204 open; a secondary source, never summed with `inpa`**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.ticonsiglio.com -->
<!-- script: ticonsiglio.py -->
<!-- countries: IT -->
<!-- terms-read: personal-use · https://www.ticonsiglio.com/condizioni-di-utilizzo/ · 2026-12-10 -->
<!-- content: measured · **`ticonsiglio.py list`, 2026-12-10 17:56:43–18:12:43Z, exit 0: 18 archive pages, 540 articles, 0 repeats, 206 emitted (119 on competitions, 87 on private employers); 250 closed, 26 without a date and older than 60 days, 58 that are no advert.** Two of the 206 announced a hiring event already past; the adapter now closes an article on the day of its event, which leaves 204 · 2026-12-10 -->
<!-- witness: none comparable — the site states 1 176 open competitions, and a row here is an article, which can cover several; many competitions have no article · 2026-12-10 -->

**What it is:** an Italian editorial site. It writes an article on each public competition («concorso») or recruiting
employer it finds worth announcing.

**A secondary source.** It draws on inPA, the official portal the adapter `inpa` covers, on the official gazette and on
employers' own pages. `same_as: "inpa:<id>"` is written when the article links exactly one inPA notice (71 rows);
`inpa_ids` when it links several (22). The 113 others name none, which does not establish that they are not on inPA.
It also overlaps Concorsando (`concorsando.md`).

**The rules (read 2026-12-10):** ClaudeBot has its own group and Claude-User falls under `*`; both are refused only
`/*?s=`, the site's search. No `Crawl-delay`: our pace is 2 s.

**The terms,** `https://www.ticonsiglio.com/condizioni-di-utilizzo/` (read 2026-12-10 13:14 UTC, per
`shared/reading-terms.md`), reserve the contents for personal use and forbid copying them. Nothing on automated access.
No text of an article is emitted: only its facts and its address.

**The route:** the lists that carry structured cards, then the two archives `/concorsi-pubblici/` and
`/offerte-di-lavoro/` by their written pager, newest first, until the articles are 60 days old. Each article still open is
opened. A full run takes a quarter of an hour. **`/ricerca-concorsi/` states the total and holds only its first 30**; the
rest comes from a data address its script calls, which is not used.

**The closing date** is the card's (87 rows), else the one the article gives for applying (41), else the day of the hiring
event its title announces. 76 rows have none and leave after 60 days. The site's own note «Le domande per questo bando si
sono chiuse il …» closes an article whatever else it writes: 60 on this run.

**Not emitted, and counted:** round-ups and news, competitions announced and not open yet, grants and courses,
recognitions of a diploma, and «lavora con noi» guides to an employer.

**Often empty:** `employer` (119 of 206), `posts` (122) and `education` (121). Only an article with a card has them; the title usually says
them, and they are not guessed.

**What can still slip through:** an article on a private employer rarely gives a closing date, so a post filled within
60 days is still shown. A traineeship («pratica forense») is emitted as the site files it.

**Never:** an account, a CV or a job-seeker section, a contact.
