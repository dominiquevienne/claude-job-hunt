# Board adapter — Government of Nova Scotia (`jobs.novascotia.ca`, Canada): a provincial civil service — **86 vacancies, equal to the total stated, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobs.novascotia.ca -->
<!-- script: successfactors.py -->
<!-- countries: CA -->
<!-- terms-read: no-clause · https://novascotia.ca/terms/ · 2026-12-10 -->
<!-- content: measured · **`successfactors.py list --host jobs.novascotia.ca --pages 10 --with-description`, exit 0: 86 vacancies read, 86 emitted, 2 with no closing date** · 2026-12-10 -->
<!-- witness: the page states 86, equal to the vacancies read · 2026-12-10 -->

**What it is:** The vacancies of the government of Nova Scotia.

**The terms**, read on 2026-12-10 at 18:23Z: The text is about comments and what users post; nothing on copying adverts or on automated access.

```
successfactors.py list --host jobs.novascotia.ca --pages 10 [--with-description] [--max-age DAYS]
```

- **`--pages 10`**: the default of 3 pages stops at 75 vacancies, and the run line says how many are missing.
- **The closing date is on the advert's page only**: `--with-description` opens each one and sets aside what is closed.
  Without it, nothing says that a vacancy is still open.
- **`validThrough` is not the closing day**: it is the day after, and 2028-01-01 on an advert «Posted Until Filled». The line
  «Closing Date: 23-Dec-26» of the text is read first.
- **The text of nearly every advert gives an e-mail**, to apply or to ask a question: `--with-description` leaves it in the text.

**Ticket:** #2219.

**Never:** an account, a CV or a job-seeker section, a contact.
