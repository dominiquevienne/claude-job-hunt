# Board adapter — SJOB (`www.sjob.gl`, Greenland): shipped as `sjob.py` — Sermitsiaq/AG's job portal, whose list is on `api.sjob.gl` under `Disallow: /`, so it is read **only under the user's own `boards.sjob.override_robots: true`**, and it has never been run against the refused host

<!-- verified: 2026-12-10 -->

<!-- hosts: www.sjob.gl, job.sermitsiaq.ag, api.sjob.gl -->
<!-- script: sjob.py -->
<!-- route: http -->
<!-- countries: GL -->
<!-- terms-read: none-found · https://www.sjob.gl/ · 2026-12-10 -->
<!-- content: indeterminate · **`www.sjob.gl/` (200 ×2, 125 435 B, identical md5, 2026-12-09 14:10:58 UTC, Claude-User): 3 `/job-dk/<slug>/<id>` adverts in the HTML, no pager; the page's tagboard loads up to 200 articles from `api.sjob.gl/api/v1/article/…`, and `api.sjob.gl/robots.txt` is `User-agent: *` / `Disallow: /` — not fetched** · 2026-12-09 -->
<!-- witness: none · 2026-12-09 -->

## 2026-12-10 — the adapter (#1951)

**Never run against the refused host.** No session of this project called `api.sjob.gl`. Owner,
2026-12-10 (Q39): «&nbsp;le plugin doit offrir à l'utilisateur la possibilité de passer outre mais doit
lui afficher un disclaimer&nbsp;».

- **Without the key**, `sjob.py` requests nothing and exits 7, naming the rule and the line to write:

```yaml
boards:
  sjob:
    enabled: true
    override_robots: true    # the user's line, in the user's name
```

- **With it:** the open front page, for the settings of its «tagboard»; ONE request to the API, built as
  the page's own code builds it (up to 200 adverts); then each advert's page on `www.sjob.gl`, which is
  open. The crossing is printed on every run and repeated in the scan report. The first refusal (401,
  403, 429) stops the run.
- **Where the shape comes from:** the front page (08:00:20Z) and
  `/view-resources/baseview/public/common/build/baseview_dependencie_modules.js` (488 102 B, 08:02:20Z),
  both open: `{"totalCount": N, "result": [{id, title, published_url, tags, …}]}`.
- **The advert page** was read once, 2026-12-10 08:00:33Z: its «FAKTA» box gives «Stillingstype»,
  «Virksomhed», «Ansøgningsfrist» and «Kontakt». **The contact (a name and an e-mail) is never emitted**,
  and it is declared in `withheld_fields`. The advert's text is not emitted.
- **What could not be verified:** how many adverts the list holds, how many pages have the box, the form of
  the Greenlandic adverts. If the answer has another shape, the run stops with exit 6 and says so.
- `country` is `GL` where one of the five municipalities is among the tags; the site files the rest under
  «andet» (other), and those have no country.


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

**Greenland, the same day:** `www.jobindex.gl` also refuses everyone (`Disallow: /`). *On 2026-12-20 the pilot decided that this refusal also closes the way through `www.jobindex.dk` (its Greenland page): see `jobindex.md`, «Greenland is not read through this host».*
