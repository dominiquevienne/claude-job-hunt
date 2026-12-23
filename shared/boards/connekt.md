# Board — Connekt (`www.connekt.africa`, «Jobs in The Gambia»): **the domain does not exist in DNS (NXDOMAIN, 2026-12-22)**; no script, nothing read (#2717)

<!-- verified: 2026-12-22 -->

<!-- hosts: www.connekt.africa, connekt.africa -->
<!-- script: none -->
<!-- countries: GM -->
<!-- terms-read: unreadable · https://www.connekt.africa/ · 2026-12-22 -->
<!-- content: indeterminate · **nothing was read on either of 2 host names: `www.connekt.africa` and `connekt.africa` do not resolve, and the zone answers NXDOMAIN; 0 requests reached a host** · 2026-12-22 -->
<!-- witness: none · 2026-12-22 -->
<!-- route: none · `www.connekt.africa` and `connekt.africa` have no A or CNAME record and the zone answers NXDOMAIN (2026-12-22 ~10:58Z); remeasure on 2027-01-05 · 2026-12-22 -->

**What it is:** a web search on 2026-12-22, during the coverage pass on Gambia, returned
`https://www.connekt.africa/jobs`, titled «Jobs in The Gambia — Latest Vacancies». The snippet described government,
NGO, UN, banking, ICT and private-sector vacancies in Banjul, Serrekunda, Kanifing and beyond. Issue #2717.

**What was measured, 2026-12-22:**

- `bin/fetch-body.py https://www.connekt.africa/robots.txt` ended at name resolution (`Errno 8`). No request reached
  any host.
- `dig`: `www.connekt.africa` and `connekt.africa` have no A and no CNAME record, and `connekt.africa` answers
  **NXDOMAIN**. The domain is not delegated at all, which is more than a server that is down.

So the search engine indexes a site that has no name today. It may be a lapsed registration or one not yet live.
**Nothing about the board is known beyond the search snippet.** The rules, the terms and the list are unread, and
`terms-read: unreadable` says only that.

**This card does not declare the host closed.** That needs the owner. It dates a measurement. **Remeasure on
2027-01-05:** if the name resolves, take robots, then the terms from `/`, then the list, in that order. `countries: GM`
is the snippet's own claim and nothing more; it counts nowhere while the route is `none`.
