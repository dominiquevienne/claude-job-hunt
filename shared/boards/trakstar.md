# Board adapter — Trakstar Hire (formerly Recruiterbox), ATS, `<employer>.hire.trakstar.com`: the openings of one employer, shipped as `trakstar.py` — **two employers read whole: 5 of 5 and 167 of 167**

<!-- verified: 2026-12-11 -->

<!-- hosts: hire.trakstar.com -->
<!-- script: trakstar.py -->
<!-- countries: * -->
<!-- terms-read: no-clause · https://mitratech.com/legal-notice/trakstar/acceptable-use-policy/ · 2026-12-11 -->
<!-- content: measured · **`trakstar.py list`, 2026-12-11 16:50:56–16:51:07Z, exit 0 twice: `cheesecakelabs` 5 emitted of 5, `bonaventureseniorliving` 125 of 167 with `--max-age 60`, the other 42 set aside.** One advert read by `ad`, one found open by `check` · 2026-12-11 -->
<!-- closure: both · the feed carries the open openings only, and an address that holds no advert answers 404: one made-up id asked once, 2026-12-11 at 16:48Z. No advert known to be closed was read · 2026-12-11 -->
<!-- witness: the total the employer's page writes (`total_jobs`): 5 and 167, equal to the feed and to the sitemap, with the same ids · 2026-12-11 -->

**What it is:** an ATS of Mitratech, formerly Recruiterbox. One employer at a time, by the first word of its careers
address. **There is no directory**: the user gives the address.

**The terms: no clause forbids a visitor's automated reading.** Three texts were read on 2026-12-11, and who each one binds matters:

- **The acceptable use policy binds whoever uses the service**, `hire.trakstar.com` named: no robot, no scraping, no sum.
  Two of its bans touch us. One is collecting «personal data about third parties without their knowledge or consent»: no
  contact is read. The other is overloading the site: two requests for a whole employer.
- **The subscription agreement binds the client who buys the tool**, not a candidate: «Client may not: (i) transmit any
  code […] that attempts to automatically gather information from the screen (screen scraping)» (1.7 b,
  <https://mitratech.com/legal-notice/trakstar/trakstar-terms-and-conditions/>).
- The privacy policy (<https://mitratech.com/privacy-policy/>) has no word on robots.

The employer's page links none of them. An employer may have terms of its own on its own site: not read.

**The rules, host by host:** each employer's host says `Allow: /` to everyone, except `/prepare*` and
`/published_jobs_list_v2*`, never asked. **`hire.trakstar.com` alone is another host, and its rules close it to everyone**:
the adapter never asks it. No delay is written; 2 s between requests is ours.

**The route:** the page of the employer gives the total and the address of its RSS feed (`/jobfeeds/<account>`); the feed
carries every opening, where the page shows 25 at a time. Two requests, no key, no account, no browser. An advert is
`/jobs/<id>/`, with a `JobPosting`.

**Commands:** `list --tenant cheesecakelabs [--place Oregon] [--max-age 60] [--limit N]`, `ad <url>`, `check <url>`.

**Traps:**

- **An employer without openings is not an unknown one**: the first states 0 (Trakstar's own page that day), the second
  answers 404. A page without its total is a misreading, exit 6, never a zero.
- **The feed and the page are set against each other.** When they differ the run says so and ends with exit 6.
- **The date is the day of posting.** The sitemap's date is the last change: later on 12 of the 172 openings, the same on
  the others. Openings stay for months: 42 of the 167 were posted more than 60 days before.
- **No closing date, state or country was filled** on the 172 openings. The place is what the employer typed
  («Washington, Vancouver», «Remote»), so `--place` searches that text and `country` stays empty rather than guessed.
- **An advert's `JobPosting` writes the word «None»** for what is missing, and escapes its HTML twice. Its postal code can
  be there on a post that is fully remote: do not read it as a place of work.
- «Fully remote» is on the employer's page and not in the feed: it is not emitted.
- A list can hold a «Talent Pool», which is not a vacancy; nothing marks it.

**Ticket:** #2348 (adapter).

**Never:** the application form, an account, a CV, a contact.
