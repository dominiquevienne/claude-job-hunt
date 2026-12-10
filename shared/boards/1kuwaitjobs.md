# Board adapter — 1KuwaitJobs (`1kuwaitjobs.com`, Kuwait): a local free-posting board — **23 adverts a page, newest first, people looking for work never opened**

<!-- verified: 2026-12-10 -->

<!-- hosts: 1kuwaitjobs.com -->
<!-- script: onejobs.py -->
<!-- countries: KW -->
<!-- terms-read: no-clause · https://1kuwaitjobs.com/ · 2026-12-10 -->
<!-- content: measured · **`onejobs.py list --site kuwait --pages 2`, exit 0: 2 of 206 pages, 23 adverts a page, 45 emitted, 1 visa trade set aside, 0 job seekers met** · 2026-12-10 -->
<!-- witness: none: no total is stated, and 206 pages are an archive back to 2018 · 2026-12-10 -->

**What it is:** a board where employers post free of charge. Same build as 1qatarjobs.com, one script for both.

**The terms** are at the foot of every page («Disclaimer and TOS»), read at 13:57Z: the site declines responsibility for what employers
write. No clause speaks of automated access or of copying. `robots.txt` refuses `/cgi-bin/` only.

```
onejobs.py list --site kuwait [--pages N | --full] [--no-open] [--max-age DAYS]
```

- **The date on the list is not the posting date**: an advert listed under «10 December 2026» says «Posted: 22 days ago» on its page.
  `listed` and `posted` are two fields; the age limit uses `listed`.
- **People looking for work post in the same list** («i'm a part time house driver», read on the Kuwaiti board): recognised on the
  title and first words, counted, never opened. Sellers of visa transfers are counted apart.
- **The telephone is drawn as an image**, with a contact name: their presence is declared, neither is read.
- No employer field and no closing date. A salary of 1 is a filled-in form field, not a salary: null.

**Ticket:** #2234.

**Never:** an account, a CV or a job-seeker section, an application form, a contact.
