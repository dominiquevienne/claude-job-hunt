# Board adapter — PageUp «careersite» (the newer PageUp product), on the employer's own careers host: one employer's openings from the sitemap its rules declare, shipped as `pageup_careersite.py` — **Yooralla 11 of 11, Duratec 5 opened of 42**

<!-- verified: 2026-12-12 -->

<!-- hosts: careersite.pageuppeople.com -->
<!-- script: pageup_careersite.py -->
<!-- countries: AU -->
<!-- terms-read: personal-use · https://www.duratec.com.au/disclaimer/ · 2026-12-12 -->
<!-- content: measured · **`pageup_careersite.py list`, 2026-12-12 09:33:51–09:35:25Z, exit 0 twice: `jobs.yooralla.com.au` 11 adverts in the sitemap, 11 opened, 11 emitted; `careers.duratec.com.au` 42 in the sitemap, 5 opened (`--max-ads 5`), 5 emitted** · 2026-12-12 -->
<!-- closure: detail · an advert that is gone answers 404: one made-up address on careers.duratec.com.au, asked once, 2026-12-12 at 09:35:44Z. `validThrough` is not a closing date (below) · 2026-12-12 -->
<!-- witness: the sitemap the rules declare, the one inventory the site serves: 11 and 42; the search page writes no count in its served HTML · 2026-12-12 -->

**What it is:** PageUp's second careers product, a Rails application. It is not the classic site `pageup.py` reads
(`/cw/<lang>/listing/`). It serves `/jobs/search` and `/jobs/<slug>`, on the employer's own domain
(`careers.duratec.com.au`, `jobs.yooralla.com.au`, `careers.sapowernetworks.com.au`) or on a
`<hash>.careersite.pageuppeople.com` host. One employer at a time, by its careers host. **There is no directory.**

**Which product a host runs is read in its `robots.txt`.** The careersite refuses `/pages/*/blocks/` and
`/jobs/search?query=`, writes `Crawl-delay: 5`, and declares the employer's sitemap. The classic site, including on some
`*.careersite.pageuppeople.com` hosts served as `/en/listing/`, refuses `/admin`, `/awake`, `/uat`… That one is #2383.
The adapter stops (exit 2) on rules that are not the careersite's.

**The terms: which text binds what.** All read on 2026-12-12, before any advert of the host they cover:

- **PageUp's own:** the «PageUp Group API Terms of Use» (<https://developers.pageuppeople.com/Terms>, last updated
  2022-11-04, served as an image). They govern a registered developer's use of PageUp's APIs, with an account and
  credentials. They name no robot and say nothing of a careers site's visitors. They are the only terms PageUp publishes.
- **Duratec** (<https://www.duratec.com.au/disclaimer/>): its material «may not be copied, reproduced, republished,
  downloaded, posted, broadcast or transmitted in any way except for your own personal, non-commercial use». No robot is
  named. Hence `personal-use` above.
- **Yooralla:** its home page (<https://www.yooralla.com.au/>) links no terms of use.
- **SA Power Networks** (read 2026-12-10, #835): «You must not reproduce any content on this site without first obtaining
  SA Power Networks' permission». No robot is named.

Each new employer's terms are read before its first advert. The adapter keeps facts and the address, never the advert's text.

**The route:** the sitemap the rules declare, on the same host, lists every advert with its `lastmod`. The newest are opened
first; each page carries a full `JobPosting`. **The search page is never asked**: its rows were not in the served HTML
(SA Power Networks, 2026-12-08), and `?query=` is refused. Other instances differ: the «career pages» of the WA and
Tasmanian governments serve their cards and count in `/jobs/search` (2026-12-20), read by `_careerpages.py`
(`wa-jobs.md`, `tas-jobs.md`). 5 s between requests, as the host writes.

**Commands:** `list --host careers.duratec.com.au [--query engineer] [--max-ads 60 | --full] [--max-age 60] [--limit N]`,
`ad <url>`.

**Traps:**

- **`validThrough` is not a closing date.** The 16 adverts read all said 2027-03-11T19:30:39Z, whether posted on
  2026-09-23 or 2026-12-10. It is the time the page was made, plus 90 days. It is not emitted; the posting date and
  `--max-age` decide.
- **The employer is named «<Name> Careers»** in `hiringOrganization` (`Duratec Careers`, `Yooralla Careers`), as served.
- **A slug can say the wrong country**: `support-coordinator-various-locations-vic-united-states` is in Victoria,
  Australia. The country comes from the `JobPosting`, never from the address.
- Duratec lists standing «Expression of interest» entries alongside its vacancies; nothing marks them.
- 5 s a page: `--max-ads 60` takes five minutes. `--full` on Duratec's 42 takes about four.

**Ticket:** #835 (adapter).

**Never:** the application form, an account, a CV, a contact, the search with `?query=`.
