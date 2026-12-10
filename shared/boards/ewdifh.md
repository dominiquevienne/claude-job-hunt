# Board measurement — Ewdifh, أي وظيفة (`www.ewdifh.com`, Saudi Arabia): announcements of public, military and company jobs — **mixed with admissions and courses**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.ewdifh.com -->
<!-- script: none -->
<!-- countries: SA -->
<!-- content: measured · **`/category/all-jobs` (200, 04:34:52 UTC, `bin/fetch-body.py`) lists 20 notices a page and writes its next page; the list also holds university admissions, courses and internship programmes; no tab** · 2026-12-10 -->
<!-- witness: none — the site states no total, and only the first page was read · 2026-12-10 -->

**What it is:** a guide to Saudi job announcements, edited by the site. Each notice sends the reader to
the employer's own page. Robots: `User-agent: *`, no rule on the lists or the adverts.

**Sorting:** the site has its own categories (civil, military, company jobs, courses, admission results).
Use them, and count admissions, courses and internships apart.

**Traps:**
- One notice announces many posts in many cities: one row.
- The `JobPosting` writes a salary of 0 to 0 and «SA» in every address field: fillers, not facts.
- Its `validThrough` is not shown on the page read. Whether it is the real closing date is not established.

**Ticket:** #2092 (adapter).

**Never:** a contact.
