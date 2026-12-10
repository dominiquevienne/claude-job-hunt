# Board adapter — INTERNSG (`www.internsg.com`, Singapore): internships first, and some jobs — **«2,400+» stated, 940 reachable, each opened for its dates, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.internsg.com -->
<!-- script: internsg.py -->
<!-- countries: SG -->
<!-- terms-read: no-clause · https://www.internsg.com/internsg-terms-of-use/ · 2026-12-10 -->
<!-- content: measured · **`internsg.py list`: 3 of 47 pages read, 60 adverts, 59 emitted, 1 closed since** · 2026-12-10 -->
<!-- witness: the site states «2,400+», which 47 pages of 20 do not reach · 2026-12-10 -->

**What it is:** Singapore's internship board. It publishes no `robots.txt` (404).

**The terms:** <https://www.internsg.com/internsg-terms-of-use/>, read on 2026-12-10: no clause on robots, scraping or automated access.

```
internsg.py list [--pages N] [--max-age DAYS]
```

- **Mostly internships**: 44 of the 59 emitted, some unpaid. `kinds` holds the badges of the list, and the run line counts them.
- **The pager stops at page 47, 940 adverts**: the rest of the stated total is out of its reach.
- **An advert closed since stays in the list**: its page says so and it is counted as closed.
- The street of the work place is never emitted.
- The site publishes no `robots.txt` (404).

**Ticket:** #2290.

**Never:** an account, a CV or a job-seeker section, a contact.
