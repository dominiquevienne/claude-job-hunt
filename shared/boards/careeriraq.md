# Board measurement — CareerIraq (`careeriraq.com`, Iraq): **25 adverts of the last three weeks read in a real tab on 2026-12-10** (pages 1 and 2 of 10); the old ones stay on the list, so the age is read on each card

<!-- verified: 2026-12-10 -->

<!-- hosts: careeriraq.com -->
<!-- script: none -->
<!-- countries: IQ -->
<!-- terms-read: none-found · https://careeriraq.com/ · 2026-12-13 -->
<!-- content: measured · **a real tab, 2026-12-10 07:47:40 UTC: 25 distinct adverts `/jobs/<slug>` on pages 1 and 2, all posted at most 3 weeks before; each page shows the same 8 promoted adverts, then 10 of its own; the pager goes to 10.** Page 10 (07:48:12 UTC) holds adverts of 21/06/2026 to 07/07/2026: past 60 days, not counted · 2026-12-10 -->
<!-- content: indeterminate · **1 bundle of 522 239 B read, 1 data call found, 0 sent**: the «Jobs feed» of `/` (37 783 B, Vite) is `GET https://<project>.supabase.co/rest/v1/jobs?select=title,location,salary_min,salary_max,currency,poster_name,…` with the project's anonymous key, embedded once in `/assets/index-YNbCP7PB.js`. The rules (160 B) give `*` `Allow: /`. Nothing was sent to Supabase: the owner's decision on that key is asked (#1797) · 2026-12-08 -->
<!-- witness: none — no total is stated; pages 3 to 9 were not read · 2026-12-10 -->
<!-- route: browser · 25 · 2026-12-10 -->
<!-- witness-before: none read — the feed is the only source of adverts and it was not called · 2026-12-08 -->

## The tab of 2026-12-10: the route

The owner decided on 2026-12-10: **read it in Chrome**. The page sends its own value itself; our client never sends it, and it is
not extracted from the tab, printed or stored. No script. At most 10 actions, stop at the first sign-in or visible challenge.

**The recipe.** Open `/`; read the `/jobs/<slug>` links; follow the numbered buttons of the pager.

- **The 8 first cards are promoted** and come back on every page: count them once.
- **Read the age on the card.** «13h ago», «3d ago», «3w ago» on the first pages, a full date on the last ones.
  An advert older than 60 days without a closing date is set aside and counted (here, the 10 of page 10).
- **The address `?page=` does not turn the page by itself here**: the buttons were used.
- No advert was opened. An advert page reads a contact address for applications: never emitted.

## Before the decision (2026-12-07 and 2026-12-08)

**What is established:**
- CareerIraq is named by the `jobsiniraq.github.io` directory (see `iraq-hosts.md`). Its
  site is open to every client.
- The board's adverts exist only in the Supabase table the page reads in the browser. The
  HTML carries none.

**What is not established:** the volume, which only the feed would give.

**The question** is the one Nortempo raised (#1025, owner's Q17): reading the feed the way
the page does, with a key re-read from the public bundle on every run and never written. It
went to the owner through the pilot; the decision of 2026-12-10 is above.

## What the terms of use say

Read on 2026-12-13, in a tab: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from its home page. Nothing was found to quote; this is not a permission.
