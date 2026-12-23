# Board adapter — Somali National Job Portal (`jobs.gov.so`, Somalia): the Ministry of Labour and Social Affairs' job portal — `jobs_gov_so.py`: **1 job against the portal's own count of 1, equal (2026-12-23)** (#2766)

<!-- verified: 2026-12-23 -->

<!-- hosts: jobs.gov.so -->
<!-- script: jobs_gov_so.py -->
<!-- countries: SO -->
<!-- terms-read: none-found · https://jobs.gov.so/ · 2026-12-23 -->
<!-- content: measured · **`jobs_gov_so.py list`, 2026-12-23 09:34:47–09:34:49Z, exit 0, under Claude-User: the home page's `stats.jobs_count` says 1, the page's own `/api/jobs/latest` returns 1 job, equal; 1 emitted** («Health Specialist (NO-3), TA», Mogadishu, posted «2 weeks ago», deadline «1 week from now»). The portal states 16 employers and 2 009 candidates · 2026-12-23 -->
<!-- witness: stated — `props.stats.jobs_count` in the home page's data-page (1); read 1, equal · 2026-12-23 -->
<!-- route: http · 1 · 2026-12-23 -->

**What it is:** the job portal of Somalia's Ministry of Labour and Social Affairs («Welcome to the Ministry of Labour
and Social Affairs Job Portal»), a Laravel and Inertia.js application. It is a different host from
`www.jobportal.gov.so` (`jobportal-gov-so.md`). Found on 2026-12-23 by a web search during the coverage pass on
Somalia. Issue #2766.

## The rules and the terms

- **`robots.txt`** (09:33:37Z, 200, 24 B): `*` with an empty `Disallow`. Nothing is refused, and there is no
  `Crawl-delay`; our `Pace` keeps 2 s.
- **Terms:** the home page (09:33:44Z) links no terms of use and no privacy page: `none-found`.

## The route

The home page carries its content in the Inertia `data-page` JSON, not in links (the root has no `<a>` to a job).

1. **`/`**: `props.stats.jobs_count`, the portal's own count, is the witness.
2. **`/api/jobs/latest`**: the request the page's own `LatestJobs` component sends (read in its bundle on
   2026-12-23), replayed under Q60 (a public request the page itself makes). It returns a JSON list of jobs.
3. **A job's address** is the site's own route `jobs.show`, `jobs/{slug}`, with `slug` = `unique_identifier`. The
   route is in the page's route table, and `route("jobs.show",{slug:s.unique_identifier})` is in its `JobListItem`
   component. Built by the site's rule, not composed.

**The ledger key is `jobs-gov-so:<slug>`.** Ages and deadlines are relative («2 weeks ago», «1 week from now») and are
kept as written. The logo (a base64 image) and the description are not kept.

- If the latest list carries fewer jobs than the count, the run is SHORT and partial (exit 6). The latest list may be
  capped; on 2026-12-23 it carried the whole count.
- A missing count, a bad slug, an untitled job or a failed request makes the run partial (exit 6).
- The request leaves for `/` and `/api/jobs/latest` only: no job page, no other API path.
