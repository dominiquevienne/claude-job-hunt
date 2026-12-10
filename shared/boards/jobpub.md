# Board measurement — Jobpub (`www.jobpub.com`, Thailand): a national board walked by region — **7 885 positions stated for Bangkok alone, 20 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.jobpub.com -->
<!-- script: none -->
<!-- countries: TH -->
<!-- terms-read: forbids-automation · https://resume.jobpub.com/terms.asp · 2026-12-10 -->
<!-- content: measured · **`/regionjob.asp?r=Bangkok` (200, 08:17:51 UTC) states 7,885 positions and 25,614 openings, 395 pages; page 2 gives 20 others, none in common** · 2026-12-10 -->
<!-- witness: the site's own 7 885 for one region; the national total was not read · 2026-12-10 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 18:09Z: The reader agrees not to «ใช้ (หรือพยายามใช้) เครื่องมือ ซอฟต์แวร์ ตัวแทน หรืออุปกรณ์หรือกลไกอื่นๆ (รวมทั้งบราวเซอร์ สไปเดอร์ โรบอท อวตาร์ หรือโปรแกรมตัวแทนอัจฉริยะ …) เพื่อท่องหรือทำการค้นหาเว็บไซต์»: spiders, robots and intelligent agents are named; the site's own search and ordinary browsers are excepted. No script is shipped, and no request goes to this host (#2273).

**What it is:** A Thai board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Recruiters' telephone and LINE ids stand inside the job titles: strip them, never emit them.**
- **25 614 is posts, 7 885 is adverts.**
- `validThrough` is not in the standard form («2027-12-5») and is far away: judge by `datePosted`.
- The home page is in windows-874 and the list in UTF-8: read the charset of each page.

**Ticket:** #2192 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
