# Board measurement — SJOB (`www.sjob.gl`, Greenland): Sermitsiaq/AG's job portal — **the front page is open and serves the client, but the list loads from `api.sjob.gl`, whose rules refuse everyone (`Disallow: /`)**; a route only under `override_robots` (#1951)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.sjob.gl, job.sermitsiaq.ag, api.sjob.gl -->
<!-- script: none -->
<!-- countries: GL -->
<!-- content: indeterminate · **`www.sjob.gl/` (200 ×2, 125 435 B, identical md5, 2026-12-09 14:10:58 UTC, Claude-User): 3 `/job-dk/<slug>/<id>` adverts in the HTML, no pager; the page's tagboard loads up to 200 articles from `api.sjob.gl/api/v1/article/…`, and `api.sjob.gl/robots.txt` is `User-agent: *` / `Disallow: /` — not fetched** · 2026-12-09 -->
<!-- witness: none · 2026-12-09 -->

**Measured 2026-12-09 for Greenland's level «the lowest first»; issue #1951.** The Nordic
Council's guide to job-seeking in Greenland names Sermitsiaq/AG's job portal. The newspaper's
own article page links «Se alle jobs» to `https://www.sjob.gl/`, and `job.sermitsiaq.ag`
redirects there.

**The rules:**
- `www.sjob.gl`: `User-agent: *` / `Disallow:`, so nothing is refused.
- `api.sjob.gl`, the host that serves the list: `User-agent: *` / `Disallow: /`, a refusal
  aimed at everyone. A real tab would call that same address, so **bound 1 holds on every
  route**. Only `override_robots`, set by the user, opens it.

**What was not done:** the API was not called, and no advert page was walked.

**Greenland, the same day:** `www.jobindex.gl` also refuses everyone (`Disallow: /`).
