# Board adapter — NextJobz (`nextjobz.com.bd`, Bangladesh, #2175): a national board — **off by default, its terms forbid automated scraping**; `nextjobz.py` reads the newest adverts of its sitemap once the user has written the key

<!-- verified: 2026-12-19 -->

<!-- hosts: nextjobz.com.bd -->
<!-- script: nextjobz.py -->
<!-- countries: BD -->
<!-- terms-read: forbids-automation · https://nextjobz.com.bd/terms-of-use · 2026-12-11 -->
<!-- terms: forbids-automation · § 9 · 2026-12-10 -->
<!-- content: measured · single read lifted by the pilote (Q56), 13 requests, 16:27:39Z–16:29Z, `/jobs` not read: `robots.txt` (731 B) is `*` with `Allow: /`, refusing the account areas, `/search`, `/job-search`, `/api/`; no `Crawl-delay`. **`sitemap-job-details.xml`: 1 171 adverts, 1 071 under `/jobs/` with `lastmod` (2026-08-24 to 2026-12-19) and 100 under `/gov-jobs/` without.** Three advert pages (about 300 KB each, two `/jobs/`, one `/gov-jobs/`) carry one `JobPosting` each. **Live run 16:29:14Z with `--max-ads 3 --max-gov 2`: 5 emitted, exit 0** · 2026-12-19 -->
<!-- witness: none — the run reads two selections of the sitemap, not the site's own count · 2026-12-19 -->

**What it is:** a Bangladeshi board, private adverts under `/jobs/` and government circulars
under `/gov-jobs/`. Measured first on 2026-12-10, when the home page stated «1,521 Live Jobs» and
the sitemap held 1 440.

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 9:

> «Use automated scraping tools without written permission»

<https://nextjobz.com.bd/terms-of-use>, read 2026-12-10. No sum of money is named.

**Off by default.** Until the user writes `boards.nextjobz.terms_acknowledged: true` in their own
`config.yml` (`shared/setup.md` 5j), `nextjobz.py` exits 7 before any request, `robots.txt`
included, and the scan report names the board as not read, with the clause. With the line, it
reads in the user's name (the owner's decisions of 2026-12-10 and 11, Q46 and Q48, #2273). The
refusal stands either way. `robots.txt` names no AI agent, so it grants nothing in writing.

## What the script reads

`/sitemap-job-details.xml`, then two **selections**, each said in the summary line, 2 s apart:

- the `--max-ads` newest `/jobs/` adverts by `lastmod` (60 by default);
- the first `--max-gov` `/gov-jobs/` adverts in the sitemap's own order (20 by default), since
  they carry no `lastmod`.

Each `JobPosting` becomes one record: the title, the employer, the locality, `posted`, and
`closes`. An advert is emitted while its `validThrough` instant is still ahead; `closes` is the
Dhaka date of the last second before it. The ledger id is `identifier.value`. **Partial runs
(exit 6):** an advert page that does not answer 200, or one with no readable `JobPosting`.

**Traps:**
- **The list page `/jobs` says «No jobs found» in its HTML**: the empty shell, not a zero. It is
  never read.
- **The site's «vacancies» count posts, not adverts** (5 308 on 2026-12-10). One record is one
  advert page.
- **Test postings.** On 2026-12-19 the oldest `/jobs/` advert, open until 2027-01-03, was
  published by an employer named «Test». An advert whose employer is exactly «Test» is counted
  and not emitted.
- Internships are mixed in: their title says so.

**Never:** an account, a CV or a job-seeker section, a contact.

## Terms of use

*Read 2026-12-11 for #2273.* See the section above: § 9 names automated scraping tools. The
result is `forbids-automation`.
