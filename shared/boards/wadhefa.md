# Board adapter — Wadhefa (`www.wadhefa.com`, «وظيفة.كوم», Saudi Arabia): a SAUDI board that the Jordan page carried — shipped as `wadhefa.py`: **its whole list on one page, 29 rows read on 2026-12-09 in ONE request, 24 emitted inside the 60-day window** (`crawl-delay: 30`, no advert opened, no closing date written by the site)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.wadhefa.com, wadhefa.com -->
<!-- script: wadhefa.py -->
<!-- countries: SA -->
<!-- terms-read: personal-use · https://www.wadhefa.com/terms/ · 2026-12-10 -->
<!-- content: measured · **`wadhefa.py jobs` read `/jobfind.php` in one request, 2026-12-09 13:50:33Z, exit 0: 29 rows, 0 unreadable; 24 emitted (added 2026-10-19 → 2026-12-07), 5 older than 60 days set aside by `--max-age`, 3 emitted with the employer hidden by the site.** The list has no pager and states no total. Neither the list nor the advert read (`/details/job/90314/`, 13:42:55Z, no JobPosting) writes a closing date, so `closes` is null. `crawl-delay: 30` · 2026-12-09 -->
<!-- witness: none — the list states no count; the run prints its 29 rows beside 0 unreadable · 2026-12-09 -->

## Shipped 2026-12-09 (#1900): the list route

```
GET /jobfind.php          13:42:05Z  200  86 782 B   29 rows, ids 90275–90315, no pager
GET /details/job/90314/   13:42:55Z  200  57 142 B   job type, salary; no JobPosting, no closing date
```

**One page is the whole list.** Each row carries the date added (`DD/MM/YYYY`), the title
(linking `/details/job/<id>/search/`), the employer (a company link, or «بيانات مخفية» when the
site hides it), and the place. **`wadhefa.py` makes one request a run** and opens no advert.
At 30 s a request, opening each advert would cost 30 s per advert for job type and salary.

**No closing date is written** on the list or on the advert. The records carry `closes: null`.
**The repository's convention for adapters with no closing date applies** (`employment_kg.py`,
`punajuaj.py`, `zzzcg.py`; the pilot, 2026-12-09): `--max-age` is 60 days by default and strict.
A row added more than 60 days ago is not emitted, and the run counts what the window set aside.
Live at 13:50:33Z: 29 rows, **24 emitted, 5 set aside** (the oldest dated 2026-09-15).

**Never emitted:** anything beyond the row's four cells. The advert's description,
requirements and application channel are not read.

## Measured 2026-12-09 08:24Z (ab)

**The Jordan page carried it** («Généraliste national, 48 794 `<loc>` dans un sitemap réel»,
02.09.2026). **Measured 2026-12-09 by the declared client, `bin/fetch-body.py`, its
`crawl-delay: 30` kept to the letter (reads 31–38 s apart):**

```
GET /robots.txt                08:24:36Z  200     372 B   *: crawl-delay 30, 14 Disallow
GET /                          08:25:14Z  200  67 487 B   lang="ar", «وظيفة.كوم | وظائف حكومية وتوظيف مباشر»
GET /details/job/90278/        08:26:12Z  200  62 341 B   JobPosting, "addressCountry": "SA"
GET /sitemap.xml.gz            08:26:44Z  200 145 891 B   49 194 <loc>
```

**The rules** refuse, among others, `/resumes/`, `/search_resumes/`, `/gulf/`,
`/list_featured_jobs/`, `/cross_network/` (its RSS) and `/js/`. `_robots.allowed` opens `/`,
`/details/job/` and the sitemap.

**Why Saudi Arabia:**
- the advert read (`مندوب توزيع ادوية`, added 28/09/2026) has `addressCountry: SA` and the
  place «الرياض - منطقة الرياض»;
- its region filter lists Riyadh, Mecca, Medina, Eastern, Qassim, Hail, Jazan, Asir,
  Al-Baha… regions;
- the home page's 43 news links announce Saudi recruitments (Jeddah airports, Saudi First
  Bank), and its text names Saudi Arabia 10 times, Jordan 0.

**What the «48 794 `<loc>`» were:** the sitemap now holds 49 194, of which 27 494 are
`/details/company/<id>/`, 21 227 `/news/<id>/`, and 400 `/details/job/<id>/` addresses that
are **20 distinct adverts** (ids 90296–90315). The home page lists 11 distinct ids
(90276–90315).

**Route not decided:** at 30 s a request, a sweep that opens each advert costs 30 s an advert.
The site's own list (`/jobfind.php`, `/search_jobs/`) is to be measured first: its size, its
pager, and whether a list row carries title, place and date. No adapter yet.
