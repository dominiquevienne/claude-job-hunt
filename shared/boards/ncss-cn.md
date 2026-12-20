# Board adapter — 国家大学生就业服务平台 National graduate employment platform (`www.ncss.cn`, China): **3188 jobs emitted on 2026-12-20, one pass per province over 34 provinces; the site shows 100 jobs a pass without an account, and 31 passes stopped there**

<!-- verified: 2026-12-20 -->

<!-- hosts: www.ncss.cn -->
<!-- script: ncss_cn.py -->
<!-- countries: CN HK MO TW -->
<!-- terms-read: none-found · https://www.ncss.cn/ · 2026-12-20 -->
<!-- content: measured · **`ncss_cn.py list`, 2026-12-20 08:08:07Z–08:14:33Z, exit 0: 34 passes over 34 provinces, 161 pages, 3200 jobs read; 31 passes stopped at the 100 jobs the site shows without an account; 12 posted before the 60-day window set aside; 3188 jobs emitted, posted 2026-10-21 to 2026-12-20, from 1288 employers; pay on 2447** · 2026-12-20 -->
<!-- witness: `pagenation.count` of each pass, never above 200; a pass is counted as stopped at the cap when its fifth page is full and the count is above 100 · 2026-12-20 -->

**The public service for graduates**, run for the Ministry of Education by its Centre for Student Services and Quality Development (教育部学生服务与素质发展中心, named in the footer). Employers, state bodies included, post jobs and internships for new graduates. Added by issue #2530.

**Terms:** none found. The root (2026-12-20 08:03:43Z) links no legal text. Its footer has only «网站介绍» (site introduction) and «联系我们» (contact us). The introduction page (08:03:58Z) carries no word about copying, robots or automated reading. Class: `none-found`.

**Rules** (`/robots.txt`, 08:03:38Z): the address answers HTTP 200 with the site's «404» HTML page, 4234 bytes. No rule is written: `allowed()` opens `/student/jobs/jobslist/ajax/` with `certain: False`.

## The adapter

- **The route is the site's own list.** The job page `/student/jobs/index.html` fills itself from `GET /student/jobs/jobslist/ajax/?areaCode=…&jobName=…&offset=<page>&limit=20` (script `jobindex-1.0.21.js`). The answer is JSON: `{flag, data: {list, pagenation}}`. No captcha and no key.
- **The cap.** The server lowers `limit` to 20. Without an account it answers pages 1 to 5, then «请登录后查看» (log in to view) with `data: null`; this was measured on Guangdong, pages 6 to 10, on 2026-12-20. One pass therefore sees the 100 newest jobs of a province. We never log in. A pass that meets this answer is counted as stopped at the cap, not as a misreading.
- **One pass per province.** The 34 codes are the site's own (`provincesShort` in `datas-1.0.2.js`); `--area 11` narrows the run to Beijing. Jobs met in two passes are emitted once. Hong Kong (81), Macao (82) and Taiwan (71) carry their own country code.
- **A search goes to the server.** `--query` is sent as `jobName`. The server looks for the words in the job title and in the employer's name. A search can therefore reach jobs older than the newest 100 of a province. One pass is made per query.
- **Order.** One or more pinned jobs come first (`sortPriority` not 0); they can be weeks old. Then the jobs come newest first. A pass stops at a short page, or at the first job past the window that is not pinned.
- **Pay** is in thousands of yuan a month. `0` and `0` means negotiable, and no pay is emitted. The day is Beijing's (UTC+8).
- **No job page is opened.** The address is `/student/jobs/<jobId>/detail.html`. Type of employer, degree and field go into `tags`.

**Per province on 2026-12-20:** each of the 31 mainland provinces gave 100 jobs. Hong Kong gave 68, Macao 17 and Taiwan 3. In Guangdong the 100 newest jobs were all posted on 2026-12-19 or 2026-12-20. On a sweep without a query, the cap is the run's main limit.

**Tests**: `tests/test_ncss_cn.py`, offline.

**Found by the coverage order** of the countries with 4 adapters (pilote, 19.12), public service first. The other Chinese public service is the Ministry of Human Resources' board (`mohrss-cn.md`). The commercial boards either refuse in writing or serve a challenge (`58-com.md`).
