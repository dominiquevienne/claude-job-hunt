# Board adapter — Nakuru County Public Service Board (`recruitment.nakuru.go.ke`, Kenya): a county's civil service — **32 vacancies for 154 posts in one request**

<!-- verified: 2026-12-10 -->

<!-- hosts: recruitment.nakuru.go.ke -->
<!-- script: nakuru.py -->
<!-- countries: KE -->
<!-- terms-read: no-clause · https://recruitment.nakuru.go.ke/careers/terms-and-conditions · 2026-12-10 -->
<!-- content: measured · **`nakuru.py list`, exit 0: 32 adverts read, the page states 32, 32 emitted for 154 posts, all closing on 2026-12-24** · 2026-12-10 -->
<!-- witness: the site's own «AVAILABLE VACANCIES (32)», equal to the cards read · 2026-12-10 -->

**What it is:** the recruitment portal of Nakuru county.

**The terms**, read at 13:48Z: the system is for applicants and staff, and an account must be used truthfully. No clause speaks of
automated access or of copying. The public list needs no account.

```
nakuru.py list [--max-age DAYS]
```

- **One campaign at a time**: «AVAILABLE VACANCIES (0)» with no card is a true zero and ends well. Without that heading, or when
  the cards do not match the number, the run stops with exit 6.
- **154 is posts, 32 is adverts**: `posts` is a field.
- The posting date is only on the advert's own page, which is not opened: `posted` is null. The closing date is on the card.

**Ticket:** #2209.

**Never:** an account, a CV or a job-seeker section, an application form, a contact.
