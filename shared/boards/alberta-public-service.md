# Board adapter — Alberta Public Service (`jobpostings.alberta.ca`, Canada): a provincial civil service — **145 vacancies, equal to the total stated, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobpostings.alberta.ca -->
<!-- script: successfactors.py -->
<!-- countries: CA -->
<!-- terms-read: personal-use · https://www.alberta.ca/disclaimer.aspx · 2026-12-10 -->
<!-- content: measured · **`successfactors.py list --host jobpostings.alberta.ca --pages 10 --with-description`, exit 0: 145 vacancies read, 144 emitted, 1 closed by its own date; 51 with no closing date** · 2026-12-10 -->
<!-- witness: the page states 145, equal to the vacancies read · 2026-12-10 -->

**What it is:** The vacancies of the government of Alberta.

**The terms**, read on 2026-12-10 at 18:09Z: «This website (and materials on it) may not be copied and/or distributed for commercial purposes without prior written permission»; non-commercial copying is free. No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

```
successfactors.py list --host jobpostings.alberta.ca --pages 10 [--with-description] [--max-age DAYS]
```

- **`--pages 10`**: the default of 3 pages stops at 75 vacancies, and the run line says how many are missing.
- **The closing date is on the advert's page only**: `--with-description` opens each one and sets aside what is closed.
  Without it, nothing says that a vacancy is still open.
- **51 of 144 write no closing date**, nearly all «Open until suitable candidate found»: they are emitted up to 60 days after their
  posting.
- **The text of nearly every advert gives an e-mail**, to apply or to ask a question: `--with-description` leaves it in the text.

**Ticket:** #2220.

**Never:** an account, a CV or a job-seeker section, a contact.
