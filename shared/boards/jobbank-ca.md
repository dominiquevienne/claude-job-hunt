# Board adapter — Job Bank / Guichet-Emplois (`www.jobbank.gc.ca`, Canada): the federal job service, through the search its own page renders — shipped as `jobbankca.py`, one scope at a time against the count the page states

<!-- verified: 2026-12-08 -->

<!-- hosts: www.jobbank.gc.ca -->
<!-- script: jobbankca.py -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://www.jobbank.gc.ca/termsofuseseeker · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1781): `jobbankca.py jobs --keywords nurse --province ON` at 16:00:27Z read 9 pages of `/jobsearch/jobsearch?searchstring=nurse&fprov=ON&sort=D&page=N`, the page stating 217 results: 217 distinct, 217 emitted, 0 unreadable.** The whole board states 62,130 results (43 320 posted on Job Bank, 18 810 from external boards, the page's own facets); at the declared `Crawl-delay: 5` that is ≈ 2 485 pages, so a run reads ONE scope · 2026-12-08 -->
<!-- witness: the «N results» the page states for the scope, printed beside the distinct count; 25 `<article id="article-N">` a page · 2026-12-08 -->
<!-- terms: forbids-automation · the terms for job seekers · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the terms for job seekers:

> «Job Bank prohibits the use of any script, robot, spider, Web crawler, screen scraper, automated query program, artificial intelligence or other automated device, software, or process to access its services or otherwise interfere in any way with its operations and infrastructure.»

<https://www.jobbank.gc.ca/termsofuseseeker>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.jobbank-ca.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `jobbankca.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**The rules (2026-12-08):** `/robots.txt` → 200, 29 B: `User-agent: *` and
`Crawl-delay: 5`. Nothing is refused, and the delay is honoured by `Pace`.

**The route** is the page's own search. `/jobsearch/jobsearch` is rendered server-side,
and its filter links write the parameters the adapter sends:
- `searchstring` (keywords);
- `fprov` (13 provinces and territories);
- `fage` (2 or 30 days);
- `sort=D` (newest first) and `page=N`.

«Show more results» calls a session-bound loader (`job_search_loader.xhtml`), which is not
used: a plain GET with `page=N` serves the same pages.

**Each advert** comes from its card in the list:
- the posting id and the address `/jobsearch/jobposting/N` (with the session id removed);
- title, date, business, location, salary as written, job number;
- **the source the card names** («Job Bank», or the external board: Talent.com, indeed.com,
  CareerBeacon, ZipRecruiter… in the 217 read).

The list carries no description and no contact, and the advert page is not read.

**Two behaviours measured on 2026-12-08:**
- **The list is live.** `fage=2` stated 2,493 results on page 1 and 2,494 on page 2. One
  advert was served on both pages; adverts are deduplicated by posting id.
- **The host is slow at times.** A page timed out at 60 s twice that afternoon, and the same
  URL answered a minute later. A page that does not answer is asked once more; then the run
  stops PARTIAL (exit 6) with what it read. `--max-pages` (default 40) bounds a scope, and
  stopping there before the stated count is PARTIAL too.
