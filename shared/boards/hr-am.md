# Board adapter — HR.am (`www.hr.am`, Armenia): tenant 21 of the HR.ge platform — `hrge.py search --tenant 21`, **the whole list on one page: 54 distinct ads = the page's `"totalCount":54`**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.hr.am, hr.am -->
<!-- script: hrge.py -->
<!-- countries: AM -->
<!-- terms-read: no-clause · https://www.hr.am/assets/documents/terms-21.hy.pdf · 2026-12-12 -->
<!-- content: measured · **`hrge.py search --tenant 21` read `www.hr.am/jobs/today` on 2026-12-09 00:13:16 UTC: 54 links, 54 distinct ads, `country: AM` on all; `hrge.py ad --url https://hr.am/announcement/503511` (00:13:21–00:13:22 UTC) found tenant 21 from a URL without `www.`** — title, employer, publish date 2026-11-20, deadline 2026-12-19; the payload's contact e-mail withheld · 2026-12-09 -->
<!-- witness: `"totalCount":54` in the page at 00:11:28 UTC — 54 distinct read on the run, equal · 2026-12-09 -->

**Second national board for Armenia's second-adapter level, after `jobam.py`; the public
service (`e-work-am.md`) did not answer. Named on the Armenia page; measured 2026-12-09
00:11:04–00:13:22 UTC; issue #1854.** The platform and its allow-list are those of
`hr-ge.md`: one script, one API host (`api.p.hr.ge`), one tenant number per brand.

```
rules        hr.am/robots.txt     110 B — `User-Agent: *` / `Allow: /`; no Crawl-delay;
                                  Sitemap: api.p.hr.ge/public-portal/tenant/21/… — the discovery
the list     /jobs/today          hr.am redirects to www.hr.am; 54 ads, "totalCount":54
the pager    ?p=1, ?p=2           404 both — the brand's whole list is the one page
the ad       api.p.hr.ge/…/tenant/21/api/v3/announcement/<id>   the Georgian shape
```

**What differs from the Georgian brands**: the tenant number (21, beyond the «7 upward answer
500» measured in September from 7 up — 21 answers); one page, no `?p=`; and `country: AM` on
its records (the Georgian tenants now say `GE`). A URL written `hr.am/…` finds tenant 21.

Contacts, the description (unless `--with-text`), and `similarAnnouncements` never leave —
see `hr-ge.md`.

## What the terms of use say

Read on 2026-12-12: the PDF «Ստանդարտ ծառայության պայմաններ» (standard terms of service), linked from the home page, was searched in Armenian for the same words.

These are the terms between HR Agency and its client, who posts adverts. The ban on reproducing or copying the site's
material binds «Հաճախորդ» (the client). No robot and no rule binding a reader of the adverts is named.
