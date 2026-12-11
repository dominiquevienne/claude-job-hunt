# Board adapter — Gröna jobb (`www.gronajobb.se`, Sweden): shipped as `gronajobb.py` — **jobs in gardening, farming, animals and forestry: 172 adverts listed for 174 stated, each with its closing date**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.gronajobb.se -->
<!-- script: gronajobb.py -->
<!-- countries: SE -->
<!-- terms-read: none-found · https://www.gronajobb.se/ · 2026-12-10 -->
<!-- content: measured · **`gronajobb.py list`, 2026-12-10 19:47:09–19:47:27Z, exit 0: 10 requests, 172 adverts listed, 172 emitted, 0 past the last day, 0 unread; 12 entered the same day** · 2026-12-10 -->
<!-- witness: the site states 174 and its list ends at 172, the same on a second walk at 19:4xZ; its own counters by county and by trade put both missing ones in the county of Stockholm · 2026-12-10 -->

**What it is:** the Swedish board for the green trades, run by Green Talent since the start of 2026.

**The rules:** `robots.txt` allows everything. 2 s between requests.

**The route:** `/jobb/`. The page **grows, it does not turn**: its own «more» link asks for the same list with a
larger `take` (20, 40, 60…). The run follows that link until the list stops growing and reads the last page alone.
The page writes a larger `take` even at the end, so the link is no sign that adverts remain. The sitemap holds
categories and no advert.

**The count is two above the list.** 174 stated, 172 shown. The run prints the gap, and exits as partial when it
passes one advert in twenty.

**The dates:** the list gives the last day to apply («Sök senast») and the day of entry. All 172 had both. One without
a last day would be kept for `--max-age` days (60 by default, strict).

**The record:** title, employer, county, trade, both days. The list writes no number: `id` is the advert's own path.
«Ej specifierad» names no county, so `country` is null there (6 adverts).

**Terms:** no page of terms was found in the pages read (2026-12-10).

**Never:** the advert's text and the contact it can hold (no advert is opened); an account; a CV.
