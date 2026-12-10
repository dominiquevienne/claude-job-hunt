# Board adapter — JobSearch.az (`jobsearch.az`, Azerbaijan): a general board — **its 30 newest adverts, each opened for its posting day and its deadline, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobsearch.az -->
<!-- script: jobsearchaz.py -->
<!-- countries: AZ -->
<!-- terms-read: none-found · https://jobsearch.az/ · 2026-12-10 -->
<!-- content: measured · **`jobsearchaz.py list`, exit 6: 30 adverts on the first screen, 28 emitted, 2 answered with the list in place of the advert** · 2026-12-10 -->
<!-- witness: none: no total is stated; the 15 categories of `/categories` state 2 070 adverts together, and whether one advert counts in two is not known · 2026-12-10 -->

**What it is:** An Azerbaijani board. Its `robots.txt` is two lines and opens everything.

**The terms:** no page of terms was found in the pages read (2026-12-10).

```
jobsearchaz.py list [--max-age DAYS]
```

- **30 is the first screen, not the board.** The page names the address of the next ones, on `unsu.jobsearch.az`: asked once on 2026-12-10,
  it answered HTTP 200 with an empty page and no data. No header was added to make it answer: nothing after the first screen is read.
- **About 2 040 adverts are missing**: the categories state 2 070 together, an upper bound, since one advert may count in two.
- **The site sometimes answers its list in place of an advert**: 2 of 30 on each of two runs, not the same ones. Such an advert is
  counted as not read and is not asked again; the run ends on 6.
- No `JobPosting`: the dates come from the data the page is drawn from.
- The employer's telephone, e-mail and street are in that data: never emitted, and the record says which were there.
- Its `robots.txt` is two lines and opens everything.

**Ticket:** #2287.

**Never:** an account, a CV or a job-seeker section, a contact.
