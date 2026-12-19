# Board adapter — Employment News / Rozgar Samachar (`employmentnews.gov.in`, India, #2506): the weekly job journal of the Ministry of Information and Broadcasting, whose home page shows 7 «job highlights» from a public JSON answer; `employmentnews.py` emits each one before its deadline

<!-- verified: 2026-12-19 -->

<!-- hosts: employmentnews.gov.in -->
<!-- script: employmentnews.py -->
<!-- countries: IN -->
<!-- terms-read: personal-use · https://employmentnews.gov.in/policies/copyright · 2026-12-19 -->
<!-- content: measured · `robots.txt` (14:32:17Z, 67 B): `*` with an empty `Disallow`. `/` (14:32:18Z, 752 B) is a React shell, and its bundle `/static/js/main.5b31d4f1.js` (937 774 B) calls `GET /backend/api/home-api?lang=en`. That answer (14:32:53Z, 24 354 B): `success: true`, **7 `jobHighlight` rows** (organisation, posts, post, «last_date» 19 Dec 2026 to 07 Jan 2027, `job_link: null` on all) and 40 showcase advertisements (title and image or PDF, no date field; the 31 that name their issue run from October 2025 to November 2026). **Live run 14:34:37Z: 7 emitted, exit 0**, 574 posts in all · 2026-12-19 -->
<!-- witness: none — the answer states no count of its own; the 7 rows are read whole · 2026-12-19 -->

**Found by the pilote's coverage of countries with three adapters** (2026-12-19, India first).
The National Career Service (`ncs-in.md`, #1794) stays closed: its API takes only encrypted
requests, which we do not reproduce. Employment News is the other public source: the
government's own weekly of central-government, PSU and autonomous-body recruitment.

## What the script reads

One `GET` of `/backend/api/home-api?lang=en`, the call the home page makes. It needs no login,
key or token.

- **Each job highlight becomes one record:** the organisation, the number of posts, the post or
  method of appointment, and `closes` from «last_date». A highlight whose deadline has passed **in
  India** (IST) is not emitted.
- **No link of its own:** every highlight has `job_link: null`, so `url` is the home page that
  shows them. The ledger id comes from organisation, post and deadline.
- **Partial runs:** `success` not true, an empty `jobHighlight` list, or an unreadable row make
  the run partial.

**What is not emitted:** the 40 advertisements of the home page. Each is a printed ad as an image
or a PDF, with no date field. Their titles show issues from October 2025 to November 2026, so
the showcase cannot say which are still open. The full weekly is an e-paper sold by
subscription, and it is not read.

## Terms of use

*Read 2026-12-19 for #2273.* The policy pages are texts inside the site's own bundle. The
copyright policy says no content may be reproduced «without prior permission from the
Publications Division». It then permits «Limited reproduction of material for personal and
non-commercial use … provided that the source is clearly acknowledged». The hyperlinking policy
says prior permission is not required to link. No clause names automated access. The result is
`personal-use`, by the precedent of `ilan-gov-tr.md` and the PBH card: the user reads for their
own job search, and each record names its source (`published_by`).
