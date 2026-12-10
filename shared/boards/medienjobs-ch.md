# Board measurement — medienjobs.ch (`medienjobs.ch`, Switzerland): media and marketing jobs — **140 entries in its sitemap, 7 pages of 21, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: medienjobs.ch, www.medienjobs.ch -->
<!-- script: none -->
<!-- countries: CH -->
<!-- content: measured · **the home page (200, 08:12:18 UTC) gives 21 adverts and `/page/2/` 21 others, none in common; the pager ends at 7; `post-sitemap.xml` holds 140 addresses** · 2026-12-10 -->
<!-- witness: the sitemap's 140 against at most 147 by the pager; no total is stated · 2026-12-10 -->

**What it is:** A Swiss media board, in no card and no issue before. Same operator as ictjobs.ch.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **On page 2 the links carry `?pg=2`**: strip it before comparing, or every advert looks new.
- Dates on the list are relative («vor 5 Stunden»); `JobPosting` gives `datePosted` and `validThrough`.
- Internships and traineeships are separate types: count them apart.

**Stopped on 2026-12-10: the terms of use.** Read that day at `https://medienjobs.ch/service/agb/`, point 5. Copying content for reuse, «von Hand oder durch Programme (Bots)», is not allowed without express permission, and the operator reserves the right to bill for it. Our reading (`shared/reading-terms.md`): the clause names programs, so it binds the sweep itself. No adapter is delivered and nothing more is asked of this host until the project's owner decides.

**Ticket:** #2202 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
