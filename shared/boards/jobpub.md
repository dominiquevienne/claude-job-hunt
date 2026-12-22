# Board measurement — Jobpub (`www.jobpub.com`, Thailand): a national board walked by region — **7 885 positions stated for Bangkok alone on 2026-12-10; since 2026-12-22 a Cloudflare challenge answers our client (403), route none for now**

<!-- verified: 2026-12-22 -->

<!-- hosts: www.jobpub.com -->
<!-- script: none -->
<!-- countries: TH -->
<!-- terms-read: forbids-automation · https://resume.jobpub.com/terms.asp · 2026-12-10 -->
<!-- content: indeterminate · **2026-12-22, one reading under Q56 (#2192): `/robots.txt` (11:50:54Z) and `/regionjob.asp?r=Bangkok` (11:51:00Z) both answered 403 «Just a moment…» (Cloudflare challenge-platform) to `bin/fetch-body.py`; nothing of the list was read** · 2026-12-22 -->
<!-- content: measured · **`/regionjob.asp?r=Bangkok` (200, 08:17:51 UTC) states 7,885 positions and 25,614 openings, 395 pages; page 2 gives 20 others, none in common** · 2026-12-10 -->
<!-- witness: the site's own 7 885 for one region; the national total was not read · 2026-12-10 -->
<!-- route: none · 403 Cloudflare to the client since 2026-12-22; no tab: the post addresses are query strings the browser extension hides, a key without them on titles that would be stripped of contacts is not worth a tab on a site that refuses in writing (pilot, 2026-12-22) · 2026-12-22 -->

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

**2026-12-22: the plain-HTTP route closed.** Under one Q56 reading (the pause line lifted for the rules and two list pages, #2192), both the rules file and the Bangkok list answered **403 «Just a moment…»** (a Cloudflare challenge) to our client. On 2026-12-10 the list had answered 200. The rules count as absent (`certain: False`, #283). **No tab was opened.** The pilot decided against one: the post addresses are query strings that the browser extension hides, and a key built without them, on titles stripped of contacts, is not worth a tab on a site that refuses in writing. **Route none for now; #2192 stays open.**
