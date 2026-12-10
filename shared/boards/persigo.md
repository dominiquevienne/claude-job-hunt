# Board adapter — persigo.ch

<!-- verified: 2026-12-07 -->

<!-- hosts: www.persigo.ch -->
<!-- script: persigo.py -->
<!-- countries: CH -->
<!-- terms-read: personal-use · https://www.persigo.ch/impressum · 2026-12-10 -->
<!-- witness: three readings, not two — 890 then 887 on 2026-09-02, 888 on 2026-09-05. **The +1 is edge noise, not growth**: a spread of three across three readings, two of them minutes apart, and publishing a direction from it would be reading a trend in the width of the measurement -->
A Swiss staffing **agency** board, like `michaelpage.md` and `fachkraft.md`:
`hiringOrganization` is *Persigo AG* on every ad and **the client employer is
never named**.

**No key, no cookie, no browser.** Since 2026-12 a Nuxt site: the listing
comes ten ads a page, and every page — listing or ad — carries its data in a
`__NUXT_DATA__` payload (see the next section). Before that, server-rendered
TYPO3 with the whole board on one page; that history is kept below.

Read by `skills/job-scan/scripts/persigo.py`.

**Verified 2026-08-29**, re-run 2026-09-02: the whole board in one request,
**887 ads today against the 890 of the first pass** — the board's own stated
figure both times, so the drift is the board's, not the parse.

**The constraint held on re-run**: `hiringOrganization` is *Persigo AG* on
**887 of 887**, and the client employer is named on none. That is the claim
worth re-testing here, because it is the one that decides whether these ads
can ever be matched against an employer's own ATS.

## Since 2026-12: ten ads a page, in a Nuxt payload (#1391)

**Measured 2026-12-07.** On 2026-12-02 `list` exited 5: `/stelle-finden/` now
answers with 0 `listitem` blocks, 0 `JobPosting` and no ld+json. The site
had moved to Nuxt.

- **The listing is paged**: `/stelle-finden/?page=N`, **10 ads a page**. The
  page shows a "50 offene Stellen" line that is not the board's size. The
  payload states `Total: 850` on the day, matching the 850 `/stelle/<token>`
  entries of `/sitemap.xml`. `page=` is the only page parameter that answered:
  `seite=`, `limit=`, `pageSize=` and `perPage=` all served page 1 unchanged.
- **The data is in `__NUXT_DATA__`**, serialised with `devalue`: one flat JSON
  array whose containers hold *indices* into it. Read it as plain JSON and you
  get integers where the strings should be. The listing's entry is
  `data["jobs-/stelle-finden-----<N>"]` = `{Jobs: [...], Total}`. Each job has
  `RefCode` (the token), `JobTitle`, `Region`, `Sector`, `ContractTypes`, and
  `Published` (`YYYY-MM-DDTHH:MMZ`). **The listing now carries a date.**
- **The ad page has no ld+json any more.** Its JobPosting sits in the same
  payload as `GoogleJob`, with `context`/`type` in place of `@context`/`@type`.
  `hiringOrganization` is still *Persigo AG* (7 of 7 sampled), and it now has
  a **`validThrough`**. On the 7 ads sampled across the sitemap's `lastmod`
  range, every `validThrough` lay in the future. **Whether it is a real expiry
  is not established.**
- The ad URL the site links to is `/stelle/<token>`. The old form,
  `/stelle-finden/stelle/<token>/`, still serves the same page, so ledger rows
  keyed `persigo:<token>` keep resolving. An unknown token answers `404`.
- **Re-exercised 2026-12-07, 05:42–05:44Z**: `list` emits **850, reads 850 over
  85 pages, and the board states 850 (complete)**. `title`, `url`, `ledger_id`
  and `published` are filled on 850 of 850, `sector` on 840 and `contract` on
  836. These are the fields `RUN_CONTRACT` holds the sweep to.
- `robots.txt` writes **`Crawl-delay: 1`**. The adapter paces every request on
  it (`_pace`), so a full sweep is about 85 requests and takes as many seconds
  at least.

## Before 2026-12 (history): the whole board in one request

