# Board adapter — USAJOBS (`data.usajobs.gov`, United States, federal): the official Search API under the user's key (#2032)

<!-- verified: 2026-12-16 -->

<!-- hosts: data.usajobs.gov -->
<!-- script: usajobs.py -->
<!-- robots: keyed-api -->
<!-- countries: US -->
<!-- terms-read: no-clause · https://developer.usajobs.gov/guides/terms-of-service · 2026-12-16 -->

**What it is:** the federal government's official employment site (`www.usajobs.gov`), read through
the publisher's own API, `GET https://data.usajobs.gov/api/search`, with a key issued per account.

**It needs a key** (owner's Q42; the key is granted). `USAJOBS_API_KEY` and `USAJOBS_EMAIL`, the
address the key was issued to, are read by `_secrets`: the environment, then the workspace's
`credentials.env`, then `~/.usajobs.env` (chmod 600). **Neither value is ever printed**: the
script's messages name the path asked, never a header. A key is requested at
`developer.usajobs.gov/apirequest`.

```bash
python3 usajobs.py count --keyword "data scientist"
python3 usajobs.py list  --keyword "data scientist" --location "Denver, Colorado"
python3 usajobs.py list                  # everything: split by department past the cap, ≤ 60 calls
```

## What the API asks for, and what it allows

**Three headers** (developer.usajobs.gov, tutorial «Search jobs», read 2026-12-16): `Host:
data.usajobs.gov`, `User-Agent` set to **the account's e-mail**, and `Authorization-Key`. The
`User-Agent` is therefore not ours: the API's identity rule wins on its own header. Our declaration
(`_ua.UA`) travels beside it in `X-Client-Agent`, so the route still introduces itself.

**The limits** (developer.usajobs.gov/guides/rate-limiting, read 2026-12-16): «Maximum of 500 rows
per page», «Maximum of 10,000 rows per query», and the search «Defaults to only "Public" jobs».

**The count stops at the cap too.** Measured 2026-12-16, 12:13:25Z–12:13:44Z, 11 calls of one row
each: the unfiltered query states 10000, **Full-Time alone (`PositionScheduleTypeCode=1`) states
10000**, and schedules 2, 3, 4 and 6 state 613, 78, 689 and 453 (5 states 0). So the stock is at least
11 833, and a midday run that emitted «10000 of 10000» had read only what one query can return.
`DatePosted` (0–60 days, cumulative: 5335 at 7 days, 9323 at 30, 10000 at 60) cannot split it.

**So `list` splits a query that states 10 000** (#2032, pilote's order of 2026-12-16):
1. the department codes come from the API's own list, `GET /api/codelist/agencysubelements`
   («No authorization required»): every code with no `ParentCode`, plus every two-letter code (`AF`,
   `AR` and `NV` have `DD` as parent; whether `Organization=DD` returns them is not documented);
2. `Organization=<codes;…>` is halved until each part states less than 10 000;
3. a single department still at the cap goes by `PositionScheduleTypeCode` 1–6.

Each part below the cap is a slice whose count is real, and it is read to the end. One announcement
has one organization, so the slices should be disjoint, **and the run checks it rather than assuming
it**: «emitted N of M», M the sum of the slice counts, and the distinct ids inside the slices must
equal M. An overlap shows as M above N; an organization missing from the code list shows as ids seen
on a capped page and in no slice. `--max-calls` (default 60) bounds everything, code list and probes
included, and a slice that would pass it is not started beyond its first page.

**The slices are not disjoint, and the run says by how much.** First split run, 2026-12-16
12:32:26Z–12:33:29Z, 32 calls: two halves stating 6047 and 7869, read in full, **13 063 distinct ids
for a sum of 13 916**. Three counts at 12:34:07Z–12:34:10Z named the overlap: `Organization=DD` states
4015, `NV` 1325, `DD;NV` 4487 — **853 announcements in both**, exactly the gap; the first one `DD` returns
carries `OrganizationCodes` «DD/ARCE», the first of `NV` «DD/NV27». So `DD` returns part of the Navy (853
of 1325) and not the rest: dropping the child codes would lose 472 announcements, and they are kept.
Instead each record carries **`organization_codes`** (`UserArea.Details.OrganizationCodes`), and an id
read in two slices is **explained** when its codes name every slice that returned it (`DD/NV27` names `DD`,
and `NV` by its prefix). The rule (pilote, 2026-12-16): **distinct ids = sum of the slice counts − the
explained duplicates**, every duplicate named on stderr with its codes; one unexplained duplicate keeps the
run partial (exit 6).

**The full run that closed #2032** (2026-12-16, 12:53:01Z–12:54:05Z, `main` at 53a83988,
`list --max-calls 60`): **32 calls**, exit 0, the key and the e-mail in neither output.
`emitted 13076 of 13930` — two slices stating 6053 and 7877, each read to the end; **854 ids read in
both, all 854 explained** (`OrganizationCodes` «DD/NV…»: Navy announcements that `DD` also returns), **0
unexplained**; 13 930 − 854 = **13 076 distinct announcements**, the board's open stock that day. The
midday «10000 of 10000» had seen 77 % of it.

**`schedule_codes`** is read from `PositionSchedule[].Code`: the `Name` beside it is empty on the API
(5 records read raw on 2026-12-16 at 12:15:23Z, all `{"Name": "", "Code": "1"}`).

**The terms** (https://developer.usajobs.gov/guides/terms-of-service, read 2026-12-16 with
`bin/fetch-body.py`, HTTP 200 as Claude-User): the announcements are «Public Data» under an open
licence, which «may be copied, stored, reformatted, adapted, analyzed, published, redistributed»; an
API Consumer may not «Circumvent authentication requirements, rate limits, or other technical
safeguards». No clause forbids automated access: the API is the automated route.

## Why the robots guard is not consulted

`data.usajobs.gov/robots.txt` closes the whole host to every agent (`User-agent: *` /
`Disallow: /`, read by `_robots` on 2026-12-16 at 11:15Z). **The owner settled this for APIs under a
key on 2026-09-04 (#100)**: «Si une API est disponible, on en conclut que l'entrée, si elle est
bloquée, l'est techniquement — jeton, quota. Le check n'est pas de notre ressort.» The pilote applied
it to this host on 2026-12-16 (#2032): the publisher issues the key for this host, documents
`/api/search`, and licenses the data for reuse. What stops this route is read in the API's answer —
401/403 on the key, the row caps — and the card says so with `robots: keyed-api`.

## The trial (2026-12-16)

One bounded call, `list --max-pages 1 --per-page 25` (the flag of that first version), 11:17:19Z–11:17:20Z: **25 records of 25**, each
with `title`, `url` (`https://www.usajobs.gov:443/job/<id>`), `ledger_id`, `employer`, `closes`,
`salary_min_stated`, `location_text` and `summary`; exit 6 (partial, by design: one page of a count
of 10 000). The key and the e-mail were in neither stdout nor stderr (checked on both files).

**Contacts.** The terms say announcements «may include names and business contact information for
agency points of contact». `AgencyContactEmail`, `AgencyContactPhone` and `AgencyContactName` are
never emitted; when one was present, `withheld_fields` names it and `contacts_withheld` is `true`.
None of the 25 trial records carried one, and no e-mail address appeared in their output.

**Never:** an advert page (`PositionURI` is emitted, not read), `www.usajobs.gov/Search/ExecuteSearch`
or its `RequestVerificationToken`, sign-in or `/applicant/…`.

## Before the key (2026-12-09)

The site's own search is a POST with a `RequestVerificationToken` (`/js/searchmain.js`), so it never
had a script route. A declared tab sample on 2026-12-09 read «1 – 25 of 8186 jobs» for «Jobs open to
the public» and 225 distinct `/job/<id>`: the site's selection, never the whole board. The site's
«Terms and conditions» on `usajobshelp.opm.gov` answered HTTP 403 on 2026-12-13; the API's own terms,
above, are the ones that govern this route.
