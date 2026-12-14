# Board measurement — Ministry of Labour, Oman: job service (`www.mol.gov.om`, Oman): the labour ministry's job service — **both job pages answer «Request Rejected» with a 200 code: 0 adverts read**

<!-- verified: 2026-12-14 -->

<!-- hosts: www.mol.gov.om -->
<!-- script: none -->
<!-- countries: OM -->
<!-- terms-read: personal-use · https://www.mol.gov.om/pages/Terms-And-Conditions · 2026-12-10 -->
<!-- content: indeterminate · **a real tab, 01:30:43 UTC: `/job/GTawtheefJobs` redirects to the ministry's sign-in, which answers «Request Rejected»; both lists sit behind the sign-in** · 2026-12-14 -->
<!-- content: indeterminate · **`/job/gjob` (08:39:24 UTC) and `/job/GTawtheefJobs` (08:39:35 UTC), linked from gov.om, answer 200 with the same kind of 246-byte «Request Rejected» page; the home page opens** · 2026-12-10 -->
<!-- witness: none: no list was served · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 18:22Z: No republication without the ministry’s written leave; copying unchanged is allowed for personal use: «يجوز نسخ المحتوى دون تغيير لغرض الاستخدام الشخصي». No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**`/job/gjob` needs an account**, a tab, 2026-12-10 at 19:16Z: the address redirects to `identity.mol.gov.om/login`, which answers «Request Rejected». Nothing was typed or clicked. No public list was found.

**What it is:** The Omani labour ministry's vacancies, private and public sector, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **A 200 that says «Request Rejected» is a refusal**, not an empty list.
- gov.om says the service asks for a sign-in: never opened.
- The next measure is one real tab: does the list display without a sign-in or a visible challenge?

## The second list, in a real tab

**Read by `code` in a real tab on 2026-12-14 at 01:30:43Z, for #2240, navigation only.** First the rules (01:30:22Z, 69 B): `User-agent: *` with an empty `Disallow`, and one sitemap.

- **`/job/GTawtheefJobs` redirects to `identity.mol.gov.om/login`**, which answers «Request Rejected» with a support identifier. This is the same as `/job/gjob` on 2026-12-10.
- Nothing was typed or clicked. No request carrying a list was seen, because the page never got past the sign-in.

**No route, and why:** both job lists the ministry links sit behind its sign-in, and this project never signs in. The host is not declared closed: a list that one day displays without a sign-in reopens the question.

**Ticket:** #2240 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
