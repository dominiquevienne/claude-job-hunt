# Board adapter — hellowork.com

<!-- verified: 2026-12-07 -->

<!-- hosts: www.hellowork.com -->
<!-- script: hellowork.py -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://www.hellowork-group.com/fr/legal/cgu-hellowork/ · 2026-12-10 -->
<!-- terms: forbids-automation · § 9.2 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 9.2:

> «l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en particulier le Contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web scraping» notamment), à quelques fins que ce soit, commerciales ou non, est strictement interdite, à moins que HELLOWORK n’ait conclu une convention de licence écrite…»

In English: using automated systems or software to extract data from the site (screen scraping, web scraping), for any purpose, commercial or not, is strictly forbidden, unless HELLOWORK has signed a written licence.

<https://www.hellowork-group.com/fr/legal/cgu-hellowork/>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The same clause is in the terms of Jobijoba, of the same publisher (`jobijoba-fr.md`).

**Off by default.** Until the user writes `boards.hellowork.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `hellowork.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Re-verified 2026-09-02**: `metier_developpeur` returned **20 cards**, and the script still says out loud that 20 is the cap and not the result count — pagination is a query string this site's `robots.txt` disallows.

**Re-exercised 2026-12-07 06:32Z (#1462):** `search --metier developpeur` returned 20 cards. The
card's `<h3>` now holds two `<span>` elements (title, then employer) where it held two `<p>`
elements. Read as `<p>` alone, all 20 cards came out with no title and no employer, under exit 0.
Both forms are read now, and title and employer are filled on 20 of 20.

France's largest private generalist board. Ex-RegionsJob, merged with Cadreo in
2022, and the umbrella over the old regional sites (ParisJob, OuestJob,
RhoneAlpesJob…) — around 5 million visitors a month. It is where French **SMEs
and the regions** publish, which is the layer HiringCafe indexes thinly.

**Everything here was verified against the live site on 2026-08-30.**

## Read this before touching the URLs

HelloWork's `robots.txt` is the most restrictive of any board here, and it
shapes the whole adapter.

```
User-Agent: *
Disallow: /*?                      ← every query-string URL
Disallow: /fr-fr/emploi/recherche.html
Disallow: /fr-fr/api/    /api/
Disallow: /search/       /fr-fr/search/
Disallow: /rss/
Disallow: /offres/postuler
Allow:    /*utm_source=
Allow:    /*xtor=
```

**There is no search carve-out.** Meteojob blocks `/*?` and then opens
`/jobs?*`; HelloWork opens only tracking parameters. Search, pagination and the
API are all behind that line, and the search page is disallowed by name on top
of it.

**The sitemap it advertises does not serve.** `robots.txt` ends with
`Sitemap: https://www.hellowork.com/fr-fr/horizon.xml`, and that URL answers
**403** from a Microsoft Azure Application Gateway. The published route is
closed; do not keep trying it.

What is left, and what this adapter uses:

| Path | What it gives |
| :-- | :-- |
| `/fr-fr/emploi/domaine_<d>.html` | 20 ads in a sector |
| `/fr-fr/emploi/domaine_<d>-ville_<slug>-<postcode>.html` | 20 ads, sector × town |
| `/fr-fr/emploi/metier_<m>.html` | 20 ads for one job title |
| `/fr-fr/emplois/<id>.html` | The ad, with a **very** rich `JobPosting` |

These are the site's own SEO landing pages: no query string, not disallowed,
and linked from each other. **`fetch()` refuses any URL containing `?`** — the
robots boundary is enforced in code rather than left to whoever edits this next,
because every forbidden route on this site is reached by adding a query string.

**One note the maintainer should weigh rather than inherit from me.** The same
`robots.txt` carries a long boilerplate bad-bots blocklist — HTTrack, Teleport
Pro, WebZIP, Wget and roughly four hundred site-rippers — and **`Python-urllib`
is in it**, with `Disallow: /`. This adapter is Python and sends a browser
User-Agent, as every adapter here does. The list's evident target is mass
downloaders, and this fetches a few dozen pages at human pace for one person's
job search; but the site does name the client, and that is worth knowing rather
than discovering later. The script never rotates the User-Agent to get around a
`403`.


## The JSON-LD is polymorphic, and two fields crashed the sweep

**schema.org lets a field be an object, a list of objects, or a bare string,
and this board uses several of those for the same field.** Measured 2026-09-01:
`experienceRequirements` arrives as a **plain string** on some ads and
`educationRequirements` as a **list** of credential objects on others. Reading
either with `.get()` raised `AttributeError` and **aborted the entire facet
sweep** — seven facets, exit 1, on the setting the file itself documents as the
one to use.

**The fix is not local.** `_ldjson.one()` takes the first object whatever
arrived, and fifteen adapters now read their schema.org fields through it —
`jobLocation`, `baseSalary`, `hiringOrganization`, `identifier`,
`employmentType` and the rest were all written assuming a single shape.

**And `label()` keeps the string form**, which matters here more than
elsewhere. Measured on 20 ads of one facet after the fix:

| | ads |
| :-- | --: |
| `months_of_experience` only (the object form) | **16** |
| `experience_text` only (the string form) | **4** |
| both | 0 |
| neither | 0 |

**The two shapes are mutually exclusive and together cover every ad.** Dropping
the string would have traded a crash for a silent blank on exactly the ads
where it is the only answer. Issue #57.

## What this adapter can see

**One facet page is 20 ads, and there is no page 2** — pagination is a
`<form id="paginationForm">` with `name="p"`, which produces `?p=2`.

But unlike Meteojob's flat 20-per-keyword cap, **the facets combine**, and the
site publishes which ones exist. `domaine_informatique` alone offered **8 city
facets and 32 job-title facets** — so that one sector is reachable as roughly
40 × 20 ads, from URLs the site itself links to.

Coverage here is a facet list, not a page count. `facets` enumerates them so
nobody guesses a slug.

## Configuration

```yaml
boards:
  hellowork:
    enabled: true
    facets:
      - { domaine: "informatique" }
      - { domaine: "informatique", ville: "lyon", cp: "69000" }
      - { metier: "administrateur-reseau" }
    with_detail: true
```

| Key | Required | Notes |
| :-- | :-- | :-- |
| `enabled` | yes | False or absent → not scanned |
| `facets` | yes | Each entry is `domaine`, or `domaine` + `ville` + `cp`, or `metier`. **The number of facets is the coverage** |
| `with_detail` | no | Reads each ad page. 20 extra requests per facet, and it is where the skills, the salary and the remote flag live |

No login, no account, no API key. France only.

**Build the facet list with the script, not from memory:**

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/job-scan/scripts/hellowork.py" \
  facets --domaine informatique
```

It returns the towns (with their postcodes) and job titles that domain actually
publishes. A slug that does not exist answers **404 with a full-looking page**,
so guessing is the one thing that fails quietly here.

## The ad id and its URL

The id is the numeric id in the listing link:

```
https://www.hellowork.com/fr-fr/emplois/<id>.html
```

In the ledger: `hellowork:<id>`.

## What a listing card yields

Measured across one 20-ad facet page — every field on every card:

| Field | Filled |
| :-- | :-- |
| `title` | 20/20 |
| `company` | 20/20 |
| `location` — `Descartes - 37` | 20/20 |
| `contract` — `CDI`, `CDD`, `Alternance` | 20/20 |
| `posted_age` — *"il y a 2 heures"* | 20/20 |

**What that age measures.** A relative label is the age of **this listing**, and on a re-listed ad that is the age of the re-listing, not of the ad. **No absolute date was measured on this board**, so treat `posted_age` as an ordering signal and nothing more. Never write a date derived from it into the ledger — an empty date is a question, a wrong one is an answer (issue #84, measured on jobup: seven weeks out, and it changed which ad topped a ranking).


The card hooks are `data-cy` attributes — `serpCard`, `offerTitle`,
`localisationCard`, `contractCard`. Those are test hooks, which is exactly why
they are the right thing to anchor on: they survive the styling churn that
would break a class selector.

## Reading one ad

```bash
python3 .../hellowork.py ad 82832314
```

The richest `JobPosting` of any board here — 22 fields, including things the
scoring rubric would otherwise have to infer from prose:

- **`skills`** as a list: `["Python", "TCP/IP", "YAML", "Anglais", …]`
- **`experienceRequirements.monthsOfExperience`** — a number, not "3 à 5 ans"
- **`educationRequirements.credentialCategory`** — `bachelor degree`
- **`jobLocationType: TELECOMMUTE`** — a real remote flag
- `baseSalary` min/max with a unit, `qualifications`, `industry`, a postcode

That makes `--with-detail` worth its 20 requests here in a way it is not
everywhere: this is structured data the rubric can score directly.

## Traps

**1. The 20-ad cap looks exactly like a thin sector.** A facet page returning 20
ads has matched more, and nothing on the page says so. The script prints the
difference whenever a facet comes back full — 20 is *the cap*, never a
measurement.

**2. A slug that does not exist answers 404 with a full page.** Not an error
message, not an empty listing — a normal-looking page. So a typo in a domain or
town slug is invisible except in the ad count. Use `facets` to get real ones.

**3. `validThrough` is a formula, not a promise.** Every ad states an expiry,
which normally makes a board authoritative on *"is this still open?"*. Here it
is **`datePosted` + 30 days, on 10 ads out of 10**, to the second. It restates
the posting date. **Do not add it to `shared/ats-open-check.md` as an expiry
oracle** — the same false authority `meteojob.md` trap 2 records at 60 days.
Two boards, two constants, zero information: treat a `validThrough` as a claim
to be tested, not a fact, on any board where nobody has checked.

**4. The ville facet's trailing number is the postcode.** `-13100` is Aix,
`-59000` Lille, `-69000` Lyon. It is part of the URL, not decoration, and
`--ville` without `--cp` cannot build one — the script says so rather than
guessing a postcode.

**5. `jobLocationType` is absent, not `ONSITE`, when a job is on site.** It
appeared on 2 of 10 ads, both remote. So the card reports `remote: true/false`
from its presence; never read a missing value as "we do not know".

**6. `employmentType` is not the contract type.** `FULL_TIME` on the ad against
`CDI` on the card — schema.org's time basis versus the French contract. Both are
kept, `contract` from the listing and `employment_type` from the ad. Merging
them replaces the useful one with the useless one, exactly as on
`meteojob.md` trap 7.

**7. `directApply` is `true` on every ad**, and applying is nonetheless out of
scope: `/offres/postuler` is robots-disallowed, and **the plugin does not create
accounts and does not fill credential fields.** Hand the user the ad URL.

**8. The WAF fronts the whole site.** The advertised sitemap answers 403, so a
403 elsewhere is a plausible state, not a bug in the adapter. The script treats
403 and 429 as a stop, never as a retry loop.

## Applying

No assisted apply. `directApply: true` means the form is on HelloWork, and the
path that serves it is disallowed — hand the user the ad URL with their
documents.

## Pace, and the note on access

One request per facet, plus one per ad with `--with-detail`; a six-facet sweep
with details is about 126 requests, spaced by `--delay` (default 1s).

This adapter reads only the site's own public landing pages and ad pages, at
human pace, for one person's job search. The cap and the closed sitemap are
documented above rather than engineered around, and the query-string guard in
`fetch()` is there so that stays true after the next edit.

## `TELECOMMUTE` is a declaration, and the visible chip is the measure

**Measured 2026-10-05 over 12 ads of the `data-analyst` facet (#942).** `jobLocationType`
appears on **one** of the twelve, and that ad's visible criteria chip reads *Télétravail
occasionnel*. With the two witnesses in the issue — 83927007 (*occasionnel*) and 83939563
(*partiel*) — that is **three ads carrying `TELECOMMUTE`, three of them not complete, and no
counter-example**. One of them reached scoring as fully remote and passed a commute filter
with no warning at all.

**The disagreement runs both ways.** Ad 82986866 shows *Télétravail partiel* with
`jobLocationType` **absent**: the field over-states remote work where it appears and
under-states it where it does not. So the adapter reads the chip and lets it decide;
`jobLocationType` alone never sets `remote` to `True`, and a `TELECOMMUTE` the chip does not
confirm yields `None` — unknown — rather than `False`, which would assert «&nbsp;on site&nbsp;»
just as unmeasured. The mode read sits beside it in `remote_mode`, and the raw declaration in
`remote_declared`.

**And the second finding has its own denominator: 3 of the 12 carry a region and no
locality** — `addressRegion` with no `addressLocality` and no postcode — which made
«&nbsp;town to be established&nbsp;» invisible to a commute filter. `location_precision` now says
which of the two the card holds.

*What is NOT established: how often this board emits `TELECOMMUTE` for genuinely complete
remote work. Three ads, none complete, is a direction and not a rate.*
