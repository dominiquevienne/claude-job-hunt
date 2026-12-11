# Board adapter — Mustakbil, Pakistan (`www.mustakbil.com`): a national board — shipped as `mustakbilpk.py`, **the Pakistani items of the RSS feed the site publishes: 322 of its 500, the list page stating 1 139 open in Pakistan**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.mustakbil.com, rss.mustakbil.com -->
<!-- script: mustakbilpk.py -->
<!-- countries: PK -->
<!-- terms-read: forbids-automation · https://www.mustakbil.com/about/terms · 2026-12-10 -->
<!-- content: measured · **`mustakbilpk.py list` read `https://rss.mustakbil.com/jobs-rss` and `/jobs/pakistan` on 2026-12-08 22:46:25–22:46:28 UTC: 500 items, 322 `country: Pakistan`, 322 distinct jobs emitted**, posted 2026-11-22 to 2026-12-08; title, employer, city, category and date on all 322; 246 employers; Lahore 143, Karachi 88, Islamabad 46, Rawalpindi 15 · 2026-12-08 -->
<!-- witness: the list page's own «1,139 open jobs in Pakistan» (`totalCount: 1139` in its transfer state) — printed beside the feed's 322, never their denominator: the feed is a window of the 500 newest ads across every Mustakbil country · 2026-12-08 -->
<!-- terms: forbids-automation · the list of what users must not do · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the list of what users must not do:

> «Scrape, crawl, harvest, mirror, frame, or otherwise extract content or data from the Services using any automated means, or attempt to bypass any access controls, rate limits, or technical protection measures.»

<https://www.mustakbil.com/about/terms>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.mustakbil-pk.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `mustakbilpk.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Mustakbil's Pakistani instance; its Eswatini page is `mustakbil.md` (#1385). Measured for
Pakistan's second-adapter level, 2026-12-08 22:43:41–22:46:28 UTC; issue #1847.** The
public service is read by `jobsgovpk.py`; Rozee, PaperPk and Rozgar are excluded by the
owner (14.09). The data's address was read in the page; no tab was opened.

```
rules        www.mustakbil.com/robots.txt   2 338 B — `*`: `Allow: /`; withheld only /clearCache, the ad-slot
                                            images, the review form, /people/; no `Crawl-delay`, no Claude token
                                            named. rss.mustakbil.com/robots.txt redirects to it → `certain: False`
the list     /jobs/pakistan                 200: 20 ads; transfer state `totalCount: 1139`, `pageSize: 20`,
                                            `hasMore: true`; the next page's call is built at runtime in a chunk the
                                            page does not load, and guests are metered (`/ws/usage/guest`)
the feed     rss.mustakbil.com/jobs-rss     linked by the list page: RSS 2.0, 500 items, every country
```

## What it reads, and what it says it did not

One request for the feed, one for the list page's count, two seconds apart. The feed is
the 500 newest ads across every Mustakbil country (Pakistan 322, Egypt 54, Saudi Arabia 18,
United States 15 on 2026-12-08): the run keeps `country: Pakistan`, prints the window's
dates and the stated count beside them. **The list's own pagination is never composed**:
its address is not written anywhere the page loads.

The feed writes its titles with the place appended («… Jobs in Lahore, Pakistan»); they
are emitted as served. Its `pubdate` escapes the «+» twice (`&amp;#x2B;0000`): the parser
drops the offset and reads the date as written, which is all that is emitted.

## What never leaves

The summary (`description`, `content:encoded`), the image, the ad pages, CVs. Title and
employer are scrubbed of e-mail addresses and telephone numbers; none was found on the run.
