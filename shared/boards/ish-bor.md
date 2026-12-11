# Board adapter — Ish-bor.uz (`ish-bor.uz`, Uzbekistan): a general board of short adverts — **2 766 stated, 12 a page, each opened for its day, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: ish-bor.uz -->
<!-- script: ishbor.py -->
<!-- countries: UZ -->
<!-- terms-read: no-clause · https://ish-bor.uz/foydalanish-shartlari · 2026-12-10 -->
<!-- content: measured · **`ishbor.py list`, exit 0: 3 of 231 pages read, 36 adverts of the 2 766 stated, 34 emitted, 2 set aside as no job offer** · 2026-12-10 -->
<!-- witness: the list states 2 766; 231 pages of 12 is at most 2 772, which agrees · 2026-12-10 -->

**What it is:** An Uzbek board.

**The terms:** <https://ish-bor.uz/foydalanish-shartlari>, read on 2026-12-10: no clause on robots, scraping or automated access.

```
ishbor.py list [--pages N] [--max-age DAYS]
```

- **Not every advert is a job offer.** Of the 36 read, one asked for a loan and one was a person looking for work. Titles that say so are
  counted, never emitted; a title that does not say it passes.
- **No closing date**: an advert is emitted up to 60 days after its day.
- **The organisation is the name on the account, often a person's**: never emitted, `employer` is null.
- A telephone or a messaging name can stand in the text: never emitted.
- The second list, «Ishchilar», is of people seeking work: **never read.**

**Ticket:** #2285.

**Never:** an account, a CV or a job-seeker section, a contact.
