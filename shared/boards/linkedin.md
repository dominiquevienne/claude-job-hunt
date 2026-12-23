# Driving LinkedIn through browser automation — hard-won constraints

<!-- hosts: www.linkedin.com -->
<!-- countries: * -->
<!-- terms-read: forbids-automation · https://www.linkedin.com/legal/user-agreement · 2026-12-16 -->
<!-- terms: forbids-automation · § 8.2 «Don'ts», items 2, 3 and 13 · 2026-12-16 -->

Read this **before improvising** any LinkedIn automation. Every line below was
established by trial; ignoring one costs many wasted round-trips, and two of
them cost a lost application.

**Re-verified against the live site on 2026-08-28.** The constraint table held —
25 cards in the DOM, **7 hydrated**, on a search reporting 2 259 results. What
changed is recorded in the two traps at the end of this file, and one bug in the
extraction snippet was corrected.

Applies to both skills: scanning search results (`job-scan`) and filling an
Easy Apply form (`cover-letter`).

> **2026-12-18 (#1241), a pass in the owner's signed-in session: a description is read with no
> click.** The constraint table was brought into line: the real click is no longer the rule for
> `currentJobId` nor for `/jobs/view/<ID>/`, `document.hidden` says nothing about whether the user
> sees the window, `/jobs/search-results/` is never opened directly, and about 20 s are left
> between two ads (one logout at about 5 s, none on 5 reads at about 18 s: one case, no cause claimed).

> **2026-12-04 (#1408): the search page LinkedIn serves changed, and every
> selector this file read the list and the detail pane with matched 0.**
> `/jobs/search/` now lands on `/jobs/search-results/`, dropping `location` and
> `sortBy` from the arrival URL; `li[data-occludable-job-id]`, `[data-job-id]`,
> `#job-details` and both `job-details-jobs-unified-top-card__*` classes counted
> **0** on a page that carried 30 `a[href*="currentJobId"]` links. Nothing raised:
> the list came back empty and the click fallback read two empty strings — the
> silent failure #1398 forbids. **The health check below runs first on every
> search, and it says which layout was served — or that none was recognised.**
> One account, one evening, a 3440 px window in the foreground.

> **2026-12-14 (#2417): the list changed again.** «No results found» and «0
> results» were not in the zero guard, so a genuine zero read `BROKEN`. The
> `currentJobId` links were in the detail pane, not in the list, so a 99+ search
> counted one id. The list item is now `div[role=button][componentkey=<id>]`,
> and on a 99+ search the keys appear only after a real scroll and about 3 s.
> **The check below counts keys, after a scroll and a wait.** Measured by the
> owner's session on four searches; **`code` did not open LinkedIn**. The live
> confirmation is the owner's next `/job-scan`.

## Configuration

This adapter runs only when it is switched on in the user's `config.yml`:

```yaml
boards:
  linkedin:
    enabled: true
    profile_url: "https://www.linkedin.com/in/<handle>"   # required
```

| Key | Required | How the user gets it |
| :-- | :-- | :-- |
| `enabled` | yes | Set by `/job-setup`, or by hand. False or absent → this board is not scanned at all |
| `profile_url` | yes | Their own LinkedIn profile page URL: open LinkedIn → **Me** → *View profile* → copy the address bar. The handle is the last path segment, and it is what builds the `/details/…` export URLs |

If `enabled` is true and `profile_url` is empty, **skip the board and say which
key is missing** — offer to fill it there and then. Never sweep with a guessed
handle.


## What `linkedin.com/robots.txt` says about us, and why this adapter is still legitimate

**Verified 2026-09-02, hand-written and not a managed block:** `ClaudeBot`,
`Claude-Web`, `Claude-User` and `anthropic-ai` all get **`Disallow: /`**, and
`Claude-SearchBot` gets a narrower refusal (`/public-profile/`,
`/people/search/`). **`Claude-User` — the agent that fetches because a person
asked — is refused with the rest.**

**So no automated fetch of LinkedIn by our agents is permitted by that file,
and this adapter does not make one.** It drives **the user's own Chrome, in
the user's own logged-in session**: that is the person browsing their own
account, which their own use of the site governs, not a crawler.

**The distinction is ours to state, not to assume** — LinkedIn's file is
exactly the document that declines to draw it, and `shared/reading-terms.md`
is explicit that being a user-driven tool is never a reason to argue past a
publisher who named us. It is a reason to be clear about which act is
happening.

**Practical consequence: never fetch a LinkedIn URL from a script here.** Not
in `cover-letter`, not in a checker, not to verify an ad is still open. If a
LinkedIn page needs reading, it is read in the user's browser or not at all.

## Prerequisites — say these out loud before touching the browser

Browser automation here is not a background capability: it needs two things
from the user, and both fail silently-looking ways if they are missing. **Tell
the user before you start, not after the first error.**

1. **The Claude extension for Chrome must be installed and connected.** Without
   it there is no browser at all — the `mcp__claude-in-chrome__*` tools are
   simply absent or return no connected browser. If you cannot reach a tab,
   say exactly that: *"this step drives your own Chrome and needs the Claude
   Chrome extension installed and connected; without it I can still produce
   your documents, but I cannot open or fill anything for you."* Then continue
   with everything that does not need a browser rather than stopping the run.
2. **The user must already be logged in to the site, in that Chrome, before
   you begin.** This automation works *inside their session* — it does not and
   must not authenticate on their behalf, and it never handles their password.
   Ask them to log in first, in as many words, and wait for confirmation:
   *"open <site> in Chrome and log in, then tell me when you're in — I work in
   your session and I won't sign in for you."*

If a page comes back showing the logged-out layout, that is the diagnosis:
name it (*"LinkedIn is showing me the signed-out page"*), give the URL, ask
the user to sign in, and resume when they confirm. Never try to work around a
login wall, and never fill a credential field.

## Setup

Load the browser tools in ONE call:

```
ToolSearch "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__form_input,mcp__claude-in-chrome__file_upload,mcp__claude-in-chrome__tabs_create_mcp"
```

Then `tabs_context_mcp{createIfEmpty:true}` and work in that tab. **This runs in
the user's own logged-in Chrome** — say so before starting, since it acts under
their identity. If a page returns the logged-out layout, stop and ask them to
log in rather than trying to authenticate.

## The constraint table

| Constraint | Consequence |
| :-- | :-- |
| `document.hidden` **does not say whether the user sees the window** (requalified 2026-12-18, #1241) | Measured `true` with Chrome in the background (2026-08-28, 2026-09-21). On 2026-12-18 a Brave window **hidden by the owner behind a full-screen terminal** still reported `hidden=false`, `visibilityState=visible`, `hasFocus=true`, and the description came back whole (7 158 characters). So it is read, never assumed, and never used to decide a route. When it is `true`, `setTimeout` is throttled to ~1 s per tick and an in-page loop of 25 × 200 ms sleeps **times out the 45 s CDP budget**: never sleep in page JS — use `computer{action:"wait"}` between steps inside a `browser_batch` |
| The results list is virtualized **and** the tab is hidden | Only the **first ~7 job cards** hydrate at the first extraction. Scrolling from page JS (`window`, the container, `scrollIntoView`) does **not** hydrate more — **a real wheel scroll does** (`computer{scroll}` on the list): 7 → 13 → 22 of 25 on one page, 2026-09-21, the tab hidden; 7 → 16 and 9 → 18 after a click and a scroll, 2026-09-14 (#586). So: extract, `computer{scroll, down, 5}` over the list, `wait 3`, extract again — two or three times for 25 cards; and keep the searches narrow, the account's cadence is the same |
| **No click is needed to read a description** (settled 2026-12-18, #1241) | `/jobs/search/?currentJobId=<ID>` → `wait 5` → `get_page_text` returned the named ad's whole description with no click: **13 of 13** narrow (2026-11-01), **5 of 5** wide (2026-12-04), **5 of 5** narrow at 729 px (2026-12-18, each ad confirmed by its `/jobs/view/<id>` link, 4 849 to 13 240 characters). `/jobs/view/<ID>/` carries it too: **4 of 4** wide (2026-12-04), **1 of 1** narrow (2026-12-18, 5 564 characters). *Before 2026-12-04, in the card layout, the pane loaded only on a real click and the standalone ad page showed nothing; that reading no longer holds.* The real click stays the **fallback** of the card layout only, when the text comes back without *About the job*: `screenshot` → card's y-position → `computer{left_click}`. `element.click()` from JS never replaces it |
| `/jobs/search/` redirects to `/jobs/search-results/` (2026-12-04, #1408) | `location` and `sortBy` are **gone from the arrival URL**; `keywords`, `f_TPR` and `currentJobId` survive. The one list measured was centred on the profile's area, not on the requested place — one query, so not established. **The health check reports `locationKept`/`sortKept`; a dropped place is said in the run report, never absorbed** |
| `/jobs/search-results/?…` **opened directly** answers `/404/` (2026-12-18, #1241, #1408) | Never navigate to it. Enter by `/jobs/search/?…&currentJobId=<ID>`, which still redirects there and keeps the named ad |
| `fetch()` of `/jobs/view/...` or `/jobs-guest/jobs/api/...` | Returns HTTP **999** or an empty body. There is no API shortcut |
| `localStorage` is unavailable in the injected world | Silently no-ops. Accumulate results in the tool output, not in the page |
| Returning `location.href` (or anything carrying a query string or cookie) from `javascript_tool` | The whole result is replaced by `[BLOCKED: Cookie/query string data]`. **Never return URLs from page JS** — rebuild them from the job ID |
| Modal buttons ignore synthetic clicks | Same rule as the cards: `screenshot`, then a real `computer{left_click}` at the coordinates you read off it |
| Anything long returned from `javascript_tool`, alone or inside `browser_batch` | The result stops at **1 000 characters** and ends in a literal `[TRUNCATED]` — measured 2026-11-01, `shared/page-js-output-ceiling.md`. In a three-field snippet that leaves **750 characters** of description, and the JSON comes back unterminated. **Read a description with `get_page_text`; page JS returns what is short and structural** |

## Pace

Pace it like a human reading job ads: a few dozen page views, not hundreds. Do
not batch-open every result — the session gets throttled, and the throttle lands
on the user's real account, not on a scraper.

**One measured fact about cadence, denominator 1 (2026-12-18, #1241).** The 2nd ad, opened about **5 s** after the 1st, came
back as the GUEST page with the «Sign in to view more jobs» window: the session had been logged out. The read stopped with no
click, and the owner signed in again. Then, at about **18 s** between ads, **0 logouts on 5 reads**. One case does not say
why — an expired session, or an answer to the pace — so no cause is claimed. **Leave about 20 s between two ads**, and if the
guest page or a sign-in window appears, stop without clicking and tell the user: signing in is theirs alone.

## Building a search URL

`sortBy=R` is relevance; relevance decays fast, so the top ~7 results are the
useful ones — which is exactly what hydrates at the first extraction; a
real scroll over the list hydrates the rest (see the constraint table and
the #586 trap: five of eighteen new adverts of a 2026-09-14 sweep were in the
cards that only a scroll rendered).

```
https://www.linkedin.com/jobs/search/?keywords=<terms>&location=<place>&sortBy=R
   &distance=50          # miles around the location. This is a net, not the commute
                         # rule: it is measured from the search city as the crow flies,
                         # so it still returns unreachable ads. The commute filter in
                         # shared/scoring-rubric.md is what actually discards them.
   &f_TPR=r2592000       # posted within: r604800 = week, r2592000 = month,
                         # r7776000 = 3 months. Map from search.posted_within
   &f_WT=2               # remote only (1 = on-site, 3 = hybrid). Set when the
                         # query has remote_only: true
```

Quoting a keyword (`keywords="Laravel"`) matches it strictly — four results
instead of six hundred of noise. Unquoted keywords are matched very loosely (a
"PHP" search returns junior Python jobs), so **always sanity-check the titles**.

## The ad id and its URL

The id is `data-occludable-job-id` on the result card in the card layout, and
the list item's `componentkey` in the key layout, bare (`<ID>`) or prefixed
(`job-card-component-ref-<ID>`) (the health check returns it either way). In the ledger it is
recorded **prefixed**, as `linkedin:<ID>`. Rebuild the canonical URL from it:

```
https://www.linkedin.com/jobs/view/<ID>/
```

**Never scrape the URL out of the page** — see the constraint table: returning
anything with a query string from page JS blocks the whole result.

## Before extracting anything: is this search a zero?

**A LinkedIn zero is not an empty card list.** A search that matches nothing
renders **seven or eight real, live, unrelated ads** — browsing-history
recommendations — and nothing in the extracted text says they are not results.
Measured 2026-09-01 on `?keywords="Laravel"&location=Switzerland`:

| Signal | Value |
| :-- | --: |
| Page text says *No matching jobs found* | **true** |
| Page text says *Jobs you may be interested in* | **true** |
| `li[data-occludable-job-id]` matched | **8** |
| …of those, inside `.scaffold-layout__list` | **8** |

**Scoping the selector to the results container does not separate them** — on a
zero-result page the suggestion block is rendered *inside* it. Seven unrelated
ads were about to enter the ledger as new Laravel matches in Switzerland for a
query whose true answer is zero. Issue #46.

**First, scroll the list for real, then wait** (2026-12-14, #2417): take a
`screenshot`, then `computer{action:"scroll", coordinate:<a point over the result
list>, scroll_direction:"down", scroll_amount:5}`, then `computer{action:"wait",
duration:3}`. On a 99+ search the list carried **no** numeric key 4 s after
loading, and **26** after a real five-notch scroll and 3 s; the one-result
search carried its key without a scroll. Scrolling from page JS does not
hydrate (constraint table). **The check counts only after that wait.**

**So run this first — the health check — and act on it before mapping any
card.** It returns no URL (a path segment and two booleans, never
`location.href`), so it is never blocked:

```js
(()=>{const t=document.body.innerText;
 const ZERO=[/No matching jobs found/i,/Aucune offre correspondante/i,/No results found/i,/^\s*0\s+results?\b/m];
 const SUGG=[/Jobs you may be interested in/i,/Offres susceptibles de vous int/i];
 const cards=document.querySelectorAll('li[data-occludable-job-id]').length;
 const ids=[...new Set([...document.querySelectorAll('[componentkey]')]
   .map(e=>(/^(?:job-card-component-ref-)?(\d{9,11})$/.exec(e.getAttribute('componentkey')||'')||[])[1]).filter(Boolean))];
 const pane=new Set([...document.querySelectorAll('a[href*="currentJobId"]')]
   .map(a=>(/[?&]currentJobId=(\d+)/.exec(a.getAttribute('href')||'')||[])[1]).filter(Boolean)).size;
 const h=/^[ \t]*(\d[\d,.' ]*?)(\+?)[ \t]+(?:results?|résultats?)\b/im.exec(t);
 const header=h?h[1].replace(/\D/g,'')+h[2]:null;
 const q=new URLSearchParams(location.search), noResults=ZERO.some(r=>r.test(t))||header==='0';
 return JSON.stringify({
   noResults, suggestions: SUGG.some(r=>r.test(t)),
   knownLanguage: /\b(jobs?|results?|offres?|résultats?)\b/i.test(t),
   route: location.pathname.split('/')[2]||'',
   locationKept: q.has('location'), sortKept: q.has('sortBy'),
   header, cards, idCount: ids.length, paneIds: pane, ids: ids.slice(0,30),
   layout: noResults?'zero':cards>0?'cards':ids.length>0?'keys':'BROKEN'
 });})()
```

- **`layout: "BROKEN"` → stop this board and report it broken** — neither the
  card layout nor the key layout was found, and the page did not say it was a
  zero. **That includes a list header that states results (`header` not null
  and not `"0"`) while no key was counted after the scroll and the wait: it is
  never 0 results.** **Never record it as a search that returned nothing.** That is the
  state #1408 measured on the old check: 0 cards, read as an empty list.
  Report it through `board-request` (*an adapter that has stopped working*).
- **`noResults` true → the search is a genuine zero.** Report the zero and
  **discard every card and every id on the page**, whatever the count. On
  `/jobs/search-results/` the zero reads «No results found» with «0 results»
  in the list header (2026-12-14, #2417); both are in `ZERO`, and `header`
  `"0"` is a zero too.
- **`suggestions` true while `noResults` is false** → the page mixes both.
  Extract, and say in the run report that a suggestion block was present.
- **`knownLanguage` false** → *the guard could not read this interface
  language*. **Do not treat the extraction as verified**: say so, and let the
  user look. **A search that could not be checked is not a search that
  returned results** — the two strings above are the only ones measured, and
  the banner is localised.
- **`layout: "cards"`** → the card layout: *Extracting search results* below.
- **`layout: "keys"`** → the list served on 2026-12-14: *The key layout* below.
  The ids are the list items' `componentkey`, in either of its two measured
  forms: a bare number, or `job-card-component-ref-<ID>` (#2779). **`currentJobId` links
  are not list ids any more**: on 2026-12-14 the only ones on the page were in
  the detail pane, so a 99+ search read as one result. They are counted apart
  as `paneIds` and never enter `ids`. The run report says *"<idCount> keys of
  <header> stated"*; a 99+ list hydrates only what was scrolled.
- **`locationKept` false while the URL asked for a `location`** → LinkedIn
  dropped the place. Say it in the run report — *"LinkedIn ignored the location
  <place>; the list is LinkedIn's choice"* — and keep the commute filter of
  `shared/scoring-rubric.md` as the only geographic judge. **`sortKept` false**
  → the order is LinkedIn's, not `R`/`DD`: the *top ~7 are the useful ones*
  advice below does not hold, say so.

**Card count can never establish a zero on its own**, and the previous version
of this file said the selector *"does not reach"* the recommendations — true on
a page with results, false on a page without. That is the shape this repository
calls *measured in one condition, written as general*.

## Extracting search results

Returns no URLs, so it is never blocked:

```js
const N=/^(with verification|Viewed|Promoted|Easy Apply|Company review|You.{0,3}d be a top|Applied|Within the past|Actively reviewing|Be an early applicant|Response managed|.*works here|.*alum.*|Reposted)/i;
JSON.stringify([...document.querySelectorAll('li[data-occludable-job-id]')].map(li=>{
  const p=li.innerText.split('\n').map(s=>s.trim()).filter(Boolean); const t=p[0];
  return {i:li.getAttribute('data-occludable-job-id'), s:[t,...p.slice(1).filter(s=>{
    // The verification badge FOLLOWS the title on its line — it never starts it,
    // so N's ^-anchored `with verification` alternative never fires. Strip the
    // suffix, then compare to the title.
    const b=s.replace(/\s+with verification$/i,'').trim();
    return b!==t&&s!==t&&!N.test(s);
  })].join(' · ')};
}).filter(c=>c.s.length>3))
```

An `Applied` marker on a card means the user **already applied** — record it as
such instead of proposing it again.

### Traps found on re-verification, 2026-08-28

**The number in the page title is the messaging badge, not the result count.**
`(25) developer Jobs in Switzerland | LinkedIn` on a search reporting **2 259
results**, and `(25) "Laravel" Jobs in Lausanne | LinkedIn` on a search
reporting **2** — the same `(25)` both times, because it counts unread messages.
Read the count from the list header (`… results`), never from `document.title`.

**The left column continues past the results.** Below the last card sit *"Are
these results helpful?"*, *"Expand your search"* and **"Top job picks for you"**
— recommendations built from the profile, not results for this query. The
selector above is scoped to `li[data-occludable-job-id]`, and **on a page that
has results it does not reach them; keep it that way.** A looser selector
silently mixes recommendations into the sweep, attributed to a search they
never matched.

**On a zero-result page it does reach them**, which is the whole of issue #46
and why the guard above runs first. This trap and that one are the same block
of ads seen from two pages, and only one of the two pages was measured when
this paragraph was written.

**`document.hidden === true` is the normal case, not a guarantee — and the
click rule follows from it.** Observed once, on 2026-08-28, while the user had
the Chrome window in the foreground: `document.hidden` was `false`, and the
description pane **rendered on plain navigation, with no click at all**. The
moment the window went back to the background, `hidden` returned to `true` and
the pane stayed empty — verified after 6 s and again after a further 8 s, so it
is a block and not slowness.

So the constraint table is right about what to *do* (screenshot, then a real
click), and the reason is narrower than it reads: **LinkedIn defers rendering
the detail pane while the tab is hidden.** Do not build on the foreground
behaviour — it depends on where the user's attention is, which the plugin does
not control and must never assume.

*Requalified 2026-12-18 (#1241): on that day a window hidden by the owner
still reported `hidden=false` to the driven page, and the description came back
whole. What the extension's page reports is not where the user's attention is,
in either direction; the route no longer depends on it (see the constraint table).*

## The key layout (2026-12-14, #2417)

*On 2026-12-04 (#1408) the list's ids were read from its `currentJobId` links.
On 2026-12-14 those links were in the detail pane only, and the list item became
`div[role=button][componentkey=<id>]`, whose text starts with the title. The
check no longer reads ids from links: a page with links and no key is
`BROKEN`.*

*Requalified 2026-12-23 (#2779): the key has two forms. A bare number
(`div[role=button][componentkey=<ID>]`, the form the 14.12 check was written on)
and `job-card-component-ref-<ID>`, which the owner's scan of 2026-12-14 09:57Z
read on all 25 list items of a 99+ search, and the scan of 16.12 named again.
The check accepted only the first, on `div[role=button]` only, so from 14.12 to
23.12 every scan that met the second read `BROKEN`, reported `method_stale` and
fell back on clicking each card. The check now reads both forms, on any element;
`auto-component-<uuid>` keys are still not ids.*

The list's ids come from the health check (`ids`, at most 30 returned;
`idCount` is the whole), read after the scroll and the wait above. **No card text is read in this layout** — no selector
for it was measured — so each ad is read by its own URL:

```
https://www.linkedin.com/jobs/view/<ID>/        navigate -> computer{wait:5} -> get_page_text
```

measured 4 of 4 on 2026-12-04 (the `currentJobId` route below, 5 of 5 the same
evening). The ad's title is the page's title, which named the ad on every one of
them; `get_page_text` carries the description under the heading *About the job*
(4 300, 5 767, 3 175 and 6 324 characters).

**Pace:** one page view per ad. Read the first **10** ids of a search and say in
the run report *"10 of <idCount> ids read"* — a cap that is said is a choice, a
cap that is not is a silent loss.

**The contract, on the first ad of every sweep (#1398):** the title is not empty
**and** the text holds *About the job* (or *À propos de l'offre d'emploi*) with
something after it. **If either fails, stop the board and report it broken**
exactly as for `layout: "BROKEN"` — one empty ad is the whole route failing,
not an ad without a description.

## Extracting one job description

### First route, measured 2026-11-01 — no click at all

Navigate to the search URL that NAMES the ad, then read the page as text:

```
https://www.linkedin.com/jobs/search/?currentJobId=<ID>&keywords=<quoted term>&location=<place>&f_TPR=r604800&sortBy=DD

navigate  ->  computer{wait:5}  ->  get_page_text
```

**13 ads of 13 returned their whole description this way** — each the ad named
in the URL, judged by its text; source element `<article>`; several thousand
characters on the longest. `#job-details` was populated (5 326 characters on
the first ad tested).

**And the bound is the half that matters.** One account, one session, **one
window in the FOREGROUND**, viewport 602 x 337 — so LinkedIn served its
single-column layout and `currentJobId` opened a detail view instead of a
two-pane list. The viewport was not chosen; it is how the window opened.

> **This is the 2026-08-28 trap above, measured 13 times with a URL shape that
> names its ad — not a new fact about LinkedIn.** *That trap already records
> the pane rendering on plain navigation, with no click, while
> `document.hidden` was `false`.* **What is new is the count, the URL shape,
> and that `get_page_text` carries the whole description where page JS cannot.**

**Settled since (#1241):** the wide two-pane layout, 5 of 5 (2026-12-04); a
narrow window at 729 px, 5 of 5 (2026-12-18); `/jobs/view/<ID>/` in both
widths; and a window the owner hid behind another one, whose tab still reported
itself visible and returned the whole description (2026-12-18). The page driven
by the extension never presented the «hidden» case during a read. This route is
the first one; the constraint table says what replaces it.

### Fallback — a real click, the card layout only

**In the id layout these selectors match nothing (2026-12-04, #1408), nor in the key layout (2026-12-14, #2417): `t` and
`m` come back as two empty strings, which is a broken route, not an ad without
a title.** Use `/jobs/view/<ID>/` there. In the card layout, when
`#job-details` comes back empty, do what the constraint table says:
`screenshot`, read the card's y-position, `computer{left_click}` at those
coordinates, then `computer{wait:4}`. Then read the two short fields from page
JS, and the description with `get_page_text`:

```js
const q=s=>(document.querySelector(s)?.innerText||'').replace(/\s+/g,' ').trim();
JSON.stringify({
  t:q('.job-details-jobs-unified-top-card__job-title').slice(0,90),
  m:q('.job-details-jobs-unified-top-card__primary-description-container').slice(0,140)
})
```

**Confirm `t` matches the ad you meant to open** — the list re-orders between
visits, so the card at a given y-coordinate is not stable across navigations.

**The third field was `d:q('#job-details').slice(0,1500)` and it is removed
here, not shortened:** with `t` and `m` filled, the 1 000-character ceiling of
`javascript_tool` returns **750 characters** of that description and leaves the
JSON unterminated, with nothing in the output saying the field was amputated
(`shared/page-js-output-ceiling.md`). A bound that cannot be delivered is worse
than no field.

Several clicks on the same search page chain nicely in one `browser_batch`
(click → wait → extract, repeated): one screenshot, then 3–6 descriptions.

## Easy Apply — established 2026-08-26, NOT re-verified since

Everything from here to the end of the file dates from **2026-08-26** and was
**deliberately left out of the 2026-08-28 re-verification**: exercising it means
driving a real application form on the user's real account, on an ad they may
not want to send. It is the oldest standing claim in this file, and
`bin/adapter-age.sh` reports the file by this date because of it.

Treat these sections as the most likely to have rotted, and re-verify them the
next time an Easy Apply is run for real.

## The Easy Apply modal may be invisible to the accessibility tree

LinkedIn has been migrating Easy Apply to an SDUI flow (the job link carries
`openSDUIApplyFlow=true`, and the modal footer reads *Application powered by
Workable*). In that flow `read_page` and `find` return the underlying job page
and report **no modal at all**, even though it is plainly on screen.

Do **not** conclude the modal failed to open. Take a `screenshot`, confirm it
visually, and drive the whole flow by coordinates: `computer{left_click}` on
fields, `computer{type}` for text, `cmd+a` then `Delete` to clear a field before
retyping. `form_input` needs a `ref` and is unusable there; so is `file_upload`.

Scrolling in that flow needs care too: the modal has its own scroll container,
and a `scroll` aimed at its upper half often scrolls the page *behind* it. Aim
low inside the modal, near its footer, and confirm on the next screenshot that
the modal content actually moved.

## Click *Easy Apply* exactly once

The button stays visible while the page is still loading, and a second click
lands *behind* the modal the first one opened — which LinkedIn reads as
dismissing it, raising a *Save this application? / Discard / Save* prompt. If
that appears, close it with its **X**: *Discard* throws the application away and
*Save* closes the modal.

## Never click a file input or an "Upload" button

It opens a native file picker that cannot be seen or controlled, and the session
hangs. Use `read_page` or `find` to get the input's `ref`, then `file_upload`
with an absolute path.

When there is no `ref` — the SDUI flow above — **this is a dead end by design,
not a failure to route around**. Hand it to the user: open the folder so the
file is one click away, name the exact button and the exact filename, and ask
them not to advance the form until you resume.

## The poster of a card is not the employer its description names (#596, 2026-09-21)

A card's poster can be an intermediary republishing another company's ad
**with the location and the mode rewritten**. Measured 2026-09-16 and
re-read 2026-09-21: `linkedin:4466567518`, poster **Torentify**,
«Netherlands (Remote)», the description naming Exact Software and «Work
Location: Delft — Remote»; `exact.com/careers/vacancies` lists 20 openings
and exactly one PHP role — **«PHP Software Engineer (Ipoh)», Malaysia,
hybrid**, whose requirements block is the card's word for word. The same
poster published two more «Switzerland (Remote)» ads for two other companies
within 24 h, all three under one template (`## About the Company / ## About
the Role`).

**So:** the employer's own careers page is the witness, and the check is on
the **place and the mode**, not on the role's existence — `cover-letter`
step 1a. Three employers in a day under one template is a repost farm:
propose `search.blocklist` (job-scan § filter), the candidate decides. A
rewritten location passes the commute filter and the right-to-work question
with no signal at all, which is what makes this trap worth its lines.

## Never trigger a native dialog

`alert`, `confirm`, `prompt` and browser modals block every subsequent command
and kill the session. If one appears by accident, tell the user it must be
dismissed by hand in their browser.

### Trap found on re-verification, 2026-09-21 (#586): a real scroll hydrates, page-JS scrolling does not

The constraint table said «scrolling the list does not hydrate more» — measured
2026-08-28 with page-JS scrolls (`window.scrollBy`, the container's
`scrollTop`, `scrollIntoView`). A reporter saw 16/25 and 18/25 hydrated on
2026-09-14 after a **real** click on a card followed by a `computer{scroll}`,
the gestures not separated. Separated on 2026-09-21 (09:2x UTC, the
candidate's own Chrome through the extension, one search `"Solutions
Architect"` Lausanne, 26 results, 25 cards in the DOM, `document.hidden` true
at the start):

```
first extraction (navigate + wait 5)                 7 / 25 hydrated   hidden: true
computer{scroll, down, 5, (640,400)} + wait 3        13 / 25            hidden: true   ← the scroll alone
computer{left_click} on a card + wait 4              13 / 25            hidden: false  ← the click adds nothing (it brings the window forward)
computer{scroll, down, 5} again + wait 3             22 / 25            hidden: false
```

**The wheel event is what hydrates, not the click and not the tab's
visibility** — a hidden tab hydrated 7 → 13 on the first scroll. Page-JS
scrolls fire no wheel event, which is why the 2026-08-28 line held for
them and did not generalise. Three pages, two days, one account (2026-09-14:
2 pages, click + scroll; 2026-09-21: 1 page, the gestures apart). The
constraint row and the search advice above are rewritten accordingly; the
pace rule is untouched — the extra cards are on a page already loaded.

## Refused in writing by the publisher

The publisher refuses automated access in its User Agreement, «Effective on November 3, 2025», § 8.2 «Don'ts»
(«You agree that you will not:»):

> «2. Develop, support or use software, devices, scripts, robots or any other means or processes (such as crawlers, browser plugins and add-ons or any other technology) to scrape or copy the Services, including profiles and other data from the Services;»

> «13. Use bots or other unauthorized automated methods to access the Services, add or download contacts, send or redirect messages, create, comment on, like, share, or re-share posts, or otherwise drive inauthentic engagement;»

The same list also forbids, in item 3, to «Override any security feature or bypass or circumvent any access controls
or use limits of the Services (such as search results, profiles, or videos)». Item 4 forbids copying, using,
displaying or distributing information obtained from the Services without the consent of its owner. Item 11 forbids
selling or otherwise monetizing the Services «or related data» without LinkedIn's consent.

<https://www.linkedin.com/legal/user-agreement>, read 2026-12-16 from a copy **downloaded by the owner** that day in
their own browser: a 16-page PDF of page images, read locally by character recognition. Our client may not fetch the
page itself: `robots.txt` gives `Claude-User` `Disallow: /`. The numbering of items 7 to 19 was checked on the page image.
Nothing was requested from `linkedin.com` to read it.

Scope: the whole of LinkedIn's Services, the job search included. A tab that Claude drives in the user's own session
uses a browser plugin, which item 2 names. The reading is not strained: this is `forbids-automation`.

**Off by default.** Until the user writes `boards.linkedin.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), no tab is opened on LinkedIn, and the scan report names it as not read, with the clause. With
the line it is read as before, in the user's own browser and in the user's name. The refusal stands either way.
