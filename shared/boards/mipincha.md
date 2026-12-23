# Board adapter — Mi Pincha (`mipinchacuba.com`, Cuba): the board's own job API, as its `/jobs` page asks it — `mipincha.py`, 36 of «36» on 2026-12-22 (#2736)

<!-- verified: 2026-12-22 -->

<!-- hosts: mipinchacuba.com -->
<!-- script: mipincha.py -->
<!-- countries: CU -->
<!-- terms-read: personal-use · https://mipinchacuba.com/legal · 2026-12-22 -->
<!-- content: measured · **`mipincha.py list`, 2026-12-22 11:53:46Z, exit 0: «total 36» stated over 2 pages, 36 distinct read, 36 emitted, 0 inactive or expired, 16 posted more than 60 days ago (likely stale), 0 undated; 21 employers, posted 2026-08-31 to 2026-12-21, 26 with a salary.** The employer's e-mail leaves every record that carried one · 2026-12-22 -->
<!-- witness: stated — `data.total` 36; read 36, met · 2026-12-22 -->
<!-- route: http · 36 · 2026-12-22 -->

**What it is:** a free Havana board for mipymes and candidates («Conectamos talento con oportunidades»), built by
uixsoftware. Its list is `/jobs`, which its own script draws. Found on 2026-12-22 by a web search during the coverage
pass on Cuba; a search snippet's «15 000 vacancies» is not what the board states (36). Issue #2736.

## The terms

`/legal` («Aviso Legal», linked from `/`, last updated June 2026, read 2026-12-22):

> «Se permite su uso personal, pero no su reproducción comercial sin autorización previa»

In English: personal use is allowed, but not commercial reproduction without prior leave. `/terms` (same day) is about
accounts and postings. Nothing names robots, scraping or automated means: **`personal-use`, the board runs**
(`shared/reading-terms.md`).

## The rules and the name we send

`robots.txt` answers **404** (11:51:57Z): no rules, for certain. No crawl delay; our `Pace` keeps 2 s. The request
goes out under **Claude-User**.

## The route

`/jobs` loads `client.js`, whose `API_BASE` is `https://mipinchacuba.com/backend`, and asks
`GET /backend/jobs/explore?page=N`. The form's filters are added only when a user fills them; the adapter sends none.
The answer is `{"success": true, "data": {"jobs": [...], "total": T, "page": N, "limit": 30, "total_pages": P}}`. The walk
reads pages 1 to `total_pages`, and the witness is `total`. The request leaves for nothing else.

- A job whose `status` is not `active`, or whose `expires_at` is past, is counted and not emitted. All 36 were active
  with no expiry on 2026-12-22.
- A job posted more than 60 days ago is emitted and counted as likely stale (16 of 36).
- Short of `total`, a failed page or an unreadable job makes the run partial (exit 6). An answer with no job list is
  INDETERMINATE (exit 6).

## What leaves the record

The API gives each job the employer's e-mail address (`company_email`, 30 of 30 on page 1). The record never carries
it: `withheld_fields` names `company.email` and `contacts_withheld` is `True`. The gender and age the advert prefers
(#183) leave too, and are named, unless they are «Cualquiera» (any): on page 1, 6 of 30 stated a gender and 7 an age.
The description is not emitted; its length is (`description_chars`). The job page is `/job?id=N`.
