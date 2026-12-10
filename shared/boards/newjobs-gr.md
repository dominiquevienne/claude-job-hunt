# Board measurement — Newjobs (`www.newjobs.gr`, Greece): a general board on Workable's platform — **9 147 adverts stated by its home page, 20 on a list, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.newjobs.gr -->
<!-- script: none -->
<!-- countries: GR -->
<!-- terms-read: forbids-automation · https://www.newjobs.gr/terms · 2026-12-10 -->
<!-- content: measured · **the home page (200, 08:37:18 UTC) carries a total of 9147 in its own state; one list it links, for drivers (200, 08:40:31 UTC), states 136 and gives 20 with title, place and date** · 2026-12-10 -->
<!-- witness: the site's own 9 147; nothing confirms it · 2026-12-10 -->

**What it is:** A Greek board, in no card and no issue before. Workable's help pages name it.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Page 2 asks for a token (`nextPageToken`): never sent.** One list gives 20 adverts at most; many lists by trade are linked.
- **Two dates disagree**: the same advert is of 2026-11-30 on the list and 2026-05-30 in its `JobPosting`. Keep both, say which is used.
- Its overlap with `workable` (read employer by employer) was not measured.
- Public-sector notices are mixed in.
- **A clause names software and scripts, and is ambiguous** — <https://www.newjobs.gr/terms>, § 10, read on 2026-12-10: users agree not to create viruses «ή εφαρμόζετε οποιαδήποτε μορφή λογισμικού ή σεναρίων στην Ιστοσελίδα» (apply any form of software or scripts to the site). § 19.2 grants candidates access for looking for a job. Quoted, not interpreted: the owner decides. Nothing is asked of the host until then.

**Ticket:** #2247 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
