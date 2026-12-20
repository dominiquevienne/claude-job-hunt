# Board adapter — Education Gazette (`gazette.education.govt.nz`, New Zealand): the school and early-learning vacancies, published by the Ministry of Education — **610 vacancies stated on 2026-12-20, 610 read on 31 pages of 20 and all emitted, from 460 schools and services**

<!-- verified: 2026-12-20 -->

<!-- hosts: gazette.education.govt.nz -->
<!-- script: gazette_nz.py -->
<!-- countries: NZ -->
<!-- terms-read: no-clause · https://gazette.education.govt.nz/about-this-site/terms-and-conditions · 2026-12-20 -->
<!-- content: measured · **`gazette_nz.py list`, 2026-12-20 11:29:36Z–11:30:37Z, exit 0: 31 pages of 20, 610 rows, the site stating 610; 610 vacancies emitted, from 460 schools and services (Auckland 173, Waikato 76, Canterbury 61); listed 2026-10-05 to 2026-12-19, closing 2026-12-21 to 2027-11-14** · 2026-12-20 -->
<!-- witness: «N open roles across Aotearoa» at the head of the list; a pass reads to it · 2026-12-20 -->

**The Ministry of Education's gazette.** Schools, kura and early-learning services advertise their teaching and support vacancies on it; the Ministry says they are published there only. The site announced on 2026-12-20 that it would publish nothing new from 23 December to 5 January 2027. Added by issue #2566.

**Rules** (`/robots.txt`, 2026-12-20 11:27:53Z): `User-agent: *`, `Allow: /`. It refuses `/staff`, `/account`, `/listings`, `/alerts/`, `/sign-in`, `/register`, `/invite`, `/auth`, `/api`, `/preview`, `/dev` and `/healthz`. `/vacancies` is not refused.

**Terms** (`/about-this-site/terms-and-conditions` and `/about-this-site/copyright`, read 11:28:17–11:28:18Z by `bin/fetch-body.py`): no clause on robots, scraping, crawling or automation. The Ministry's material is under «Creative Commons Attribution 3.0 New Zealand». That licence does not cover «notice, vacancy and article information», which remains the advertisers' copyright. Class: `no-clause`.

## The adapter

- **The route is the site's own list**, `/vacancies?q=<words>&page=N`. It is server-rendered (Next.js), 20 rows a page, «Latest listed» first, and the pager counts from 1. The head states the count, and a pass reads to it.
- **The record:** title, school or service, region, contract («Full-time · Permanent», «Part-time (0.5 FTTE) · Permanent»), position type and the remaining details in `tags`, subject in `field`, listing day and closing day. The reference is the id and also the address (`/vacancies/<ref>`). References may contain `_` (`1HB2E_`). **No pay** is shown in the list.
- **The dates carry no year** («Closes Tue 19 Jan, 11pm», «Listed Fri 18 Dec»):
  - the listing day is taken as the latest such day not after today, in this year or the last;
  - the closing day is the first such day not before the listing day, in its year or the next;
  - a weekday that disagrees with the year found leaves the row unread, and the run names it.
  - On 2026-12-20 every row read.
- **No vacancy page is opened.**

**Tests**: `tests/test_gazette_nz.py`, offline.
