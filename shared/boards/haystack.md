# Board measurement — Haystack (`web.haystackapp.io`, United Kingdom): a UK tech job board — **on 2026-12-08 every path of both its hosts answers CloudFront «Request blocked» (403, 919 B), the rules file included**; nothing of the board read; consigned, not defeated; no adapter

<!-- verified: 2026-12-09 -->

<!-- hosts: web.haystackapp.io, eu.haystackapp.io -->
<!-- script: none -->
<!-- countries: GB -->
<!-- terms-read: personal-use · https://haystackapp.io/terms-conditions · 2026-12-12 -->
<!-- content: indeterminate · **re-checked 2026-12-09 (level 6): `https://web.haystackapp.io/roles` 403 ×2, 919 B, md5 520c1e8e12ea / b57807d3122c (moving), 21:10:06Z, CloudFront's «Request blocked»; robots.txt still unread (`no-rules-403`). No tab: the body is not stable, so bound 0 is not established** · 2026-12-09 -->
<!-- content: indeterminate · **`https://web.haystackapp.io/robots.txt`, `/roles` and `https://eu.haystackapp.io/` answer HTTP 403 ×2, 919 B each, md5 moving (938a58ae5854 / 063e82fb4775, 249bd20e08b4 / 987c98938bdf, 7d51deb130f6 / 91569649b8e5) — CloudFront's «ERROR: The request could not be satisfied — Request blocked», under the declared identity, 02:32 UTC; the rules file could not be read (absence of rules, `certain: False`). On 2026-09-25 a role page had answered 200 (241 826 B) to the same client** · 2026-12-08 -->
<!-- witness: none — nothing was served · 2026-12-08 -->

**Found on 2026-09-25 by following the external «Apply» button of a LinkedIn
advert during a `/cover-letter` (#914); this card written 2026-12-08 at the
pilot's request, on the measurement of that day.**

```
https://web.haystackapp.io/robots.txt   403 ×2   919 B   CloudFront «Request blocked»
https://web.haystackapp.io/roles        403 ×2   919 B
https://eu.haystackapp.io/              403 ×2   919 B
```

**A web application firewall in front of the app, on both hosts and on the rules
path itself.** The body is the same size everywhere; its fingerprint moves
because it carries a request id. It is consigned and never defeated (borne 2);
there is no browser route for an anti-bot (pilot, 2026-12-08).

## What was read on 2026-09-25, for the day the host answers

- Each advert lives at `/roles/<24-hex id>`, a Next.js page whose whole state is
  in `__NEXT_DATA__` → `props.pageProps.__APOLLO_STATE__` (`Job:<id>`,
  `Company:<id>`); no `JobPosting` JSON-LD.
- **LinkedIn shows the platform as the employer**: the real employer is only on
  the Haystack page. **LinkedIn's date is not the advert's**: `created` decides
  (`boosted: true` re-publishes).
- **The salary may be hidden by the employer**: `salary.visible: false` with
  `min`/`max` still in the served data, the page showing «Competitive».
  **Recommendation (2026-12-08): when `visible` is false, no figure is emitted**
  — read like Jobandtalent's `hideCompanyInfo` (#1671): the data a board serves
  is not a licence to publish what the employer chose to hide.

## What the terms of use say

Read on 2026-12-12, in a tab (`web.haystackapp.io` redirected to `haystackapp.io`, whose footer links them): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

«If you are a Techie User, you may view and download material from the Services for your personal use only». No robot
is named. **The reading applied:** one person reading for their own search is personal use.
