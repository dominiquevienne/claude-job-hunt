# Board measurement — About SVG — Job Vacancies (`aboutsvg.com`, Saint Vincent and the Grenadines): the jobs page of a business directory — `/jobs` served to the declared client (756 KB) with the ads embedded in the markup (about 17, listed by employer `/business/<slug>`: ACADO SVG, LiAT Air, Coreas Hazells, the Mustique Company, the Community College; deadlines from February to September 30, 2026), rules open; no count stated THEN — **SHIPPED 2026-11-04 as `aboutsvg.py` (#733) against a route this line does not describe: the site was rebuilt, the page is now a 15 KB shell, and the ads come from `api-next.aboutsvg.com` (PocketBase, `postType=job` SINGULAR) with TWO agreeing counts of 187**

<!-- verified: 2026-11-04 -->

<!-- hosts: aboutsvg.com, api-next.aboutsvg.com -->
<!-- script: aboutsvg.py -->
<!-- countries: VC -->
<!-- terms-read: none-found · https://aboutsvg.com/ · 2026-12-10 -->
<!-- content: measured · **the site was REBUILT: `/jobs` is now a 15 074 B Vite+TanStack shell with 437 characters of visible text and ZERO occurrence of `/business/`, `ACADO`, `LiAT` or `HOW TO APPLY`. The data lives on a SECOND host — the bundle declares `https://api-next.aboutsvg.com`, whose robots.txt is 404 (`absent`, `certain: True`) and whose `/api/health` answers 200 — as a PocketBase collection `posts` filtered on `postType='job'` (SINGULAR; the interface section is `jobs`). TWO witnesses agree at 187: the chrome the site writes itself and the API's `totalItems`, and `event` 63/63 and `deal` 5/5 agree too. Exercised: 187 of 187 emitted, exit 0, complete** · 2026-11-04 -->
<!-- witness: the site's own chrome count AND the API's `totalItems`, compared to each other — both 187, and `event`/`deal` agree; `menu` (274 vs 40) and `outage` (5 vs 0) diverge and are NOT this board's object, declared unresolved · 2026-11-04 -->
<!-- content: measured · **`/jobs` (200, 755 823 B, md5 f288cf000b68 / 2fe94c9bb1e3 — a rendered element moves) is a Vite-built page whose served markup carries the ads themselves — title, employer link `/business/<slug>` (ACADO SVG 11 links, LiAT Air 8, Coreas Hazells 5, Mustique Company 4…), the ad's text as markdown («## HOW TO APPLY Send your resume…»), dates (September 30, May 31, May 29, April 12 … February 2, 2026 — 17 distinct entries, each twice in the markup); no count stated, no JobPosting, no pager; `_robots.allowed('aboutsvg.com', '/jobs')` → open, certain** · 2026-09-18 -->
<!-- witness: none — no count stated; 17 dated entries counted in the markup, not stated by the site · 2026-09-18 -->

**Found by the Saint Vincent and the Grenadines search of #616 (a country
never searched), measured 2026-09-18 07:55–08:01 UTC by the declared client, the
guard on the exact path first, `bin/fetch-body.py`, two reads.** The method
is written on #616: two searches naming the Government, the Service
Commissions Department and the private boards, no composed host names. *A
measurement, not an adapter.*

```
_robots.allowed('aboutsvg.com', '/jobs')   open
GET https://aboutsvg.com/jobs   200 ×2 — the ads in the markup, by employer
```

The adapter's first line: the embedded list (its shape — a JSON island or rendered blocks — to read), the ad's text with its application address scrubbed (the ads carry «Send your resume …» addresses), the deadline as the ad's date; whether the page is the whole inventory or the latest.

## 2026-11-04 — #733 SHIPPED as `aboutsvg.py`, 187 of 187, and the premise above was 47 days old

**THE SITE WAS REBUILT UNDER THE MEASUREMENT ABOVE, AND THAT MEASUREMENT IS KEPT
RATHER THAN REWRITTEN** (a correction cites what it corrects). What it recorded
on 2026-09-18 was true then and is false now:

| the `content:` line above | measured 2026-11-04 11:52 UTC |
| :-- | --: |
| `/jobs` → **755 823 B**, ads in the served markup | **15 074 B**, **437 characters** of visible text |
| `/business/<slug>`, `ACADO SVG`, `LiAT Air`, `HOW TO APPLY` | **0 occurrence of each** |
| «&nbsp;no count stated&nbsp;» | **two counts stated, and they agree** |

It is now a Vite + TanStack Router **shell**. *The two md5 differing at identical
size remain the «rendered element that moves» the September note already had —
not an unstable board.*

