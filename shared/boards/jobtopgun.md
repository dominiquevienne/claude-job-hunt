# Board measurement — JOBTOPGUN (`www.jobtopgun.com`, Thailand): a national board — **7 517 positions stated, 30 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.jobtopgun.com -->
<!-- script: none -->
<!-- countries: TH -->
<!-- terms-read: forbids-automation · https://www.jobtopgun.com/term · 2026-12-10 -->
<!-- content: measured · **`/th/jobs` (200, 08:17:43 UTC) states 7,517 positions and gives 30; `?page=2` gives 30 others, none in common; the sitemap index holds 156 snapshot files, the first of which lists 637 adverts in Thai and in English** · 2026-12-10 -->
<!-- witness: the list's own 7 517; the home page claims «more than 100,000», which the list does not support · 2026-12-10 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 18:09Z: § 3.3: «ห้ามผู้ใช้บริการใช้โปรแกรมดึงข้อมูล (Screen Scraping) การทำเหมืองข้อมูล (Data Mining) โรบอต (Robots) หรือเทคนิคการรวบรวมข้อมูล (Data Gathering) ในลักษณะเดียวกันหรือใกล้เคียง …», without prior written consent. No script is shipped, and no request goes to this host (#2273).

**What it is:** A Thai board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The sitemap holds far more than the list** (156 files of about 637): closed adverts are probably kept in it. Not checked; walk the list.
- **Each advert has a Thai and an English address**: keep one.
- `JobPosting` gives `datePosted`, `validThrough` and the salary.

**Ticket:** #2191 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
