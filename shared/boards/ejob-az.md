# Board adapter — eJob.az (`ejob.az`, Azerbaijan): a general board — **1 987 adverts stated, 30 a page, each opened for its posting day, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: ejob.az -->
<!-- script: ejobaz.py -->
<!-- countries: AZ -->
<!-- terms-read: none-found · https://ejob.az/ · 2026-12-10 -->
<!-- content: measured · **`ejobaz.py list --pages 2`, exit 0: 2 of 67 pages read, 63 adverts of the 1 987 stated, 63 emitted, 4 repeats of VIP adverts** · 2026-12-10 -->
<!-- witness: the site states 1 987; 67 pages of 30 is at most 2 010, which agrees · 2026-12-10 -->

**What it is:** An Azerbaijani board.

**The terms:** no page of terms was found in the pages read (2026-12-10).

```
ejobaz.py list [--pages N] [--max-age DAYS]
```

- **3 pages by default**, newest first, about 95 adverts. The whole board is 67 pages and about 2 000 requests; it was not read.
- **`validThrough` is the posting day plus 150 days on the 63 adverts read**: a default, not a closing date. `closes` is then null and the
  advert is emitted up to 60 days after its posting.
- **The day printed on a «VIP» card belongs to the paid place**: only those cards have one. These adverts stand at the top of every
  page: each is kept once.
- The advert's page names a contact: never emitted.
- The sitemap holds old adverts and is not read.

**Ticket:** #2286.

**Never:** an account, a CV or a job-seeker section, a contact.
