# Board — Eluta (`www.eluta.ca`, Canada): a Canadian job search engine that indexes employers' own career pages — **browser route, off by default: the publisher forbids copying and storing in writing; a tab on a job-title list from `/browse`, 10 cards a page against «JOBS 1 TO 10 OF N», the site's own `pg=` link followed; 3 663 stated for «Software Developer» on 2026-12-31** (#2905)

<!-- verified: 2026-12-31 -->

<!-- hosts: www.eluta.ca, eluta.ca -->
<!-- script: none -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://www.eluta.ca/terms · 2026-12-31 -->
<!-- content: measured · **one tab (the pilot's), 2026-12-31 within 12:16–12:33Z, text rendered by the browser, no challenge: `/browse` lists jobs by employer (A–Z), by province (`?section=province&q=…`) and by category (`?section=category&q=…`); a category page lists job titles, each linking to a list (`/Software-Developer-jobs`); that list states «JOBS 1 TO 10 OF 3663», 10 a page, the pager «1 2 3 4 5 . . . 367 ›», › → `/Software-Developer-jobs?q=Software+Developer+sort%3Arank&pg=2`; a card gives title, employer, an optional «TOP EMPLOYER», city and province, a snippet, a salary when present, an age («1 hour ago») and an optional «Sponsored Job»; the title's link is `href="#!"` (a script). **13:38Z, the same tab: clicking a title («Senior Software Developer … | Scotiabank») opens a detail pane inside the list page — the address stays `/Software-Developer-jobs`, no tab opens; the pane carries the full ad text, «Apply Now» (`href="#"`, a script, not clicked) and «See all jobs at …» (`#!`); no permalink, no ad address visible.** · 2026-12-31 -->
<!-- witness: the list's own «JOBS 1 TO 10 OF N» (3663 for «Software Developer» on 2026-12-31) — one job title's list, not the board's total; report «n read of N stated» for that title · 2026-12-31 -->
<!-- route: browser · 3663 · 2026-12-31 -->
<!-- terms: forbids-automation · Acceptable Use Policy · 2026-12-31 -->

## Refused in writing by the publisher

The publisher refuses copying and storing in its terms of use, Acceptable Use Policy:

> «Under no circumstances are you permitted to copy materials that appear on the Site or store the information from the Site in a database or other data retrieval service. All other uses of the Site require prior written authorization from Eluta.»

<https://www.eluta.ca/terms>, read in the pilot's tab on 2026-12-31 («Revision 1.1, September 10, 2007»). No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

Scope: the same section allows «Personal and commercial users» to «browse, receive email notifications and subscribe to RSS feeds from the Site without prior written authorization». A scan reads and keeps records, so it is not one of those three uses; and `robots.txt` refuses `/rss?`, so the feed is not a way round.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.eluta.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab eluta`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
in the user's name. The refusal stands either way.

## Rules

`robots.txt` was never read by our client: TLS handshake failure (`TLS_ALERT_HANDSHAKE_FAILURE`) on `https://eluta.ca/robots.txt`, 2026-12-25 17:01:17Z, TLS not weakened. In the pilot's tab (2026-12-31) `eluta.ca/robots.txt` redirects to `www.eluta.ca` and reads: `User-agent: *` with `Disallow` on `/asp/`, `/cache?`, `/cache/`, `/notification_search`, `/notify?`, `/rss?`, `/sandbox?`, `/search/`, `/static/`, `/system/`; five named bots (008, ia_archiver, OmniExplorer_Bot, Baiduspider-image, YandexImages) get `Disallow: /`; neither of our tokens is named. **`/search/` and `/rss?` are refused; `/browse` and the `/<Title>-jobs` lists are not.**

## The tab (2026-12-31)

**The recipe.**
1. `python3 "$S/checked_run.py" tab eluta --url https://www.eluta.ca/browse` first (SKILL.md); exit 9 without the user's line → open no tab.
2. Open `https://www.eluta.ca/browse`. **A check that lifts by itself is waited out and read after (Q75); one that asks for a click, a CAPTCHA or a sign-in: stop, click nothing, and say so.**
3. Choose by the site's own links: a category (`?section=category&q=…`), then the job title nearest the user's search, which opens its list (`/Software-Developer-jobs`). **The search box is never used** (`/search/` is refused); no list address is composed.
4. Read the head «JOBS 1 TO 10 OF N» (the witness, for that title), then the cards in rendered order.
5. **The next page: the site's own «›» link** (`…&pg=2` on 2026-12-31), 10 cards a page. Stop at `--pages`, a declared sample.
6. **A card has no address of its own** (the pilot's tab, 2026-12-31 13:38Z). The title's link is `#!` (a script): clicking it opens a detail pane inside the list page, with the full ad text, and **the address does not change** (no tab opens, no permalink is shown). So a record keeps the list page as its `url` and the run says so; no ad address is composed. **«Apply Now»** in the pane is `href="#"` (a script) and is **never clicked**: it likely leads to the employer's own host, unknown beforehand, so `hote-libre` cannot be run on it first.

**A card:** title, employer, «TOP EMPLOYER» (optional), city and province, a snippet, a salary when present («$114,000 - $139,000», printed after the title), the age («1 hour ago»), «Sponsored Job» (optional).

**The record:**
- `title`, `employer`, `place` (city, province), the salary as printed with amounts and currency CAD when the phrase gives them;
- `posted_ago` as printed; a day is not claimed beyond what the phrase gives;
- `top_employer` and `sponsored` as flags;
- `url`: the list page (see step 6); `id` and `ledger_id` `eluta:<employer>|<title>|<place>`, since the site shows no ad id or address (2026-12-31 13:38Z);
- the snippet's length only.

**Traps:**
- **N is one title's count, not the board's.** «3663» is «Software Developer» on 2026-12-31; another title states its own.
- **«Sponsored Job» cards** are paid placements and may repeat: dedupe on employer, title and place.
- Eluta indexes employers' own career pages: the same vacancy may also come from that employer's ATS adapter.
- «See how this page looked when Eluta indexed it» is a cached copy (`#!`): never read (`/cache` is refused).

**Not measured on 2026-12-31:** where «Apply Now» leads (not clicked), and whether the server body of a list carries the cards. The detail pane was opened once (13:38Z) and its fields were not itemised.

**Never:** the search box, `/search/`, `/rss?`, `/cache`, notifications, an account.
