# Board measurement — ite wiki, työpaikat (`www.itewiki.fi`, Finland): an IT directory with a jobs section — **its lists are refused in writing; its declared jobs sitemap holds 2 502 addresses**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.itewiki.fi -->
<!-- script: none -->
<!-- countries: FI -->
<!-- terms-read: none-found · https://www.itewiki.fi/yksityisyys-ja-tietosuoja · 2026-12-10 -->
<!-- content: indeterminate · **the rules refuse `/list/` to everyone; the declared `write/sitemaps/jobs.xml` (200, 07:21:09 UTC) holds 2 502 addresses. No advert was opened, so how many are open is not known** · 2026-12-10 -->
<!-- witness: none — 2 502 is the number of addresses, not of open jobs · 2026-12-10 -->

**No terms of use found**, 2026-12-10 at 18:24Z: The site links a privacy page and a page about the service; no terms of use.

**What it is:** A Finnish directory of IT companies with job adverts.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **`Disallow: /list/` binds every route, a tab included**, except an `override_robots` set by the user.
- The sitemap is declared and open: one advert read would say whether a date lets us keep only the open ones.

**Ticket:** #2131 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
