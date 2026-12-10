# Board adapter — krippenstellen.ch (`krippenstellen.ch`, Switzerland): jobs in nurseries and childcare, shipped as `krippenstellen_ch.py` — **565 adverts stated, 565 read and emitted over 39 pages, 155 of them training places**

<!-- verified: 2026-12-10 -->

<!-- hosts: krippenstellen.ch, www.krippenstellen.ch -->
<!-- script: krippenstellen_ch.py -->
<!-- countries: CH -->
<!-- terms-read: personal-use · https://krippenstellen.ch/de/agbs · 2026-12-10 -->
<!-- content: measured · **`krippenstellen_ch.py list`, 2026-12-10 20:15:27–20:16:45Z, exit 0: 565 adverts stated, 565 distinct read over 39 pages, 565 emitted, no repeat.** Earlier measurement, a real tab, 08:29:48Z: 559 stated · 2026-12-10 -->
<!-- witness: the total the site states for the same list, reached exactly · 2026-12-10 -->

**What it is:** a Swiss board for nurseries and childcare, mostly in German-speaking cantons.

**The terms**, read whole on 2026-12-10 at 20:14:04Z (version of 3 April 2026): no robot is named. § 4.1
forbids third parties to exploit the published adverts without permission. Read for one user's own
search: the facts and the link are kept, never the advert's text, and nothing is republished.

**The rules:** no `robots.txt` (404). 2 s between requests is ours.

**The route:** `/de/ajax/inseratelist`, the GET the page fills itself with, 15 adverts a page, newest
first, until an empty page. With `count=true` the same address states the total. No key, no token.
Over plain HTTP the page itself is empty («Laden ...»).

**The record:** title, employer, place, canton, category, workload, start and posting day. On that run
8 rows had no workload and 2 no employer.

**Traps:**

- **No closing date is written.** § 2.1: an advert stays eight weeks on the site unless its employer
  takes it down. The oldest of the run was posted on 16 October. Being in the list is what says it is
  open.
- **Apprenticeships and internships are mixed in**: the site's categories 4 and 5 leave with
  `training: true`. The category decides, not the title: «Lernende begleiten …» is a group leader's
  post. Three «Trainee» adverts are filed by their employer among the qualified posts.
- An advert under a box number («Chiffre-Inserat») names no employer.
- The site cuts Zürich in two, the city and the rest: `region` and `--canton` join them.
- The advert's page names a contact: never opened by the script.

**Never:** an account, a CV or a job-seeker section, a contact.
