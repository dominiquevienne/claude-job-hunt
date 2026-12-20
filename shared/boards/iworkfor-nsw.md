# Board measurement — I Work for NSW (`iworkfor.nsw.gov.au`, Australia): the job site of the New South Wales Government — **a real tab of 2026-12-20 is served `/jobs` without a visible challenge, 1745 jobs stated, 15 a page**; our client gets a Cloudflare challenge, so the route is the browser

<!-- verified: 2026-12-20 -->

<!-- hosts: iworkfor.nsw.gov.au -->
<!-- script: none -->
<!-- countries: AU -->
<!-- terms-read: none-found · https://iworkfor.nsw.gov.au/ · 2026-12-20 -->
<!-- content: measured · **a real tab, 2026-12-20 09:4xZ: `/` then `/jobs`, no challenge shown; «Page 1 of 117, showing jobs 1 to 15 of 1745»; page 2 (`/jobs?page=2`, through the page's own pager) holds 15 distinct `/job/<slug>-<id>`, none in common with page 1** · 2026-12-20 -->
<!-- content: indeterminate · **`/` answered our client HTTP 403, a Cloudflare challenge «Just a moment...» (2026-12-20 09:45:19Z, md5 7f7ba10f207d)** · 2026-12-20 -->
<!-- witness: «showing jobs 1 to 15 of N» on the list page · 2026-12-20 -->
<!-- route: browser · 1745 · 2026-12-20 -->

**The search engine for NSW Government vacancies** (nsw.gov.au). It does not carry every agency: NSW Health and TAFE NSW also run their own career systems. Issue #2545.

**Rules** (`/robots.txt`, read 2026-12-20, Cloudflare's managed file): `User-agent: *` gets `Content-Signal: search=yes,ai-train=no,use=reference` and `Allow: /`. `ClaudeBot`, `anthropic-ai` and `Claude-Web` are refused `/` by name. Claude-User is not named, so it falls under `*` (decision of 2026-09-07: a refusal that names ClaudeBot does not bind Claude-User). The signal `ai-train=no` concerns training, which this plugin never does.

**Terms:** none found. Where they were looked for, in the tab, between 09:45:19Z (our client's 403) and 09:46:48Z (the tab closed); the exact minute of each reading was not noted:
- `https://iworkfor.nsw.gov.au/`: every link whose text says terms, conditions, copyright, disclaimer, privacy, legal or accessibility. Only `/accessibility` and `/privacy` came back. The footer reads «NSW Government · Accessibility · Privacy and security · How search works · Contact and Help · Copyright © 2026», and no terms of use are linked.
- `https://iworkfor.nsw.gov.au/privacy`, the whole text (10 195 characters): no robot, scraping, crawling, spider, harvesting or AI. «automatically» appears only in the visitor-logging sentence.

Class: `none-found`.

## The tab of 2026-12-20

The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing. The tab showed none. The page carries a **hidden** «Verify browser» button, which was not touched.

- **List:** `/jobs`, 15 jobs a page, 117 pages. Sorts: Relevance (default), Most recent, A to Z. Filters: location, occupation, agency, work type, salary, advertised date.
- **Pager:** `/jobs?page=N`. Page 2 held 15 jobs, none in common with page 1.
- **A card:** agency, title, category, salary range («$116,981 to $129,492»), work type, location, closing date («18 January 2027»).
- **Job address:** `/job/<slug>-<id>`. No job page was opened.

**No script:** our client is challenged on `/` itself, so there is no HTTP route today.
