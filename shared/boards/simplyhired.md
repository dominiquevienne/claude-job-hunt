# Board adapter — SimplyHired (`www.simplyhired.com`, United States, Indeed, #2909): a national aggregator whose search page carries its jobs in its own Next.js data; `simplyhired.py` reads the first pages of its «remote» search under Claude-User — **on by default, the owner's Q108 (2027-01-01) under Q52**

<!-- verified: 2027-01-01 -->

<!-- hosts: www.simplyhired.com -->
<!-- script: simplyhired.py -->
<!-- countries: US -->
<!-- terms-read: permitted-in-writing · https://www.indeed.com/legal#tos · 2026-12-31 -->
<!-- content: measured · `robots.txt` (2027-01-01 15:53:32Z, 919 B, md5 45607e58aa6a, under Claude-User): `*` refuses `/a/job-details/`, `/job-id/`, `/job-post/`, `/serp$`, `/serp?`, `/c/jobs-api/`, `/out?r=` among others, and not `/search` or `/job/`; a group naming `ClaudeBot`, `anthropic-ai`, GPTBot and others refuses `/`; `Claude-User` is not named; no `Crawl-delay`. `/search?q=remote&l=united+states` (the home page's own link; 2027-01-01 15:53:36Z, 458 323 B, md5 bcf7c05703ea, HTTP 200 under Claude-User): `__NEXT_DATA__` holds 20 jobs and `resultCount` 105 877; `simplyhired.py list --from` on that saved page read 20 of 20. The only list page fetched; **no adapter run** · 2027-01-01 -->
<!-- witness: the page's own `resultCount` (105 877 on 2027-01-01; «Top 98726 Remote Jobs in United States» in the pilot's tab of 2026-12-31) printed beside the jobs read — a declared sample of one search, not a match · 2027-01-01 -->

**What it is:** SimplyHired is a US job aggregator run by Indeed. Its `robots.txt`, its terms and its job data are Indeed's.
The Atlas page États-Unis named it «à construire» (#949); this card and #2909 answer that.

## The rules and the name we send

`robots.txt` read 2027-01-01 15:53:32Z (the pilot read the same groups in a tab on 2026-12-31; our client had a
Cloudflare 403 on 2026-12-25, so that earlier miss counted as an absence of rules, `certain: False`):

- a group naming `008`, dotbot, SemrushBot, PetalBot, GPTBot, CCBot, **`anthropic-ai`**, FacebookBot, AmazonBot,
  Applebot-Extended, Bytespider, Baiduspider, cohere-training-data-crawler, FriendlyCrawler, img2dataset, **`ClaudeBot`**,
  meta-externalagent and GoogleOther: `Disallow: /`;
- **`Claude-User` is not named**, so `*` answers for it: `/discover`, `/a/job-details/`, `/a/job-alerts/`, `/serp$`,
  `/serp?`, `/a/special-searches/`, `/a/trends/`, `/account/`, `/ask/questions/`, `/ask/users/`, `/job-id/`,
  `/job-post/`, `/c/jobs-api/`, `/c/jobs-widget/`, `/a/jobtrends/`, `/out?r=`, `/post-jobs/*`, `/search/advice`,
  `/hr-tools`, `/app_sitemap_index.xml` are refused. `/search?…` and `/job/…` are not.

Owner, Q41 (2026-12-10): the more permissive of our two names, and the request goes out under it. So the adapter sends
**Claude-User** on every request and guards every URL for `claude-user`. If the rules refuse the list to `claude-user`,
nothing is sent.

## What the terms of use say

`/about/terms-of-service` redirects to Indeed's terms, `https://www.indeed.com/legal#tos` (read by the pilot in a tab
on 2026-12-31, 12:16–12:33Z, owner's Q102). Under «DO NOT, directly or indirectly»:

> «Use any automated system (bots, scrapers, spiders, AI or Agentic AI) to access, data-mine, or submit content to the
> Site, in bulk or otherwise, without Indeed's express written permission (we conditionally grant permission to crawl the
> Site solely as outlined in our robots.txt file).»

The same item goes on: «You may not crawl, scrape, extract data from, reproduce, duplicate, copy, sell, exploit, trade or
resell any part of the Site or access the Site for the development, training, fine-tuning, or improvement of any
third-party machine learning model…». Another item forbids accessing «any data, especially personal data, by automated
means or otherwise, without permission». No sum of money is named.

Allowed in writing: «Use any automated system (bots, scrapers, spiders, AI or Agentic AI) … without Indeed's express written permission (we conditionally grant permission to crawl the Site solely as outlined in our robots.txt file)»

**The reading** (owner, 2027-01-01, Q108 «1. a», on #2909, under Q52 «toujours utiliser le plus permissif»,
`shared/reading-terms.md`): the clause that forbids automated systems, AI named, grants crawling itself, as `robots.txt`
outlines it, and that file does not refuse `Claude-User` on `/search` or `/job/`. **The board is on by default**, under
Claude-User. Unlike Indeed's own card (`indeed.md`), where the rules name `Claude-User` in a group of their own, here the
permission is the terms' parenthesis read with the `*` group; the owner ruled on that case by name. Every path `*`
refuses stays refused, and the click and apply links (`/out?r=`) are never kept. **Nothing this adapter emits is used
to train a model** (the clause's second sentence). If the parenthesis leaves the terms, or the rules refuse the list to
`Claude-User`, the clause applies in full and the board is to be turned off.

## What the script reads

`/search?q=remote&l=united+states`, the address the home page links («Remote Jobs - United States»), never rebuilt:

- **The page data:** a Next.js page; `__NEXT_DATA__` → `props.pageProps` holds `jobs` (20 a page), `resultCount`
  (the stated total) and `currentPageNumber`.
- **Paging is by an opaque cursor.** The next page is the `href` of the pager's own «Next page» link
  (`data-testid="pageNumberBlockNext"`), followed as written, never composed; the script refuses a link that leaves the
  search. Jobs are deduplicated by `jobKey`. A run reads the first `--pages` (default 5).
- **This is a declared sample** of one search set against its stated total, never the board.
- **Each job becomes one record:** `jobKey` (the ledger key), the address `/job/<jobKey>` (the page's own `botUrl`),
  title, company as `employer`, place, the salary as shown («$22.75 - $27.00 an hour»), job types, remote attributes,
  `posted` (the date the job reached Indeed, `dateOnIndeed` in epoch milliseconds, as a UTC date) and `sponsored`.
  `country` is US. No summary is carried. An e-mail address or a telephone number in a title is withheld and declared.
- **Partial runs (exit 6):** a job whose `botUrl` is not `/job/<its jobKey>`, or with no title. A page with no
  `__NEXT_DATA__` jobs list is a misreading, not an empty board.
- **A Cloudflare challenge served to our client** (the 403 of 2026-12-25) stops the run and says so: the route is then
  the user's own browser (Q40). They save the list page from it and pass it with `--from FILE`, which reads that one page
  and sends nothing.

*Measured 2027-01-01:* one GET of the list under Claude-User answered 200, and the saved page read 20 of 20 jobs against
105 877 stated; 17 of the 20 show a salary; `posted` ran from 2026-02-27 to 2026-12-30; none was sponsored. No adapter run was made against
the host.
