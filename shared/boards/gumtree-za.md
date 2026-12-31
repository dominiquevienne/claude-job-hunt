# Board — Gumtree, «Jobs» section (`www.gumtree.co.za`, South Africa): the jobs section of South Africa's general classifieds site — **browser route: a tab on `/jobs`, 25 cards a page against the list's own «Showing 1 to 25 of N results», the site's own `?page=N` links followed; «6 153 results» stated on 2026-12-31** (#2914)

<!-- verified: 2026-12-31 -->

<!-- hosts: www.gumtree.co.za, gumtree.co.za -->
<!-- script: none -->
<!-- countries: ZA -->
<!-- terms-read: permitted-in-writing · https://support.gumtree.co.za/portal/en/kb/articles/gumtree-terms-of-use · 2026-12-25 -->
<!-- content: measured · **one tab (the pilot's), 2026-12-31 within 12:16–12:33Z, text rendered by the browser, no challenge, the cookie banner answered «Decline»: the home page's «Jobs» link → `/jobs`, «Jobs in South Africa | Gumtree», «(6 153 results)», «Showing 1 to 25 of 6153 results»; region facets with counts (Gauteng 2 455, Western Cape 2 073 …), category facets, a «Top Listings in Jobs» block of FEATURED ads; the pager names «Page 2» → `/jobs?page=2` and «Next page»; a card gives title, advertiser, a relative age («Posted Today»), a snippet and the town; an ad is `/jobs/<town>/<slug>-<alphanumeric id>`.** No ad page opened, no page beyond the first read · 2026-12-31 -->
<!-- witness: the list's own «Showing 1 to 25 of N results» (6153 on 2026-12-31) — report «n read of N stated», N as read on the last page walked · 2026-12-31 -->
<!-- route: browser · 6153 · 2026-12-31 -->

**Issue #2914.** Gumtree South Africa is a general classifieds site. Its «Jobs» section carries vacancies from employers, agencies and individuals. A separate «Job Seekers» section carries the posts of people looking for work; this route never reads it.

## Two texts of this publisher, and the more permissive one applies

**The terms** (<https://support.gumtree.co.za/portal/en/kb/articles/gumtree-terms-of-use>, read 2026-12-25 17:12:50Z): the licence

> «does not include the right to use any data mining robots or other extraction tools»

**`robots.txt`** (read 2026-12-25 17:02:20Z, `bin/fetch-body.py` as Claude-User: 200, 2 299 B, md5 d0e5fe7a33ec): a group that **names `Claude-User`** (with Claude-SearchBot, ChatGPT-User, OAI-SearchBot and Perplexity-User) and refuses only `/api/`, `/auth`, `/signup`, `/account`, `/account-deletion`, `/sitemap_vip_` and `/sitemaps/`. `/jobs` and `/jobs/…` are not among them.

Allowed in writing: «# AI ASSISTANTS (search on behalf of a user) # These fetch pages when a user asks, so they can use search and pagination. […] User-agent: Claude-User»

Those are the file's own comment lines over the group (read again from the copy stored on this machine, the read of 2026-12-25 17:02:19Z; the same 2 299 B on 2026-12-26 02:48:59Z).

**The reading** (the pilot's ruling of 2026-12-25 on #2914, under the owner's Q52, `shared/reading-terms.md`): a `robots.txt` group that names our token and opens the public paths is a written permission addressed to our agent by name, and «toujours utiliser le plus permissif». **The board is on by default.**

**The reversal.** The route re-reads the rules each run (`checked_run.py tab gumtree-za --url …` reads `robots.txt` through `_robots.allowed()`). **If the group naming `Claude-User` disappears, or closes `/jobs`, the terms apply again: the board is to be turned off by default** (`terms_acknowledged`, with the warning, Q46/Q48), and this card corrected. Nothing it emits is used to train a model.

## The tab (2026-12-31)

**The recipe.**
1. `python3 "$S/checked_run.py" tab gumtree-za --url https://www.gumtree.co.za/jobs` first (SKILL.md); any exit but 0 → open no tab.
2. Open `https://www.gumtree.co.za/` and follow its «Jobs» link (`/jobs`), or open `/jobs`. A cookie banner: answer «Decline». **A check that lifts by itself is waited out and read after (Q75); one that asks for a click, a CAPTCHA or a sign-in: stop, click nothing, and say so.**
3. Read the head «Showing 1 to 25 of N results» (the witness), then the cards in rendered order.
4. **The next page: the site's own «Page N» / «Next page» link** (`/jobs?page=2` on 2026-12-31), 25 cards a page. No address is composed beyond what the pager links.
5. Each card's own link is the record's address, **as the page gives it**: `/jobs/<town>/<slug>-<id>`. The id is its trailing alphanumeric part.
6. Stop at `--pages` (a sample of the stated total; the run says «n read of N stated»).

**A card:** title, advertiser, the relative age («Posted Today»), a snippet, the town. Example (2026-12-31): «Technical Sales Representative [Industrial Vacuum Pumps/Blowers]…» / Executive Placements / Posted Today / Johannesburg.

**The record:**
- `id` and `ledger_id` `gumtree-za:<id>`, the id taken from the card's own link;
- `title`, `employer` (the advertiser as printed: an agency, an employer or an individual — the card does not say which), `place` (the town), `url`;
- the age as printed (`posted_ago`); a day is not claimed beyond what the phrase gives;
- the snippet's length only.

**Traps:**
- **FEATURED «Top Listings in Jobs» repeat across pages:** de-duplicate by id.
- **Job seekers' posts are not vacancies.** The home page features them («CARER/CAREGIVER IS LOOKING FOR LIVE IN OR OUT POSI…»); they live in the separate «Job Seekers» category, which this route never reads. A card in `/jobs` that is a person offering themselves is not emitted as a vacancy.
- **Side-income offers** sit among the vacancies («Earn extra income by recording your everyday work activities…»): emitted as the board shows them, never scored up for being on a jobs board.
- The region facets' counts (Gauteng 2 455, Western Cape 2 073 …) are facets, not the witness.

**Not measured on 2026-12-31:** an ad page (its fields, its date), page 2's cards, and whether the server body itself carries the cards (a GET route was not tried; this session sends nothing to the host).

**Never:** an account, a poster's page or profile, a phone number, an e-mail address, a message to a poster, «Job Seekers», `/api/`, `/auth`, `/signup`, `/account*`, the sitemaps.
