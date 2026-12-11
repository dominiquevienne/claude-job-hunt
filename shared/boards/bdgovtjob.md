# Board adapter — BD Govt Job (`bdgovtjob.net`, Bangladesh): a private site that retypes government, bank and NGO notices — **137 running notices on 12 pages, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: bdgovtjob.net -->
<!-- script: bdgovtjob.py -->
<!-- countries: BD -->
<!-- terms-read: personal-use · https://bdgovtjob.net/terms-conditions/ · 2026-12-10 -->
<!-- content: measured · **`bdgovtjob.py list`, exit 0: 12 of 12 pages of running notices read, 137 notices, 136 emitted, 1 closed by its own date; 37 give no number of posts** · 2026-12-10 -->
<!-- witness: none — the site states no total on this list; the pager and the cards read are the only count · 2026-12-10 -->

**What it is:** A private site that republishes public notices.

**The terms**, read on 2026-12-10 at 18:09Z: «অনুমতি ছাড়া কনটেন্ট কপি, পুনঃপ্রকাশ বা বাণিজ্যিকভাবে ব্যবহার করা নিষিদ্ধ»: no copy, republication or commercial use without permission. The text adds that the facts of an official notice belong to the authority that issued it. No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

```
bdgovtjob.py list [--pages N] [--max-age DAYS]
```

- **The site's own filter of running notices**, `/?deadline=active_deadline`, 12 pages, where the whole archive has 129. Each card
  gives its closing days, so no notice is opened.
- **A secondary source**: the institution publishes, this site retypes. `employer` is read out of the title and is null when the
  title does not give it (4 of 136). Check the institution's own notice before applying.
- **One card can group several circulars**, each with its closing day: `closes` is the last, `closing_days` holds them all.
- The same address serves the next year's notice: `ledger_id` carries the closing day.
- `posts` is null when the site writes «অনির্দিষ্ট», not stated.

**Ticket:** #2177.

**Never:** an account, a CV or a job-seeker section, a contact.
