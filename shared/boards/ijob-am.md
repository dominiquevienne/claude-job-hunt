# Board adapter — iJob.am (`ijob.am`, Armenia): **502 jobs read in one call on 2026-12-19, all 502 emitted, from 115 employers**; WP Job Manager's own listing call, newest first, posting days read from the age the list writes

<!-- verified: 2026-12-19 -->

<!-- hosts: ijob.am -->
<!-- script: ijob_am.py -->
<!-- countries: AM -->
<!-- terms-read: personal-use · https://ijob.am/terms-and-conditions/ · 2026-12-19 -->
<!-- content: measured · **`ijob_am.py list`, 2026-12-19 14:58:50Z, exit 0: one call `/jm-ajax/get_listings/?per_page=600`, 502 cards, 502 distinct, 502 emitted from 115 employers, 0 undated, the oldest posted about 2026-10-20** · 2026-12-19 -->
<!-- witness: 503 · the `job_listing` sitemap (`/job_listing-sitemap.xml`, 14:57:13Z) names 503 `/jobs/` addresses; the run read 502 · 2026-12-19 -->

**Terms read first**, 2026-12-19 14:56:45Z, found from `/` (14:56:38Z), before any list: `/terms-and-conditions/`, read whole. Its § 2, «Use License», grants «personal, non-commercial transitory viewing only». Nothing names robots, scripts or automated access. Class: `personal-use`. A person reading for their own job search is that use.

**Rules** (`/robots.txt`, 14:56:32Z): `*` is refused only WordPress's administration and the shop's cart. `allowed()` gives `/jm-ajax/get_listings/` and `/jobs/` as open, certain.

## The adapter

Added by issue #2511.

- **The route.** `GET /jm-ajax/get_listings/?per_page=N&orderby=date&order=DESC`. This is the call the site's own search page makes (WP Job Manager). It answers JSON whose `html` holds one card per job: title, `/jobs/<slug>/`, employer, place, contract type and age. The site's category travels as `tags`.
- **One call.** `page=` answers 404 in a GET (14:57:2xZ), because WordPress takes the word for itself. So the run asks for the whole window at once (`--per-page`, 600). When the answer states more than one page and the oldest job read is still inside the window, the run says jobs were left unread and exits 6.
- **The age, not the day.** «Posted 3 days ago», read against the run's day: a week as 7 days, a month as 30. A posting day older than a week is approximate. Another form leaves the job undated, and it is counted.
- **Places.** On 2026-12-19: Yerevan 214, «Armenia» 176, «Anywhere» 35, a few in Gyumri and Vanadzor, and a few abroad (an Estonian employer in Tallinn).
- No job page is opened.

**Tests**: `tests/test_ijob_am.py`, offline.

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12), by a search that named it with `careercenter.am`.
