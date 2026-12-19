# Board adapter — BDJobs Live (`www.bdjobslive.com`, Bangladesh, #2176): a national board, not bdjobs.com — **off by default, its terms forbid automated access**; `bdjobslive.py` reads the newest adverts of its sitemap once the user has written the key

<!-- verified: 2026-12-19 -->

<!-- hosts: www.bdjobslive.com -->
<!-- script: bdjobslive.py -->
<!-- countries: BD -->
<!-- terms-read: forbids-automation · https://www.bdjobslive.com/cms/Terms-Conditions · 2026-12-11 -->
<!-- terms: forbids-automation · § 2, Prohibited uses · 2026-12-10 -->
<!-- content: measured · single read lifted by the pilote (Q56), 13 requests, 15:57:12Z–15:59Z: `robots.txt` (63 B) is `*` with no rule and no `Crawl-delay`, and names `/sitemap.xml`, an index of 8 sitemaps. **`sitemap-jobs.xml`: 559 adverts**, all under `/bdjobs-details/`, `lastmod` from 2026-11-07 to 2026-12-19. Three advert pages (about 1 MB each) carry one `JobPosting` with `identifier.value`, `datePosted`, `validThrough` (`18:00:00Z`, midnight in Dhaka). **Live run 15:59:18Z with `--max-ads 5`: 4 emitted, 1 past, exit 0** · 2026-12-19 -->
<!-- witness: none — the run reads a selection of the sitemap, not the site's own count · 2026-12-19 -->

**What it is:** a Bangladeshi board. **It is not `bdjobs`**, which has its own card. Measured
first on 2026-12-10, when the home page stated «598 Live Jobs» and the sitemap held 603.

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 2, among the prohibited uses:

> «Use any automated means to access the site or collect data from the site»

<https://www.bdjobslive.com/cms/Terms-Conditions>, read 2026-12-10. No sum of money is named.

**Off by default.** Until the user writes `boards.bdjobslive.terms_acknowledged: true` in their own
`config.yml` (`shared/setup.md` 5j), `bdjobslive.py` exits 7 before any request, `robots.txt`
included, and the scan report names the board as not read, with the clause. With the line, it
reads in the user's name (the owner's decisions of 2026-12-10 and 11, Q46 and Q48, #2273). The
refusal stands either way. `robots.txt` names no AI agent, so it grants nothing in writing.

## What the script reads

`/sitemap-jobs.xml`, then the advert pages in order of `lastmod`, newest first, **at most
`--max-ads` (60 by default)**, 2 s apart. Each page weighs about 1 MB, so reading the 559 adverts
would move some 560 MB. The cap is a SELECTION, and the summary line says how many adverts it
left unread.

- **Each `JobPosting` becomes one record:** the title, the employer, the locality, `posted`, and
  `closes`. An advert is emitted while its `validThrough` instant is still ahead. `validThrough`
  is midnight in Dhaka, so `closes` is the Dhaka date of the last second before it.
- **The ledger id** is `identifier.value`, or the slug when that is not a plain token.
- **Partial runs (exit 6):** an advert page that does not answer 200, or one with no readable
  `JobPosting`. A sitemap with no advert is a misreading.

**Traps:**
- **The site's «vacancies» count posts, not adverts** (4 604 against 598 on 2026-12-10). One
  record is one advert page.
- Internships have a page of their own and are in the sitemap too: they are emitted like any
  advert, and their title says so.

**Never:** an account, a CV or a job-seeker section, a contact.

## Terms of use

*Read 2026-12-11 for #2273.* See the section above: § 2 names automated means. The result is
`forbids-automation`.
