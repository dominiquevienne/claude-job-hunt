# Board adapter — Haystack (`haystackapp.io`, 16 countries, exercised for the United Kingdom and Switzerland): shipped as `haystack.py` — **the country hub pages alone, 30 adverts a page read from the state the page serves; no advert page opened; `robots.txt` allows `Claude-User` by name**

<!-- verified: 2026-12-13 -->

<!-- hosts: haystackapp.io, web.haystackapp.io, eu.haystackapp.io -->
<!-- script: haystack.py -->
<!-- countries: GB CH -->
<!-- terms-read: personal-use · https://haystackapp.io/terms-conditions · 2026-12-12 -->
<!-- content: measured · **`checked_run.py run haystack.py list --country united-kingdom --country switzerland` (default sample), 2026-12-13 17:35:33–17:35:40Z, exit 0, contract held: 2 hub pages per country, stopped as a SAMPLE, 113 adverts read, 71 emitted, 42 posted (else listed) more than 30 days ago; 16 name the system they were read from, 55 do not (`feed`); 32 carry no `posted_at`** · 2026-12-13 -->
<!-- witness: the hubs state «Browse 84,706 live jobs in United Kingdom» and «Browse 256 live jobs in Switzerland»; printed, never compared · 2026-12-13 -->

**Found on 2026-09-25 by following the external «Apply» button of a LinkedIn
advert during a `/cover-letter` (#914). Then a British tech board on
`web.haystackapp.io`; on 2026-12-13 a job aggregator on `haystackapp.io` with
hubs for 16 countries.**

## Where the board lives now, and the old hosts

```
https://web.haystackapp.io/robots.txt   403 ×2   919 B   CloudFront «Request blocked»   2026-12-08 and 2026-12-13 17:31Z
https://web.haystackapp.io/roles        403 ×2   919 B
https://eu.haystackapp.io/              403 ×2   919 B
https://haystackapp.io/robots.txt       200 ×2   1 230 B, identical                     2026-12-13 17:31Z
```

The two old hosts still answer CloudFront's «Request blocked» to our client; once
its request id is taken out, the page is the same six times out of six. **That is
the state of two hosts the board has left, not a verdict on the board**: a
browser tab sent to `web.haystackapp.io` on 2026-12-12 was redirected to
`haystackapp.io`, and the board is read there. The old hosts are never asked.

**The rules of `haystackapp.io`** name `Claude-User`, `ClaudeBot` and other
assistants in a group «explicitly allowed, same rules as the general group»:
`Allow: /`, refusing `/admin`, `/auth`, `/app`, `/api/`, `/redirect/` and an
analytics beacon. No `Crawl-delay`; our pace is 2 s a page. Five sitemaps are
declared, among them `sitemap-hubs.xml` (7 134 URLs, of which the country hubs
this tool knows) and `sitemap-jobs-fresh.xml` (four parts of 10 000 adverts).

## What a run reads

- **A hub page**, `/jobs/in/<country>` then `?page=N` as the page writes it. Its
  serialised state holds `jobs:[…]`: one object per advert of the page, with
  `title`, `company`, `city`, `state`, `country`, `work_mode`, `job_type`,
  `salary_min`/`max`/`currency`/`period`, `posted_at`, `activated_at`, `source`.
  A second array, `atsJobs`, is not the page's list and is never read.
- **No advert page.** `/jobs/<uuid>` carries a full `JobPosting` (employer,
  place, dates, `baseSalary` when there is one); the record's `url` points there.
- `--country` takes the 16 slugs of the hubs sitemap; the British hub is the
  default. Only the British and Swiss hubs have been exercised.

## Three things to know before trusting a record

1. **An aggregator.** `employer` is the real employer, as the advert names it.
   `aggregated_from` is the system Haystack read the advert from (`oracle`,
   `greenhouse`, `lever`, `ashby`, `smartrecruiters`, `teamtailor`…) and is
   null when the state says `feed` or `default`, which name none: every
   Swiss advert of 2026-12-13 said `feed`. The run counts both.
2. **The hub is ordered by the day Haystack listed an advert**, not the day the
   employer posted it: page 1 of the British hub held adverts posted in May and
   June 2026, listed again that day. A record is judged on `posted` (the
   employer's date), else on `listed`; `posted` is null when Haystack has none
   (21 of 23 on the first Swiss page).
3. **The salary.** It leaves only when the state carries a bound. An advert
   whose page shows «Salary not listed» carries no figure at all, nor any
   `baseSalary` in its `JobPosting` (2026-12-13): the hidden range of
   2026-09-25 (`salary.visible: false` beside `min`/`max`) is not served any more.

**Never given:** the application. «Auto Apply» and «Quick apply» need a Haystack
account; apply where the advert's page sends you.

## What the terms of use say

Read on 2026-12-12, in a tab (`web.haystackapp.io` redirected to `haystackapp.io`, whose footer links them): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

«If you are a Techie User, you may view and download material from the Services for your personal use only». No robot
is named. **The reading applied:** one person reading for their own search is personal use.
