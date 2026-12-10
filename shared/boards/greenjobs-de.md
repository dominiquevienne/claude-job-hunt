# Board adapter — greenjobs.de (`www.greenjobs.de`, Germany): shipped as `greenjobs.py` — **environmental jobs, the whole board in three requests: 670 adverts stated, 670 cards read, 626 emitted; the 180 that live on eejobs.de come from this board's own list**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.greenjobs.de -->
<!-- script: greenjobs.py -->
<!-- countries: DE -->
<!-- terms-read: no-clause · https://www.greenjobs.de/home/agb.html · 2026-12-10 -->
<!-- content: measured · **`greenjobs.py list`, 2026-12-10 08:40:29–08:42:58Z, exit 0: 670 cards, 626 emitted, 0 closed, 44 set aside (older than 60 days, no closing date); of the emitted, 500 jobs and 126 internships, apprenticeships or volunteer posts; 165 on eejobs.de; 72 adverts opened, 0 unread. `--full`, 08:23:48–08:40:14Z, exit 0: 490 adverts opened, 0 unread, the same 626** · 2026-12-10 -->
<!-- witness: the index page's own «alle 670 Angebote zeigen», equal to the 670 cards and to the feed's 670 entries · 2026-12-10 -->

**What it is:** a German board for environmental work, run with a sister board for renewable energy, eejobs.de.

**The rules:** one group, `*`, which refuses `/_ads/`, `/a/` and some sorted lists. We present ourselves as
Claude-User, 2 s between requests.

**The terms** (`/home/agb.html`, read 2026-12-10 08:16:56Z) name no robot and no automatic means. § 12 allows
content to be used «ausschließlich innerhalb der zur Verfügung gestellten Funktionalitäten […] bzw. online
abrufen und anzeigen»; § 13 forbids spreading it publicly and overloading the portal. *The reading*
(`shared/reading-terms.md`): that governs publication and load, not a candidate's reading. So the advert's text
never leaves, the default run is small, and the dates come from the feed the site offers.

**The route:** `/angebote/index.html` states the total and links the whole list (`?z=alle`); the list links its
feed (`?feed=atom`), which gives one day per advert. That day equals the advert's `datePosted` on the 10
adverts compared. The bare list shows only the latest 64 or so.

**180 of the 670 live on eejobs.de**, another host. Its rules are open (read 08:16:18Z), but it is never asked:
the card on this list already gives the title, the employer, the place and often the closing date. `hosted_by`
names the host, and the URL is the one this list links.

**The closing date** is on 306 cards of 670 («Bewerbungsfrist»). For the others:
- at most 60 days old by the feed (`--max-age`): emitted, `closes` null;
- older, on this host: the advert is opened for its `validThrough` (72 opened, 43 had a date still to come);
- older, on eejobs.de: counted and named, 15.

`2222-01-01` (the site) and `01.11.2099` (one employer, on a card) mean «no end» and are read as no date.

**An old day is not a dead advert.** Thirty emitted rows were first posted more than a year ago, one in 2013,
and still write a closing date in the future. `posted` lets the reader judge.

**`validThrough` is not always the employer's.** The terms say an advert without a closing date is taken down
after six weeks, and `validThrough` is then that day. `closes_from` says `card` or `advert`.

**Two sections.** «Stellenangebote», and «Praktika, Azubistellen, Abschlussarbeiten etc.» (internships,
apprenticeships, theses, volunteer service). Both are emitted, `section` carries the heading, the run counts
them apart.

**The country is on the advert's page only**, so it is null unless the page was opened. With `--full` (490
requests, 16 minutes): 453 DE, 2 UG, 1 NL, 1 CH, and 4 that the site marks `XX` («weltweit»), emitted as null. Posts
on eejobs.de keep a null country, among them Basel and Puerto Cayo: `place` says so.

**The record:** id, URL, host, title, employer, place as written, section, day posted, closing date and its
source, country. The advert's text and its contacts never leave. All 462 slugs of this host agree with their
title.

**Never:** an account, `/gesuche/` (people looking for work), a contact.