`/stelle-finden/` ships all **887** ads — the figure the page states, 890 on
2026-08-29 — as
`<div class="row listitem listitem-<TOKEN>">` blocks. There is no pagination to
write, and each card already yields:

```
token | title | town | sector | contract type
9YNM68 | (Junior) Techniker:in HF Hochbau … | Raum Sursee |
        Ingenieurwesen / Projektmanagement | Festanstellung
```

The ledger key is that token, and **it rebuilds the URL on its own**:

```
persigo:<token>          e.g. persigo:00G6LE
                         -> /stelle-finden/stelle/00G6LE/
```

## Age is the only staleness signal, and the listing does not carry it

*Before 2026-12. **Since the Nuxt rebuild the listing carries `Published`**
on every row, and `list` emits it, so the freshness of a row no longer needs
`--with-detail`. The sample below stays as history.*

**There is no `validThrough` anywhere on this board** — unlike sozialinfo,
fachkraft or Prospective, so the expiry rule in `shared/ats-open-check.md`
cannot help here.

**And the listing carries no date at all.** Only the ad page does, as
`datePosted` in its `JobPosting` block.

That combination matters more than it would elsewhere, because **this board
keeps ads a long time**. Of 14 ads sampled at random from the 890:

| Posted | Count |
| :-- | --: |
| 2026 | 11 |
| **2025** | **3** — the oldest 2025-05-23, over a year old |

So a listing row on its own says nothing about freshness, and 890 is not 890
current openings. `list` says so on every run that omits `--with-detail`, and
`--with-detail` fetches each kept ad for its date and full text — one request
per ad, and the only way to know an ad's age here. **Filter first.**

## Traps

**1. Local filtering only.** The search form is a TYPO3 Extbase extension
(`tx_wttempro2_employeelisting[...]`) whose POST needs `__trustedProperties` and
`__referrer` tokens. The whole board already arrives in one request, so the
adapter filters locally and does not touch that machinery — which would break on
the next TYPO3 upgrade.

**2. The town is on the card, not in the JSON-LD.** *(Before 2026-12. Since
then the card names a REGION (`Nidwalden`, `Zentralschweiz`), emitted as
`location`, and the town is on the ad, as `GoogleJob.jobLocation.address.
addressLocality`. `--with-detail` and `ad` emit it as `town`.)* `jobLocation.address`
carries only `addressRegion` (`LU`); the listing card carries the actual place
(`Horw`, `Raum Sursee`). Reading location from the structured data alone loses
it. The adapter takes the town from the card and the region from the ad.

**3. `identifier` is useless.** It is `{"@type": "PropertyValue", "name":
"Persigo AG"}` — the agency, on every ad, with no value. Do not build a key
from it; the URL token is the id.

**4. The employer is never named.** The card carries `company: null` and
`employer_named: false` rather than writing *Persigo AG* where the ledger
expects the company the user would work for. The fuzzy employer-name dedup
cannot match these ads against the same role on an employer's own ATS — expect
that duplicate to survive.

## Is it still open?

| Response | Reading |
| :-- | :-- |
| `200` + a `JobPosting` (`GoogleJob` in the payload, or an ld+json block) | **Listed** — but check `datePosted`, see above |
| `404` | **Not listed** |
| `200`, no `JobPosting` | A page-shape change, **not** a dead ad |

`persigo.py check --token …` returns this with the posting date and, since
2026-12, the `validThrough`. It exits `0` only when open.

## Applying

Through the agency, and through a consultant. The plugin does not create
accounts and does not fill credential fields — hand the user the ad URL and
their documents, and tell them the employer's identity usually arrives only
after contact.

## Pace

*Since 2026-12:* one request per page of ten, paced on the host's
`Crawl-delay: 1`, about 85 for the whole board. *Before:* one request for the
whole board. `--with-detail` is where the cost is: one per
kept ad, so narrow with `--search`, `--place` and `--type` first.

**Re-exercised 2026-09-08**: `list` emits **888, reads 888, and the board
states 888 (complete)**. *Three counts, and the third is the board's own — so a
broken parser here shows 888 against 0 rather than a quiet zero.* **This is the
shape issue #181 is looking for.**
