# Board adapter — SPA, Suruhanjaya Perkhidmatan Awam (`spa.gov.my`, Malaysia): the federal Public Service Commission — **6 notices for 957 posts, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: spa.gov.my -->
<!-- script: spamy.py -->
<!-- countries: MY -->
<!-- terms-read: no-clause · https://spa.gov.my/?view=article&id=48:terma-syarat&catid=2 · 2026-12-10 -->
<!-- content: measured · **`spamy.py list`, exit 0: 6 notices read, the pager states 6, 6 emitted for 957 posts, closing between 2026-12-10 and 2026-12-16** · 2026-12-10 -->
<!-- witness: the pager states 6 pages of one notice, equal to the notices read · 2026-12-10 -->

**What it is:** The commission that recruits for the Malaysian federal civil service.

**The terms**, read on 2026-12-10 at 18:10Z: They limit the commission’s liability and its right to change the service; nothing on robots or on copying.

```
spamy.py list [--max-age DAYS]
```

- **One notice a page, one request each.** When the notices read do not match the pager, the run stops with exit 6.
- **«Tiada iklan kerjaya buat masa ini» (no notice at present) is printed under every live notice.** It counts as a zero only on a
  first page with no notice and no pager.
- **957 is posts, 6 is notices**: `posts` and `reserve` are fields.
- **A notice has no address of its own**: `url` is the page it was read on, and the next notice takes that page over. `ledger_id` is
  made of the title, the employer and the closing date.
- No posting date is written: `posted` is null.
- The states have their own commissions: not covered here.

**Ticket:** #2174.

**Never:** an account, a CV or a job-seeker section, a contact.
