# Board adapter — SmartJob.az (`smartjob.az`, Azerbaijan): a general board — **801 adverts in its sitemap, each opened for its dates, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: smartjob.az -->
<!-- script: smartjobaz.py -->
<!-- countries: AZ -->
<!-- terms-read: no-clause · https://smartjob.az/istifade-sertleri · 2026-12-10 -->
<!-- content: measured · **`smartjobaz.py list --max-adverts 60`, exit 0: 60 of 801 adverts read, 60 emitted** · 2026-12-10 -->
<!-- witness: the list stated 775 in the morning of 2026-12-10, equal to its sitemap then · 2026-12-10 -->

**What it is:** An Azerbaijani board.

**The terms:** <https://smartjob.az/istifade-sertleri>, read on 2026-12-10: no clause on robots, scraping or automated access.

```
smartjobaz.py list [--max-adverts N | --full] [--max-age DAYS]
```

- **A sample by default**: the 100 adverts changed last. `--full` opens all 801, about 27 minutes; it was not run.
- **The sitemap's date is the last change, not the posting**: an advert of 2026-09-17 carried 2026-12-10 there. `posted` comes from the
  `JobPosting`.
- Some adverts give no closing date: they are emitted up to 60 days after their posting.
- **The sitemap index also names CVs: never read.**
- The advert prints an e-mail to apply to: not emitted, and the record says so when it stands in the advert's text.

**Ticket:** #2288.

**Never:** an account, a CV or a job-seeker section, a contact.
