# Board adapter — MeroJob (Nepal)

<!-- verified: 2026-12-10 -->

<!-- hosts: merojob.com, sg.merojob.com, api.merojob.com -->
<!-- host-forms: merojob.com, sg.merojob.com, api.merojob.com -->
<!-- host-forms-basis: read — `merojob.py:BASE` and `:JOBS` are literals; the index is served by the apex and every child by `sg.`, so BOTH are declared · 2026-09-07 -->
<!-- script: merojob.py -->
<!-- countries: NP -->
<!-- terms-read: forbids-automation · https://merojob.com/terms-and-conditions · 2026-12-10 -->
<!-- content: measured · 379 advertisements read from the site's own list, which states 379, 0 duplicates, on 2026-12-10; before that, on 2026-09-07, 239 advertisements in `sitemap-job_post-1.xml.gz`, raw 239 / distinct 239, 0 duplicates, 0 under `/etender/`; a sample spread over the file keeps 4 of 5 on `validThrough` · 2026-12-10 -->
<!-- witness: `count` of the site's own job list, 379 on 2026-12-10 -->
<!-- terms: forbids-automation · the limits of the licence · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the limits of the licence:

> «Data scraping, automated bots, or other tools for collecting or mining personal or professional data.»

<https://merojob.com/terms-and-conditions>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: the sentence names personal or professional data; whether an advert is such data is not settled, and the doubt is read prudently.

**Off by default.** Until the user writes `boards.merojob.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `merojob.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Nepal's largest board, and the second of its four to get an adapter.**

## The list: the site's own, with the sitemap as fallback

Issue #2196. `list` reads `https://api.merojob.com/api/v1/jobs/?page=1&page_size=50` and follows the
pages the answer names. This is the address the site's own pages call. It needs no key, no
session and no header of the site's: only an ordinary `Accept` that admits JSON, since a
request for HTML gets a 406. Read on 2026-12-10, 08:34 UTC: 379 advertisements stated, newest first, the first
one published two minutes earlier. That host's `robots.txt` answers 200 with comments and no
rule.

**The sitemap is read only when that list does not answer.** The host may keep it 7 days
(`max-age=604800`). On 2026-12-10 it was 73 h old, its latest entry dated 12-04, and six
advertisements out of six taken from the home page and absent from it had been published
between 12-06 and 12-09. The run then says the date of its latest entry.

**The list answers what employers asked to hide.** `offered_salary` was filled on 37 of the
50 rows although `hide_salary` was true. Such a salary is never emitted, and the row says
`salary_hidden_by_employer`. The employer is `client_name`, the name the site displays
(«A School» on some rows); `org_name` is never emitted, nor is the prose.

`--since` and `--live` work on this route without `--fetch`: each row carries its dates.

**Everything below on the sitemap describes the fallback.**

## The index is on one host and every child on another

```
https://merojob.com/sitemap.xml          the index, 14 children
https://sg.merojob.com/sitemap-*.xml.gz  ALL FOURTEEN
```

**`sg.merojob.com` is the host `shared/robots-policy.md` rule 5 was written
about** — *it is not in any card's `hosts:` line and the guard had only ever
been asked about `merojob.com`.* **Both hosts are declared here, and each URL is
gated on the host that will actually be fetched.**

## Tenders are rejected BY PATH, never by filename

```
jobs     https://merojob.com/<slug>            depth 1   239 of 239
tenders  https://merojob.com/etender/<slug>    depth 2   15 940 of 15 940
```

**`sitemap-tender_post-1.xml.gz` sits beside the jobs file in the same index.**
*Reading "every sitemap in the index" would report 16 179 Nepali jobs.*

**But the filename is not what this adapter trusts, because a filename is not a
predicate.** *The path is one, it was measured on both files, and `/etender/` is
rejected explicitly with a count — so the check reports whether the named file
stayed clean instead of assuming it.*

**And the `lastmod` is not a predicate either**, which is worth writing because
it looks like one:

```
sitemap-job_post-1.xml.gz     2026-09-07T03:00   the ads
sitemap-tender_post-1.xml.gz  2026-09-02T11:04   the tenders — also recent
sitemap-job_by_category-1     2025-07-24         a facet
six of the fourteen           no <lastmod> at all
```

> **`lastmod` separates facets from content. It does not separate tenders from
> jobs — both regenerate.** *`kumarijob.md` carries the mirror case, where two
> files whose names DO say "job" hold only facets and `lastmod` does separate
> them. Neither signal generalises; the path did.*

## Three layers of date, and only the deepest is true

```
the index's <lastmod> for the child   2026-09-07T03:00   regenerated today
the child's own <lastmod> per entry   2 values over 239: 09-03 and 09-04
the advertisement's datePosted        2026-08-24 -> 2026-09-07, spread
```

**An advertisement posted 2026-09-07 carries `2026-09-04` in the sitemap.** *So
the middle layer is neither the regeneration nor the posting: it is inert — and
it is the one a reader would take for a date.* **`--since` refuses without
`--fetch`, in code, exit 8**, and the field travels as `sitemap_lastmod_inert`
so nothing downstream mistakes it.

*This also corrects the country page of 2026-09-04, which read "210 of 239 carry
the file's regeneration date". That was true then; the file has regenerated
since and those dates did not move.*

## `--limit` takes the head, and the head is the stalest

```
list --fetch --live --limit 5    kept 0, expired 5
entries 0 / 60 / 120 / 180 / 238  4 live of 5
```

**The first rows of this file are its oldest advertisements**, so truncating
reads exactly the wrong end. *The adapter says so on every run that uses
`--limit`.*

**This card nearly said the opposite.** *The first two advertisements read were
adjacent in the file and both expired, which suggested a frozen archive of dead
ads. A spread sample refuted it.* **Two adjacent rows are not a sample** — the
defect `jobsbotswana.md` already carries, reproduced here before it was caught.

## Shapes read before the adapter was written

| field | shape here | on `kumarijob.com` |
| :-- | :-- | :-- |
| `employmentType` | **a list** — `["FULL_TIME"]` | a string, in two spellings |
| `datePosted` | full ISO with milliseconds | a bare date |
| `validThrough` | present 5 of 5 | present 3 of 3 |
| `baseSalary` | absent 5 of 5 | absent 3 of 3 |

*The page ships more than one `ld+json` block and four occurrences of the word
`JobPosting`; `posting_on()` skips a block it cannot parse rather than giving up
on the page.*

## What this card does not establish

- **no rate.** *239 is a stock read once. The sitemap's own dates cannot give a
  flow here, which is the whole point of the section above.*
- **nothing about the tenders' content** — 15 940 entries were counted and
  none was opened.
- **nothing about the other two Nepali boards.** *`merorojgari.com` is open and
  unadapted, an archive of 1 766 on 2026-09-04. `jobsnepal.com` REFUSES as of
  2026-09-07 — `allowed=False`, `certain` — where that same page measured it
  open.*
