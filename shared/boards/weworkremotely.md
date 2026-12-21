# Board adapter — We Work Remotely (`weworkremotely.com`, remote work, worldwide): employers publish their own adverts — **2 004 open adverts emitted from the 12 RSS feeds the board's RSS page writes**; adapter `weworkremotely.py` (#2615)

<!-- verified: 2026-12-20 -->

<!-- hosts: weworkremotely.com -->
<!-- script: weworkremotely.py -->
<!-- countries: * -->
<!-- terms-read: no-clause · https://weworkremotely.com/terms-and-conditions · 2026-12-20 -->
<!-- content: measured · **`weworkremotely.py list`, 2026-12-20 17:29:07–17:29:31Z, exit 0, under Claude-User — 2 004 emitted, 2 004 distinct adverts in the 12 feeds (2 166 items), 0 past `expires_at`, 0 unreadable.** Region: «Anywhere in the World» 1 358, «USA Only» 432, «Canada Only» 70, «Asia Only» 38, «Europe Only» 36; 263 name the countries a candidate may be hired from · 2026-12-20 -->
<!-- witness: each item's `expires_at`, against the run's instant · 2026-12-20 -->
<!-- route: http · 2004 · 2026-12-20 -->

**What it is:** We Work Remotely is a job board for remote work, where employers publish and pay for their own adverts.
The pilote accepted it on 2026-12-20 under the owner's rule that every board deserves an adapter. Issue #2615.

## Why `countries: *`

The board has no country instances. Each advert says where a candidate may be from: `region` («Anywhere in the World»,
«USA Only», «Europe Only»…), and, for 263 of the 2 004, `country`, a list of countries with their flags. **That is
hiring eligibility, not a workplace**, and not a part of the board. So the card declares `*` (a global board, see
`EveryCardDeclaresItsCountries`), the record's `country` is `null`, and the list goes into the record's `eligible`.

## The rules, the challenge, the terms and the name we send

- **Rules** (`robots.txt`, 200, 297 B, 2026-12-20 17:27:09Z): `*` allows `/` and refuses `/admin/`, `/account/`, the
  job-seeker account and profile, `/manage-company/` and the token links. The request goes out under **Claude-User**.
- **`/` answers our client a Cloudflare challenge** (403, «Just a moment…», 5 510 B, 17:27:09Z). Under Q40 a challenge
  served to our client does not close the tab. In a tab opened at 17:27Z, `/` was served with **no visible challenge**.
  Nothing was clicked through.
- **Terms** (`/terms-and-conditions`, read in that tab): no clause on automated access, robots, scraping, crawling or AI.
  They cover accounts, payments and users' content. So: `no-clause`.
- **The feeds are not challenged.** The «RSS» page (`/remote-job-rss-feed`, read in the tab) writes `/remote-jobs.rss`
  and 11 category feeds. `/remote-jobs.rss` answered our client 200 (910 704 B, 17:28:01Z). The adapter holds those 12
  addresses as the page wrote them on 2026-12-20, since the page itself is challenged for our client. If the page changes
  its feeds, a feed answering 404 is said and the run is partial.

## The record

Each `<item>` gives `title` («Company: Post»), `region`, `country`, `state`, `category`, `type`, `pubDate`, `expires_at`
and `guid`. Items are merged by guid across the 12 feeds: the combined feed carries 10 per category, and the category
feeds carry many more. The record holds the id (the advert's slug), title, employer, region, eligibility, state,
category, contract, posting date, expiry, `remote: true` and the address. **The description is not carried.** An item
past `expires_at` is set aside. An item with no guid on this board, or no title, makes the run partial.

**Old dates are renewals:** 11 adverts carry a posting date before October 2026 (the oldest is 2023-06-21) with an expiry
in the coming weeks. They are still live.
