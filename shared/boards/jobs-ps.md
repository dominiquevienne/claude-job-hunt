# Board measurement — Jobs.ps, جوبس (`www.jobs.ps`, Palestine): «the #1 job site in Palestine» by its own account — **our client gets Cloudflare's «Just a moment...» (403 ×2); a real browser tab is served directly (bound 0)**; the list is a hub whose enumeration route is not established; no adapter yet

<!-- verified: 2026-12-08 -->

<!-- hosts: www.jobs.ps, jobs.ps -->
<!-- script: none -->
<!-- countries: PS -->
<!-- content: indeterminate · **our client: `https://www.jobs.ps/` 403 ×2 «Just a moment...» (5 440 / 5 435 B, md5 moving, Cloudflare) at 14:40–14:42 UTC; no count stated; the enumeration (`/categories`, `/locations`, #1772) not established — no route declared until it is** · 2026-12-08 -->
<!-- witness: none — no count stated on `/` or `/jobs` · 2026-12-08 -->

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
