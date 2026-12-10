# Board adapter — JobTH (`www.jobth.com`, Thailand): a general board — **34 236 adverts stated, 10 a page, each opened for its dates, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.jobth.com -->
<!-- script: jobth.py -->
<!-- countries: TH -->
<!-- terms-read: none-found · https://www.jobth.com/ · 2026-12-10 -->
<!-- content: measured · **`jobth.py list`, exit 0: 3 of 3 424 pages read, 30 adverts of the 34 236 stated, 30 emitted** · 2026-12-10 -->
<!-- witness: the site states 34 236, and 3 424 pages of 10 agree; its home page advertises «100,000», which nothing read supports · 2026-12-10 -->

**No terms of use found**, 2026-12-10 at 19:00Z: In a tab, 387 links: none to terms of use.

**What it is:** A Thai board.

```
jobth.py list [--pages N] [--category NNNNNN] [--max-age DAYS]
```

- **3 pages by default.** The whole board is about 37 000 requests: it was not read. `--category` narrows it: accounts and finance
  (`000008`) states 3 121.
- **The day on the list is not the posting day**: most adverts carry the current day. Adverts listed under 10 December had a
  `datePosted` of 27 November, and that one may have moved too. `closes` is what tells an open advert, and it can be more than a year away.
- The first pages repeat a few employers: 11 of the 30 adverts read are from one, the others from another.
- `salary_min` is the number the employer wrote, by the day or by the month: the data of every advert
  read says «MONTH», for 600 baht as for 15 000.
- A contact name, telephones and a street stand on each advert: never emitted.
- A government-jobs section is in the menu: not read apart.

**Ticket:** #2194.

**Never:** an account, a CV or a job-seeker section, a contact.
