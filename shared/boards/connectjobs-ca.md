# Board adapter — Connect Nonprofit Jobs (`connectjobs.ca`, Canada): the board of the Ontario Nonprofit Network, shipped as `connectjobs_ca.py` — **11 adverts in the sitemap, 11 opened, 11 emitted**

<!-- verified: 2026-12-10 -->

<!-- hosts: connectjobs.ca -->
<!-- script: connectjobs_ca.py -->
<!-- countries: CA -->
<!-- terms-read: none-found · https://connectjobs.ca/about/ · 2026-12-10 -->
<!-- content: measured · **`connectjobs_ca.py list`, 2026-12-10 19:56:31–19:56:54Z, exit 0: 11 adverts in the sitemap, 11 opened, 11 emitted, 5 with a closing date** · 2026-12-10 -->
<!-- witness: the sitemap's 11 advert addresses, all opened · 2026-12-10 -->

**What it is:** the job board of the Ontario Nonprofit Network, the province's network of non-profits
and charities.

**No terms of use found**, 2026-12-10 at 18:24Z: the footer links «About», «Contact» and a FAQ.

**The rules**, read on 2026-12-10 at 19:55:35Z: Cloudflare's managed text. `ClaudeBot` is refused,
`Claude-User` is not named and `*` is open. The signal is `search=yes, ai-train=no, use=reference`: the
facts and the link are kept, never the advert's text. 2 s between requests is ours.

**The route:** `job_listing-sitemap.xml`, then the `JobPosting` of each advert. The list page is filled
by script and carried only the 10 latest.

**Traps:**

- **`validThrough` is the day the listing leaves the site, not the closing date.** One advert says
  «Closes: Jan 10, 2027» and carries 2027-03-07; another says «Until Filled» and carries 2027-01-26.
  `closes` is the page's own «Closes:» line, or None (6 of the 11).
- An advert with no closing date is set aside 60 days after its posting, as everywhere (`--max-age`).
- The place is a region («All Ontario», «York Region»): `region`, never `place`. The town, the pay and
  remote work are in the advert's text only.
- The same title can stand twice for one employer: two adverts, two addresses.

**Never:** an account, a CV or a job-seeker section, a contact.
