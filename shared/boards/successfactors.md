# Board adapter — SAP SuccessFactors

<!-- hosts: per-tenant -->
<!-- script: successfactors.py -->
<!-- verified: 2026-09-11 -->
<!-- countries: * -->
<!-- terms-read: none-found · https://jobs.bcv.ch/ · 2026-12-13 -->

An ATS, not a board: one employer per host, no search across employers.
Employers front it with a vanity domain of their own (`jobs.<employer>.ch`,
`www.carrieres-<employer>.com`), so **the host tells you nothing and the path
tells you everything.**

Read by `skills/job-scan/scripts/successfactors.py`.

**Verified 2026-08-28** against `jobs.bcv.ch` (36 postings, read in full), with
the refusal paths cross-checked on `www.carrieres-rolex.com`.

## Two routes, and the rules file chooses — #202, 2026-09-11

**`/services/`, the JSON service and until today this adapter's only route, is
refused by 3 tenants of 3** — `Disallow: /services/` to `User-agent: *` on
`jobs.fr.ch`, `jobs.bcv.ch` and `jobs.sicpa.com`, measured with
`_robots.allowed()` path by path on 2026-09-11 11:35 UTC:

| host | `/services/recruiting/v1/jobs` | `/search/` | `/job/…` |
| :-- | :-- | :-- | :-- |
| `jobs.fr.ch` | **False** (`/services/`) | True | True |
| `jobs.bcv.ch` | **False** (`/services/`) | True | True |
| `jobs.sicpa.com` | **False** (`/services/`) | True | True |

*Three tenants of the three configured in one workspace — not a property of
the platform proved, and not an isolated case either.* Every one of them
answered `list` with exit 7 and zero rows, **a zero indistinguishable from an
employer with nothing open**, and the État de Fribourg publishes 133 vacancies.

**So the adapter now has a second route, and the rules file picks between
them, path by path** — `route_for()`, and the chosen route is printed on every
run:

```
api    /services/ permitted                 → POST the JSON service, as before
html   /services/ refused, /search/ + /job/ permitted
                                            → GET /search/?q=&startrow=N   the job tiles
                                              GET /job/<slug>/<id>/        one JobPosting (microdata)
none   every route refused                  → exit 7 · rules unreadable → exit 8
```

