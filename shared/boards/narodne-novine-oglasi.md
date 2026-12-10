# Board measurement — Narodne novine, natječaji za radna mjesta (`narodne-novine.nn.hr`, Croatia): the official gazette's vacancies — **99 notices in the issue of 9 December 2026, as a PDF, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: narodne-novine.nn.hr -->
<!-- script: none -->
<!-- countries: HR -->
<!-- terms-read: none-found · https://narodne-novine.nn.hr/ · 2026-12-10 -->
<!-- content: measured · **the home page (200, 08:39:51 UTC) links each issue; issue 142 (08:42:17 UTC) puts «Natječaji za radna mjesta» on pages 4 to 58, where 99 distinct notice numbers were counted, some of them cancellations** · 2026-12-10 -->
<!-- witness: none: the count is ours, on one issue · 2026-12-10 -->

**What it is:** Croatia's official gazette, advertisement pages, published on Wednesdays and Fridays. In no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The same file carries court notices that name private people**: only the pages of «Natječaji za radna mjesta» are read.
- The PDF is in columns, with no field: employer, post and closing date come from the text.
- Cancellations and corrections are in the same section: count them apart.
- One notice can open several posts.
- **Terms:** only instructions for use are linked; no terms were found (2026-12-10).

**Ticket:** #2250 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
