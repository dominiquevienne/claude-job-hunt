# Board measurement — Wadhefa (`www.wadhefa.com`, «وظيفة.كوم», Saudi Arabia): a SAUDI board that the Jordan page carried — `crawl-delay: 30`, 20 adverts in its sitemap, route not decided (#1900)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.wadhefa.com, wadhefa.com -->
<!-- script: none -->
<!-- countries: SA -->
<!-- content: measured · **20 distinct adverts in `/sitemap.xml.gz` (49 194 `<loc>`: 27 494 company pages, 21 227 news, 400 job addresses), and they are SAUDI: the advert read carries `"addressCountry": "SA"`, place «الرياض - منطقة الرياض»; the home page names السعودية ×10, الأردن ×0.** `crawl-delay: 30`; route not decided. 2026-12-09 08:24:36–08:26:44Z · 2026-12-09 -->
<!-- witness: none — neither the home page nor the advert states a count of open adverts · 2026-12-09 -->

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
