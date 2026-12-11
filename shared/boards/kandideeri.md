# Board adapter — Kandideeri.ee (`www.kandideeri.ee`, Estonia): shipped as `kandideeri.py` — **a general board: the 106 adverts it states, reached by its sitemap (89) and its first list page (17 more), 97 emitted**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.kandideeri.ee -->
<!-- script: kandideeri.py -->
<!-- countries: EE -->
<!-- terms-read: no-clause · https://www.kandideeri.ee/terms-of-use/ · 2026-12-10 -->
<!-- content: measured · **`kandideeri.py list`, 2026-12-10 19:41:12–19:44:48Z, exit 0: 89 adverts in the sitemap and 17 more on the first list page, 106 opened, 97 emitted (78 without a closing date, 1 in Finland), 9 without one and older than 60 days, 0 past the closing date, 0 unread** · 2026-12-10 -->
<!-- witness: the site's own «106 töökohta leitud», equal to the 106 reached · 2026-12-10 -->

**What it is:** an Estonian general board, with a few adverts abroad.

**The rules:** `robots.txt` allows `/jobs/` and `/job/`. It refuses every filter and the list's own pager (`/jobs/?`,
`page=`): neither is ever asked. 2 s between requests.

**The route is two pages that complete each other.** The sitemap is behind by the newest adverts: 17 of the 20 on the
first list page were not in it, and 89 + 17 = 106, the total the site states. If more than 20 new adverts wait for
the sitemap one day, the run says how many it did not reach and exits as partial.

**The dates:** `validThrough` is empty on 78 of the 97 emitted. Those are kept for `--max-age` days after their
posting (60 by default, strict); 9 were older.

**The record:** id, title, employer, place, region, the trade, both dates. The country is the advert's own; one that
the table does not know is null, with `country_as_written`. `employment` said «OTHER» on all 97: it tells nothing.

**Not measured:** its overlap with the other Estonian boards.

**Terms:** <https://www.kandideeri.ee/terms-of-use/>, read on 2026-12-10: no clause on robots, scraping or automated
access, and no sum of money. The page is above all a privacy notice.

**Never:** the advert's text, the contact it can hold, the street; an account; a CV.
