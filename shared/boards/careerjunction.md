# Board adapter — CareerJunction (`www.careerjunction.co.za`, South Africa): a national job board — shipped as `careerjunction.py`: `/jobs/results?page=N` as far as the pager names, from the cards — **517 open emitted of 538 read, 21 expired cards set aside; no total stated**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.careerjunction.co.za -->
<!-- script: careerjunction.py -->
<!-- countries: ZA -->
<!-- terms-read: forbids-automation · https://www.careerjunction.co.za/about/terms · 2026-12-10 -->
<!-- content: measured · **`careerjunction.py list`, 2026-12-09 16:48:31–16:49:29Z, exit 0: 22 pages of the 22 the pager names, 0 unread, 538 distinct cards, 0 repeated; 21 read «Job expired on YYYY/MM/DD» (as old as 2023) and are not emitted; 517 emitted, against the pager's 22 × 25 = 550 at most — the site states no total.** Cape Town, Johannesburg and «South Africa» lead the places. ab's measurement of 15:36:21Z is kept below. · 2026-12-09 -->
<!-- witness: none — no total stated; the pager's last page × 25 is a bound, not a count · 2026-12-09 -->
<!-- terms: forbids-automation · «Restrictions on Website usage» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Restrictions on Website usage»:

> «using any robot, spider, other automatic device or manual process to monitor or copy any part of the Website»

<https://www.careerjunction.co.za/about/terms>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.careerjunction.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `careerjunction.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**The route:** the root's search form posts to `jobs/results`. That list is server-rendered and
writes its own pager. The adverts are `.aspx` pages ending in `-job-<id>`.

**Also measured for ZA the same day:**
- `www.pnet.co.za`: the root is 200, but a category list (`/jobs/accounting_auditing`) answers a
  1 865-byte «Challenge Validation» page that reloads itself. That is a challenge to the client.
  Since the owner's answer to Q40 (2026-12-10, «40: oui») a tab that displays without a visible challenge
  would be a route; no tab has been opened yet.
- `www.careers24.com`: 403 «Attention Required! | Cloudflare» on `/`.

## Shipped 2026-12-09 (#1976): `careerjunction.py`

**The route.** `/jobs/results` (the home page's search form `action`), then `/jobs/results?page=N`
as the page writes it, up to the highest page number the pages read name. **No advert page is
read:** the record comes from the card — id, title, employer, salary as shown, position, place,
«Posted …», and «Expires in N days» (the run's date + N gives `closes`). **Only `KEEP` leaves**
(#75). The `?PerPage=100` link is `rel="nofollow"` and never followed. 2 s between requests.

**Expired adverts stay on the list.** 21 of 538 cards read «Job expired on YYYY/MM/DD», some
from 2023. They are read, counted, and never emitted. **No total is stated** anywhere the
adapter reads, so the run line sets «emitted N» against the pager's last page × 25 and says so.

