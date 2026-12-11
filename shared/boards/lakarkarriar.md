# Board adapter — Läkarkarriär (`lakarkarriar.se`, Sweden): shipped as `lakarkarriar.py` — **the doctors' vacancies of Läkartidningen, the whole board in one request: 39 notices, 33 of them jobs**

<!-- verified: 2026-12-10 -->

<!-- hosts: lakarkarriar.se -->
<!-- script: lakarkarriar.py -->
<!-- countries: SE -->
<!-- terms-read: none-found · https://lakarkarriar.se/ · 2026-12-10 -->
<!-- content: measured · **`lakarkarriar.py list`, 2026-12-10 19:41:12–19:41:13Z, exit 0: 39 notices on the page, 33 emitted, 6 not a job (2 grants, 1 course, 1 meeting, 1 premises to let, 1 practice to take over), 0 past the closing date, 0 unread; 32 of the 33 lead to another site** · 2026-12-10 -->
<!-- witness: the page's own specialty menu: its counts add up to 39, and the declared sitemap of notices held the same 39 addresses · 2026-12-10 -->

**What it is:** the vacancies board of the Swedish Medical Association's journal.

**The rules:** `robots.txt` refuses `ClaudeBot` by name; the group `*`, which governs this client (`Claude-User`),
refuses `/wp-admin/` alone and asks for 10 s between requests.

**The route:** the home page lists every notice, with its specialty, its region and its closing date. One request
reads the board. No notice is opened: most of them have no page here.

**Most notices lead elsewhere.** 35 of the 39 link straight to a region's or an employer's own page (Varbi, Heroma,
Webcruiter, Platsbanken…). `url` is that address, and `on_this_site` is true for the board's own pages. The same post
can therefore come from `platsbanken.py` too; the overlap is not measured.

**Not only jobs.** Grants, courses, meetings, premises to let and practices to take over are in the same list. The
board's specialty decides, never the title. They are counted apart.

**The record:** id, title, specialty, region, closing date, address. The card gives **no employer and no posting
date**: the title often names the workplace, and the row does not guess it. «Övriga Norden» (other Nordic countries)
names no country, so `country` is null there (4 notices, in Norway and Denmark by their titles), and also on the 2 without a region.

**Terms:** no page of terms was found; the footer reserves the reprinting of articles and pictures (2026-12-10).

**Never:** the notice's text, which prints names, numbers and addresses; an account; a CV.
