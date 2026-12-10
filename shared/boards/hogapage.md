# Board adapter — HOGAPAGE (`www.hogapage.de`, Germany): shipped as `hogapage.py` — **a hotel and restaurant board read from its declared jobs sitemap; the newest 150 of 4 978 adverts opened by default, all 150 emitted**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.hogapage.de -->
<!-- script: hogapage.py -->
<!-- countries: DE AT CH -->
<!-- terms-read: personal-use · https://www.hogapage.de/%C3%BCber-uns/agb · 2026-12-10 -->
<!-- content: measured · **`hogapage.py list` (default sample), 2026-12-10 08:20:45–08:25:47Z, exit 0: the jobs sitemap names 4 978 adverts; 150 opened, 150 emitted (5 apprenticeships, counted apart; 146 in Germany, 4 in Switzerland), 0 past their closing date, 0 unread, 4 828 not opened.** Every one of the 150 states a closing date. One advert in Vienna was read by hand at 08:17:05Z: the board writes `AT` on it · 2026-12-10 -->
<!-- witness: the sitemap's own 4 978 entries, 4 978 distinct ids; the site states no total on a page we may read · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 18:10Z: «Die Nutzung der Jobbörsen ist nur im Zusammenhang mit der Anbahnung eines konkret beabsichtigten Dienst- oder Arbeitsverhältnisses gestattet.» Any other purpose, such as acquiring data, is refused: reading for one person’s own search fits, building a database does not. No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**What it is:** the German hospitality trade's job board, run by HOGAPAGE Media GmbH. It carries adverts in
Austria and Switzerland too: `country` is the advert's own `addressCountry`, never «DE» by default.

**The rules:** `robots.txt` has one group, `*`. It refuses the search (`/jobs/suche*`), the employers' profiles,
the print and PDF forms and the social login, and leaves the jobs sitemap and the adverts open. We present
ourselves as Claude-User, 2 s between requests.

**The route:** `/jobs/` holds no advert in its HTML, and the search is refused in writing. The jobs sitemap, which
`robots.txt` declares, gives each advert's address and a `lastmod` day, nothing else. Each advert is opened once
for its `JobPosting`. The whole board is close to three hours, so **the default is a declared sample of the
newest 150**; `--max-adverts N` reads more or fewer and `--full` opens them all.

**«Newest» is the day the advert was last touched, not posted.** In the sample, every `lastmod` was 2026-12-10,
and 125 of the 150 were posted on 2026-11-27: one staffing agency (BUHL Personal) refreshes its adverts in bulk
and held 132 of the 150. The sample says nothing of the board's make-up, and the row carries both dates
(`posted`, `listed_on`).

**Apprenticeships are counted apart, not left out.** `apprenticeship` is true when the advert writes
«Auszubildender/Lehrling» among its `qualifications`. The title is not asked. The advertiser picks that label: an
internship at Grindelwald carried it.

**What is emitted:** an advert whose closing date is today or later. Where none is written, only one posted at
most `--max-age` days ago (60 by default, strict); the others are counted. Title, employer, city, region (empty on
135 of 150), postal code, branch, level, employment type, both dates. **The text of the advert is never emitted**:
it can name a person, a number or an address. Nor are the street and the employer's site.

**Not established:** how many of the 4 978 are past their date, and how many are apprenticeships: `--full` was not
run.
