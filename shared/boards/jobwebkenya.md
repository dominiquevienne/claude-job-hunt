# Board measurement — JobWebKenya (`jobwebkenya.com`, Kenya): a general board — **«6214 Jobs» stated, probably an archive, 21 a page, plain HTTP, 60 s between requests**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobwebkenya.com -->
<!-- script: none -->
<!-- countries: KE -->
<!-- terms-read: unreadable · https://jobwebkenya.com/privacy-policy/ · 2026-12-10 -->
<!-- content: measured · **the home page (200, 08:17:12 UTC) states «6214 Jobs» and gives 21 dated cards; `/jobs/page/2/` gives 21 others, none in common, and says «Page 2 of 266»** · 2026-12-10 -->
<!-- witness: the site's 6 214, which looks like an archive: adverts of 2024 are still reachable · 2026-12-10 -->

**What it is:** A Kenyan board, in no card and no issue before. **Its rules ask for 60 s between requests.**

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **No closing date and no `JobPosting`**: the date on the card decides; stop at the first card too old for the user.
- At 60 s a request, two or three pages are the reasonable reach.
- Internships are mixed in: count them apart.
- The place is often just «Kenya».

**No script yet: the terms are not read.** The home page links no terms, only `/privacy-policy/`, which answered 403 to our client
between 13:55Z and 13:57Z, 60 s after a home page in 200. A tab opened once at 17:47:37Z got the same answer:
«Error 403 - Forbidden. You don't have permission to access the requested resource.» No other page was opened.

**Ticket:** #2210 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
