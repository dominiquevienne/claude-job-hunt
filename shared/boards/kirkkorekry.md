# Board measurement — KirkkoRekry (`kirkkorekry.fi`, Finland): the Lutheran Church's recruitment site — **50 adverts on 5 pages, all read, plain HTTP, same template as `kuntarekry.py`**

<!-- verified: 2026-12-10 -->

<!-- hosts: kirkkorekry.fi -->
<!-- script: none -->
<!-- countries: FI -->
<!-- content: measured · **`/fi/tyopaikat/` and `sivu2/` to `sivu5/` (200, 07:21:11–07:22:14 UTC) hold 12, 12, 12, 12 and 2 adverts: 50 distinct ids, the whole list** · 2026-12-10 -->
<!-- witness: none — no total is stated; the 5 pages the pager names were all read · 2026-12-10 -->

**What it is:** The job site of the Finnish Evangelical Lutheran Church's parishes. It runs on the Kuntarekry template (`kuntarekry.md`).

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **A tenant, not a new adapter**: try `kuntarekry.py` on this host first.
- One promoted card comes back on each page: 50 is the count of distinct ids.
- Open applications (8 seen) are not vacancies: count them apart.
- `JobPosting` with `datePosted` and `validThrough`.

**Ticket:** #2130 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
