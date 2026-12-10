# Board measurement — SPA, Suruhanjaya Perkhidmatan Awam (`spa.gov.my`, Malaysia): the federal Public Service Commission — **6 notices, one a page, with the closing date, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: spa.gov.my -->
<!-- script: none -->
<!-- countries: MY -->
<!-- terms-read: no-clause · https://spa.gov.my/?view=article&id=48:terma-syarat&catid=2 · 2026-12-10 -->
<!-- content: measured · **`/informasi/iklan-kerjaya` (200, 08:13:07 UTC) gives one notice a page and a pager of 6; pages 1, 2 and 6 hold three different posts, each with its ministry, number of posts and closing date** · 2026-12-10 -->
<!-- witness: the pager's 6 pages; the site states no total · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 18:10Z: They limit the commission’s liability and its right to change the service; nothing on robots or on copying.

**What it is:** The commission that recruits for the Malaysian federal civil service, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Each page also prints «Tiada iklan kerjaya buat masa ini» (no notice at present) under a live notice**: never read that sentence as zero.
- **One notice opens many posts**: keep the number as a field, never as adverts.
- No `JobPosting`. Applying goes through a sign-in, never opened.
- The states have their own commissions: not covered here.

**Ticket:** #2174 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
