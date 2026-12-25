# Board measurement — Jobs.ps, جوبس (`www.jobs.ps`, Palestine): «the #1 job site in Palestine» by its own account — **our client gets Cloudflare's «Just a moment...» (403 ×2); a real browser tab is served directly (bound 0)**; **browser route, one place per run** — Ramallah on 2026-12-09: 579 rows on its list, an archive back to 2015; of the 111 of 2026, **74 open by the deadline each ad page states**

<!-- verified: 2026-12-24 -->

<!-- hosts: www.jobs.ps, jobs.ps -->
<!-- script: none -->
<!-- route: browser · 20 · 2026-12-24 -->
<!-- route-before-2026-12-24: browser · 74 · 2026-12-09 -->
<!-- countries: PS -->
<!-- terms-read: no-clause · https://www.jobs.ps/terms-of-use · 2026-12-24 -->
<!-- content: measured · **2026-12-24 ~12:3xZ, the pilote's tab at the owner's request in chat (Q94): `/locations/ramallah-jobs` page 1, 20 rows, pager `?page=2` (4 pages), no challenge shown. Our client the same day: `/` 403 «Just a moment...» (11:51:36Z), `/rss` 403 «Just a moment...», 5 455 B, 0 items (12:39Z) — the challenge is served to our client, the RSS is no HTTP route** · 2026-12-24 -->
<!-- content: measured · **one tab, 2026-12-09 10:15–10:20:13 UTC: the 111 rows of 2026 on `/locations/ramallah-jobs` pages 1–6, each ad page opened (`navigate`, 0 challenge): «آخر موعد للتقديم» read on 111 of 111 — 74 on or after 2026-12-09, 37 passed** — the open ads of ONE place, Ramallah-al-Bireh, not the country's · 2026-12-09 -->
<!-- content: measured · **one tab, 2026-12-09 ~10:09–10:13:51 UTC: `/locations/ramallah-jobs` pages 1–29 every one read (`?page=N` as the pager writes it), 0 challenge, 0 widget; 579 rows, 579 distinct ids = 28 × 20 + 19, the pager's own last page 29; employer on 579; place cut with «...» on 11; dates: 111 without a year (2026, «9, Dec» back to «19, Jan»), 468 with one, 2015–2025; the oldest row «12, Sep, 2015» (id 23419); ad 66682 «12, May» states «آخر موعد للتقديم 24 - May - 2026» and is still listed** — one location's list, an archive, not the open inventory and not the board's · 2026-12-09 -->
<!-- content: indeterminate · **our client: `https://www.jobs.ps/` 403 ×2 «Just a moment...» (5 440 / 5 435 B, md5 moving, Cloudflare) at 14:40–14:42 UTC; no count stated; the enumeration (`/categories`, `/locations`, #1772) not established — no route declared until it is** · 2026-12-08 -->
<!-- witness: the list's own pager («الأخير» → `?page=29`) against rows read — 579 read on 29 pages of 29; never a count of open ads · 2026-12-09 -->

## The terms — read 2026-12-24, no clause on automation: on by default

<https://www.jobs.ps/terms-of-use> (Arabic), read in full in the pilote's tab on 2026-12-24 at the owner's request
(on 2026-12-10 they were unreadable: 403 to our client, a challenge in that day's tab).

- **§ 4** grants a limited, non-exclusive, non-transferable right of use **for the user's personal, non-commercial
  use**, and forbids decompiling, malware, and any use beyond that grant.
- **§ 7** forbids reproducing, republishing or storing the site's materials beyond ordinary permitted use; the footer
  says that copying material without prior permission exposes one to legal liability.
- **No clause names robots, automation, scraping or AI.**

**Class `no-clause`, on by default** (pilote's ruling of 2026-12-24, under Q96). What this board is used for here is
one job seeker's own, personal, non-commercial search, in their own tab: it keeps the title, the employer, the place
and the date, and sends each application to the source; nothing is republished or stored as a copy of the site
(the Q85 «usage personnel» class). **If the publisher adds a clause on automated access, or tells us our use is not
personal, the board is switched off by default the same day** and the clause is quoted here.

## The walk of 2026-12-09 (#1772) — what a browser recipe would read

**One tab, the user's Chrome, `navigate` only — no click, no reload loop; the walk stops
at the first challenge or widget shown (bound 0).** None was shown on any of the 30 pages.

### Configuration and URL

- The list: `https://www.jobs.ps/locations/<place>-jobs`, then `?page=N` **as the pager
  writes it** (links «2», «3», «التالي», «الأخير»). **The tab, not HTTP**: our client is
  challenged on `/` and on `/rss` (2026-12-24); a check that lifts by itself is waited out
  (Q75), one that asks for a click stops the walk. `/locations` names 24 places;
  `/categories` some thirty fields; **neither states a count.**
- The last page is the pager's «الأخير» link, read on page 1 — **29 on 2026-12-09, 30 on
  2026-12-08**: it moves, so it is read on each walk, never kept.

### Extraction — one card

`a.list-3--title.list-3--row` is the whole card:

| field | where | note |
| :-- | :-- | :-- |
| url, id | `href` — `/jobs/<slug>-<id>` | the id is the trailing digits |
| title | the anchor's `title` attribute | Arabic or English as posted |
| employer | `.list--cell--company` | present on 579 of 579 |
| place | `.tooltip` text | **cut with «...» when long** (11 of 579); the full value is held by Tooltipster in script, not in an attribute |
| posted | `.list-3--cell-4` | «9, Dec» **without a year for the current year**, «12, Sep, 2015» with one otherwise |

The ad page carries **no JobPosting**; its deadline is printed: «آخر موعد للتقديم 24 - May - 2026».

### Traps

- **The list is an archive, not the open inventory.** 579 rows reach back to 2015; 111 are
  of 2026. **An ad stays listed after its deadline** (66682, posted «12, May», deadline
  24 May 2026, listed on 2026-12-09) and nothing on the card marks it closed. Openness is
  read on the ad page's «آخر موعد للتقديم», never inferred from the list.
- **A yearless date is the current year**, and only that: a reader that gives every
  «d, Mon» the year of the run is right; one that infers the year from the row's position
  is wrong at the January boundary.
- **Past the last page the site serves a «not found» page WITH rows**: `?page=30` was titled
  «الصفحة التي تبحث عنها غير موجودة.» and held 25 cards, 10 of them already in the list. A
  walk ends on the pager's last page, never on an empty page — there is none.
- **A truncated place is truncated**: «رام الله والبيرة, الخليل, أريح...» is not three places.

### The recipe — decided by the pilot, 2026-12-09 (#1772)

1. **One place per run**, named by the user (`/locations/<place>-jobs`); the count is that
   place's, **never the country's** — no sum of places stands for the board.
2. Walk the pager from page 1 to the «الأخير» page read on page 1, **and stop there**: the
   page past it is a «not found» page that still serves 25 rows.
3. Keep **only the rows without a year** (the current year).
4. Open each kept ad's page and read «آخر موعد للتقديم d - Mon - YYYY». **Emit only an ad whose
   deadline is today or later; an unreadable deadline is not emitted.**
5. Stop at the first challenge or widget shown (bound 0). Never a contact.

**Measured on Ramallah, 2026-12-09:** 111 rows of 2026 on pages 1–6 → 111 ad pages read →
**74 open**, 37 past their deadline, 0 unreadable.

**What a tab showed, not a route** (the pilot, 08.12 15:3x: a floor of home-page links
is neither a stated count nor a sample of an enumerated list, so no `route:` line):
at 14:48:27 UTC `/` was served directly to a tab (200, no redirect, no interstitial, no
widget — bound 0), «وظائف شاغرة في فلسطين», 29 advert links `/jobs/<slug>-<id>`; `/jobs`
at 14:48:47 UTC a hub «تصفّح وظائف فلسطين حسب المدينة والمجال» with 8 advert links, no
pager, no count. The enumeration by `/categories` or `/locations` (#1772) is to be
established; no sum of categories will stand for it.

**The enumeration (#1772), measured 2026-12-08 15:58 UTC in one tab, every page
served directly (200, no interstitial, no widget — bound 0), one tab, no reload:**
`/categories` (15:58:13) lists 30-odd fields and `/locations` (15:58:23) 24 places,
**neither with a count**; `/locations/ramallah-jobs` (15:58:32) shows 20 adverts and a
pager to page 30; page 30 (15:58:45) holds **1 advert** (id 23419) and names 29 as
the page before. **Ramallah-al-Bireh therefore enumerates to 29 × 20 + 1 = 581
adverts, derived from the pager** — pages 2 to 29 were not walked, so the 581 is
a bound read from the pager, not a count of rows read. It is one location's list,
**not the board's**: no sum of locations or categories stands for the board, and
no `route:` line is declared from it until the pilot says what it is worth.

**Found by the search of the countries at zero (the order of 27.09; the pilot's
list of 2026-12-08), measured 2026-12-08 14:40–14:48 UTC: the declared client
first (`bin/fetch-body.py`, the guard on the exact path in its own call), then one
browser tab under the pilot's rule.** No issue named the host or the board before.

```
rules            /robots.txt   200, 2 676 B — `*`: `Allow: /`, Content-Signal search=yes, ai-train=no, use=reference;
                               ClaudeBot, anthropic-ai, Claude-Web refused by name; Claude-User not named → `*`
our client       /             403 ×2 «Just a moment...» — the Cloudflare JavaScript challenge, aimed at the client
a real tab       /             200, navigate, 0 redirect — «وظائف شاغرة في فلسطين - وظائف فلسطين - جوبس»
                 /jobs         200 — a hub: 8 advert links, no pager, no stated count
```

- **Bound 0 in the tab.** The page was served with no click, no interstitial and
  no widget. A reCAPTCHA script and Cloudflare's beacon are loaded; no challenge
  is placed in front of the page.
- **The rules let us through, the transport does not**: `Claude-User` falls to
  `*`, which allows `/` (#230: a refusal of ClaudeBot does not bind Claude-User).
  The Content-Signal `use=reference` is what a job search does.
- **Not established**: how many adverts the site holds and which page lists
  them all — `/jobs` shows 8, the home page 29; `/categories` and `/locations`
  were not walked. Tenders (`/tenders`) are a separate section and are not jobs.
- **Next**: walk one category and one location in a tab to find the listing
  that pages, then a count against it. Stop at the first challenge or widget
  shown (bound 2).
