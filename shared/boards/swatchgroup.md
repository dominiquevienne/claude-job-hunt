# Board adapter — The Swatch Group (`www.swatchgroup.com`): the watch group's own job adverts, Lumesse TalentLink behind the «Apply» button — shipped as `swatchgroup.py`, **its sitemap (1 137 advert addresses on 2026-12-08), then each advert's JobPosting**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.swatchgroup.com, swatchgroup.com -->
<!-- script: swatchgroup.py -->
<!-- countries: CH -->
<!-- terms-read: forbids-automation · https://www.swatchgroup.com/de/nutzungsbedingungen · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **2026-12-08: `swatchgroup.py discover` listed 1 137 `/en/job/<id>` of the 1 990 `<loc>` of `/sitemap.xml` (02:25:53Z); `search --since 2026-12-01 --limit 20` read 14 JobPosting and found 6 adverts gone (404), to 02:26:57Z.** The JobPosting names the hiring company of the group, the date posted and a place («33126 Miami FL»), and no country · 2026-12-08 -->
<!-- witness: the site states no total; 1 137 is OUR count of the sitemap's job addresses, and the sitemap keeps adverts that are gone (6 of 20 read answered 404), so it is an upper bound, not a count of open adverts · 2026-12-08 -->
<!-- terms: forbids-automation · § 4.2 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 4.2:

> «Die Lizenz unterliegt den Nutzungsbedingungen und umfasst nicht die Verwendung von Daten-Mining, Robotern oder ähnlichen Tools zur Datenerfassung und –extraktion.»

In English: the licence to use the site does not cover data mining, robots or similar tools to collect and extract data.

<https://www.swatchgroup.com/de/nutzungsbedingungen>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.swatchgroup.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `swatchgroup.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**The route, as the `route:` line stated it** (moved out of the line word for word, #2062 — the line now reads `http` alone, which the country pages can read):

the rules (2 185 B, `User-agent: *`) refuse `/search/` and Drupal's back office, nothing under `/en/job/`; `_robots.allowed` answers `True`, group `*`, certain · 2026-12-08

## Shipped 2026-12-08 — `swatchgroup.py` (#1108)

**The listing the board request could not find is the site's own sitemap.** On 2026-10-09 one guessed listing address answered 404 and no other was tried. The group's Drupal site serves `/sitemap.xml` (683 124 B; the rules do not declare it): 1 990 `<loc>`, of which **1 137 are `/en/job/<id>`**, each with its own `<lastmod>` (624 distinct values; 194 in December). The example of the request, `/en/job/33347`, is among them.

**The sitemap keeps adverts that are gone.** `/en/job/30675` (lastmod 2026-06-16) answers 404 «…no longer…». Among the 20 most recent read with `--since 2026-12-01`, **6 answered 404**. `search` counts a 404 as gone, not as a failure, and 1 137 is an upper bound.

**The adverts are the group's, worldwide.** The 14 read name six companies of the group — The Swatch Group (U.S.) Inc. (6), (Belgium) SA (4), The Swatch Group Ltd, ST Sportservice GmbH, the Macau company — and places from Bloomington MN to Bangkok, Leipzig and Brussels. **The JobPosting carries no country field**: `addressRegion` holds postcode and place («1000 Bruxelles»). So the record's `country` is empty rather than a guess, and `countries: CH` names the one instance exercised — the group's Swiss site — not where its adverts are.

**The ATS is Lumesse TalentLink.** Each advert's «Apply» link goes to `apply5.lumessetalentlink.com/apply-app/pages/application-form?jobId=<opaque id>`: carried as `apply_url` (14 of 14), **never fetched**. Whether TalentLink exposes a public list per tenant is not measured; this adapter does not need it.

**The JobPosting is thin**: title (escaped twice, «&amp;amp;» — unescaped until stable), employer, `datePosted`, place. No contract, no salary, no closing date. The description is counted, never copied. No `Crawl-delay`; 2 s are ours.