**A third markup, read on 2026-12-10** (#2219, #2220): `jobs.novascotia.ca` and `jobpostings.alberta.ca` serve their vacancies as
table rows. The list gives the place, the posting date and the total («Results 1 – 25 of 86»). **The closing date is only on the
advert's page**, so `--with-description` reads it and sets aside what is closed. The line «Closing Date:» of the text comes
before `validThrough`, which is the day after on both, and 2028-01-01 on an advert «Posted Until Filled».

**And the HTML route returns THREE states, not two** — this is the point that
decides the value of the fix:

| what `/search/` served | what `list` says | exit |
| :-- | :-- | :-- |
| `n` tiles | `n` cards, and «`n` emitted, page states `N`» | 0 |
| **no tile, no stated total** | **INDETERMINATE — a tenant that sends a shell, or a markup we have not met: read the page and say which** | **6** |
| the same, on a tenant of `BROWSER_ONLY` | **NOT READ — the host answered, and its list exists only in a browser; the line gives the address to open there** | **9** |
| no tile, the page states «0 offres» | a real zero | 0 |

**Both were exit 8 until #2103 (2026-12-11)**, which `checked_run.py` reads as «the rules could not be read» and files as
`server_down`: `jobs.bcv.ch` was reported down on every sweep while it answered 200. Exit 8 is now the unreadable rules only.

**Measured 2026-09-11 11:39–11:40 UTC, the same invocation on the three (exit codes of that day):**

```
list --host jobs.fr.ch    --pages 6   exit 0   133 emitted, page states 133; 133 tiles on 6 pages (25+25+25+25+25+8), 0 repeated
list --host jobs.bcv.ch   --pages 3   exit 8   /search/ returned no job tile — INDETERMINATE
list --host jobs.sicpa.com --pages 3  exit 8   /search/ returned no job tile — INDETERMINATE
```

*Before, at 11:35 UTC on `main` 5ffd40b: all three exit 7, zero rows.*
`--with-description` on `jobs.fr.ch` reads each vacancy's `JobPosting`
**microdata** (no JSON-LD on this platform): 25 of 25 with a description and
a `datePosted`, one request per vacancy.

**Two traps the first run fell into, both now in the pattern's comment:** a
tenant's brand sub-site prefixes the vacancy path — `/Police_Cantonale/job/…`,
2 tiles of 25 on page 3, so a pattern anchored on `/job/` read 23 of the 25
the page itself declared (`data-record-returned="25"`); and the label span
beside each field carries `aria-describedby="…-section-city-value"`, so a
pattern without the `id="` anchor read «Ville» as the city.

### «Rendered entirely client-side» was measured on one tenant and written as the platform

v1.9.0 recorded, and this card repeated, that `/search/` *is rendered entirely
client-side and lists nothing to a plain fetch*. **That is a property of the
TENANT, dated** — `jobs.bcv.ch` serves a 66 kB shell with 0 `/job/` links
(2026-09-09, and again 2026-09-11); `jobs.sicpa.com` the same (2026-09-11);
`jobs.fr.ch` serves 25 tiles a page and states «133 offres» (378 kB,
2026-09-11). *The sentence was true where it was measured and served as the
reason for having only the route that is refused.* `shared/ats-open-check.md`
carried the same sentence and is corrected with this card.

The JSON service, where its path is permitted, remains the better route: it
answers unauthenticated, with no key, no cookie and **no browser**.

### The browser route for `jobs.bcv.ch`, and what it does NOT generalise to — #925

**Measured 2026-10-05 in a real browser, no login, no cookie typed, no challenge met.**
Guard taken on the exact host first: `jobs.bcv.ch` `/search/` and `/job/` are permitted,
`/services/` refused — and `jobs.bcv.ch` is not `bcv.ch`, which resolves to `www.bcv.ch`
and says nothing about this host.

**The route, in the rendered page:**

```
GET /search/?q=&locale=fr_FR          in a browser
a[href*="/job/"]                      -> one link per vacancy
/job/<slug>/(\d+)(?:-xx_XX)?/?$        -> the requisition id
deduplicate by id                     -> a tenant may link each ad twice
```

| re-measured | 2026-09-28 (the report) | **2026-10-05** |
| :-- | :-- | :-- |
| stated total, `q=` empty | 34 | **31** |
| `a[href*="/job/"]` on the rendered page | **0** | **10** — one per tile, ids matching the text |
| `&startrow=10` | repeats page 1 | **repeats page 1** — identical 10 ids, 0 new, still «1 à 10 sur 31 résultats» |
| `q=IT` / `q=informatique` | 6 / 9, union 12 | **6 / 8, union 12 distinct**, every IT-domain id covered |

**Two corrections to the report, and the first changes the route.** The tiles **are**
`/job/` links in the rendered page — 10 of 10, immediately, stable from t=0 to t=12.5 s, so
it is not a late-attachment artefact. *«&nbsp;A link extractor concludes zero on a page of 34
posts&nbsp;» was true when measured and is not true now.* And the report's four-field text
regex **loses the first tile**: 9 of 10 unfiltered, 7 of 8 on `q=informatique` — measured
twice, both times short by exactly one. **So read the links, not the text**; the two methods
agree id for id where both work, which is what makes either trustworthy.

**The browser is still required here, and that is a separate fact from the links.** The
server sends a 66 kB shell with **0** `/job/` links to a plain client (2026-10-05), which is
why `list --host jobs.bcv.ch` lists nothing and exits 9. **Rendered ≠ served**, and only the second is
the adapter's business.

**The shell was measured again on 2026-12-11** (06:14:39Z, as Claude-User): HTTP 200, 66 530 bytes, 0 `/job/` links.

**The browser route was measured again the same day** (17:31:32Z, one tab, the list alone, no form, no click): the list
shows without a login and without a challenge. The page states **«1 à 10 sur 39 résultats»** and carries **10 `/job/` links, 10
distinct ids**, read five seconds after loading. So the links are still the thing to read, and one page is **10 of 39**.

**How to read it in a scan.** `checked_run.py tab successfactors` first; then `https://jobs.bcv.ch/search/?q=<word>&locale=fr_FR`,
one word of the user's search at a time, in one tab; read `a[href*="/job/"]`, deduplicate by id, and report «n read of N stated».
`&startrow=` repeated page 1 on 2026-10-05, so a word that states more than 10 is read in part: say so, or narrow the word.
Open no `/services/` address: the rules refuse it. Stop if a challenge shows.

**This employer's terms were read** on 2026-12-11: the page links «Conditions d'utilisation» to
`https://performancemanager5.successfactors.eu/doc/custom/BCV/Disclaimer+site+RH+publie.docx`. Our tools may not fetch it (that
host's `robots.txt` says `Disallow: /` to everyone), so the user opened it in their own browser and gave us the text.

- **The clause:** «Sauf accord écrit de la BCV, l'utilisation sous quelque forme que ce soit de ce Site à des fins publiques ou
  commerciales est interdite.» It also forbids framing the site and inline links to it without written consent.
- **The reading:** `personal-use`. Nothing names robots, scraping, extraction or automatic means, and no sum of money is set. One
  person's own job search is neither public nor commercial. Keep what is read on the user's machine and publish none of it.
- **It is BCV's, not the platform's.** Each SuccessFactors employer has its own terms, so this result is not in this card's header.

**The platform's own terms: none found (2026-12-13, #2273), and that is the header's result.** As for iCIMS (#2379), the header
speaks for the hosts SAP runs, and each employer's own domain keeps its own terms. Searched at 12:51:44–45Z, one request
each: the two hosted careers pages this card names. Neither links any SAP text.
- `jobs.bcv.ch` links only BCV's «Conditions d'utilisation», above.
- `jobs.sicpa.com` links SICPA's privacy policy, and LinkedIn's User Agreement under «Terms and Conditions». Not SAP's.

**SICPA's terms (`jobs.sicpa.com`, exercised by this card): LinkedIn's User Agreement, which forbids automated access
(read 2026-12-16, #2273).** The employer itself names, as its «Terms and Conditions», `https://www.linkedin.com/legal/user-agreement`.
Our client may not fetch it (`www.linkedin.com/robots.txt` gives `Claude-User` `Disallow: /`). The text was downloaded by
the owner on 2026-12-16 and read locally: version «Effective on November 3, 2025», § 8.2 «Don'ts», item 2:

> «Develop, support or use software, devices, scripts, robots or any other means or processes (such as crawlers, browser plugins and add-ons or any other technology) to scrape or copy the Services, including profiles and other data from the Services;»

The clause speaks of «the Services», LinkedIn's own, and not of `jobs.sicpa.com`. SICPA links no other text. Read
prudently, SICPA's only designated terms forbid automated access, and nothing more permissive stands beside them, so
**SICPA falls under Q46: off by default, and the user may go past it for this employer.** This card has no switch per
employer yet: a tenant is read only when the user lists its host in `employers:`, and nothing today asks first. That
gate is not built (#2273). The same quote and its scope are on
`linkedin.md`, «Refused in writing by the publisher». The platform header above is unchanged: SAP's own hosts link no
terms.

SAP's own hosts here serve assets (`rmkcdn.successfactors.com`) and documents (`performancemanager5.successfactors.eu`, closed
to everyone by its `robots.txt`). No SAP address was composed. **Each employer's terms are read on its own domain before its
first list**, as BCV's were (`personal-use`, 2026-12-11).

**And the template predicts the ROUTE, not the PARSING.** Re-measured on
`jobs.sicpa.com` the same day: `/search/` in a browser carries **40** `/job/` links for
**20 distinct** ids — so each ad is linked twice there and once on BCV, and an extractor
that does not deduplicate doubles its count. Its hrefs end `/job/<slug>/1393513233/` — a
trailing slash, **no locale suffix**, a 10-digit id against BCV's 5 — and it carries **no
tile text at all**: «&nbsp;Identifiant de la demande&nbsp;» is absent, so BCV's text regex
returns nothing there. *One pattern does hold on both shapes, and it is the one written
above; it was checked against both before being put here.*

**So: «&nbsp;browser + `/search/` + links&nbsp;» is the route for a client-side tenant. The id
pattern and the tile-text form are NOT platform properties, and this card does not claim
them as any.**


```
POST https://<host>/services/recruiting/v1/jobs
{"locale": "fr_FR", "pageNumber": 0, "keywords": "analyste"}
```

It was found by watching what the page actually requests, after five guessed
endpoint shapes had all returned 404 or 302. The field names came from the
widget's own bundle: `locale`, `pageNumber`, `keywords`, `location`, `sortBy`,
`facetFilters`, `brand`, `categoryId`. **`keyword` singular is silently
ignored** — it returns the unfiltered board, which is how the first attempt
concluded the parameters did nothing.

- `pageNumber` is **0-indexed**, **10 postings per page**, fixed. `limit` and
  `offset` are ignored. Past the last page the service returns zero rows and no
  error.
- `totalJobs` is reliable and is what the script reports against.


## The classic format, `career0NN.successfactors.eu/career?company=`: no route (#2761, 2026-12-23)

SAP's **classic** Recruiting pages live on a host shared by a whole data centre, the customer in a
parameter: `https://career012.successfactors.eu/career?career_ns=job_listing&company=banquepict&career_job_req_id=125604`
(a Banque Pictet ad found on HiringCafe, 22.12.2026). `career_ns=job_search` would be the list.

| Measure (#2761) | Result |
| :-- | :-- |
| 1. Rules of `career012.successfactors.eu`, read 2026-12-23 11:33:50Z (`_robots`, HTTP 200, 59 bytes, `server: Successfactors`) | `User-agent: *` · `Disallow: /` · `Disallow: /*company` · `Allow: /login`. `allowed()` refuses `/career?company=…` (rule `/*company`) and `/` to every agent, `certain: True`. No `Crawl-delay` |
| 2. Terms of the host | **Not read**: its root is refused too, and no SAP address is composed. As above, the terms that count are each employer's, on its own domain |
| 3. What `job_listing` / `job_search` serve | **Not measured**: it would cross a written `Disallow` aimed at everyone (borne 1 of the browser route too) |
| 4. A site in the RMK format for the same employer | **Not established** for Pictet: no `jobs.<employer>` host was seen on a real ad. SICPA has both: its classic hop redirects to `jobs.sicpa.com` (2026-09-02) |

**So the classic format is `route: none` for this adapter**, unless the user writes
`boards.successfactors.override_robots: true`, which no code here honours for this format yet.
An employer that also has an RMK site is read there, with `--host`, once that host is seen on a real ad.

`tenant_offer.py` no longer takes the shared host for a tenant: it returns `tenant: null`, the
customer in `company`, and a `tenant_unresolved` sentence, so `scan` rates it `tenant-unresolved`
and never offers SAP's data centre as an employer. Before #2761 it offered it (`tenant-missing`).

## The open/closed check reads a `JobPosting` block, not a title

**The tell, the two URL shapes and the numbers live in
`shared/ats-open-check.md`** — one place, so a corrected figure cannot survive
in a second copy. In short: a served vacancy carries exactly one
`itemtype="…JobPosting"`, an id that does not resolve carries none and lands on
the portal's `/errorpage/`, **and the vacancy URL has two shapes that differ by
tenant** — reading only the first reported a live SICPA advert as unresolvable.

`successfactors.py check --host … --id …` implements it, and **the slug is
decorative**: the id alone rebuilds the URL. Issue #87.

## The locale is the trap, and it fails silently

**A locale the tenant does not publish returns an EMPTY board with
`error: null`.** On `jobs.bcv.ch`: `fr_FR` → 36 postings, `en_US` → **0**, no
error, no warning. That is indistinguishable from an employer with nothing open.

**Re-tested 2026-09-02, still silent, and now with the byte counts:** `fr_FR`
answered 200 with 4 079 bytes and `totalJobs: 32`; `en_US` and `de_DE` both
answered **200 with 15 bytes — `{"totalJobs":0}` — and `error: null`**. A
fifteen-byte success is the whole warning this service gives, and it is not
one.

**Never guess it.** The tenant declares it in its own `/search/` page, and the
script reads it from there:

```
$ successfactors.py locale --host jobs.bcv.ch
{"host": "jobs.bcv.ch", "locale": "fr_FR"}
```

`list` does this on its own when `--locale` is omitted, and when a run comes
back empty it re-reads the locale and says *"zero jobs for locale 'en_US', and
this tenant publishes 'fr_FR'"* rather than reporting an empty board.

Each posting also carries `supportedLocales`, which confirms it — but only once
you already have a posting.

## A tenant that refuses says so, and that is not an empty board

`www.carrieres-rolex.com` answers the same endpoint with an explicit refusal —
`{"error": {"code": "Error", "message": "Error retrieving jobs"}}`, and on a
later run **HTTP 401**. The endpoint exists on every SuccessFactors host; **it
is not enabled for every tenant.** The script refuses with its own exit code and
says to read that tenant in a browser instead — never *"they are not hiring"*.

## Traps

**1. `location` takes a facet value, not a town.** `location: "Lausanne"`
returns **0** on a Lausanne bank whose postings all say `Lausanne`. It is not
free text. Filter locally on `location_raw` instead, and never pass a town here.

**2. `filter1`…`filter5` are per-tenant configuration**, exactly as on Workday.
On BCV, `filter1` is a region (*Lausanne*, *Broye*, *Chablais*, and *Non-défini*
on two postings) and `filter5` a business area. Another tenant may map them to
anything. They are recorded raw — `location_raw`, `category_raw` — and never
renamed into a location the commute rule would trust.

**3. The slug is decorative, and the API returns it HTML-escaped.**
`Responsable-d&apos;applications-...` comes straight out of `unifiedUrlTitle`.
`/job/x/<id>-<locale>` answers `200` just as well, so the slug is unescaped for
readability rather than relied on — confirmed on a second host, where
`/job/Zzz-Not-A-Job/<real id>/` serves the whole vacancy.

**But the rest of that URL is not decorative, and it differs by tenant.** BCV
serves `/job/<slug>/<id>-<locale>`; SICPA serves `/job/<slug>/<id>/` and sends
the locale form to `/errorpage/`. **Try both** — reading only the first
reported a live SICPA vacancy as unresolvable. `shared/ats-open-check.md`
carries the measurement (issue #87).

**4. Reading the description needs the vacancy page, not the API.** The search
payload carries no description at all. The vacancy page **is** server-rendered —
unlike `/search/` — and its text sits in `.joblayouttoken` (4 216 characters on
the ad measured). `--with-description` therefore costs one request per posting.

## Is it still open? Use a control, not a rule

`ats-open-check.md` says the job title is present in `<title>` if and only if
the requisition resolves. True, and **a first implementation still gets it
wrong**: the empty slot is not empty text. A live requisition reads

```
IT Business Analyst - domaine Opérations de Marché Détails du poste | BCV
```

and an invented id reads `  Détails du poste | BCV` — the chrome is still there.
Testing that "something precedes the separator" passes an invented id, which is
exactly what this adapter did on its first run. The chrome phrase is per-tenant
**and** per-locale, so it cannot be matched either.

**One control request settles it without knowing any of that:** fetch an id that
cannot exist on the same tenant, and compare. Identical page → the requisition
does not resolve.

```
$ successfactors.py check --host jobs.bcv.ch --id 31130   # exit 0, open
$ successfactors.py check --host jobs.bcv.ch --id 99999   # exit 1, unverified
```

> **A genuinely *closed* requisition has still never been observed.** Only the
> invented-id state was tested, here and in v1.9.0. So *"does not resolve"* is
> reported as **unverified**, never as *closed* — the affirmative direction is
> the only sound one on this ATS.

## The ledger

```
successfactors:<host>:<id>        e.g. successfactors:jobs.bcv.ch:31130
```

The host is part of the key: one board per employer, and the id alone cannot
rebuild a URL.

## Applying

The employer's own SuccessFactors flow, behind account creation. **The plugin
does not create accounts and does not fill credential fields.** One tenant was
also recorded (2026-08-20) as opening its portal *only* in the tab where the
session was authenticated — hand the user the URL and their documents.

## Pace

One `list` per employer is a handful of POSTs. `--with-description` multiplies
it by the number of postings kept; filter first, read second.

**Re-exercised 2026-09-08**: `list --host jobs.bcv.ch` **exits 7** —
`jobs.bcv.ch` refuses `/services/recruiting/v1/jobs` to our token. *A refusal on
one tenant is a refusal on that tenant*, and this card's other hosts were not
asked.
