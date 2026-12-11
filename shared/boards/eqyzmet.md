# Board adapter — Civil-service vacancies of Kazakhstan (`eqyzmet.gov.kz`): the state's own portal — **1 336 vacancies read, equal to the total stated, with the days to apply, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: eqyzmet.gov.kz -->
<!-- script: eqyzmet.py -->
<!-- countries: KZ -->
<!-- terms-read: none-found · https://eqyzmet.gov.kz/ · 2026-12-10 -->
<!-- content: measured · **`eqyzmet.py list`, exit 0: 1 336 vacancies on 27 pages, 690 emitted, 646 closed, read at 20:45 UTC** · 2026-12-10 -->
<!-- witness: the portal states 1 336, equal to the vacancies read · 2026-12-10 -->

**What it is:** The portal where Kazakhstan's state bodies publish their contests. `gov-kz-qyzmet.md` is the older page of the same agency, an
archive since July 2026.

**The terms:** no link to any was found on the home page or the help page (2026-12-10).

```
eqyzmet.py list [--pages N] [--max-age DAYS]
```

- **Applications are open for two days, and often not yet**: 219 of the 690 emitted open after the day of the run. `opens` and `closes` are
  the first and the last day; `applications` says «not yet open» or «open». Re-read every day or two: the next contest comes and goes.
- The list comes from the POST the page itself sends to `/api/vacancies/common`, without token, key or copied header. The run asks 50 a page
  where the page asks 5, every 3 seconds. If the answer changes shape, it stops and says so.
- **Closed contests stay in the portal's «current» list** until it clears them: 646 of 1 336 at 01:45 on 11 December there, counted as closed.
- A contest reserved to serving officials is counted apart, never emitted; none was in the list that day, all were general ones.
- The day is Kazakhstan's, five hours ahead of UTC.
- Contacts of the body, in four fields, and its street: never emitted.
- Its rules file does not read as one: the guard answers «no rules», not certain.

**Ticket:** #2284.

**Never:** an account, a CV or a job-seeker section, a contact.