**THE DATA MOVED TO A SECOND HOST, which is where the guard goes.** The bundle
`/assets/index-c9kot8E3.js` (608 635 B) declares
``Wx=`https://api-next.aboutsvg.com` ``. §3 bis: `robots.txt` binds a HOST and
not a brand, so reading one host's verdict as the other's is a false closure.
Measured per host, not inferred from one:

```
aboutsvg.com          robots.txt 200, 1 248 B, NO User-agent / Disallow / Allow anywhere
                      -> state: unrecognised, certain: FALSE, open (policy on an absence)
api-next.aboutsvg.com robots.txt 404 -> state: absent, certain: TRUE  (a 404 is KNOWLEDGE)
                      /api/health 200 {"message": "API is healthy."}
NEITHER host writes a `Crawl-delay`, so the rate is OURS — and a silent rules
file does not say there is no threshold, only that it will not say where it is;
the single way to learn that would be to cross it. `Pace(host, own=1.0)`.
GET https://api-next.aboutsvg.com/api/collections/posts/records
    ?filter=(postType='job')&expand=business&sort=-postDate&perPage=50&page=N
```

**AND `postType` IS `job`, SINGULAR, WHERE THE INTERFACE SECTION IS `jobs`.** The
bundle's section table is `{food:food, jobs:jobs, events:events, deals:deals,
business:businesses, outage:outages}`; the records discriminate elsewhere.
Composing the plural returns nothing and nothing says why.

**THREE CANDIDATE ROUTES WERE REFUTED, not abandoned:**
`/api/browse?section=jobs&page=1` → `404 {"message": "The requested resource
wasn't found."}`, the same by **POST** → `404`, and
`/api/collections/listings/records` → `404 {"message": "Missing collection
context."}`. The collection id `pbc_1125843985` was **extracted from an image URL
in the page**, never guessed, and it is what named `posts`.

### Two witnesses, and they are compared to each other

| | |
| :-- | --: |
| the chrome of `/jobs`, which the site writes itself | **187** |
| `totalItems` from the API for `postType='job'` | **187** |

Agreement holds on three comparable sections out of three — `job` 187/187,
`event` 63/63, `deal` 5/5. **`menu` (274 against 40) and `outage` (5 against 0)
diverge and are NOT this card's object: declared unresolved rather than
explained.**

**AND READING THE CHROME COST A CORRECTION OF THE AUTHOR'S OWN MAKING.** It reads
«&nbsp;Food & menus 274 Jobs 187 Events 63…&nbsp;» — `<label> <count>` — and was
first read as «&nbsp;274 Jobs&nbsp;»: a number attached to the WRONG label, 274
being the menu count. `site_witness()` therefore asserts its label matched
**exactly once** and refuses to choose among several; a motif that merely finds
digits near «Jobs» reproduces that fault in silence.

### What a record carries, measured on the WHOLE run and not on page 1

Exercised: `aboutsvg.py jobs` → **187 of 187 emitted, exit 0, «complete»**, both
witnesses at 187, 4 pages, 40 distinct employers.

```
title 148/187 · posted 125/187 · description 159/187 · company 145/187
location_text 108/187 · source_stated 3/187 · status `approved` 187/187
```

**Page 1 is sorted `-postDate`, so it holds the freshest and most complete
records — there `title` and `postDate` were 50/50.** Taking that for the board's
shape is the trap §4 spends its length on, and the first draft of the adapter's
docstring did exactly that; the final line now reports the rates **for the run
that happened**, since a fill rate is a property of a corpus.

**EXPURGATION IS AN OBLIGATION HERE: 45 of 50 advertisements carry an e-mail and
10 of 50 a `+1 784` number.** Over the full run, contacts left 113 of 187
descriptions, **0 e-mail and 0 `+1 784` survive anywhere in the output**, 177
e-mail markers and 19 telephone markers are placed, and `withheld_fields` never
contradicts the body it describes (0 inconsistencies on 187) — a board that is
merely poor must not read like a board we censored.

`skills` is a list of **identifiers and not names**, so it is not emitted.

**THE HUMAN ADDRESS IS REASONED FROM A CLOSED LIST AND SAYS SO.** The bundle
declares the route ``/$kind/$id`` and a closed list of five kinds — `post`,
`product`, `business`, `outage`, `person` — of which `post` is the only one that
fits a record of `posts`. So an advertisement reads at
`https://aboutsvg.com/post/<id>`. **A status code cannot confirm it**: a
single-page app serves its shell for any path, so a `200` on a composed path
proves nothing. Reasoned, and declared as reasoned.
