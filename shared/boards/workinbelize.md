# Board adapter — Work in Belize (`www.workinbelize.com`, Belize): a job board for Belize — **«205 opportunities» on 2026-12-22, 205 of 205 emitted, from 90 employers**; adapter `workinbelize.py` (#2691)

<!-- verified: 2026-12-22 -->

<!-- hosts: www.workinbelize.com -->
<!-- script: workinbelize.py -->
<!-- countries: BZ -->
<!-- terms-read: no-clause · https://www.workinbelize.com/terms · 2026-12-22 -->
<!-- content: measured · **`workinbelize.py list`, 2026-12-22 09:14:00–09:14:41Z, exit 0, under Claude-User — «205 opportunities», 21 pages, 205 distinct, 205 emitted, 0 unreadable, every page linked from a page read.** Posted 2026-09-09 to 2026-12-21; 90 employers, the largest 18, 16 and 10 jobs; 15 from verified employers, 9 remote, 4 without a place. Against Belize Job Hub (#2689) read the same morning: 10 postings with the same title and employer, 5 employers on both · 2026-12-22 -->
<!-- witness: the list's own «205 opportunities», against the distinct job slugs read · 2026-12-22 -->
<!-- route: http · 205 · 2026-12-22 -->

**What it is:** a job board for Belize, filed by district, town and industry, with salary and company pages. Employers
post themselves; those who manage their own listings carry a «Verified employer» badge. Found on 2026-12-22 by the
same web search as Belize Job Hub, during the coverage pass on the countries with one adapter. Issue #2691.

**Why it matters for a user:** with Belize Job Hub it is one of two private boards where Belize's employers post in
volume, and the two barely overlap (10 shared postings out of 205 and 147).

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 09:12:17Z): HTTP 200, 239 B, md5 `b4b772c4973b`. `*` allows `/` and refuses
  `/dashboard`, `/recruiter`, `/admin`, `/messages`, `/forgot-password`, `/login`, `/signup` and `/jobs/*/apply`;
  sitemap declared. `allowed()` opens `/` and `/jobs`, `certain: True`. No `Crawl-delay` (`crawl_delay: None`); the
  adapter waits 2 s between requests. The request goes out under **Claude-User**.
- **Terms** (`/terms`, «Terms of use», linked from `/`, «Version 2026-09-29», read 2026-12-22 09:12:32Z, 200,
  42 037 B): no clause on automated access, robots or AI. «Acceptable use» forbids users to «bypass access controls»
  or «extract private candidate information without authorization». That clause is about candidates' data, which the
  adapter never reads, not about the public list: `no-clause` (`shared/reading-terms.md`, a clause tied to another
  purpose).

## The route

`/jobs` (2026-12-22 09:12:38Z, 200, 448 167 B) is rendered by the server (Next.js). It states «205 opportunities»,
shows a «Recommended» block (3 cards) and ten «Newest jobs» a page, and links some of its pages: page 1 links
`/jobs?page=2` and `?page=21`, and each page links its neighbours. The adapter reads the lowest-numbered page linked
and not yet read, so no path is composed. A page never linked from a page read, or a shortfall against the stated
count, is exit 6. The «Recommended» cards repeat jobs of the same list and are removed by their slug. Only `/jobs`
and its `?page=<n>` pages are requested: a job page, an apply page, another query string or another host is never
sent.

**The record:** from each `<article class="job-row">`, the job slug and page, the title, the employer and whether it
is verified, the place, the job type and work arrangement, the pay text and the posting time. The card has no closing
date, so nothing is dropped as expired.
