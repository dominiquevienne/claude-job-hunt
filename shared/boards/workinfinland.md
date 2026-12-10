# Board adapter — Work in Finland, Open jobs (`www.workinfinland.com`, Finland): the State's selection of jobs for people who work in English, shipped as `workinfinland.py` — **1 218 adverts stated, 1 218 read and emitted over 13 pages, each with the board it lives on**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.workinfinland.com -->
<!-- script: workinfinland.py -->
<!-- countries: FI -->
<!-- terms-read: personal-use · https://www.workinfinland.com/en/terms-of-use/ · 2026-12-10 -->
<!-- content: measured · **`workinfinland.py list`, 2026-12-10 19:49:04–19:49:29Z, exit 0: 1 218 adverts stated, 1 218 read over 13 pages, 1 218 emitted, no repeat.** Earlier measurement, a real tab, 08:12:42Z: 1 195 stated · 2026-12-10 -->
<!-- witness: the list's own `totalJobs`, reached exactly · 2026-12-10 -->

**What it is:** Business Finland's site to attract foreign workers. Its «Open jobs» section gathers
adverts from other boards.

**The terms**, read whole on 2026-12-10 at 19:47:00Z: no robot is named. Non-commercial use is allowed,
anything else needs written permission; the source is to be named. They warn that unauthorized use
«may … incur penalties or liability for damages», without an amount. Read for one user's own search:
the facts and the link are kept.

**The rules:** `robots.txt` refuses preview addresses only. 2 s between requests is ours.

**The route:** `/api/jobs/?limit=&page=`, the address the page `/en/open-jobs/` fills itself from. Plain
GET, no key. The page asks for 12 adverts at a time; 100 makes it 13 requests instead of 102.

**Where the adverts live**, on that run: Työmarkkinatori 520, Jobly 432, The Hub 157, Academic
Positions 41, Aalto University 30, and five employers for the other 38.

**Traps:**

- **The site owns no advert.** `listed_on` names the board and `url` leads there. The script never asks
  for that address. Never add this count to those of `tyomarkkinatori.py` or `jobly.py`: it repeats them.
- **Jobly refuses robots in its terms** (`jobly.md`). Its rows carry `open_by_hand: true`: the address is
  for the user to open, never for a script or a tab that Claude drives.
- **`expireDate` is often the hour of the import plus one day**: 479 rows on that run, all 432 of Jobly
  among them. `closes` is then None, and their openness rests on the site's own list.
- **`employer.city` is not always the place of work**: in 3 of the 8 titles that name a town, out of 118
  adverts read, the town differs. It leaves as `employer_city`; read the title first.
- The same job can stand twice, once from each source: 70 pairs of title and employer were met more than
  once on that run. Both rows are emitted.

**Never:** an account, a CV or a job-seeker section, a contact.
